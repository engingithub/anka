//! C3/C4 versioned, zero-copy interface evidence and bounded compatibility.
//!
//! This is an admission component, not an AOM replacement or execution grant.
//! AOM v6 binds ATY1 v6 to guest-emitted symbols and guest linking. Callers must retain
//! and charge the backing, bind these exact bytes to the module and receipt,
//! and independently check current authorities before publication/execution.
//! See DN-71 for the wire format and remaining integration acceptance.

pub const TYPE_MAGIC: &[u8; 8] = b"ANKATY1\0";
pub const TYPE_VERSION: u64 = 6;
pub const BIT_FIELD_TYPE_VERSION: u64 = 7;
const BIT_FIELD: u64 = 1 << 31;
pub const HEADER_BYTES: usize = 40;
pub const DECL_BYTES: usize = 112;
pub const FIELD_BYTES: usize = 176;
pub const REF_BYTES: usize = 96;
pub const INLINE_PARAMETERS: usize = 8;
pub const FUNCTION_BYTES: usize = 80 + (INLINE_PARAMETERS + 1) * REF_BYTES;
const SIGNED_MAX: u64 = i64::MAX as u64;

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum TypeError {
    Header, Bounds, Limit, Work, Name, Duplicate, Type, Incomplete,
    Layout, Cycle, Signature, Conflict, Unresolved, Changed,
}

/// Trusted policy. Neither the wire header nor a guest may select these limits.
#[derive(Clone, Copy, Debug)]
pub struct TypeLimits {
    pub bytes: u64,
    pub declarations: u64,
    pub fields: u64,
    pub functions: u64,
}

/// One shared budget across parsing, resolution and revalidation. Exhaustion
/// fails closed. Graph comparison uses an iterative queue, with each allocation
/// and traversal charged to this budget.
#[derive(Debug)]
pub struct TypeWork { remaining: u64 }
impl TypeWork {
    pub fn new(units: u64) -> Self { Self { remaining: units } }
    pub fn remaining(&self) -> u64 { self.remaining }
    pub(crate) fn take(&mut self, n: u64) -> Result<(), TypeError> {
        self.remaining = self.remaining.checked_sub(n).ok_or(TypeError::Work)?;
        Ok(())
    }
}

fn word(b: &[u8], off: usize) -> Result<u64, TypeError> {
    let end = off.checked_add(8).ok_or(TypeError::Bounds)?;
    let raw = b.get(off..end).ok_or(TypeError::Bounds)?;
    Ok(u64::from_le_bytes(raw.try_into().map_err(|_| TypeError::Bounds)?))
}
fn end(start: usize, count: u64, stride: usize) -> Result<usize, TypeError> {
    let count = usize::try_from(count).map_err(|_| TypeError::Bounds)?;
    start.checked_add(count.checked_mul(stride).ok_or(TypeError::Bounds)?)
        .ok_or(TypeError::Bounds)
}
fn identifier(b: &[u8]) -> bool {
    if b.len() != 64 { return false; }
    let Some(n) = b.iter().position(|&c| c == 0) else { return false; };
    n > 0 && (b[0].is_ascii_alphabetic() || b[0] == b'_')
        && b[..n].iter().all(|c| c.is_ascii_alphanumeric() || *c == b'_')
        && b[n..].iter().all(|&c| c == 0)
}
fn type_name(b: &[u8]) -> bool {
    identifier(b) || (b.len()==64 && b[0]==b'@'
        && b[1..8].iter().all(|c|c.is_ascii_hexdigit()) && b[8..].iter().all(|&c|c==0))
}
fn align(n: u64, a: u64) -> Result<u64, TypeError> {
    if a == 0 || !a.is_power_of_two() { return Err(TypeError::Layout); }
    n.checked_add(a - 1).map(|n| n & !(a - 1)).filter(|&n| n <= SIGNED_MAX)
        .ok_or(TypeError::Layout)
}

#[derive(Clone, Copy)]
struct Decl<'a> { raw: &'a [u8] }
impl<'a> Decl<'a> {
    fn name(self) -> &'a [u8] { &self.raw[..64] }
    fn kind(self) -> u64 { word(self.raw,104).unwrap() }
    fn complete(self) -> bool { word(self.raw, 64).unwrap() == 1 }
    fn size(self) -> u64 { word(self.raw, 72).unwrap() }
    fn alignment(self) -> u64 { word(self.raw, 80).unwrap() }
    fn count(self) -> u64 { word(self.raw, 88).unwrap() }
    fn rank(self) -> u64 { word(self.raw, 96).unwrap() }
    fn field(self, i: u64) -> &'a [u8] {
        let p = DECL_BYTES + i as usize * FIELD_BYTES;
        &self.raw[p..p + FIELD_BYTES]
    }
}
#[derive(Clone, Copy)]
struct Ref<'a> { raw: &'a [u8] }
impl<'a> Ref<'a> {
    fn kind(self) -> u64 { word(self.raw, 0).unwrap() }
    fn depth(self) -> u64 { word(self.raw, 8).unwrap() }
    fn tag(self) -> &'a [u8] { &self.raw[16..80] }
}

