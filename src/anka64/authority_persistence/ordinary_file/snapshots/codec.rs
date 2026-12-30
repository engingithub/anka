//! Canonical bounded FS129 catalog. No serialized live handles or Rust pointers.
use super::*;
const MAGIC:&[u8;8]=b"ANKAFS02";
#[derive(Clone,Copy,Debug,PartialEq,Eq)]
pub(super) struct Version {pub id:u64,pub revision:u64,pub length:u64,pub crc:u64,pub phase:u64}
#[derive(Clone,Copy,Debug,PartialEq,Eq)]
pub(super) struct Mutation {pub request:u64,pub actor:Actor,pub expected:u64,pub offset:u64,pub count:u64,pub committed:bool}
#[derive(Clone,Debug,PartialEq,Eq)]
pub(super) struct State {
    pub namespace:Namespace,pub profile:Profile,pub sequence:u64,pub session:u64,
    pub high:u64,pub read_high:u64,pub remaining:u64,pub used:u64,pub name:String,pub head:u64,
    pub versions:Vec<Version>,pub pending:Option<Mutation>,pub last:Option<Mutation>,
}
impl State {
    pub(super) fn valid(&self)->bool {
        let s=self;let p=s.profile;
        if !s.namespace.valid() || !p.valid() || s.sequence==0 || s.session==0 || s.remaining>p.work
            || s.versions.len()>p.versions || (!s.name.is_empty() && !component(&s.name)) {return false}
        let mut used=match p.service(){Some(v)=>v,None=>return false};let mut candidate=0;
        for (i,v) in s.versions.iter().enumerate() {
            if v.id==0 || v.id>s.high || v.revision==0 || v.revision>v.id || !matches!(v.phase,1..=3)
                || s.versions[..i].iter().any(|old|old.id==v.id) || (v.length==0 && v.crc!=0) {return false}
            used=match p.charge(v.length).and_then(|n|used.checked_add(n)){Some(n)=>n,None=>return false};
            if v.phase==2 {candidate+=1;}
        }
        if used!=s.used || used>p.owner_bytes || p.other_bytes.checked_add(used).is_none_or(|n|n>p.total_bytes) {return false}
        let head=s.versions.iter().find(|v|v.id==s.head);
        if s.head!=0 && head.is_none_or(|v|v.phase!=1) {return false}
        if (s.head!=0 || s.high!=0) && s.name.is_empty() {return false}
        for m in [s.last,s.pending].into_iter().flatten() {
            if m.request==0 || m.request>s.high || !m.actor.valid() || m.expected==u64::MAX
                || (m.expected==0 && (m.offset!=0 || m.count!=0))
                || (m.expected!=0 && ((m.count==0 && m.offset!=0) || m.count>p.window as u64)) {return false}
            if m.committed {
                if head.is_none_or(|v|v.id!=m.request || m.expected.checked_add(1)!=Some(v.revision) || (m.count==0 && v.length!=0)) {return false}
            } else if head.map_or(0,|v|v.revision)!=m.expected {return false}
        }
        if let Some(m)=s.pending {
            if m.committed || m.request!=s.high || candidate!=1 || s.last.is_some_and(|last|last.request>=m.request) {return false}
            let Some(v)=s.versions.iter().find(|v|v.id==m.request) else {return false};
            let old_length=head.map_or(0,|v|v.length);
            if v.phase!=2 || v.revision!=m.expected+1 || m.offset>old_length
                || m.offset.checked_add(m.count).is_none_or(|end|v.length!=(if m.count==0 {0} else {old_length.max(end)})) {return false}
        } else if candidate!=0 || s.high!=s.last.map_or(0,|m|m.request) {return false}
        if s.head!=0 && s.last.is_none() {return false}
        if s.high==0 && (!s.versions.is_empty() || s.head!=0 || s.last.is_some() || s.pending.is_some()) {return false}
        true
    }
}
fn put(b:&mut[u8],word:usize,n:u64){let start=8+word*8;b[start..start+8].copy_from_slice(&n.to_le_bytes());}
fn get(b:&[u8],word:usize)->u64{let start=8+word*8;u64::from_le_bytes(b[start..start+8].try_into().unwrap())}
fn mutation(b:&mut[u8],start:usize,m:Option<Mutation>){if let Some(m)=m {
    // Tag 2 is an explicit truncate. Canonical re-encoding rejects a
    // malformed legacy tag 1 with expected != 0 and count == 0.
    let tag=if m.expected!=0 && m.count==0 {2} else {1};
    for (i,n) in [tag,m.request,m.actor.caller.owner,m.actor.caller.incarnation,m.actor.executor,m.actor.execution,m.expected,m.offset,m.count,u64::from(m.committed)].into_iter().enumerate(){put(b,start+i,n);}
}}
fn read_mutation(b:&[u8],start:usize)->Result<Option<Mutation>,Error>{
    match get(b,start){0=>Ok(None),1|2=>{
        let committed=match get(b,start+9){0=>false,1=>true,_=>return Err(Error::CorruptRecord)};
        Ok(Some(Mutation{request:get(b,start+1),actor:Actor{caller:Caller{owner:get(b,start+2),incarnation:get(b,start+3)},executor:get(b,start+4),execution:get(b,start+5)},expected:get(b,start+6),offset:get(b,start+7),count:get(b,start+8),committed}))
    },_=>Err(Error::CorruptRecord)}
}
pub(super) fn encode(s:&State)->Result<Vec<u8>,Error>{
    if !s.valid(){return Err(Error::CorruptRecord)}
    let size=s.profile.record_bytes().ok_or(Error::Capacity)?;let mut b=Vec::new();b.try_reserve_exact(size).map_err(|_|Error::Capacity)?;b.resize(size,0);b[..8].copy_from_slice(MAGIC);
    let n=s.namespace;let p=s.profile;
    let words=[2,n.anchor,n.installation,n.directory,n.policy,n.object,p.handles as u64,p.operations as u64,p.versions as u64,p.max_payload,p.window as u64,p.owner_bytes,p.total_bytes,p.other_bytes,p.work,s.sequence,s.session,s.high,s.read_high,s.remaining,s.used,s.head,s.name.len() as u64,s.versions.len() as u64];
    for (i,n) in words.into_iter().enumerate(){put(&mut b,i,n);}
    mutation(&mut b,24,s.pending);mutation(&mut b,34,s.last);
    b[384..384+s.name.len()].copy_from_slice(s.name.as_bytes());
    for (i,v) in s.versions.iter().enumerate(){for (j,n) in [v.id,v.revision,v.length,v.crc,v.phase,0].into_iter().enumerate(){let start=512+i*48+j*8;b[start..start+8].copy_from_slice(&n.to_le_bytes());}}
    let crc=checksum(&b[..size-8]);b[size-8..].copy_from_slice(&crc.to_le_bytes());Ok(b)
}
pub(super) fn decode(b:&[u8],n:Namespace,p:Profile)->Result<State,Error>{
    if !p.valid() || b.len()!=p.record_bytes().ok_or(Error::CorruptRecord)? || &b[..8]!=MAGIC {return Err(Error::CorruptRecord)}
    let size=b.len();if checksum(&b[..size-8])!=u64::from_le_bytes(b[size-8..].try_into().unwrap()) || get(b,0)!=2 {return Err(Error::CorruptRecord)}
    let expected=[n.anchor,n.installation,n.directory,n.policy,n.object,p.handles as u64,p.operations as u64,p.versions as u64,p.max_payload,p.window as u64,p.owner_bytes,p.total_bytes,p.other_bytes,p.work];
    if expected.into_iter().enumerate().any(|(i,n)|get(b,i+1)!=n){return Err(Error::Authority)}
    let len=usize::try_from(get(b,22)).map_err(|_|Error::CorruptRecord)?;
    let count=usize::try_from(get(b,23)).map_err(|_|Error::CorruptRecord)?;
    if len>128 || count>p.versions {return Err(Error::CorruptRecord)}
    let name=String::from_utf8(b[384..384+len].to_vec()).map_err(|_|Error::CorruptRecord)?;
    let mut versions=Vec::new();versions.try_reserve_exact(count).map_err(|_|Error::Capacity)?;
    for i in 0..count {let word=|j:usize|{let start=512+i*48+j*8;u64::from_le_bytes(b[start..start+8].try_into().unwrap())};
        versions.push(Version{id:word(0),revision:word(1),length:word(2),crc:word(3),phase:word(4)});}
    let s=State{namespace:n,profile:p,sequence:get(b,15),session:get(b,16),high:get(b,17),read_high:get(b,18),remaining:get(b,19),used:get(b,20),head:get(b,21),name,versions,pending:read_mutation(b,24)?,last:read_mutation(b,34)?};
    if encode(&s)?.as_slice()!=b {return Err(Error::CorruptRecord)}Ok(s)
}
