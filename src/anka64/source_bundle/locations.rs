//! TH141: immutable diagnostic evidence bound to exact input and output bytes.
//! Labels never participate in source-member authorization or include lookup.
use super::*;

#[derive(Clone,Debug,PartialEq,Eq)]
pub struct SourceMap { wire:Vec<u8> }
#[derive(Clone,Debug,PartialEq,Eq)]
pub struct SourceLocation<'a> {
    pub member:&'a str, pub physical_offset:u64, pub physical_line:u64,
    pub presumed_line:u64, pub presumed_name:&'a [u8],
}
fn word(b:&[u8],at:usize)->Option<u64> {Some(u64::from_le_bytes(b.get(at..at.checked_add(8)?)?.try_into().ok()?))}
impl SourceMap {
    pub(super) fn from_parts(bundle:&SourceBundle,source:&[u8],records:&[u8],names:&[u8])
        ->Result<Self,AnkaPreprocessError> {
        let invalid=||AnkaPreprocessError::InvalidResultGeometry;
        if records.len()%64!=0 || records.len()/64>bundle.policy.location_records as usize
            || names.len()>bundle.policy.logical_name_bytes as usize {return Err(invalid());}
        let members:Vec<_>=bundle.members().collect();
        let mut end=0;
        for r in records.chunks_exact(64) {
            let w=|i:usize|word(r,i*8).unwrap();
            let m=members.get(usize::try_from(w(2)).map_err(|_|invalid())?).ok_or_else(invalid)?;
            if w(0)!=end || w(1)<=end || w(1)>source.len() as u64 || w(3)>m.bytes.len() as u64
                || w(4)==0 || w(5)==0 || w(4)>i64::MAX as u64 || w(5)>i64::MAX as u64
                || w(6)>names.len() as u64 || w(7)>names.len() as u64-w(6)
                || names[w(6) as usize..(w(6)+w(7)) as usize].contains(&0) {return Err(invalid());}
            end=w(1);
        }
        if end!=source.len() as u64 {return Err(invalid());}
        let identity=bundle.canonical_bytes().map_err(|_|invalid())?;
        let size=40usize.checked_add(identity.len()).and_then(|n|n.checked_add(source.len()))
            .and_then(|n|n.checked_add(records.len())).and_then(|n|n.checked_add(names.len())).ok_or_else(invalid)?;
        let mut wire=Vec::new();wire.try_reserve_exact(size).map_err(|_|AnkaPreprocessError::StoragePolicy)?;
        if wire.capacity()>size {return Err(AnkaPreprocessError::StoragePolicy);}
        wire.extend_from_slice(b"TH141M1\0");
        for n in [identity.len(),source.len(),records.len()/64,names.len()] {wire.extend_from_slice(&(n as u64).to_le_bytes());}
        for part in [identity.as_slice(),source,records,names] {wire.extend_from_slice(part);}
        Ok(Self {wire})
    }
    /// Complete evidence, including exact bundle policy and output. Read only;
    /// there is no public constructor from a guest-supplied byte vector.
    pub fn bytes(&self)->&[u8] {&self.wire}
    pub fn matches(&self,bundle:&SourceBundle,source:&[u8])->bool {
        let Some(n)=word(&self.wire,8).and_then(|n|usize::try_from(n).ok()) else{return false;};
        if word(&self.wire,16)!=Some(source.len() as u64) {return false;}
        let Ok(b)=bundle.canonical_bytes() else{return false;};
        self.wire.get(40..40+n)==Some(b.as_slice()) && self.wire.get(40+n..40+n+source.len())==Some(source)
    }
    /// Query a token interval. Leading trivia belongs to that token. Physical
    /// offset denotes its origin token; it is never a presumed filename lookup.
    pub fn locate<'a>(&'a self,bundle:&'a SourceBundle,offset:u64)->Option<SourceLocation<'a>> {
        let n=word(&self.wire,8)? as usize;let size=word(&self.wire,16)? as usize;
        let count=word(&self.wire,24)? as usize;let start=40+n+size;
        let names=self.wire.get(start+count*64..)?;
        let records=self.wire.get(start..start+count*64)?;
        // Maps originate only from validated immutable construction. Require the
        // same canonical bundle even for read-only diagnostic lookup.
        if self.wire.get(40..40+n)!=Some(bundle.canonical_bytes().ok()?.as_slice()){return None;}
        let i=records.chunks_exact(64).position(|r|word(r,0).unwrap()<=offset && offset<word(r,8).unwrap())?;
        let r=&records[i*64..i*64+64];let w=|j:usize|word(r,j*8).unwrap();
        Some(SourceLocation {member:bundle.members().nth(w(2) as usize)?.logical_name(),physical_offset:w(3),
            physical_line:w(4),presumed_line:w(5),presumed_name:names.get(w(6) as usize..(w(6)+w(7)) as usize)?})
    }
    #[cfg(test)]
    pub(crate) fn fixture(bundle:&SourceBundle,source:&[u8])->Self {
        let member=bundle.members().position(|m|m.logical_name()==bundle.root_name()).unwrap();
        let name=bundle.root_name().as_bytes();let mut record=Vec::new();
        if !source.is_empty(){for n in [0,source.len() as u64,member as u64,0,1,1,0,name.len() as u64]{record.extend(n.to_le_bytes());}}
        Self::from_parts(bundle,source,&record,name).unwrap()
    }
}
#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn th141_locations_bind_exact_text_bundle_policy_and_physical_origin(){
        let b=SourceBundle::new("physical.c",[SourceBundleMember::new("physical.c",b"x\n".to_vec()).unwrap()]).unwrap();
        let mut r=Vec::new();for n in [0u64,2,0,0,1,42,0,13]{r.extend(n.to_le_bytes());}
        let m=SourceMap::from_parts(&b,b"x\n",&r,b"../../private").unwrap();
        assert!(m.matches(&b,b"x\n"));assert!(!m.matches(&b,b"y\n"));
        let l=m.locate(&b,0).unwrap();assert_eq!(l.member,"physical.c");assert_eq!(l.presumed_line,42);
        assert_eq!(l.presumed_name,b"../../private");
        let mut p=b.policy();p.location_records+=1;let changed=b.clone().with_policy(p).unwrap();
        assert!(!m.matches(&changed,b"x\n"));assert!(m.locate(&changed,0).is_none());
        for (at,value) in [(0,1u64),(8,3),(16,1),(24,3),(32,0),(40,0),(48,14),(56,14)]{
            let mut bad=r.clone();bad[at..at+8].copy_from_slice(&value.to_le_bytes());
            assert!(SourceMap::from_parts(&b,b"x\n",&bad,b"../../private").is_err());
        }
        assert!(SourceMap::from_parts(&b,b"x\n",&[],&[]).is_err());
    }
}