/// Validated, immutable views borrow the entire exact wire object and allocate
/// a bounded function-offset index. Reordering declarations does not change type identity.
#[derive(Debug)]
pub struct TypeEvidence<'a> {
    bytes: &'a [u8], declarations: u64, functions: u64, functions_at: usize, function_offsets: Vec<usize>,
}
impl<'a> TypeEvidence<'a> {
    pub fn exact_bytes(&self) -> &'a [u8] { self.bytes }

    fn decl_at(&self, at: usize) -> Result<Decl<'a>, TypeError> {
        let count = word(self.bytes, at.checked_add(88).ok_or(TypeError::Bounds)?)?;
        let stop = end(at.checked_add(DECL_BYTES).ok_or(TypeError::Bounds)?, count, FIELD_BYTES)?;
        Ok(Decl { raw: self.bytes.get(at..stop).ok_or(TypeError::Bounds)? })
    }
    fn find(&self, name: &[u8], work: &mut TypeWork) -> Result<Option<Decl<'a>>, TypeError> {
        let mut at = HEADER_BYTES;
        for _ in 0..self.declarations {
            work.take(1)?;
            let d = self.decl_at(at)?;
            if d.name() == name { return Ok(Some(d)); }
            at += d.raw.len();
        }
        Ok(None)
    }
    fn function(&self, i: u64) -> &'a [u8] {
        let at = self.function_offsets[i as usize];
        let count=word(self.bytes,at+72).unwrap() as usize;
        &self.bytes[at..at + 80 + (count.max(INLINE_PARAMETERS)+1)*REF_BYTES]
    }
    fn reference<'r>(&self, raw: &'r [u8], work: &mut TypeWork) -> Result<Ref<'r>, TypeError> {
        work.take(1)?;
        if raw.len()!=REF_BYTES{return Err(TypeError::Bounds);}
        let r = Ref { raw };
        if (!(1..=14).contains(&r.kind()) && !(r.depth()==0 && matches!(r.kind(),16..=21))) || r.depth() > 63 { return Err(TypeError::Type); }
        if r.kind() == 4 {
            if !type_name(r.tag()) || self.find(r.tag(), work)?.is_none() { return Err(TypeError::Type); }
        } else if r.tag().iter().any(|&b| b != 0) { return Err(TypeError::Type); }
        let qualifiers=(word(raw,80)? as u128)|((word(raw,88)? as u128)<<64);
        let used=2*(r.depth()+1);
        if used<128 && qualifiers>>used!=0 {return Err(TypeError::Type);}
        Ok(r)
    }
    fn layout(&self, r: Ref<'_>, work: &mut TypeWork) -> Result<(u64,u64,u64), TypeError> {
        if r.depth() > 0 { return Ok((16,16,0)); }
        match r.kind() {
            1 | 10..=14 => Ok((8,8,0)), 2 | 5..=7 => Ok((1,1,0)),
            8 | 9 => Ok((2,2,0)),
            4 => {
                let d = self.find(r.tag(), work)?.ok_or(TypeError::Type)?;
                if !d.complete() { return Err(TypeError::Incomplete); }
                Ok((d.size(),d.alignment(),d.rank()))
            }
            _ => Err(TypeError::Layout),
        }
    }

    // TC170. The declaration graph distinguishes value parameters from
    // pointers even though both are transported in protected pairs.
    fn valid_call_ref(&self, r: Ref<'_>, index: u64, work: &mut TypeWork) -> Result<bool, TypeError> {
        if r.depth() != 0 { return Ok(true); }
        match r.kind() {
            3 => Ok(index == 0),
            4 => {
                let d = self.find(r.tag(), work)?.ok_or(TypeError::Type)?;
                Ok(index > 0 && d.complete() && matches!(d.kind(), 0 | 1 | 3 | 4) && d.size() > 0)
            }
            _ => Ok(true),
        }
    }

    pub fn parse(bytes: &'a [u8], limits: TypeLimits, work: &mut TypeWork) -> Result<Self, TypeError> {
        work.take(1)?;
        if bytes.len() < HEADER_BYTES || bytes.get(..8) != Some(TYPE_MAGIC.as_slice())
            || !matches!(word(bytes,8)?,TYPE_VERSION|BIT_FIELD_TYPE_VERSION) || word(bytes,16)? != bytes.len() as u64 {
            return Err(TypeError::Header);
        }
        let version = word(bytes,8)?;
        let declarations = word(bytes,24)?;
        let functions = word(bytes,32)?;
        if bytes.len() as u64 > limits.bytes || declarations > limits.declarations
            || functions > limits.functions { return Err(TypeError::Limit); }
        // Preflight minimum geometry before any count-controlled traversal.
        let min = end(end(HEADER_BYTES,declarations,DECL_BYTES)?,functions,FUNCTION_BYTES)?;
        if min > bytes.len() { return Err(TypeError::Bounds); }
        let mut this = Self { bytes, declarations, functions, functions_at: 0, function_offsets: Vec::new() };
        let mut at = HEADER_BYTES;
        let mut fields = 0u64;
        for i in 0..declarations {
            work.take(1)?;
            let d = this.decl_at(at)?;
            if !type_name(d.name()) { return Err(TypeError::Name); }
            fields = fields.checked_add(d.count()).ok_or(TypeError::Limit)?;
            if fields > limits.fields { return Err(TypeError::Limit); }
            let complete = word(d.raw,64)?;
            if complete > 1 || d.kind()>5 || matches!(d.kind(),0|3)!=identifier(d.name()) {
                return Err(TypeError::Type);
            }
            if d.kind()==5 {
                if !d.complete() || d.size()!=0 || d.alignment()!=0 || d.count()==0 || d.rank()>1
                    || (d.rank()==1 && d.count()==1) {return Err(TypeError::Signature);}
            } else if d.kind()==2 && d.count()!=1 {return Err(TypeError::Type);}
            if matches!(d.kind(),1|4) && !d.complete() {return Err(TypeError::Incomplete);}
            if d.kind()==5 {} else if complete == 0 && d.kind()!=2 {
                if d.size() != 0 || d.alignment() != 0 || d.count() != 0 || d.rank() != 0 {
                    return Err(TypeError::Incomplete);
                }
            } else if (d.size() == 0 && (d.kind()!=2 || complete!=0)) || d.size() > SIGNED_MAX || d.count() == 0
                || !d.alignment().is_power_of_two() || d.alignment() > 16
                || d.rank() == 0 || d.rank() > declarations {
                return Err(TypeError::Layout);
            }
            let mut previous = HEADER_BYTES;
            for _ in 0..i {
                work.take(1)?;
                let old = this.decl_at(previous)?;
                if old.name() == d.name() { return Err(TypeError::Duplicate); }
                previous += old.raw.len();
            }
            at += d.raw.len();
        }
        this.functions_at = at;
        let mut next=at;
        this.function_offsets.try_reserve_exact(usize::try_from(functions).map_err(|_|TypeError::Limit)?)
            .map_err(|_|TypeError::Limit)?;
        for _ in 0..functions {
            work.take(1)?;
            let count=word(bytes,next.checked_add(72).ok_or(TypeError::Bounds)?)?;
            let stop=end(next.checked_add(80).ok_or(TypeError::Bounds)?,
                count.max(INLINE_PARAMETERS as u64).checked_add(1).ok_or(TypeError::Bounds)?,REF_BYTES)?;
            if stop>bytes.len(){return Err(TypeError::Bounds);}
            this.function_offsets.push(next);next=stop;
        }
        if next!=bytes.len(){return Err(TypeError::Bounds);}
        at = HEADER_BYTES;
        let mut saw_bit_field = false;
        for _ in 0..declarations {
            work.take(1)?;
            let d = this.decl_at(at)?;
            at += d.raw.len();
            if !d.complete() && d.kind()!=2 { continue; }
            if d.kind()==5 {
                for i in 0..d.count() {
                    let f=d.field(i);let r=this.reference(&f[64..160],work)?;
                    if !identifier(&f[..64]) || word(f,160)?!=i || word(f,168)?!=1
                        || !this.valid_call_ref(r, i, work)? {
                        return Err(TypeError::Signature);
                    }
                }
                continue;
            }
            let (mut used, mut alignment, mut rank) = (0u64,1u64,1u64);
            let mut open:Option<(u64,u64,u64,u64)>=None; // integer rank, size, offset, used bits
            let mut named=false;
            for i in 0..d.count() {
                work.take(1)?;
                let f = d.field(i);
                let count=word(f,168)?;
                let bit_field=count&BIT_FIELD!=0;
                let has_name=identifier(&f[..64]);
                if !has_name && !(bit_field && f[..64].iter().all(|&b|b==0)) {return Err(TypeError::Name);}
                if has_name {
                    named=true;
                    for j in 0..i {
                        work.take(1)?;
                        if d.field(j)[..64] == f[..64] { return Err(TypeError::Duplicate); }
                    }
                }
                let r = this.reference(&f[64..160],work)?;
                let (size,a,child_rank) = this.layout(r,work)?;
                // A strict rank decrease on embedded values rules out cycles.
                // Pointer edges terminate here; no recursive type expansion.
                if child_rank >= d.rank() { return Err(TypeError::Cycle); }
                rank = rank.max(child_rank.checked_add(1).ok_or(TypeError::Cycle)?);
                let offset = word(f,160)?;
                if bit_field {
                    if version!=BIT_FIELD_TYPE_VERSION || !matches!(d.kind(),0|1)
                        || count&!(BIT_FIELD|8191)!=0 || r.depth()!=0 {return Err(TypeError::Layout);}
                    let integer_rank=match r.kind() {5=>0,2|6|7=>1,8|9=>2,1|10=>3,11|12=>4,13|14=>5,_=>return Err(TypeError::Type)};
                    let width=count&127;let shift=(count>>7)&63;
                    if width>(if r.kind()==5 {1}else{size*8}) || width==0 && has_name{return Err(TypeError::Layout);}
                    alignment=alignment.max(a);
                    if width==0 {
                        used=align(used,a)?;open=None;
                        if offset!=used || shift!=0{return Err(TypeError::Layout);}
                    }else{
                        let (start,expected)=match open {
                            Some((k,n,at,bits)) if k==integer_rank && n==size && bits+width<=size*8=>(at,bits),
                            _=>{let at=align(used,a)?;used=at.checked_add(size).filter(|&n|n<=SIGNED_MAX).ok_or(TypeError::Layout)?;(at,0)}
                        };
                        if offset!=start || shift!=expected{return Err(TypeError::Layout);}
                        open=Some((integer_rank,size,start,shift+width));
                    }
                    saw_bit_field = true;
                    continue;
                }
                open=None;
                if count>=BIT_FIELD {return Err(TypeError::Layout);}
                if (count == 0 && (d.kind()!=2 || d.complete())) || offset != if d.kind()>=3 {0} else {align(used,a)?} {
                    return Err(TypeError::Layout);
                }
                if d.kind()==2 && (offset!=0 || &f[..8]!=b"element\0" || f[8..64].iter().any(|&c|c!=0)
                    || d.complete()!=(count!=0)) {return Err(TypeError::Layout);}
                let next = offset.checked_add(size.checked_mul(count).ok_or(TypeError::Layout)?)
                    .filter(|&n| n <= SIGNED_MAX).ok_or(TypeError::Layout)?;
                used = if d.kind()>=3 {used.max(next)} else {next};
                alignment = alignment.max(a);
            }
            if !named || d.size() != align(used,alignment)? || d.alignment() != alignment || d.rank() != rank {
                return Err(TypeError::Layout);
            }
        }
        // The version is canonical, not an optional feature advertisement.
        // Ordinary type evidence retains v6; v7 requires a validated bit-field.
        if (version == BIT_FIELD_TYPE_VERSION) != saw_bit_field {
            return Err(TypeError::Header);
        }
        for i in 0..functions {
            work.take(1)?;
            let f = this.function(i);
            if !identifier(&f[..64]) { return Err(TypeError::Name); }
            if !matches!(word(f,64)?&3,1|2|3) || word(f,64)?>7 || (word(f,64)?&4!=0 && word(f,72)?==0) { return Err(TypeError::Signature); }
            for j in 0..i {
                work.take(1)?;
                if this.function(j)[..64] == f[..64] { return Err(TypeError::Duplicate); }
            }
            let n = word(f,72)? as usize;
            let mut lane = 0;
            for p in 0..=n.max(INLINE_PARAMETERS) {
                let raw = &f[80+p*REF_BYTES..80+(p+1)*REF_BYTES];
                if p > n {
                    if raw.iter().any(|&b| b != 0) { return Err(TypeError::Signature); }
                    continue;
                }
                let r = this.reference(raw,work)?;
                if !this.valid_call_ref(r, p as u64, work)? {
                    return Err(TypeError::Signature);
                }
                if p > 0 {
                    lane = if r.depth() > 0 || r.kind() == 4 { ((lane+1)&!1)+2 } else { lane+1+usize::from(r.kind()==19) };
                    // Overflow is transported by the checked argument packet.
                }
            }
        }
        Ok(this)
    }

    /// Exact table-order binding; equal numeric struct placeholders alone are
    /// insufficient. The canonical references retain full tag names.
    pub fn check_symbols(&self, symbols: &[crate::anka64::aom::AomSymbol],
        work: &mut TypeWork) -> Result<(),TypeError> {
        if symbols.len() as u64!=self.functions {return Err(TypeError::Signature);}
        for (i,s) in symbols.iter().enumerate() {
            work.take(1)?;
            let f=self.function(i as u64);
            let len=f[..64].iter().position(|&b|b==0).ok_or(TypeError::Name)?;
            let variadic = if s.kind==crate::anka64::aom::AOM_SYMBOL_DATA {0} else {s.size};
            if &f[..len]!=s.name.as_bytes() || word(f,64)?&3!=s.binding || (word(f,64)?>>2)!=variadic
                || word(f,72)?!=s.parameter_types.len() as u64 {return Err(TypeError::Signature);}
            for p in 0..=s.parameter_types.len() {
                work.take(1)?;
                let r=Ref {raw:&f[80+p*REF_BYTES..80+(p+1)*REF_BYTES]};
                let expected=if p==0 {s.return_type} else {s.parameter_types[p-1]};
                if r.depth()*1000+r.kind()!=expected {return Err(TypeError::Signature);}
            }
        }
        Ok(())
    }

    /// The public data symbol describes a pointer to its object type. Strip
    /// that address layer, then walk embedded values only. Pointer edges stop
    /// here; recursive data graphs do not recursively expand their pointees.
    pub(crate) fn static_shape(&self, index:usize, work:&mut TypeWork)
        -> Result<(u64,u64,bool,Vec<u64>),TypeError> {
        self.static_shape_selected(index,work,&[])
    }
    pub(crate) fn static_shape_selected(&self,index:usize,work:&mut TypeWork,selections:&[(u64,u64,usize)])
        ->Result<(u64,u64,bool,Vec<u64>),TypeError> {
        let mut selection=0;
        if index as u64>=self.functions {return Err(TypeError::Signature);}
        let f=self.function(index as u64);
        if word(f,72)?!=0 {return Err(TypeError::Signature);}
        let raw=&f[80..80+REF_BYTES];let r=Ref{raw};
        let depth=r.depth().checked_sub(1).ok_or(TypeError::Type)?;
        let geometry=|r:Ref<'a>,depth:u64,work:&mut TypeWork|->Result<(u64,u64),TypeError>{
            work.take(1)?;
            if depth>0 {return Ok((16,16));}
            let (s,a,_)=self.layout(Ref{raw:r.raw},work)?;
            // The root retains its address depth in the serialized reference.
            if r.depth()>0 {
                return match r.kind(){
                    1|10..=14=>Ok((8,8)),2|5..=7=>Ok((1,1)),8|9=>Ok((2,2)),
                    4=>{let d=self.find(r.tag(),work)?.ok_or(TypeError::Type)?;
                        if !d.complete(){return Err(TypeError::Incomplete);}Ok((d.size(),d.alignment()))},
                    _=>Err(TypeError::Layout),
                };
            }
            Ok((s,a))
        };
        let (size,alignment)=geometry(r,depth,work)?;
        let mut root=r;let mut root_depth=depth;
        let mut readonly=(word(raw,80)?>>2)&1!=0;
        while root_depth==0 && root.kind()==4 {
            let d=self.find(root.tag(),work)?.ok_or(TypeError::Type)?;
            if d.kind()!=2 {break;}
            root=Ref{raw:&d.field(0)[64..160]};root_depth=root.depth();
            readonly|=word(root.raw,80)?&1!=0;
        }
        let mut todo=vec![(r,depth,0u64)];let mut cells=Vec::new();
        while let Some((r,depth,base))=todo.pop(){
            work.take(1)?;
            if depth>0 {cells.try_reserve(1).map_err(|_|TypeError::Limit)?;cells.push(base);continue;}
            if r.kind()!=4 {continue;}
            let d=self.find(r.tag(),work)?.ok_or(TypeError::Type)?;
            if !d.complete(){return Err(TypeError::Incomplete);}
            let chosen=if d.kind()>=3 {
                let &(offset,length,member)=selections.get(selection).ok_or(TypeError::Layout)?;selection+=1;
                if offset!=base || length!=d.size() || member as u64>=d.count(){return Err(TypeError::Layout);}Some(member as u64)
            }else{None};
            for i in (0..d.count()).rev(){
                if chosen.is_some_and(|member|member!=i){continue;}
                work.take(1)?;let f=d.field(i);let child=Ref{raw:&f[64..160]};
                let (stride,_)=geometry(child,child.depth(),work)?;
                let count=word(f,168)?;if count&BIT_FIELD!=0{continue;}work.take(count)?;
                let count=usize::try_from(count).map_err(|_|TypeError::Limit)?;
                todo.try_reserve(count).map_err(|_|TypeError::Limit)?;
                for j in (0..count).rev() {
                    let offset=(j as u64).checked_mul(stride).and_then(|n|n.checked_add(word(f,160).ok()?))
                        .and_then(|n|n.checked_add(base)).ok_or(TypeError::Layout)?;
                    todo.push((child,child.depth(),offset));
                }
            }
        }
        if selection!=selections.len(){return Err(TypeError::Layout);}
        cells.sort_unstable();Ok((size,alignment,!readonly,cells))
    }

    pub(crate) fn static_cell_reference(&self,index:usize,wanted:u64,selections:&[(u64,u64,usize)],work:&mut TypeWork)->Result<[u8;REF_BYTES],TypeError>{
        if index as u64>=self.functions{return Err(TypeError::Signature);}
        let raw=&self.function(index as u64)[80..80+REF_BYTES];
        let mut root:[u8;REF_BYTES]=raw.try_into().unwrap();let depth=word(raw,8)?.checked_sub(1).ok_or(TypeError::Type)?;
        root[8..16].copy_from_slice(&depth.to_le_bytes());
        let qualifiers=((word(raw,80)? as u128)|((word(raw,88)? as u128)<<64))>>2;
        root[80..88].copy_from_slice(&(qualifiers as u64).to_le_bytes());root[88..96].copy_from_slice(&((qualifiers>>64) as u64).to_le_bytes());
        let mut todo=vec![(root,0u64)];let mut found=None;let mut selection=0;
        while let Some((raw,base))=todo.pop(){
            work.take(1)?;
            if word(&raw,8)?>0{if base==wanted{if found.is_some_and(|old|old!=raw){return Err(TypeError::Conflict);}found=Some(raw);}continue;}
            if word(&raw,0)?!=4{continue;}
            let d=self.find(&raw[16..80],work)?.ok_or(TypeError::Type)?;
            if d.kind()==5{return Err(TypeError::Type);}
            let chosen=if d.kind()>=3 {
                let &(at,len,member)=selections.get(selection).ok_or(TypeError::Layout)?;selection+=1;
                if at!=base||len!=d.size()||member as u64>=d.count(){return Err(TypeError::Layout);}Some(member as u64)
            }else{None};
            for i in (0..d.count()).rev(){
                if chosen.is_some_and(|member|member!=i){continue;}
                let f=d.field(i);let child:&[u8]=&f[64..160];let count=word(f,168)?;if count&BIT_FIELD!=0{continue;}work.take(count)?;
                let (stride,_,_)=self.layout(Ref{raw:child},work)?;
                let start=base.checked_add(word(f,160)?).ok_or(TypeError::Bounds)?;
                todo.try_reserve(usize::try_from(count).map_err(|_|TypeError::Limit)?).map_err(|_|TypeError::Limit)?;
                for j in (0..count).rev(){
                    let at=j.checked_mul(stride).and_then(|n|start.checked_add(n)).ok_or(TypeError::Bounds)?;
                    todo.push((child.try_into().unwrap(),at));
                }
            }
        }if selection!=selections.len(){return Err(TypeError::Layout);}found.ok_or(TypeError::Type)
    }

    pub fn same_function(&self,index:usize,other:&Self,other_index:usize,
        work:&mut TypeWork) -> Result<bool,TypeError> {
        work.take(8)?;
        if index as u64>=self.functions || other_index as u64>=other.functions {
            return Err(TypeError::Signature);
        }
        let a=self.function(index as u64);let b=other.function(other_index as u64);
        if word(a,72)?!=word(b,72)? || word(a,64)?&4!=word(b,64)?&4 {return Ok(false);}
        let mut queue=Vec::new();
        for p in 0..=word(a,72)? as usize {
            if !self.compare_ref(&a[80+p*REF_BYTES..80+(p+1)*REF_BYTES],other,
                &b[80+p*REF_BYTES..80+(p+1)*REF_BYTES],&mut queue,work)? {return Ok(false);}
        }
        self.compare_graph(other,queue,work)
    }

    pub(crate) fn record_parameter_size(&self, raw: &[u8], work: &mut TypeWork) -> Result<u64, TypeError> {
        let r = self.reference(raw, work)?;
        if r.kind() != 4 || r.depth() != 0 || !self.valid_call_ref(r, 1, work)? {
            return Err(TypeError::Signature);
        }
        Ok(self.layout(r, work)?.0)
    }

    pub(crate) fn callable_reference(&self,raw:&[u8],work:&mut TypeWork)->Result<bool,TypeError> {
        work.take(1)?;
        if raw.len()!=REF_BYTES {return Err(TypeError::Bounds);}
        self.reference(raw,work)?;
        if word(raw,0)?!=4 || word(raw,8)?!=1 {return Ok(false);}
        Ok(self.find(&raw[16..80],work)?.is_some_and(|d|d.kind()==5))
    }
    pub(crate) fn callable_signature(&self,raw:&[u8],work:&mut TypeWork)
        ->Result<(Vec<[u8;REF_BYTES]>,bool),TypeError> {
        if !self.callable_reference(raw,work)? {return Err(TypeError::Signature);}
        let d=self.find(&raw[16..80],work)?.ok_or(TypeError::Type)?;
        let mut refs=Vec::new();refs.try_reserve_exact(d.count() as usize).map_err(|_|TypeError::Limit)?;
        for i in 0..d.count(){work.take(1)?;refs.push(d.field(i)[64..160].try_into().unwrap());}
        Ok((refs,d.rank()==1))
    }
    pub(crate) fn function_signature(&self,index:usize,work:&mut TypeWork)
        ->Result<(Vec<[u8;REF_BYTES]>,bool),TypeError> {
        if index as u64>=self.functions{return Err(TypeError::Signature);}
        let f=self.function(index as u64);let count=word(f,72)? as usize;
        let mut refs=Vec::new();refs.try_reserve_exact(count+1).map_err(|_|TypeError::Limit)?;
        for i in 0..=count{work.take(1)?;refs.push(f[80+i*REF_BYTES..80+(i+1)*REF_BYTES].try_into().unwrap());}
        Ok((refs,word(f,64)?&4!=0))
    }
    pub(crate) fn same_reference<'b>(&self,a:&[u8],other:&TypeEvidence<'b>,b:&[u8],work:&mut TypeWork)
        ->Result<bool,TypeError> {
        if a.len()!=REF_BYTES||b.len()!=REF_BYTES{return Err(TypeError::Bounds);}
        self.reference(a,work)?;other.reference(b,work)?;
        let mut queue=Vec::new();
        if !self.compare_ref(a,other,b,&mut queue,work)?{return Ok(false);}
        self.compare_graph(other,queue,work)
    }

    // Coinductive comparison of validated descriptor graphs. An edge is
    // recorded before following it, so recursive pointer records terminate.
    // Local anonymous IDs are only lookup keys; names never stand in for shape.
    fn enqueue<'b>(&self,a:Decl<'a>,b:Decl<'b>,queue:&mut Vec<(Decl<'a>,Decl<'b>)>,
        work:&mut TypeWork)->Result<(),TypeError> {
        for (x,y) in queue.iter() {work.take(1)?;if x.raw.as_ptr()==a.raw.as_ptr() && y.raw.as_ptr()==b.raw.as_ptr(){return Ok(());}}
        work.take(1)?;queue.try_reserve(1).map_err(|_|TypeError::Limit)?;queue.push((a,b));Ok(())
    }
    fn compare_ref<'b>(&self,a:&[u8],other:&TypeEvidence<'b>,b:&[u8],
        queue:&mut Vec<(Decl<'a>,Decl<'b>)>,work:&mut TypeWork)->Result<bool,TypeError> {
        work.take(1)?;
        if a[..16]!=b[..16] || a[80..]!=b[80..] {return Ok(false);}
        if word(a,0)?==4 {
            let x=self.find(&a[16..80],work)?.ok_or(TypeError::Type)?;
            let y=other.find(&b[16..80],work)?.ok_or(TypeError::Type)?;
            self.enqueue(x,y,queue,work)?;
        }
        Ok(true)
    }
    fn same_record<'b>(&self,a:Decl<'a>,other:&TypeEvidence<'b>,b:Decl<'b>,
        work:&mut TypeWork)->Result<bool,TypeError> {
        let mut queue=Vec::new();self.enqueue(a,b,&mut queue,work)?;
        self.compare_graph(other,queue,work)
    }
    fn compare_graph<'b>(&self,other:&TypeEvidence<'b>,mut queue:Vec<(Decl<'a>,Decl<'b>)>,
        work:&mut TypeWork)->Result<bool,TypeError> {
        let mut i=0;
        while i<queue.len() {
            work.take(1)?;let (a,b)=queue[i];i+=1;
            if a.kind()!=b.kind() || (matches!(a.kind(),0|3) && a.name()!=b.name()) {return Ok(false);}
            if a.kind()!=2 && (!a.complete() || !b.complete()) {continue;}
            if (a.kind()==5 && a.rank()!=b.rank()) || a.count()!=b.count() || (a.complete() && b.complete()
                && (a.size()!=b.size() || a.alignment()!=b.alignment())) {return Ok(false);}
            for f in 0..a.count() {
                work.take(1)?;let x=a.field(f);let y=b.field(f);
                if x[..64]!=y[..64] || x[160..168]!=y[160..168]
                    || (x[168..]!=y[168..] && (a.kind()!=2 || (a.complete() && b.complete()))) {return Ok(false);}
                if !self.compare_ref(&x[64..160],other,&y[64..160],&mut queue,work)? {return Ok(false);}
            }
        }
        Ok(true)
    }

    fn public_reaches(&self,wanted:Decl<'a>,work:&mut TypeWork)->Result<bool,TypeError>{
        let mut queue:Vec<Decl<'a>>=Vec::new();
        let mut add=|d:Decl<'a>,work:&mut TypeWork|->Result<(),TypeError>{
            for old in &queue {work.take(1)?;if old.raw.as_ptr()==d.raw.as_ptr(){return Ok(());}}
            work.take(1)?;queue.try_reserve(1).map_err(|_|TypeError::Limit)?;queue.push(d);Ok(())
        };
        for i in 0..self.functions {
            work.take(1)?;let f=self.function(i);if word(f,64)?&3==3{continue;}
            for p in 0..=word(f,72)? as usize {
                let r=Ref{raw:&f[80+p*REF_BYTES..80+(p+1)*REF_BYTES]};
                if r.kind()==4{add(self.find(r.tag(),work)?.ok_or(TypeError::Type)?,work)?;}
            }
        }
        drop(add);let mut i=0;
        while i<queue.len(){
            work.take(1)?;let d=queue[i];i+=1;if d.raw.as_ptr()==wanted.raw.as_ptr(){return Ok(true);}
            for j in 0..d.count(){
                work.take(1)?;let r=Ref{raw:&d.field(j)[64..160]};if r.kind()!=4{continue;}
                let next=self.find(r.tag(),work)?.ok_or(TypeError::Type)?;let mut seen=false;
                for old in &queue {work.take(1)?;if old.raw.as_ptr()==next.raw.as_ptr(){seen=true;break;}}
                if !seen {queue.try_reserve(1).map_err(|_|TypeError::Limit)?;queue.push(next);}
            }
        }
        Ok(false)
    }

    /// Object-size-dependent operations require a local complete declaration.
    /// This says nothing about runtime pointer rights, bounds or lifetime.
    pub fn object_layout(&self, tag: &[u8], work: &mut TypeWork) -> Result<(u64,u64),TypeError> {
        if !identifier(tag) { return Err(TypeError::Name); }
        let d = self.find(tag,work)?.ok_or(TypeError::Type)?;
        if !d.complete() { return Err(TypeError::Incomplete); }
        Ok((d.size(),d.alignment()))
    }
}

