//! TC144 immutable signatures and call-site contracts. No integer is callable authority.
use super::compiler_adapter::interfaces::{TypeError,TypeEvidence,TypeLimits,TypeWork,REF_BYTES};
use super::compiler_run_config::CompilerRunConfig;
use super::pointer_frames::{FrameError,FrameManifest};

pub(crate) type TypeRef=[u8;REF_BYTES];
#[derive(Clone,Copy,Debug,PartialEq,Eq)]
pub(crate) enum Location { Register(u8), Packet(usize) }
#[derive(Clone,Debug,PartialEq,Eq)]
pub(crate) struct ArgumentLayout {pub locations:Vec<Location>,pub packet_bytes:usize}
pub(crate) fn word(b:&[u8],at:usize)->Result<u64,FrameError>{
    let stop=at.checked_add(8).ok_or(FrameError::Geometry)?;
    Ok(u64::from_le_bytes(b.get(at..stop).ok_or(FrameError::Geometry)?.try_into().unwrap()))
}
pub(crate) fn pointer_type(r:&TypeRef)->bool {u64::from_le_bytes(r[8..16].try_into().unwrap())!=0}
// TC170. A by-value record uses a tagged carrier but is never a
// promoted pointer in a variadic tail.
pub(crate) fn aggregate_argument(r: &TypeRef) -> bool {
    !pointer_type(r) && r[..8] == 4u64.to_le_bytes()
}
impl ArgumentLayout {
    pub fn new(arguments:&[TypeRef],fixed:usize,policy:CompilerRunConfig)->Result<Self,FrameError>{
        if arguments.len()>policy.call_arguments || fixed>arguments.len(){return Err(FrameError::Capacity);}
        let mut locations=Vec::new();locations.try_reserve_exact(arguments.len()).map_err(|_|FrameError::Capacity)?;
        if arguments.iter().any(|r| matches!(word(r,0), Ok(16..=21))) {
            if fixed!=arguments.len() || arguments.len()>8 {return Err(FrameError::Manifest);}
            let tags=arguments.iter().map(|r| {
                let kind=word(r,0)?;
                match word(r,8)? {
                    0=>Ok(kind), 1 if kind==7=>Ok(1007), _=>Err(FrameError::Manifest)
                }
            }).collect::<Result<Vec<_>,_>>()?;
            let regs=super::aom::fp_argument_registers(&tags).ok_or(FrameError::Manifest)?;
            locations.extend(regs.into_iter().map(Location::Register));
            return Ok(Self{locations,packet_bytes:0});
        }
        let(mut lane,mut bytes,mut spill)=(0usize,0usize,false);
        for (i,r) in arguments.iter().enumerate(){
            if i >= fixed && aggregate_argument(r) { return Err(FrameError::Manifest); }
            let pair=pointer_type(r) || aggregate_argument(r);let lanes=if pair{2}else{1};
            if pair {lane=(lane+1)&!1;}
            spill|=i>=fixed || lane+lanes>8;
            if spill{
                let alignment=lanes*8;
                bytes=bytes.checked_add(alignment-1).ok_or(FrameError::Capacity)?&!(alignment-1);
                locations.push(Location::Packet(bytes));
                bytes=bytes.checked_add(alignment).ok_or(FrameError::Capacity)?;
            }else{locations.push(Location::Register(lane as u8));lane+=lanes;}
        }
        bytes=bytes.checked_add(15).ok_or(FrameError::Capacity)?&!15;
        if bytes>policy.call_packet_bytes{return Err(FrameError::Capacity);}
        Ok(Self{locations,packet_bytes:bytes})
    }
}
#[derive(Clone,Debug,PartialEq,Eq)]
pub(crate) struct CallSite {
    pub pc:u64,pub kind:u64,pub expected:TypeRef,pub arguments:Vec<TypeRef>,pub packet_local:Option<usize>,
}
#[derive(Clone,Debug,PartialEq,Eq)]
pub(crate) struct CallModule {
    pub base:u64,pub length:u64,pub entries:Vec<(u64,usize)>,pub sites:Vec<CallSite>,pub types:Vec<u8>,
}
// Exhaustion while traversing a signature is the same resource refusal as
// exhaustion while scanning code. Invalid type evidence still fails closed.
fn type_failure(error: TypeError) -> FrameError {
    match error {
        TypeError::Work => FrameError::Capacity,
        _ => FrameError::Manifest,
    }
}

