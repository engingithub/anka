//! Live private SU113 dialogue. A public report cannot construct this owner.
//! The fixed importer never creates Approval, Checkpoint, Journal or Store.
use super::{owner::{Owner,Phase,View},types::*};
pub(in crate::anka64) const PACKET: usize = 640;
const ACK: &[u8;8] = b"SH113A1\0";
const CLOSED: &[u8;8] = b"SH113C1\0";
#[derive(Clone, Debug, PartialEq, Eq)]
struct Snapshot {
    sequence:u64, config:Config, intent:Intent, binding:Binding, view:View,
    size:u64, wallfloor:u64, ceiling:u64,
}
fn decode(raw:&[u8], nonce:Digest)->Result<Snapshot,()> {
    if raw.len()!=PACKET || &raw[..8]!=b"SH113P1\0" || raw[8..40]!=nonce || nonce==ZERO {return Err(());}
    let n=|i:usize|u64::from_le_bytes(raw[40+i*8..48+i*8].try_into().unwrap());
    let d=|i:usize|->Digest {raw[160+i*32..192+i*32].try_into().unwrap()};
    if !matches!(n(0),1|2) || n(1)!=1 || n(2)!=0 || n(13)!=1 || n(14)!=1 {return Err(());}
    let config=Config {installation:d(0),bootstrap:d(1),issuer:d(2),provider:d(3),snapshot:d(4),
                       platform:1,age:n(11),bytes:n(12)};
    let intent=Intent {operation:Operation::Enroll,transaction:d(5),provider:d(3),baseline:None,
        candidate:Record {installation:d(0),revision:1,root:d(1),issuer:d(2),trust:d(6),
            credential:d(7),policy:d(8),bundle:d(9),person:d(10),platform:1}};
    let binding=Binding {session:d(11),owner:d(12),incarnation:d(13),query:d(14),installation:d(0),platform:1};
    if !intent.valid(&config) || config.snapshot!=intent.candidate.bundle || !binding.valid() {return Err(());}
    Ok(Snapshot {sequence:n(0),config,intent,binding,size:n(10),wallfloor:n(8),ceiling:n(9),
        view:View {phase:Phase::Open,work:n(3),start:n(4),deadline:n(5),last:Now {tick:n(6),wall:n(7)}}})
}
/// Exists only in the supervising setup invocation and is never serialized.
/// Drop fences a partially imported owner on cancellation, EOF or worker failure.
pub(in crate::anka64) struct Exchange {
    nonce:Digest, baseline:Option<Snapshot>, owner:Option<Owner>, complete:bool, failed:bool,
}
impl Exchange {
    pub(in crate::anka64) fn new(nonce:Digest)->Result<Self,()> {
        if nonce==ZERO {return Err(());}
        Ok(Self {nonce,baseline:None,owner:None,complete:false,failed:false})
    }
    pub(in crate::anka64) fn complete(&self)->bool {self.complete && !self.failed}
    pub(in crate::anka64) fn packet(&mut self, raw:&[u8])->Result<Vec<u8>,()> {
        let result=self.step(raw);
        if result.is_err() {self.failed=true;self.fence();}
        result
    }
    fn step(&mut self,raw:&[u8])->Result<Vec<u8>,()> {
        if self.complete || self.failed {return Err(());}
        let v=decode(raw,self.nonce)?;
        if self.baseline.is_none() {
            if v.sequence!=1 {return Err(());}
            let mut owner=Owner::from_setup(v.config.clone(),v.intent.clone(),v.binding.clone(),
                v.view.clone(),v.size,v.wallfloor,v.ceiling)?;
            owner.reserve_probe(&v.config,v.view.last)?;
            let remaining=owner.view().work;
            self.owner=Some(owner);self.baseline=Some(v);
            let mut reply=ACK.to_vec();reply.extend_from_slice(raw);reply.extend(remaining.to_le_bytes());return Ok(reply);
        }
        let old=self.baseline.as_ref().ok_or(())?;
        if v.sequence!=2 || v.config!=old.config || v.intent!=old.intent || v.binding!=old.binding ||
            v.size!=old.size || v.wallfloor!=old.wallfloor || v.view.start!=old.view.start {return Err(());}
        let owner=self.owner.as_mut().ok_or(())?;
        owner.sync_setup(v.view.work,v.view.deadline,v.ceiling,v.view.last)?;
        // No deployed local approval/checkpoint supplier is registered. Exercise
        // the actual IE110 transition; identity alone must close without staging.
        if owner.prepare(&v.config,None,v.view.last) || owner.view().phase!=Phase::Closed {return Err(());}
        let remaining=owner.view().work;
        self.complete=true;
        let mut reply=CLOSED.to_vec();reply.extend_from_slice(raw);reply.extend(remaining.to_le_bytes());Ok(reply)
    }
    fn fence(&mut self) {
        if let Some(owner)=self.owner.as_mut() {
            let v=owner.view();if v.phase!=Phase::Closed {owner.close(v.last);}
        }
    }
}
impl Drop for Exchange {fn drop(&mut self){self.fence();}}
#[cfg(test)]
#[path="setup_bridge_tests.rs"] mod tests;