/// Compatibility evidence only. No kernel, Fabric or pointer capability is
/// accepted or returned. Publication must still bind to current sealed inputs.
#[derive(Debug)]
pub struct CompatibleInterfaces<'a,'m> { modules: &'m [TypeEvidence<'a>] }
impl<'a,'m> CompatibleInterfaces<'a,'m> {
    pub fn validate(modules: &'m [TypeEvidence<'a>], work: &mut TypeWork) -> Result<Self,TypeError> {
        if modules.is_empty() { return Err(TypeError::Unresolved); }
        for (i,m) in modules.iter().enumerate() {
            work.take(1)?;
            let mut at = HEADER_BYTES;
            for _ in 0..m.declarations {
                work.take(1)?;
                let a = m.decl_at(at)?; at += a.raw.len();
                // Global pairwise comparison prevents an opaque declaration
                // from connecting two incompatible complete definitions.
                for peer in &modules[..i] {
                    work.take(1)?;
                    if let Some(b) = peer.find(a.name(),work)? {
                        if matches!(a.kind(),0|3) && a.complete() && b.complete() {
                            work.take(a.count().max(b.count()))?;
                            if !m.same_record(a,peer,b,work)? { return Err(TypeError::Conflict); }
                        }
                    }
                }
            }
            for f in 0..m.functions {
                work.take(1)?;
                let a = m.function(f);
                if word(a,64)?&3==3 {continue;}
                let mut found = false;
                for (j,peer) in modules.iter().enumerate() {
                    work.take(1)?;
                    for g in 0..peer.functions {
                        work.take(1)?;
                        if i == j && f == g { continue; }
                        let b = peer.function(g);
                        if a[..64] != b[..64] || word(b,64)?&3 != 1 { continue; }
                        if word(a,64)?&3 == 1 { return Err(TypeError::Duplicate); }
                        if found { return Err(TypeError::Duplicate); }
                        // Includes result type, argument count, full tag names
                        // and pointer depth. Local ordinals never cross this ABI.
                        if !m.same_function(f as usize,peer,g as usize,work)? { return Err(TypeError::Signature); }
                        found = true;
                    }
                }
                if word(a,64)?&3 == 2 && !found { return Err(TypeError::Unresolved); }
            }
        }
        Ok(Self { modules })
    }

    pub fn check_exact_inputs(&self, current: &[&[u8]], work: &mut TypeWork) -> Result<(),TypeError> {
        if current.len() != self.modules.len() { return Err(TypeError::Changed); }
        for (m,now) in self.modules.iter().zip(current) {
            work.take(1 + m.bytes.len() as u64 / 64)?;
            if m.bytes != *now { return Err(TypeError::Changed); }
        }
        Ok(())
    }
}