impl CallModule {
    pub fn evidence<'a>(&'a self,work:&mut TypeWork)->Result<TypeEvidence<'a>,FrameError>{
        TypeEvidence::parse(&self.types,TypeLimits{bytes:self.types.len() as u64,
            declarations:self.types.len() as u64/112,fields:self.types.len() as u64/176,
            functions:self.types.len() as u64/944},work).map_err(type_failure)
    }
}
#[derive(Clone,Debug,Default)]
pub(crate) struct CallMetadata {pub modules:Vec<CallModule>,pub wire_offset:usize,pub wire_bytes:Vec<u8>,
    // BA155: sorted index derived only from the same sealed site records.
    // Absent for ordinary programs; no lookup through their call-site table.
    byte_sites:Vec<(u64,u64)>}
pub(crate) const BYTE_READ_SITE:u64=2;
pub(crate) const BYTE_WRITE_SITE:u64=3;
pub(crate) const BYTE_READ_WORD:u32=(42<<26)|(4<<22)|(2<<18);
pub(crate) const BYTE_WRITE_WORD:u32=(43<<26)|(1<<22)|(2<<18);
struct Reader<'a>{bytes:&'a [u8],at:usize}
impl<'a> Reader<'a>{
    fn take(&mut self,n:usize)->Result<&'a [u8],FrameError>{
        let end=self.at.checked_add(n).filter(|&v|v<=self.bytes.len()).ok_or(FrameError::Geometry)?;
        let out=&self.bytes[self.at..end];self.at=end;Ok(out)
    }
    fn word(&mut self)->Result<u64,FrameError>{Ok(u64::from_le_bytes(self.take(8)?.try_into().unwrap()))}
    fn count(&mut self,stride:usize)->Result<usize,FrameError>{
        let n=usize::try_from(self.word()?).map_err(|_|FrameError::Capacity)?;
        if n>(self.bytes.len()-self.at)/stride{return Err(FrameError::Geometry);}Ok(n)
    }
}
impl CallMetadata {
    pub fn parse(bytes:&[u8],at:&mut usize)->Result<Self,FrameError>{
        if *at==bytes.len(){return Ok(Self::default());}
        let policy=CompilerRunConfig::from_environment().map_err(|_|FrameError::Capacity)?;
        let mut r=Reader{bytes:bytes.get(*at..).ok_or(FrameError::Geometry)?,at:0};
        if r.word()?!=144||r.word()?!=1{return Err(FrameError::Manifest);}
        let total=usize::try_from(r.word()?).map_err(|_|FrameError::Capacity)?;
        if total!=r.bytes.len(){return Err(FrameError::Geometry);}
        let n=r.count(40)?;let mut modules=Vec::new();modules.try_reserve_exact(n).map_err(|_|FrameError::Capacity)?;
        for _ in 0..n {
            let base=r.word()?;let length=r.word()?;
            let ec=r.count(16)?;let sc=r.count(128)?;let types_len=usize::try_from(r.word()?).map_err(|_|FrameError::Capacity)?;
            if types_len>policy.call_signature_bytes{return Err(FrameError::Capacity);}
            let mut entries=Vec::new();entries.try_reserve_exact(ec).map_err(|_|FrameError::Capacity)?;
            for _ in 0..ec{entries.push((r.word()?,usize::try_from(r.word()?).map_err(|_|FrameError::Capacity)?));}
            let mut sites=Vec::new();sites.try_reserve_exact(sc).map_err(|_|FrameError::Capacity)?;
            for _ in 0..sc{
                let pc=r.word()?;let kind=r.word()?;let expected=r.take(REF_BYTES)?.try_into().unwrap();
                let count=r.count(REF_BYTES)?;if count>policy.call_arguments{return Err(FrameError::Capacity);}
                let local=r.word()?;
                let packet_local=if local==u64::MAX{None}else{Some(usize::try_from(local).map_err(|_|FrameError::Capacity)?)};
                let mut arguments=Vec::new();arguments.try_reserve_exact(count).map_err(|_|FrameError::Capacity)?;
                for _ in 0..count{arguments.push(r.take(REF_BYTES)?.try_into().unwrap());}
                sites.push(CallSite{pc,kind,expected,arguments,packet_local});
            }
            let raw=r.take(types_len)?;let mut types=Vec::new();types.try_reserve_exact(raw.len()).map_err(|_|FrameError::Capacity)?;types.extend_from_slice(raw);
            modules.push(CallModule{base,length,entries,sites,types});
        }
        if r.at!=total{return Err(FrameError::Geometry);}
        // One index entry per already bounded 128-byte site record.
        // Use the selected validation-work budget, not a second hard cap.
        let mut byte_sites=Vec::new();
        let count=modules.iter().flat_map(|m|m.sites.iter()).filter(|s|matches!(s.kind,BYTE_READ_SITE|BYTE_WRITE_SITE)).count();
        if count>policy.call_validation_steps{return Err(FrameError::Capacity);}
        byte_sites.try_reserve_exact(count).map_err(|_|FrameError::Capacity)?;
        for m in &modules {for site in &m.sites {
            if matches!(site.kind,BYTE_READ_SITE|BYTE_WRITE_SITE) {
                byte_sites.push((m.base.checked_add(site.pc).ok_or(FrameError::Geometry)?,site.kind));
            }
        }}
        byte_sites.sort_unstable_by_key(|&(pc,_)|pc);
        if byte_sites.windows(2).any(|w|w[0].0==w[1].0){return Err(FrameError::Manifest);}
        let wire_offset=*at;let mut wire_bytes=Vec::new();wire_bytes.try_reserve_exact(r.bytes.len()).map_err(|_|FrameError::Capacity)?;wire_bytes.extend_from_slice(r.bytes);*at=bytes.len();Ok(Self{modules,wire_offset,wire_bytes,byte_sites})
    }
    pub(crate) fn byte_site(&self,pc:u64)->Option<u64>{
        self.byte_sites.binary_search_by_key(&pc,|&(at,_)|at).ok().map(|i|self.byte_sites[i].1)
    }
    pub fn entry(&self,pc:u64)->Option<(usize,usize)>{
        self.modules.iter().enumerate().find_map(|(m,module)|module.entries.iter().find_map(|&(entry,index)|
            module.base.checked_add(entry).filter(|&at|at==pc).map(|_|(m,index))))
    }
    pub fn site(&self,pc:u64)->Option<(usize,&CallSite)>{
        self.modules.iter().enumerate().find_map(|(m,module)|module.sites.iter()
            .find(|site|module.base.checked_add(site.pc)==Some(pc)).map(|site|(m,site)))
    }
    pub fn validate(&self,code:&[u8],frames:&[FrameManifest],policy:CompilerRunConfig,imports:&std::collections::BTreeSet<u64>)->Result<(),FrameError>{
        self.validate_counted(code, frames, policy, imports).map(|_| ())
    }

