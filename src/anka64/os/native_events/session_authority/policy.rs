//! Explicit selected SM149 resource policy. No capacities are ABI constants.
use super::{Account, Actor, Entry, Error, Registry};
use std::mem::size_of;

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Budget { pub records:usize, pub bytes:usize, pub work:u64 }
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Policy {
    pub global:Budget, pub owner:Budget, pub session:Budget,
    pub global_control:Budget, pub owner_control:Budget, pub session_control:Budget,
    pub subjects:usize, pub actors:usize, pub actors_per_subject:usize,
    pub max_lineage:usize, pub arena_bytes:usize,
}
impl Policy {
    pub fn parse(source:&str)->Result<Self,String> {
        let mut vals=std::collections::BTreeMap::new();
        for line in source.lines() {
            let line=line.split('#').next().unwrap_or("").trim();
            if line.is_empty(){continue;}
            let (key,value)=line.split_once('=').ok_or("SM149 policy: expected name=value")?;
            let key=key.trim();
            let value=value.trim().parse::<u64>().map_err(|_|format!("SM149 invalid {key}"))?;
            if vals.insert(key,value).is_some(){return Err(format!("SM149 duplicate {key}"));}
        }
        macro_rules! read {($key:expr)=>{vals.remove($key).ok_or_else(||format!("SM149 missing {}",$key))?};}
        macro_rules! size {($key:expr)=>{usize::try_from(read!($key)).map_err(|_|format!("SM149 {} exceeds host representation",$key))?};}
        macro_rules! budget {($prefix:literal)=>{Budget{records:size!(concat!($prefix,"_records")),bytes:size!(concat!($prefix,"_bytes")),work:read!(concat!($prefix,"_work"))}};}
        let p=Self{global:budget!("global"),owner:budget!("owner"),session:budget!("session"),
            global_control:budget!("global_control"),owner_control:budget!("owner_control"),session_control:budget!("session_control"),
            subjects:size!("subjects"),actors:size!("actors"),actors_per_subject:size!("actors_per_subject"),
            max_lineage:size!("max_lineage"),arena_bytes:size!("arena_bytes")};
        if !vals.is_empty(){return Err(format!("SM149 unknown fields {:?}",vals.keys()));}
        p.validate().map_err(|e|format!("SM149 incompatible policy {e:?}: {p:?}"))?;
        Ok(p)
    }
    pub fn selected()->Result<Self,String> {
        match std::env::var_os("ANKA_SESSION_AUTHORITY_CONFIG") {
            None=>Self::parse(include_str!("../../../../../config/session-authority.conf")),
            Some(path)=>{
                if path.is_empty(){return Err("ANKA_SESSION_AUTHORITY_CONFIG must name a file".into());}
                Self::parse(&std::fs::read_to_string(path).map_err(|e|format!("ANKA_SESSION_AUTHORITY_CONFIG: {e}"))?)
            }
        }
    }
    pub(super) fn slots(self)->Option<usize>{self.global.records.checked_add(self.global_control.records)}
    pub(super) fn arena_size(self,entries:usize,subjects:usize,actors:usize)->Option<usize>{
        size_of::<Registry>().checked_add(entries.checked_mul(size_of::<Entry>())?)?
            .checked_add(subjects.checked_mul(size_of::<Account>())?)?
            .checked_add(actors.checked_mul(size_of::<Actor>())?)
    }
    pub(super) fn attempt_work(self,native_records:usize)->Option<u64>{
        // Conservative scan schedule, not wall time. The bounded ancestry walk
        // may look up every parent; native sealed admission scans the NE arena.
        let pass=self.slots()?.checked_add(self.subjects)?.checked_add(self.actors)?.checked_add(native_records)?;
        let passes=self.max_lineage.checked_mul(4)?.checked_add(64)?;
        u64::try_from(pass.checked_mul(passes)?.checked_add(1)?).ok()
    }
    pub(super) fn validate(self)->Result<(),Error>{
        fn within(a:Budget,b:Budget)->bool{a.records>0&&a.records<=b.records&&a.bytes>0&&a.bytes<=b.bytes&&a.work>0&&a.work<=b.work}
        let slots=self.slots().ok_or(Error::Policy)?;
        if self.subjects==0||self.actors==0||self.actors_per_subject==0||self.actors_per_subject>self.actors
            ||self.max_lineage==0||self.max_lineage>self.global.records
            || !within(self.owner,self.global)|| !within(self.session,self.global)
            || !within(self.owner_control,self.global_control)||!within(self.session_control,self.global_control)
            || self.owner.records<2||self.session.records<2
            || self.global.bytes<self.subjects.checked_mul(size_of::<Account>()).ok_or(Error::Policy)?
            || self.owner.bytes<size_of::<Account>().checked_add(size_of::<Actor>()).ok_or(Error::Policy)?
            || self.arena_size(slots,self.subjects,self.actors).is_none_or(|n|n>self.arena_bytes||n>isize::MAX as usize)
            || self.global.records.checked_add(self.global_control.records).is_none()
            || self.global.bytes.checked_add(self.global_control.bytes).is_none()
            || self.global.work.checked_add(self.global_control.work).is_none()
            || self.owner.work.checked_add(self.owner_control.work).is_none()
            || self.session.work.checked_add(self.session_control.work).is_none() {
            return Err(Error::Policy);
        }
        Ok(())
    }
}
