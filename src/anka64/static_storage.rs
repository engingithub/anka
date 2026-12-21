//! TC140 immutable initialization plans. These are coordinates, never authority.
use std::collections::BTreeSet;
use super::pointer_frames::{FrameError, FrameManifest};
use super::aom::AOM_SYMBOL_DATA;

#[derive(Debug,Clone,PartialEq,Eq)]
pub(crate) struct StaticUnionGuard {pub offset:u64,pub member:usize,pub descriptor:Vec<u8>}
#[derive(Debug,Clone,PartialEq,Eq)]
pub(crate) struct StaticRelocation {
    pub cell:u64, pub target:u64, pub position:u64, pub base:u64, pub length:u64, pub guards:Vec<StaticUnionGuard>,
}
#[derive(Debug,Clone,PartialEq,Eq)]
pub(crate) struct StaticObject {
    pub symbol:u64, pub alignment:u64, pub writable:bool, pub bytes:Vec<u8>,
    pub pointer_cells:Vec<u64>, pub relocations:Vec<StaticRelocation>,
    pub union_recipe:Vec<u8>,
}
#[derive(Debug,Clone,PartialEq,Eq)]
pub(crate) struct StaticSite { pub site:u64, pub target:u64 }
#[derive(Debug,Clone,Default,PartialEq,Eq)]
pub(crate) struct StaticManifest {
    pub objects:Vec<StaticObject>, pub sites:Vec<StaticSite>,
    pub wire_offset:usize, pub wire_bytes:Vec<u8>,
}
fn word(bytes:&[u8],at:&mut usize)->Result<u64,FrameError> {
    let end=at.checked_add(8).ok_or(FrameError::Geometry)?;
    let n=u64::from_le_bytes(bytes.get(*at..end).ok_or(FrameError::Geometry)?.try_into().unwrap());
    *at=end;Ok(n)
}
impl StaticManifest {
    /// Allocation-free geometry preflight. Full manifest validation still follows.
    pub(crate) fn image_backing_bytes(bytes:&[u8],limits:super::structures::StructureLimits)->Result<u64,FrameError> {
        fn skip(at:&mut usize,n:u64,stride:usize,length:usize)->Result<(),FrameError>{
            *at=usize::try_from(n).ok().and_then(|n|n.checked_mul(stride)).and_then(|n|at.checked_add(n))
                .filter(|&n|n<=length).ok_or(FrameError::Geometry)?;Ok(())
        }
        let mut at=0;
        if word(bytes,&mut at)?!=1345400887 {return Err(FrameError::Manifest);}
        let version=word(bytes,&mut at)?;
        if version!=7{return Err(FrameError::Manifest);}
        word(bytes,&mut at)?;let frames=word(bytes,&mut at)?;
        if frames>bytes.len() as u64/32{return Err(FrameError::Geometry);}
        for _ in 0..frames {skip(&mut at,3,8,bytes.len())?;let n=word(bytes,&mut at)?;skip(&mut at,n,32,bytes.len())?;}
        let literals=word(bytes,&mut at)?;
        if literals>bytes.len() as u64/24{return Err(FrameError::Geometry);}
        for _ in 0..literals {word(bytes,&mut at)?;let n=word(bytes,&mut at)?.checked_add(7).ok_or(FrameError::Geometry)?&!7;skip(&mut at,n,1,bytes.len())?;}
        let count=word(bytes,&mut at)?;let sites=word(bytes,&mut at)?;
        if count>limits.shape_records as u64 || count>limits.tracked_objects as u64{return Err(FrameError::Capacity);}
        let mut total=0u64;
        for _ in 0..count {
            word(bytes,&mut at)?;let n=word(bytes,&mut at)?;
            if n==0 || n>limits.object_bytes as u64{return Err(FrameError::Capacity);}
            total=total.checked_add(n.checked_add(15).ok_or(FrameError::Geometry)?&!15).ok_or(FrameError::Geometry)?;
            if total>limits.tracked_bytes as u64{return Err(FrameError::Capacity);}
            skip(&mut at,2,8,bytes.len())?;let cells=word(bytes,&mut at)?;let rels=word(bytes,&mut at)?;let recipe=word(bytes,&mut at)?;
            skip(&mut at,n.checked_add(7).ok_or(FrameError::Geometry)?&!7,1,bytes.len())?;
            skip(&mut at,cells,8,bytes.len())?;
            if rels>bytes.len() as u64/48{return Err(FrameError::Geometry);}
            for _ in 0..rels {skip(&mut at,5,8,bytes.len())?;let guards=word(bytes,&mut at)?;skip(&mut at,guards,1,bytes.len())?;}
            skip(&mut at,recipe.checked_add(7).ok_or(FrameError::Geometry)?&!7,1,bytes.len())?;
        }
        skip(&mut at,sites,16,bytes.len())?;
        if at!=bytes.len(){
            let start=at;
            if word(bytes,&mut at)?!=144||word(bytes,&mut at)?!=1{return Err(FrameError::Manifest);}
            let length=word(bytes,&mut at)?;
            if length<32||usize::try_from(length).ok().and_then(|n|start.checked_add(n))!=Some(bytes.len()){return Err(FrameError::Geometry);}
            // Detailed call records are checked by immutable executable admission.
        }Ok(total)
    }
    pub(crate) fn parse(bytes:&[u8],at:&mut usize,code:&[u8],frames:&[FrameManifest],
        sites:&mut BTreeSet<u64>)->Result<Self,FrameError> {
        let start=*at;let objects=word(bytes,at)?;let references=word(bytes,at)?;
        if objects>bytes.len() as u64/56 || references>bytes.len() as u64/16 {return Err(FrameError::Capacity);}
        let mut plan=Self::default();let mut symbols=BTreeSet::new();
        for _ in 0..objects {
            let symbol=word(bytes,at)?;let length=word(bytes,at)?;let alignment=word(bytes,at)?;
            let rights=word(bytes,at)?;let cells=word(bytes,at)?;let relocs=word(bytes,at)?;let recipe_bytes=word(bytes,at)?;
            if length==0 || length>i64::MAX as u64 || !alignment.is_power_of_two() || alignment>16
                || rights>1 || !symbols.insert(symbol) || cells>length/16 || relocs>cells {
                return Err(FrameError::Manifest);
            }
            let end=at.checked_add(usize::try_from(length).map_err(|_|FrameError::Capacity)?).ok_or(FrameError::Geometry)?;
            let template=bytes.get(*at..end).ok_or(FrameError::Geometry)?.to_vec();
            let padded=end.checked_add(7).ok_or(FrameError::Geometry)?&!7;
            if bytes.get(end..padded).ok_or(FrameError::Geometry)?.iter().any(|&b|b!=0){return Err(FrameError::Manifest);}
            *at=padded;let mut offsets=BTreeSet::new();let mut pointer_cells=Vec::new();
            for _ in 0..cells {
                let offset=word(bytes,at)?;
                if offset%16!=0 || offset.checked_add(16).is_none_or(|n|n>length) || !offsets.insert(offset)
                    || template[offset as usize..offset as usize+16].iter().any(|&b|b!=0) {return Err(FrameError::Manifest);}
                pointer_cells.push(offset);
            }
            let mut occupied=BTreeSet::new();let mut relocations=Vec::new();
            for _ in 0..relocs {
                let mut r=StaticRelocation{cell:word(bytes,at)?,target:word(bytes,at)?,position:word(bytes,at)?,base:word(bytes,at)?,length:word(bytes,at)?,guards:Vec::new()};
                if (r.length==0&&(r.position!=0||r.base!=0)) || !offsets.contains(&r.cell) || !occupied.insert(r.cell) || r.position<r.base
                    || r.base.checked_add(r.length).is_none_or(|end|r.position>end) {return Err(FrameError::Manifest);}
                let guard_bytes=word(bytes,at)?;
                let guard_end=usize::try_from(guard_bytes).ok().and_then(|n|at.checked_add(n)).filter(|&n|n<=bytes.len()).ok_or(FrameError::Geometry)?;
                let limits=super::structures::StructureLimits::from_environment().map_err(|_|FrameError::Capacity)?;
                if (r.length==0&&guard_bytes!=0) || guard_bytes%8!=0 || guard_bytes>limits.scratch_bytes as u64{return Err(FrameError::Capacity);}
                while *at<guard_end {
                    if r.guards.len()>=limits.nesting{return Err(FrameError::Capacity);}
                    let offset=word(bytes,at)?;let member=usize::try_from(word(bytes,at)?).map_err(|_|FrameError::Geometry)?;
                    let length=usize::try_from(word(bytes,at)?).map_err(|_|FrameError::Geometry)?;
                    let end=at.checked_add(length).filter(|&n|n<=guard_end).ok_or(FrameError::Geometry)?;
                    let descriptor=bytes[*at..end].to_vec();
                    let padded=end.checked_add(7).filter(|&n|n&!7<=guard_end).ok_or(FrameError::Geometry)?&!7;
                    if bytes[end..padded].iter().any(|&b|b!=0){return Err(FrameError::Manifest);}
                    super::fabric::UnionSchema::decode(&descriptor,limits).map_err(|_|FrameError::Manifest)?;
                    r.guards.push(StaticUnionGuard{offset,member,descriptor});*at=padded;
                }
                relocations.push(r);
            }
            let end=usize::try_from(recipe_bytes).ok().and_then(|n|at.checked_add(n)).ok_or(FrameError::Geometry)?;
            let union_recipe=bytes.get(*at..end).ok_or(FrameError::Geometry)?.to_vec();
            let padded=end.checked_add(7).ok_or(FrameError::Geometry)?&!7;
            if bytes.get(end..padded).ok_or(FrameError::Geometry)?.iter().any(|b|*b!=0){return Err(FrameError::Manifest);}
            *at=padded;
            if !union_recipe.is_empty() {
                let limits=super::structures::StructureLimits::from_environment().map_err(|_|FrameError::Capacity)?;
                let schema=super::fabric::UnionSchema::decode(&union_recipe,limits).map_err(|_|FrameError::Manifest)?;
                if schema.size!=length as usize || schema.initial_pointer_cells().map_err(|_|FrameError::Manifest)?!=pointer_cells.iter().copied().collect::<BTreeSet<_>>() {return Err(FrameError::Manifest);}
            }
            plan.objects.push(StaticObject{symbol,alignment,writable:rights==1,bytes:template,pointer_cells,relocations,union_recipe});
        }
        for _ in 0..references {
            let r=StaticSite{site:word(bytes,at)?,target:word(bytes,at)?};
            let pc=usize::try_from(r.site).map_err(|_|FrameError::Geometry)?;
            if r.site<4 || r.site%4!=0 || !sites.insert(r.site)
                || !frames.iter().any(|f|f.entry<r.site && r.site.checked_add(4).is_some_and(|n|n<=f.end))
                || code.get(pc..pc+4)!=Some(&(57u32<<26).to_le_bytes()[..])
                || code.get(pc-4..pc)!=Some(&((22u32<<26)|29).to_le_bytes()[..]) {return Err(FrameError::Manifest);}
            plan.sites.push(r);
        }
        plan.wire_offset=start;plan.wire_bytes=bytes[start..*at].to_vec();Ok(plan)
    }
    pub(crate) fn validate_module(&self,module:&super::aom::AomModule)->Result<(),FrameError> {
        let symbols=&module.symbols;
        if self.objects.is_empty() && self.sites.is_empty(){return Ok(());}
        use super::compiler_adapter::interfaces::{TypeEvidence,TypeLimits,TypeWork};
        let selected=super::compiler_run_config::CompilerRunConfig::from_environment().map_err(|_|FrameError::Capacity)?;
        let mut work=TypeWork::new(selected.control_work as u64);
        let types=TypeEvidence::parse(&module.interface,TypeLimits{bytes:module.interface.len() as u64,
            declarations:module.interface.len() as u64/112,fields:module.interface.len() as u64/176,
            functions:symbols.len() as u64},&mut work).map_err(|_|FrameError::Manifest)?;
        let data=|i:u64|symbols.get(i as usize).filter(|s|s.kind==AOM_SYMBOL_DATA);
        if symbols.iter().filter(|s|s.kind==AOM_SYMBOL_DATA&&!s.is_import()).count()!=self.objects.len(){return Err(FrameError::Manifest);}
        for o in &self.objects {
            let s=data(o.symbol).ok_or(FrameError::Manifest)?;
            if s.is_import() || s.value!=o.symbol || s.size!=o.bytes.len() as u64 {return Err(FrameError::Manifest);}
            let selections=if o.union_recipe.is_empty(){Vec::new()}else{
                super::fabric::UnionSchema::decode(&o.union_recipe,super::structures::StructureLimits::from_environment().map_err(|_|FrameError::Capacity)?)
                    .and_then(|s|s.initial_selections()).map_err(|_|FrameError::Manifest)?};
            let (size,alignment,writable,cells)=types.static_shape_selected(o.symbol as usize,&mut work,&selections).map_err(|_|FrameError::Manifest)?;
            let mut actual=o.pointer_cells.clone();actual.sort_unstable();
            if size!=s.size || alignment!=o.alignment || writable!=o.writable || cells!=actual {return Err(FrameError::Manifest);}
            for r in &o.relocations {
                if r.length==0{
                    let target=symbols.get(r.target as usize).filter(|s|s.kind==super::aom::AOM_SYMBOL_FUNCTION).ok_or(FrameError::Manifest)?;
                    let cell=types.static_cell_reference(o.symbol as usize,r.cell,&selections,&mut work).map_err(|_|FrameError::Manifest)?;
                    let (a,var)=types.callable_signature(&cell,&mut work).map_err(|_|FrameError::Manifest)?;
                    let (b,tvar)=types.function_signature(r.target as usize,&mut work).map_err(|_|FrameError::Manifest)?;
                    if var!=tvar||a.len()!=b.len()||target.size!=u64::from(var){return Err(FrameError::Manifest);}
                    for (a,b) in a.iter().zip(&b){if !types.same_reference(a,&types,b,&mut work).map_err(|_|FrameError::Manifest)?{return Err(FrameError::Manifest);}}
                }else{data(r.target).ok_or(FrameError::Manifest)?;}
            }
        }
        for r in &self.sites {data(r.target).ok_or(FrameError::Manifest)?;}
        Ok(())
    }
    pub(crate) fn validate_closed(&self)->Result<(),FrameError> {
        for (i,o) in self.objects.iter().enumerate() {
            if o.symbol!=i as u64 {return Err(FrameError::Manifest);}
            for r in &o.relocations {
                if r.length==0{if r.position!=0||r.base!=0||!r.guards.is_empty(){return Err(FrameError::Manifest);}continue;}
                let target=self.objects.get(r.target as usize).ok_or(FrameError::Manifest)?;
                if r.base.checked_add(r.length).is_none_or(|n|n>target.bytes.len() as u64) {return Err(FrameError::Manifest);}
                if !r.guards.is_empty() {
                    let limits=super::structures::StructureLimits::from_environment().map_err(|_|FrameError::Capacity)?;
                    let schema=super::fabric::UnionSchema::decode(&target.union_recipe,limits).map_err(|_|FrameError::Manifest)?;
                    schema.validate_static_alias(&r.guards,r.base,r.length,limits).map_err(|_|FrameError::Manifest)?;
                }
            }
        }
        for r in &self.sites {self.objects.get(r.target as usize).ok_or(FrameError::Manifest)?;}
        Ok(())
    }
    /// Private allocation geometry; each identity has disjoint sixteen-byte backing.
    pub(crate) fn backing_bytes(&self)->Result<u64,FrameError> {
        self.objects.iter().try_fold(0u64,|n,o|n.checked_add((o.bytes.len() as u64).checked_add(15).ok_or(FrameError::Geometry)?&!15).ok_or(FrameError::Geometry))
    }
}

#[cfg(test)]
mod tests;