    // Return the actual work charged by this validator, never a guest estimate.
    pub(crate) fn validate_counted(&self, code: &[u8], frames: &[FrameManifest],
        policy: CompilerRunConfig, imports: &std::collections::BTreeSet<u64>)
        -> Result<u64, FrameError> {
        use super::desc::Sem;
        let mut work=TypeWork::new(policy.call_validation_steps as u64);
        let mut entries=std::collections::BTreeSet::new();let mut sites=std::collections::BTreeSet::new();let mut previous=0;let mut arities=std::collections::BTreeMap::new();let mut byte_sites=0usize;
        for module in &self.modules{
            let stop=module.base.checked_add(module.length).ok_or(FrameError::Geometry)?;
            if module.base!=previous || stop>code.len() as u64 || module.types.len()>policy.call_signature_bytes{return Err(FrameError::Capacity);}
            previous=stop;let types=module.evidence(&mut work)?;
            for &(local,index) in &module.entries{
                let pc=module.base.checked_add(local).ok_or(FrameError::Geometry)?;
                if local>=module.length||!entries.insert(pc)||!frames.iter().any(|f|f.entry==pc){return Err(FrameError::Manifest);}
                let (signature,_)=types.function_signature(index,&mut work).map_err(type_failure)?;
                arities.insert(pc,signature.len()-1);
                if signature.len()-1>policy.call_arguments{return Err(FrameError::Capacity);}
            }
            for site in &module.sites{
                work.take(1).map_err(|_|FrameError::Capacity)?;
                let pc=module.base.checked_add(site.pc).ok_or(FrameError::Geometry)?;
                let frame=frames.iter().find(|f|f.entry<pc&&pc.checked_add(4).is_some_and(|end|end<=f.end)).ok_or(FrameError::Manifest)?;
                if pc%4!=0||site.pc>=module.length||!sites.insert(pc){return Err(FrameError::Manifest);}
                let insn=super::isa::decode(u32::from_le_bytes(code.get(pc as usize..pc as usize+4).ok_or(FrameError::Geometry)?.try_into().unwrap()));
                if site.kind==0{
                    if !matches!(insn.desc.semantics,Sem::Call|Sem::PointerCall){return Err(FrameError::Manifest);}
                    let (signature,variadic)=types.callable_signature(&site.expected,&mut work).map_err(type_failure)?;
                    if signature.iter().any(|r| matches!(word(r,0), Ok(16..=21))) {
                        if variadic || insn.desc.semantics!=Sem::Call || signature.len()>9 {return Err(FrameError::Manifest);}
                        let tags=signature.iter().map(|r| Ok(word(r,0)?+1000*word(r,8)?)).collect::<Result<Vec<_>,FrameError>>()?;
                        super::aom::soft_float_registers(tags[0],&tags[1..]).ok_or(FrameError::Manifest)?;
                    }
                    let fixed=signature.len()-1;
                    if site.arguments.len()<fixed||(!variadic&&site.arguments.len()!=fixed){return Err(FrameError::Manifest);}
                    for (a,b) in site.arguments.iter().zip(&signature[1..]){
                        if !types.same_reference(a,&types,b,&mut work).map_err(type_failure)?{return Err(FrameError::Manifest);}
                    }
                    // Every tail entry must be a promoted integer or an explicitly typed pointer.
                    for a in &site.arguments[fixed..]{
                        types.same_reference(a,&types,a,&mut work).map_err(type_failure)?;let kind=word(a,0)?;if !pointer_type(a)&&!matches!(kind,1|10..=14){return Err(FrameError::Manifest);}
                    }
                    let layout=ArgumentLayout::new(&site.arguments,fixed,policy)?;
                    match (site.packet_local,layout.packet_bytes){
                        (None,0)=>{},(Some(i),n) if n>0=>{
                            let local=frame.locals.get(i).ok_or(FrameError::Manifest)?;
                            if local.length!=n as u64||local.alignment!=16{return Err(FrameError::Manifest);}
                        },_=>return Err(FrameError::Manifest),
                    }
                }else if site.kind==1{
                    if insn.desc.semantics!=Sem::PointerVa||insn.raw&0x3fff!=1||!site.arguments.is_empty()||site.packet_local.is_some(){return Err(FrameError::Manifest);}
                    types.same_reference(&site.expected,&types,&site.expected,&mut work).map_err(type_failure)?;
                    if !pointer_type(&site.expected)&&!matches!(word(&site.expected,0)?,1|10..=14){return Err(FrameError::Manifest);}
                }else if matches!(site.kind,BYTE_READ_SITE|BYTE_WRITE_SITE){
                    // Descriptor requests a stricter access, never grants authority.
                    let exact=if site.kind==BYTE_READ_SITE{BYTE_READ_WORD}else{BYTE_WRITE_WORD};
                    if insn.raw!=exact||!site.arguments.is_empty()||site.packet_local.is_some()
                        || word(&site.expected,0)?!=1||site.expected[8..].iter().any(|&b|b!=0)
                        || self.byte_site(pc)!=Some(site.kind){return Err(FrameError::Manifest);}
                    byte_sites=byte_sites.checked_add(1).ok_or(FrameError::Capacity)?;
                }else{return Err(FrameError::Manifest);}
            }
        }
        if byte_sites!=self.byte_sites.len(){return Err(FrameError::Manifest);}
        if !self.modules.is_empty()&&(previous!=code.len() as u64||entries.len()!=frames.len()){return Err(FrameError::Manifest);}
        for (i,raw) in code.chunks_exact(4).enumerate(){
            work.take(1).map_err(|_|FrameError::Capacity)?;
            let insn=super::isa::decode(u32::from_le_bytes(raw.try_into().unwrap()));let pc=(i*4) as u64;
            match insn.desc.semantics{
                Sem::PointerCall=>if !sites.contains(&pc){return Err(FrameError::Manifest);},
                Sem::PointerFunction=>{
                    let target=pc as i128+insn.imm as i128*4;
                    if !imports.contains(&pc)&&(target<0||!entries.contains(&(target as u64))){return Err(FrameError::Manifest);}
                },
                Sem::PointerArgument=>{
                    let frame=frames.iter().find(|f|f.entry<=pc&&pc<f.end).ok_or(FrameError::Manifest)?;
                    let arity=*arities.get(&frame.entry).ok_or(FrameError::Manifest)?;
                    if insn.imm<0||insn.imm as usize>=arity{return Err(FrameError::Manifest);}
                },
                Sem::Call if !self.modules.is_empty()=>if !sites.contains(&pc){return Err(FrameError::Manifest);},
                Sem::PointerVa if insn.raw&0x3fff==1=>if !sites.contains(&pc){return Err(FrameError::Manifest);},
                _=>{},
            }
        }
        Ok(policy.call_validation_steps as u64 - work.remaining())
    }
}

