//! Live private SU113 dialogue. A public report cannot construct this owner.
//! The importer checks local InitialPermit and authenticated read-only Checkpoint
//! evidence from its private worker. SU116 additionally verifies the live action
//! grant and exact externally committed result; no public report creates Approval.
use super::{owner::{Owner,Phase,View},types::*};
pub(in crate::anka64) const PACKET: usize = 640;
const ACK: &[u8;8] = b"SH113A1\0";
const CLOSED: &[u8;8] = b"SH113C1\0";
#[derive(Clone, Debug, PartialEq, Eq)]
struct Snapshot {
    sequence:u64, config:Config, intent:Intent, binding:Binding, view:View,
    size:u64, wallfloor:u64, ceiling:u64, permit:Option<PermitObservation>, checkpoint:Option<CheckpointObservation>, action:Option<ActionObservation>,
}
#[derive(Clone,Debug,PartialEq,Eq)]
struct ActionObservation {version:u64,serial:u64,observed:u64,until:u64,committed:bool}
impl ActionObservation {
    fn same_scope(&self,b:&Self)->bool {self.version==b.version && self.serial==b.serial && self.observed==b.observed && self.until==b.until}
    fn evidence(&self,v:&Snapshot)->Result<Approval,()> {
        let p=v.permit.as_ref().ok_or(())?;
        Ok(Approval {config:v.config.clone(),intent:v.intent.clone(),binding:v.binding.clone(),root:p.root,
            person:v.intent.candidate.person,first:self.observed,until:self.until,observed:self.observed,
            identity:Verdict::Valid,entitlement:Verdict::Valid,authentic:Verdict::Valid,current:Verdict::Valid,
            possession:Verdict::Valid,custody:Verdict::Valid,initial:Some(p.initial(v))})
    }
}
#[derive(Clone,Debug,PartialEq,Eq)]
struct CheckpointObservation {root:Digest,provider:Digest,epoch:u64,version:u64,serial:u64,observed:u64,until:u64,journal:Digest}
impl CheckpointObservation {
    fn same_scope(&self,b:&Self)->bool {self.root==b.root && self.provider==b.provider && self.epoch==b.epoch && self.version==b.version && self.serial==b.serial && self.journal==b.journal && self.observed<=b.observed && b.until<=self.until}
    fn evidence(&self)->Checkpoint {Checkpoint {record:None,provider:self.provider,observed:self.observed,until:self.until,authentic:Verdict::Valid,current:Verdict::Valid,independent:Verdict::Valid}}
}
#[derive(Clone,Debug,PartialEq,Eq)]
struct PermitObservation {root:Digest,digest:Digest,first:u64,until:u64,observed:u64,version:u64}
impl PermitObservation {
    fn initial(&self,v:&Snapshot)->InitialPermit {
        InitialPermit {root:self.root,installation:v.config.installation,person:v.intent.candidate.person,
            policy:v.intent.candidate.policy,query:v.binding.query,observed_wall:self.observed,
            first:self.first,until:self.until,person_kind:1,enroll:true,selected:Verdict::Valid,
            identity:Verdict::Valid,possession:Verdict::Valid,identity_current:Verdict::Valid,
            authentic:Verdict::Valid,current:Verdict::Valid}
    }
    fn same_scope(&self,other:&Self)->bool {
        self.root==other.root && self.digest==other.digest && self.first==other.first &&
        self.until==other.until && self.version==other.version && self.observed<=other.observed
    }
}
fn decode(raw:&[u8], nonce:Digest)->Result<Snapshot,()> {
    if !matches!(raw.len(),PACKET|744|888|936) || &raw[..8]!=b"SH113P1\0" || raw[8..40]!=nonce || nonce==ZERO {return Err(());}
    let n=|i:usize|u64::from_le_bytes(raw[40+i*8..48+i*8].try_into().unwrap());
    let d=|i:usize|->Digest {raw[160+i*32..192+i*32].try_into().unwrap()};
    if !matches!(n(0),1|2|3) || n(1)!=1 || n(2)!=0 || n(13)!=1 || n(14)!=1 {return Err(());}
    let config=Config {installation:d(0),bootstrap:d(1),issuer:d(2),provider:d(3),snapshot:d(4),
                       platform:1,age:n(11),bytes:n(12)};
    let intent=Intent {operation:Operation::Enroll,transaction:d(5),provider:d(3),baseline:None,
        candidate:Record {installation:d(0),revision:1,root:d(1),issuer:d(2),trust:d(6),
            credential:d(7),policy:d(8),bundle:d(9),person:d(10),platform:1}};
    let binding=Binding {session:d(11),owner:d(12),incarnation:d(13),query:d(14),installation:d(0),platform:1};
    if !intent.valid(&config) || config.snapshot!=intent.candidate.bundle || !binding.valid() {return Err(());}
    let permit=if raw.len()>=744 {
        let b=&raw[PACKET..744];let word=|i:usize|u64::from_le_bytes(b[72+i*8..80+i*8].try_into().unwrap());
        if &b[..8]!=b"SH114L1\0" {return Err(());}
        let p=PermitObservation {root:b[8..40].try_into().unwrap(),digest:b[40..72].try_into().unwrap(),
            first:word(0),until:word(1),observed:word(2),version:word(3)};
        if p.root!=config.bootstrap || p.digest==ZERO || p.first==0 || p.first>p.observed ||
            p.observed!=n(7) || p.observed>=p.until || p.until-p.first>3600 || n(9)>p.until ||
            p.version==u64::MAX {return Err(());}
        Some(p)
    } else {None};
    let checkpoint=if raw.len()>=888 {
        let b=&raw[744..888];let word=|i:usize|u64::from_le_bytes(b[72+i*8..80+i*8].try_into().unwrap());
        if &b[..8]!=b"SH115K1\0" {return Err(());}
        let k=CheckpointObservation {root:b[8..40].try_into().unwrap(),provider:b[40..72].try_into().unwrap(),
            epoch:word(0),version:word(1),serial:word(2),observed:word(3),until:word(4),journal:b[112..144].try_into().unwrap()};
        if k.root!=config.bootstrap || k.provider!=config.provider || k.epoch==0 || k.journal==ZERO || k.serial==u64::MAX ||
            k.version!=permit.as_ref().ok_or(())?.version || k.observed==0 ||
            !fresh(k.observed,k.until,config.age,n(7)) || k.until-k.observed>5 || n(9)>k.until {return Err(());}
        Some(k)
    } else {None};
    let action=if raw.len()==936 {
        let b=&raw[888..];let word=|i:usize|u64::from_le_bytes(b[8+i*8..16+i*8].try_into().unwrap());
        if &b[..8]!=b"SH116A1\0" || word(4)>1 {return Err(());}
        let k=checkpoint.as_ref().ok_or(())?;
        let a=ActionObservation {version:word(0),serial:word(1),observed:word(2),until:word(3),committed:word(4)==1};
        if k.version.checked_add(1)!=Some(a.version) || k.serial.checked_add(1)!=Some(a.serial) ||
            !fresh(a.observed,a.until,config.age,n(7)) || a.observed<k.observed || a.until>k.until ||
            a.until-a.observed>5 || n(9)>a.until || (n(0)==2 && a.committed) || (n(0)==3 && !a.committed) || n(0)==1 {
            return Err(());
        }Some(a)
    }else{if n(0)==3{return Err(());}None};
    Ok(Snapshot {action,checkpoint,permit,sequence:n(0),config,intent,binding,size:n(10),wallfloor:n(8),ceiling:n(9),
        view:View {phase:Phase::Open,work:n(3),start:n(4),deadline:n(5),last:Now {tick:n(6),wall:n(7)}}})
}
/// Exists only in the supervising setup invocation and is never serialized.
/// Drop fences a partially imported owner on cancellation, EOF or worker failure.
pub(in crate::anka64) struct Exchange {
    nonce:Digest, baseline:Option<Snapshot>, owner:Option<Owner>, complete:bool, failed:bool, permit_checked:bool, checkpoint_checked:bool, pending:Option<ActionObservation>, published:bool,
}
impl Exchange {
    pub(in crate::anka64) fn new(nonce:Digest)->Result<Self,()> {
        if nonce==ZERO {return Err(());}
        Ok(Self {nonce,baseline:None,owner:None,complete:false,failed:false,permit_checked:false,checkpoint_checked:false,pending:None,published:false})
    }
    pub(in crate::anka64) fn complete(&self)->bool {self.complete && !self.failed}
    pub(in crate::anka64) fn permit_checked(&self)->bool {self.complete() && self.permit_checked}
    pub(in crate::anka64) fn checkpoint_checked(&self)->bool {self.complete() && self.checkpoint_checked}
    pub(in crate::anka64) fn published(&self)->bool {self.complete() && self.published}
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
        if v.sequence!=(if self.pending.is_some(){3}else{2}) || v.config!=old.config || v.intent!=old.intent || v.binding!=old.binding ||
            v.size!=old.size || v.wallfloor!=old.wallfloor || v.view.start!=old.view.start {return Err(());}
        match (&old.permit,&v.permit) {
            (None,None)=>(),(Some(a),Some(b)) if a.same_scope(b)=>(),_=>return Err(()),
        }
        match (&old.checkpoint,&v.checkpoint) {
            (None,None)=>(),(Some(a),Some(b)) if a.same_scope(b)=>(),_=>return Err(()),
        }
        let owner=self.owner.as_mut().ok_or(())?;
        owner.sync_setup(v.view.work,v.view.deadline,v.ceiling,v.view.last)?;
        if let Some(action)=&v.action {
            let a=action.evidence(&v)?;let k=v.checkpoint.as_ref().ok_or(())?.evidence();
            let j=Journal {intent:v.intent.clone(),binding:v.binding.clone(),durable:Verdict::Valid};
            let tag=if let Some(pending)=&self.pending {
                if !pending.same_scope(action) || !action.committed ||
                    !owner.complete_external(&v.config,&a,&k,&j,&v.intent.candidate,v.view.last) {return Err(());}
                self.published=true;self.complete=true;b"SH116C1\0"
            }else{
                if action.committed || !owner.prepare(&v.config,Some((&a,&k)),v.view.last) ||
                    !owner.submit(&v.config,&a,&k,&j,v.view.last) {return Err(());}
                self.pending=Some(action.clone());self.permit_checked=true;self.checkpoint_checked=true;b"SH116S1\0"
            };
            let mut reply=tag.to_vec();reply.extend_from_slice(raw);reply.extend(owner.view().work.to_le_bytes());return Ok(reply);
        }
        if self.pending.is_some(){return Err(());}
        if let Some(p)=&v.permit {
            if !owner.inspect_initial(&p.initial(&v),v.view.last) {return Err(());}
            self.permit_checked=true;
        }
        if let Some(k)=&v.checkpoint {
            if !owner.inspect_checkpoint(&k.evidence(),v.view.last) {return Err(());}
            let j=Journal {intent:v.intent.clone(),binding:v.binding.clone(),durable:Verdict::Valid};
            if !owner.inspect_journal(&j,v.view.last) {return Err(());}
            self.checkpoint_checked=true;
        }
        // Checked local permission and a checkpoint do not supply action approval. The
        // real IE110 transition still closes without a current action grant.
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
