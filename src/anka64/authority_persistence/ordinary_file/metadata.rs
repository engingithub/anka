//! FM150 native observation. No Unix ownership, mode, descriptors or host stat.
//! Clock/realm/grant evidence comes exclusively from the trusted adapter.
use super::{Namespace, snapshots::Actor};
use crate::anka64::authority_persistence::{Error,Verdict};

#[derive(Clone,Copy,Debug,PartialEq,Eq)]
pub(crate) enum Kind { File, Directory }
#[derive(Clone,Copy,Debug,PartialEq,Eq)]
pub(crate) struct Key {
    pub kind:Kind, pub anchor:u64, pub installation:u64, pub realm:u64,
    pub object:u64, pub generation:u64,
}
#[derive(Clone,Copy,Debug,PartialEq,Eq)]
pub(crate) struct View {
    pub key:Key, pub revision:u64, pub version:u64, pub extent:Option<u64>,
    pub cut:u64,
}
/// Exact live FS129 handle identity, never serialized to the guest.
#[derive(Clone,Copy,Debug,PartialEq,Eq)]
pub(crate) struct HandleToken { pub session:u64, pub slot:usize, pub epoch:u64 }
#[derive(Clone,Copy,Debug,PartialEq,Eq)]
pub(crate) struct Request {
    pub namespace:Namespace, pub actor:Actor, pub session:u64,
    pub view:View, pub handle:Option<HandleToken>,
}
#[derive(Clone,Copy,Debug,PartialEq,Eq)]
pub(crate) enum Field { Access, Modification }
#[derive(Clone,Copy,Debug,PartialEq,Eq)]
pub(crate) struct WallTime {
    pub seconds:u64, pub nanoseconds:u64, pub source:u64, pub sample:u64,
}
impl WallTime {
    fn valid(self)->bool {
        self.seconds<=i64::MAX as u64 && self.nanoseconds<1_000_000_000
            && self.source!=0 && self.sample!=0
    }
}
/// Evidence carries the request and field it actually attests; a valid
/// sample from another view/field/cut cannot be silently reused.
#[derive(Clone,Copy,Debug,PartialEq,Eq)]
pub(crate) struct TimeEvidence {
    pub request:Request, pub field:Field, pub time:WallTime, pub verdict:Verdict,
}
impl TimeEvidence {
    fn for_request(self,r:Request,f:Field)->Option<WallTime>{
        (self.request==r && self.field==f && self.verdict==Verdict::Valid && self.time.valid()).then_some(self.time)
    }
}
#[derive(Clone,Copy,Debug,PartialEq,Eq)]
pub(crate) struct Observation {
    pub view:View, pub access:Option<WallTime>, pub modification:Option<WallTime>,
    pub request:Request,
}
// 17 little-endian words, fits the existing DR132 reply buffer.
// Clock-source/sample identities stay in the trusted adapter, not the wire.
// Absence is explicit. Unknown times have no source/sample and are NOT epoch.
pub(crate) const BYTES:usize=17*8;
impl Observation {
    pub(crate) fn encode(self)->[u8;BYTES] {
        let v=self.view; let k=v.key;
        let mut words=[0u64;17];
        words[..11].copy_from_slice(&[match k.kind{Kind::File=>0,Kind::Directory=>1},
            k.anchor,k.installation,k.realm,k.object,k.generation,v.revision,v.version,
            u64::from(v.extent.is_some()),v.extent.unwrap_or(0),v.cut]);
        for (i,time) in [(11,self.access),(14,self.modification)] {
            if let Some(t)=time {words[i..i+3].copy_from_slice(&[1,t.seconds,t.nanoseconds]);}
        }
        let mut out=[0;BYTES];
        for (i,w) in words.into_iter().enumerate(){out[i*8..i*8+8].copy_from_slice(&w.to_le_bytes());}
        out
    }
}
/// The provider is trusted to attest the exact request and field. It must
/// return absence for unrecorded views, including after restart; a query-time
/// wall clock, host mtime, logical revision or authorization tick is not evidence.
pub(crate) fn recheck(e:&mut impl super::directories::Evidence,r:Request)->Result<(),Error>{
    if e.metadata_realm(r.namespace)!=Some(r.view.key.realm) || r.view.key.realm==0
        || e.metadata_authorize(r)!=Verdict::Valid{return Err(Error::Authority)}
    Ok(())
}
pub(crate) fn observe(e:&mut impl super::directories::Evidence,r:Request)->Result<Observation,Error>{
    recheck(e,r)?;
    let access=e.metadata_time(r,Field::Access).and_then(|t|t.for_request(r,Field::Access));
    let modification=e.metadata_time(r,Field::Modification).and_then(|t|t.for_request(r,Field::Modification));
    recheck(e,r)?;
    Ok(Observation{view:r.view,access,modification,request:r})
}

impl View {
    /// Guest expectation is only a comparison operand, never evidence.
    pub(crate) fn expected(bytes:&[u8])->Result<Self,Error>{
        if bytes.len()!=BYTES{return Err(Error::InvalidRequest)}
        let mut w=[0u64;17];
        for(i,b)in bytes.chunks_exact(8).enumerate(){w[i]=u64::from_le_bytes(b.try_into().map_err(|_|Error::InvalidRequest)?);}
        if w[0]!=0 || w[1..8].contains(&0) || w[5]!=1 || w[8]!=1{return Err(Error::InvalidRequest)}
        Ok(Self{key:Key{kind:Kind::File,anchor:w[1],installation:w[2],realm:w[3],object:w[4],generation:w[5]},
            revision:w[6],version:w[7],extent:Some(w[9]),cut:w[10]})
    }
    pub(crate) fn same_version(self,other:Self)->bool{
        self.key==other.key && self.revision==other.revision && self.version==other.version && self.extent==other.extent
    }
}