#[cfg(test)]
mod tests;


/// Cross-check typed modules against every actual export/import in the link
/// input set. Current AOM v1 primitive modules may participate; local ordinals
/// never substitute for the exact canonical references.
pub(crate) fn validate_link_modules(modules: &[&crate::anka64::aom::AomModule]) -> Result<(),TypeError> {
    if modules.iter().all(|m|m.interface.is_empty()) {return Ok(());}
    let selected=crate::anka64::compiler_run_config::CompilerRunConfig::from_environment()
        .map_err(|_|TypeError::Limit)?;
    let mut work=TypeWork::new(selected.control_work as u64);
    let mut views=Vec::new();
    for m in modules {
        if m.interface.is_empty() {views.push(None);continue;}
        let view=TypeEvidence::parse(&m.interface,TypeLimits {bytes:m.interface.len() as u64,
            declarations:m.interface.len() as u64/DECL_BYTES as u64,
            fields:m.interface.len() as u64/FIELD_BYTES as u64,functions:m.symbols.len() as u64},&mut work)?;
        view.check_symbols(&m.symbols,&mut work)?;views.push(Some(view));
    }
    for (i,m) in views.iter().enumerate() {
        if let Some(m)=m {
            let mut at=HEADER_BYTES;
            for _ in 0..m.declarations {
                work.take(1)?;let a=m.decl_at(at)?;at+=a.raw.len();
                for peer in views[..i].iter().flatten() {
                    if let Some(b)=peer.find(a.name(),&mut work)? {
                        work.take(a.count().max(b.count()))?;
                        if matches!(a.kind(),0|3) && a.complete() && b.complete() && m.public_reaches(a,&mut work)? && peer.public_reaches(b,&mut work)? && !m.same_record(a,peer,b,&mut work)? {return Err(TypeError::Conflict);}
                    }
                }
            }
        }
        // A non-providing, unused inline body has type evidence but no call
        // target. Compare it to every public peer, even without a provider.
        // A real import still requires exactly one compatible definition.
        for (si,s) in modules[i].symbols.iter().enumerate()
            .filter(|(_,s)|s.is_import() || s.is_function_declaration()) {
            let declaration=s.is_function_declaration();
            let mut found=false;
            for (j,peer) in modules.iter().enumerate() {
                if i==j {continue;}
                for (sj,t) in peer.symbols.iter().enumerate() {
                    work.take(1)?;
                    if !t.is_export() && !(declaration && (t.is_import() || t.is_function_declaration())) {continue;}
                    if s.name!=t.name {continue;}
                    if t.is_export() {
                        if found {return Err(TypeError::Duplicate);}
                        found=true;
                    }
                    let data=crate::anka64::aom::AOM_SYMBOL_DATA;
                    if (s.kind==data)!=(t.kind==data) || (s.kind!=data && s.size!=t.size)
                        || s.return_type!=t.return_type || s.parameter_types!=t.parameter_types {
                        return Err(TypeError::Signature);
                    }
                    if let (Some(a),Some(b))=(&views[i],&views[j]) {
                        if !a.same_function(si,b,sj,&mut work)? {return Err(TypeError::Signature);}
                    } else if declaration {
                        return Err(TypeError::Signature);
                    } else if let Some((typed, index)) = views[i].as_ref().map(|v| (v, si))
                        .or_else(|| views[j].as_ref().map(|v| (v, sj)))
                    {
                        // TC159. A primitive peer cannot attest either qualifier word.
                        // Mirror ankald's mixed-interface check, including return types.
                        let signature = typed.function(index as u64);
                        for part in 0..=word(signature, 72)? as usize {
                            work.take(1)?;
                            let at = 80 + part * REF_BYTES;
                            if word(signature, at + 80)? != 0 || word(signature, at + 88)? != 0 {
                                return Err(TypeError::Signature);
                            }
                        }
                    }
                }
            }
            if !declaration && !found {return Err(TypeError::Unresolved);}
        }
    }
    Ok(())
}