use super::scoped_pointers::{ScopedPointer,heap::AllocationOwner};
#[derive(Clone,Copy,Debug)]
pub(crate) enum Value {Scalar(u64),Wide(u64,u64),Pointer(Option<ScopedPointer>)}
#[derive(Clone,Debug)]
pub(crate) struct Invocation {
    pub depth:usize,pub lease:u64,pub module:usize,pub site:Option<u64>,
    pub fixed:usize,pub variadic:bool,pub values:Vec<Value>,pub charge:usize,
}
#[derive(Clone,Debug)]
pub(crate) struct Cursor {pub token:ScopedPointer,pub lease:u64,pub index:usize}
#[derive(Clone,Debug)]
pub(crate) struct Callable {pub token:ScopedPointer,pub entry:u64}
#[derive(Clone,Debug)]
pub(crate) struct Contract {pub pc:u64,pub target:u64,pub module:usize,pub fixed:usize,pub variadic:bool,pub layout:ArgumentLayout}
#[derive(Clone,Debug)]
pub(crate) struct CallState {
    pub policy:CompilerRunConfig,pub invocations:Vec<Invocation>,pub cursors:Vec<Cursor>,
    pub functions:Vec<Callable>,pub contracts:Vec<Contract>,pub next_lease:u64,pub live_bytes:usize,
}
impl CallState {
    pub fn new(policy:CompilerRunConfig)->Self {Self{policy,invocations:Vec::new(),cursors:Vec::new(),functions:Vec::new(),contracts:Vec::new(),next_lease:1,live_bytes:0}}
    /// Call-owned host records share one selected count/byte allowance.
    pub fn can_retain(&self,objects:usize,bytes:usize,object_limit:usize,byte_limit:usize)->bool {
        self.functions.len().checked_add(self.cursors.len()).and_then(|n|n.checked_add(self.contracts.len()))
            .and_then(|n|n.checked_add(self.invocations.len())).and_then(|n|n.checked_add(objects))
            .is_some_and(|n|n<=object_limit)
            && self.live_bytes.checked_add(bytes).is_some_and(|n|n<=byte_limit)
    }
    pub fn retire_depth(&mut self,depth:usize,registry:&mut super::scoped_pointers::ScopedPointers,owner:Option<AllocationOwner>){
        if let Some(i)=self.invocations.iter().position(|c|c.depth==depth){
            let call=self.invocations.remove(i);self.live_bytes-=call.charge;
            let before=self.cursors.len();
            self.cursors.retain(|c|{if c.lease==call.lease{if let Some(o)=owner{let _=registry.retire_opaque(c.token,o);}false}else{true}});
            self.live_bytes-=(before-self.cursors.len())*std::mem::size_of::<Cursor>();
        }
    }
    pub fn retire(&mut self,registry:&mut super::scoped_pointers::ScopedPointers,owner:Option<AllocationOwner>){
        if let Some(owner)=owner{for p in self.functions.iter().map(|f|f.token).chain(self.cursors.iter().map(|c|c.token)){let _=registry.retire_opaque(p,owner);}}
        self.functions.clear();self.cursors.clear();self.invocations.clear();self.contracts.clear();self.live_bytes=0;
    }
}

#[cfg(test)] mod tests;
