//! Versioned canonical catalog; bounds are checked before allocation and decode.
use super::*;
const MAGIC:&[u8;8]=b"ANKADR01";
fn word(b:&mut Vec<u8>,n:u64){b.extend_from_slice(&n.to_le_bytes())}
fn entry(b:&mut Vec<u8>,n:Entry){for v in [n.id,n.parent,if n.kind==Kind::File{0}else{1},n.name.len as u64]{word(b,v)}b.extend_from_slice(&n.name.bytes)}
fn proposal(b:&mut Vec<u8>,p:Option<Proposal>){
    word(b,u64::from(p.is_some()));if let Some(p)=p{
        word(b,match p.op{Mutation::Create(Kind::File)=>1,Mutation::Create(Kind::Directory)=>2,Mutation::Rename=>3,Mutation::Unlink=>4,Mutation::Rmdir=>5});
        entry(b,p.node);for v in [p.source,p.actor.caller.owner,p.actor.caller.incarnation,p.actor.executor,p.actor.execution,p.request,p.expected,u64::from(p.committed)]{word(b,v)}
    }
}
fn profile(p:Profile)->[u64;16]{[p.entries as u64,p.depth as u64,p.capabilities as u64,p.owner_bytes,p.total_bytes,p.other_bytes,p.work,
    p.file.handles as u64,p.file.operations as u64,p.file.versions as u64,p.file.max_payload,p.file.window as u64,p.file.owner_bytes,p.file.total_bytes,p.file.other_bytes,p.file.work]}
pub(super) fn encode(s:&State)->Result<Vec<u8>,Error>{
    if !s.valid(){return Err(Error::CorruptRecord)}let mut b=Vec::new();b.try_reserve_exact(s.profile.record_bound().ok_or(Error::Capacity)?).map_err(|_|Error::Capacity)?;
    b.extend_from_slice(MAGIC);let n=s.namespace;for v in [n.anchor,n.installation,n.directory,n.policy,n.object]{word(&mut b,v)}
    for v in profile(s.profile){word(&mut b,v)}
    for v in [s.sequence,s.session,s.revision,s.serial,s.high,s.work,s.nodes.len() as u64]{word(&mut b,v)}
    proposal(&mut b,s.pending);proposal(&mut b,s.last);
    for n in &s.nodes{entry(&mut b,n.entry);word(&mut b,n.phase)}
    let crc=checksum(&b);word(&mut b,crc);Ok(b)
}
struct Reader<'a>{b:&'a[u8],i:usize}
impl Reader<'_>{
    fn take(&mut self,n:usize)->Result<&[u8],Error>{let end=self.i.checked_add(n).ok_or(Error::CorruptRecord)?;let b=self.b.get(self.i..end).ok_or(Error::CorruptRecord)?;self.i=end;Ok(b)}
    fn word(&mut self)->Result<u64,Error>{Ok(u64::from_le_bytes(self.take(8)?.try_into().map_err(|_|Error::CorruptRecord)?))}
    fn entry(&mut self)->Result<Entry,Error>{
        let id=self.word()?;let parent=self.word()?;let kind=match self.word()?{0=>Kind::File,1=>Kind::Directory,_=>return Err(Error::CorruptRecord)};
        let len=usize::try_from(self.word()?).map_err(|_|Error::CorruptRecord)?;if len>NAME_MAX{return Err(Error::CorruptRecord)}
        let b=self.take(NAME_MAX)?;if b[len..].iter().any(|b|*b!=0){return Err(Error::CorruptRecord)}
        Ok(Entry{id,parent,kind,name:Name::new(&b[..len]).map_err(|_|Error::CorruptRecord)?})
    }
    fn proposal(&mut self)->Result<Option<Proposal>,Error>{
        match self.word()?{0=>return Ok(None),1=>{},_=>return Err(Error::CorruptRecord)}
        let op=match self.word()?{1=>Mutation::Create(Kind::File),2=>Mutation::Create(Kind::Directory),3=>Mutation::Rename,4=>Mutation::Unlink,5=>Mutation::Rmdir,_=>return Err(Error::CorruptRecord)};
        let node=self.entry()?;let source=self.word()?;let actor=Actor{caller:Caller{owner:self.word()?,incarnation:self.word()?},executor:self.word()?,execution:self.word()?};
        let request=self.word()?;let expected=self.word()?;let committed=match self.word()?{0=>false,1=>true,_=>return Err(Error::CorruptRecord)};
        Ok(Some(Proposal{op,node,source,actor,request,expected,committed}))
    }
}
pub(super) fn decode(b:&[u8],namespace:Namespace,p:Profile)->Result<State,Error>{
    if b.len()<16 || b.len()>p.record_bound().ok_or(Error::Capacity)? || &b[..8]!=MAGIC{return Err(Error::CorruptRecord)}
    let end=b.len()-8;let crc=u64::from_le_bytes(b[end..].try_into().map_err(|_|Error::CorruptRecord)?);if checksum(&b[..end])!=crc{return Err(Error::CorruptRecord)}
    let mut r=Reader{b:&b[..end],i:8};let n=namespace;
    for v in [n.anchor,n.installation,n.directory,n.policy,n.object]{if r.word()?!=v{return Err(Error::Authority)}}
    for v in profile(p){if r.word()?!=v{return Err(Error::Authority)}}
    let sequence=r.word()?;let session=r.word()?;let revision=r.word()?;let serial=r.word()?;let high=r.word()?;let work=r.word()?;
    let count=usize::try_from(r.word()?).map_err(|_|Error::CorruptRecord)?;if count>p.entries{return Err(Error::CorruptRecord)}
    let pending=r.proposal()?;let last=r.proposal()?;let mut nodes=Vec::new();nodes.try_reserve_exact(p.entries).map_err(|_|Error::Capacity)?;
    for _ in 0..count{nodes.push(Node{entry:r.entry()?,phase:r.word()?})}
    if r.i!=end{return Err(Error::CorruptRecord)}
    let s=State{namespace,profile:p,sequence,session,revision,serial,high,work,nodes,pending,last};
    if !s.valid() || encode(&s)?.as_slice()!=b{return Err(Error::CorruptRecord)}Ok(s)
}
/// Plain record: identity, generation, parent, kind, length, then 128 exact name
/// bytes. Padding is zero; the record contains no authority or protected pointer.
pub(crate) fn entry_bytes(e:Entry)->[u8;ENTRY_BYTES]{
    let mut b=[0;ENTRY_BYTES];for(i,v)in [e.id,1,e.parent,if e.kind==Kind::File{0}else{1},e.name.len as u64].into_iter().enumerate(){b[i*8..i*8+8].copy_from_slice(&v.to_le_bytes())}
    b[40..40+e.name.len].copy_from_slice(e.name.bytes());b
}
