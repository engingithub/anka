//! Fixed canonical control record; payload bytes never carry this envelope.
use super::*;
pub(super) const RECORD_BYTES:usize=1024;
pub(super) const NAME_MAX:usize=128;
const MAGIC:&[u8;8]=b"ANKAOF01";
#[derive(Clone,Debug,PartialEq,Eq)]
pub(super) struct Metadata {pub name:String,pub generation:u64,pub revision:u64,pub serial:u64,pub length:u64,pub crc:u64}
#[derive(Clone,Debug,PartialEq,Eq)]
pub(super) struct Pending {pub kind:u64,pub request:u64,pub caller:Caller,pub expected:u64,pub offset:u64,pub count:u64,pub length:u64,pub name:String}
#[derive(Clone,Debug,PartialEq,Eq)]
pub(super) struct Last {pub kind:u64,pub committed:bool,pub request:u64,pub caller:Caller,pub expected:u64,pub offset:u64,pub count:u64,pub revision:u64,pub name:String}
#[derive(Clone,Debug,PartialEq,Eq)]
pub(super) struct Snapshot {
    pub namespace:Namespace,pub limits:Limits,pub sequence:u64,pub session:u64,
    pub high:u64,pub remaining:u64,pub used:u64,pub file:Option<Metadata>,pub last:Option<Last>,pub pending:Option<Pending>,
}
impl Snapshot {
    fn valid(&self)->bool {
        let s=self;let l=s.limits;
        if !s.namespace.valid() || !l.valid() || s.sequence==0 || s.session==0 || s.high>l.max_versions
            || s.remaining>l.work || s.used<l.service().unwrap_or(u64::MAX) || s.used>l.owner_bytes
            || l.other_bytes.checked_add(s.used).is_none_or(|v|v>l.total_bytes) {return false}
        if let Some(m)=&s.file {
            if !component(&m.name) || m.generation!=1 || m.revision==0 || m.serial==0
                || m.serial>s.high || m.revision>m.serial || m.length>l.max_payload || (m.length==0 && m.crc!=0) {return false}
        }
        if let Some(r)=&s.last {
            if !matches!(r.kind,1|2) || !component(&r.name) || !r.caller.valid() || r.request==0 || r.request>s.high
                || (r.committed && r.expected.checked_add(1)!=Some(r.revision)) || (!r.committed && r.revision!=r.expected)
                || (r.kind==1 && (r.expected!=0 || r.offset!=0 || r.count!=0))
                || (r.kind==2 && (r.expected==0 || r.count==0 || r.count>l.window)) {return false}
            if r.committed && s.file.as_ref().is_none_or(|m|m.revision!=r.revision || m.serial!=r.request || m.name!=r.name) {return false}
            if !r.committed {
                match (r.kind,s.file.as_ref()) {
                    (1,None)=>{},
                    (2,Some(m)) if m.revision==r.expected && m.name==r.name=>{},
                    _=>return false,
                }
            }
        }
        if let Some(p)=&s.pending {
            if !component(&p.name) || !p.caller.valid() || p.request==0 || p.request!=s.high
                || s.last.as_ref().is_some_and(|r|r.request>=p.request) || l.charge(p.length).is_none() {return false}
            match (p.kind,s.file.as_ref()) {
                (1,None) if p.expected==0 && p.offset==0 && p.count==0 && p.length==0=>{},
                (2,Some(m)) if p.name==m.name && p.expected==m.revision && p.offset<=m.length && p.count>0 && p.count<=l.window
                    && p.offset.checked_add(p.count).is_some_and(|n|p.length==n.max(m.length))=>{},
                _=>return false,
            }
        } else if s.high!=s.last.as_ref().map_or(0,|r|r.request) {return false}
        if s.file.is_some() && s.last.is_none() {return false}
        if s.high==0 && (s.file.is_some() || s.last.is_some() || s.pending.is_some()) {return false}
        true
    }
}
pub(super) fn encode(s:&Snapshot)->Result<[u8;RECORD_BYTES],Error> {
    if !s.valid() {return Err(Error::CorruptRecord)}
    let n=s.namespace;let l=s.limits;let mut w=[0u64;64];
    w[..18].copy_from_slice(&[1,n.anchor,n.installation,n.directory,n.policy,n.object,l.max_payload,l.window,
        l.owner_bytes,l.total_bytes,l.other_bytes,l.max_versions,l.work,s.sequence,s.session,s.high,s.remaining,s.used]);
    if let Some(m)=&s.file {w[18..25].copy_from_slice(&[1,m.generation,m.revision,m.serial,m.length,m.crc,m.name.len() as u64]);}
    if let Some(r)=&s.last {w[25..34].copy_from_slice(&[r.kind,if r.committed {1} else {2},r.request,r.caller.owner,r.caller.incarnation,r.expected,r.offset,r.count,r.revision]);w[43]=r.name.len() as u64;}
    if let Some(p)=&s.pending {w[34..43].copy_from_slice(&[p.kind,p.request,p.caller.owner,p.caller.incarnation,p.expected,p.offset,p.count,p.length,p.name.len() as u64]);}
    let mut b=[0u8;RECORD_BYTES];b[..8].copy_from_slice(MAGIC);
    for (i,v) in w.iter().enumerate(){b[8+i*8..16+i*8].copy_from_slice(&v.to_le_bytes());}
    for (start,name) in [(520,s.file.as_ref().map(|m|m.name.as_str())),(648,s.pending.as_ref().map(|p|p.name.as_str())),(776,s.last.as_ref().map(|r|r.name.as_str()))] {
        if let Some(name)=name {b[start..start+name.len()].copy_from_slice(name.as_bytes());}
    }
    let crc=checksum(&b[..RECORD_BYTES-8]);b[RECORD_BYTES-8..].copy_from_slice(&crc.to_le_bytes());Ok(b)
}
pub(super) fn decode(b:&[u8],namespace:Namespace,limits:Limits)->Result<Snapshot,Error> {
    if b.len()!=RECORD_BYTES || &b[..8]!=MAGIC {return Err(Error::CorruptRecord)}
    let word=|i:usize|u64::from_le_bytes(b[i..i+8].try_into().unwrap());
    if checksum(&b[..RECORD_BYTES-8])!=word(RECORD_BYTES-8) {return Err(Error::CorruptRecord)}
    let mut w=[0u64;64];for (i,v) in w.iter_mut().enumerate(){*v=word(8+i*8);}
    if w[0]!=1 {return Err(Error::CorruptRecord)}
    let n=Namespace{anchor:w[1],installation:w[2],directory:w[3],policy:w[4],object:w[5]};
    let l=Limits{max_payload:w[6],window:w[7],owner_bytes:w[8],total_bytes:w[9],other_bytes:w[10],max_versions:w[11],work:w[12]};
    if n!=namespace || l!=limits {return Err(Error::Authority)}
    let name=|start:usize,len:u64|->Result<String,Error>{let len=usize::try_from(len).map_err(|_|Error::CorruptRecord)?;
        if len>NAME_MAX {return Err(Error::CorruptRecord)}
        String::from_utf8(b[start..start+len].to_vec()).map_err(|_|Error::CorruptRecord)};
    let file=match w[18] {0=>None,1=>Some(Metadata{name:name(520,w[24])?,generation:w[19],revision:w[20],serial:w[21],length:w[22],crc:w[23]}),_=>return Err(Error::CorruptRecord)};
    let last=match w[25] {0=>None,1|2=>Some(Last{kind:w[25],committed:match w[26]{1=>true,2=>false,_=>return Err(Error::CorruptRecord)},request:w[27],caller:Caller{owner:w[28],incarnation:w[29]},expected:w[30],offset:w[31],count:w[32],revision:w[33],name:name(776,w[43])?}),_=>return Err(Error::CorruptRecord)};
    let pending=match w[34] {0=>None,1|2=>Some(Pending{kind:w[34],request:w[35],caller:Caller{owner:w[36],incarnation:w[37]},expected:w[38],offset:w[39],count:w[40],length:w[41],name:name(648,w[42])?}),_=>return Err(Error::CorruptRecord)};
    let s=Snapshot{namespace:n,limits:l,sequence:w[13],session:w[14],high:w[15],remaining:w[16],used:w[17],file,last,pending};
    // Re-encoding rejects all reserved, absent-field and name-padding bytes.
    if encode(&s)?.as_slice()!=b {return Err(Error::CorruptRecord)}Ok(s)
}
