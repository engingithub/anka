//! TC142 union alternatives are protected metadata, never an in-band C tag.
//! The descriptor carries layout only; all bytes and pointer kinds still pass
//! through the ordinary fabric authority and initialization checks.
use super::*;
use super::structures::{AggregateRegion,AggregateShape,AggregateStorage,validate_leaf};
use crate::anka64::scoped_pointers::ScopedPointer;
use std::sync::Arc;

#[derive(Debug,Clone,PartialEq,Eq)]
pub(crate) struct UnionSchema { pub size:usize, pub rows:Vec<[usize;3]>, ends:Vec<usize>, initial:Vec<usize> }
impl UnionSchema {
    pub(crate) fn decode(bytes:&[u8],limits:crate::anka64::structures::StructureLimits)->Result<Self,()> {
        let word=|at:usize| ->Result<usize,()> {usize::try_from(u64::from_le_bytes(bytes.get(at..at+8).ok_or(())?.try_into().map_err(|_|())?)).map_err(|_|())};
        let size=word(8)?;let count=word(16)?;
        if word(0)?!=142 || size==0 || size>limits.object_bytes || count==0 || count>limits.shape_records
            || count.checked_mul(24).and_then(|n|n.checked_add(25))!=Some(bytes.len()) || bytes.last()!=Some(&0)
            || count.checked_mul(64).is_none_or(|n|n>limits.scratch_bytes) {return Err(());}
        let mut rows=Vec::new();rows.try_reserve_exact(count).map_err(|_|())?;
        let mut ends=Vec::new();ends.try_reserve_exact(count).map_err(|_|())?;ends.resize(count,0);
        for i in 0..count {rows.push([word(24+i*24)?,word(32+i*24)?,word(40+i*24)?]);}
        let mut initial=vec![0;count];for (i,row) in rows.iter_mut().enumerate(){if row[2]&255==2 {initial[i]=row[2]>>8;row[2]=2;}}
        let mut s=Self{size,rows,ends,initial};let mut cursor=0;
        s.sequence(&mut cursor,0,size,0,limits.nesting,None)?;
        if cursor!=count {return Err(());}Ok(s)
    }
    fn sequence(&mut self,cursor:&mut usize,lo:usize,hi:usize,depth:usize,limit:usize,stop:Option<usize>)->Result<(),()> {
        if depth>limit {return Err(());}let mut prior=None;
        while *cursor<self.rows.len() {
            let i=*cursor;let [offset,length,kind]=self.rows[i];
            if Some(kind)==stop {if offset!=0 || length!=0{return Err(());}*cursor+=1;return Ok(());}
            if kind==2 {
                if length==0 || offset<lo || offset>hi || length>hi-offset
                    || prior.is_some_and(|(a,n,_)|offset<a+n){return Err(());}
            }else{validate_leaf(prior,offset,length,kind,lo,hi)?;}
            prior=Some((offset,length,kind));*cursor+=1;
            if kind==2 {
                let mut members=Vec::new();
                while *cursor<self.rows.len() && self.rows[*cursor][2]==3 {
                    let m=*cursor;let [at,n,_]=self.rows[m];
                    if at!=offset || n==0 || n>length {return Err(());}
                    *cursor+=1;self.sequence(cursor,at,at+n,depth+1,limit,Some(4))?;
                    self.ends[m]=*cursor;members.push(n);
                }
                if members.is_empty() || self.initial[i]>=members.len(){return Err(());}
                let mut prior=None;
                while *cursor<self.rows.len() && self.rows[*cursor][2]&255==6 {
                    let [a,b,code]=self.rows[*cursor];let n=code>>8;
                    if a>=b || b>=members.len() || n==0 || n>members[a].min(members[b])
                        || prior.is_some_and(|old|old>=(a,b)) {return Err(());}
                    prior=Some((a,b));*cursor+=1;
                }
                if self.rows.get(*cursor)!=Some(&[0,0,5]) {return Err(());}*cursor+=1;
            }
            self.ends[i]=*cursor;
        }
        if stop.is_some(){Err(())}else{Ok(())}
    }

    fn same_union(&self,a:usize,other:&Self,b:usize)->bool {
        let left=&self.rows[a..self.ends[a]];let right=&other.rows[b..other.ends[b]];
        if left.len()!=right.len(){return false;}
        left.iter().zip(right).all(|(x,y)|{if x[2]!=y[2] || x[1]!=y[1]{return false;}
            if x[2]<=3 || x[2]&255==7 {x[0].checked_sub(self.rows[a][0])==y[0].checked_sub(other.rows[b][0])}else{x[0]==y[0]}})
    }
    fn plain_range(&self,start:usize,end:usize,lo:usize,hi:usize,base:usize,states:&[UnionState])->Result<bool,()> {
        let mut i=start;let mut covered=lo;
        while i<end && covered<hi {let [offset,length,kind]=self.rows[i];
            if offset+length>covered {
                if offset>covered || kind==1{return Ok(false);}
                let next=hi.min(offset+length);
                if kind==2 {
                    let state=states.iter().find(|s|s.region.base==base+offset && s.schema.same_union(s.row,self,i)).ok_or(())?;
                    let m=self.member(i,state.active.ok_or(())?)?;
                    if !self.plain_range(m+1,self.ends[m]-1,covered,next,base,states)?{return Ok(false);}
                }
                covered=next;
            }i=self.ends[i];
        }Ok(covered==hi)
    }
    pub(crate) fn initial_selections(&self)->Result<Vec<(u64,u64,usize)>,()> {
        fn walk(s:&UnionSchema,start:usize,end:usize,out:&mut Vec<(u64,u64,usize)>)->Result<(),()> {
            let mut i=start;while i<end {if s.rows[i][2]==2 {let active=s.initial[i];out.push((s.rows[i][0] as u64,s.rows[i][1] as u64,active));let m=s.member(i,active)?;walk(s,m+1,s.ends[m]-1,out)?;}i=s.ends[i];}Ok(())
        }
        let mut out=Vec::new();out.try_reserve_exact(self.rows.len()).map_err(|_|())?;walk(self,0,self.rows.len(),&mut out)?;Ok(out)
    }
    pub(crate) fn initial_pointer_cells(&self)->Result<std::collections::BTreeSet<u64>,()> {
        let mut out=Vec::new();out.try_reserve_exact(self.rows.len()).map_err(|_|())?;self.leaves(0,self.rows.len(),0,&[],true,&mut out)?;
        Ok(out.into_iter().filter_map(|(o,_,p)|(p==1).then_some(o as u64)).collect())
    }
    fn members(&self,row:usize)->impl Iterator<Item=usize>+'_ {
        std::iter::successors(Some(row+1),move |i|Some(self.ends[*i]))
            .take_while(move |i|self.rows.get(*i).is_some_and(|r|r[2]==3))
    }
    fn member(&self,row:usize,index:usize)->Result<usize,()> {self.members(row).nth(index).ok_or(())}
    fn prefix(&self,row:usize,a:usize,b:usize)->usize {
        let (a,b)=(a.min(b),a.max(b));let mut i=row+1;
        while self.rows[i][2]==3 {i=self.ends[i];}
        self.rows[i..self.ends[row]-1].iter().find(|r|r[0]==a && r[1]==b && r[2]&255==6).map_or(0,|r|r[2]>>8)
    }
    fn leaves(&self,start:usize,end:usize,base:usize,states:&[UnionState],zero:bool,out:&mut Vec<(usize,usize,usize)>)->Result<(),()> {
        let mut i=start;
        while i<end {
            let [offset,length,kind]=self.rows[i];
            if kind<=1 || kind&255==7 {out.push((offset,length,kind));}
            else if kind==2 {
                let active=if zero {self.initial[i]}else{states.iter().find(|s|s.region.base==base+offset && s.schema.rows[s.row][1]==length && s.schema.same_union(s.row,self,i))
                    .and_then(|s|s.active).ok_or(())?};
                let m=self.member(i,active)?;self.leaves(m+1,self.ends[m]-1,base,states,zero,out)?;
            }else{return Err(());}
            i=self.ends[i];
        }
        Ok(())
    }
}
#[derive(Debug)]
pub(super) struct UnionState {
    id:u64, root:ScopedPointer, domain:DomainId,context:u64,region:AggregateRegion,
    schema:Arc<UnionSchema>,row:usize,active:Option<usize>,typed:Vec<u8>,
}
#[derive(Debug,Clone,Copy)]
pub(super) struct UnionView {id:u64,state:u64,member:usize,parent:u64,start:u64,length:u64}
impl Fabric {
    fn union_retained_bytes(&self)->Result<usize,()> {
        let mut n=self.union_states.capacity().checked_mul(std::mem::size_of::<UnionState>()).ok_or(())?
            .checked_add(self.union_views.capacity().checked_mul(std::mem::size_of::<UnionView>()).ok_or(())?).ok_or(())?;
        // Conservative charge: shared schema is charged per referencing state.
        for s in &self.union_states {n=n.checked_add(s.typed.capacity()).and_then(|v|v.checked_add(s.schema.rows.capacity()*24+s.schema.ends.capacity()*8+s.schema.initial.capacity()*8)).ok_or(())?;}
        Ok(n)
    }
    pub(super) fn union_accounted_bytes(&self)->usize {self.union_retained_bytes().unwrap_or(usize::MAX)}
    fn union_reserve(&mut self,states:usize,views:usize,bytes:usize)->Result<(),()> {
        let records=self.union_states.len().checked_add(self.union_views.len()).and_then(|n|n.checked_add(self.aggregate_init.len())).and_then(|n|n.checked_add(states+views)).ok_or(())?;
        let extra=states.checked_mul(std::mem::size_of::<UnionState>()).and_then(|n|n.checked_add(views*std::mem::size_of::<UnionView>())).and_then(|n|n.checked_add(bytes)).ok_or(())?;
        if records>self.structure_limits.tracked_objects || self.aggregate_retained_bytes()?.checked_add(extra).is_none_or(|n|n>self.structure_limits.tracked_bytes)
            || self.next_union_identity.checked_add((states+views) as u64).is_none(){return Err(());}
        self.union_states.try_reserve_exact(states).map_err(|_|())?;
        self.union_views.try_reserve_exact(views).map_err(|_|())?;Ok(())
    }
    pub(super) fn prune_unions(&mut self) {
        let registry=&self.scoped_pointers;
        self.union_states.retain(|s|if registry.is_heap_pointer(s.root){registry.identity_is_live(s.root)}
            else{registry.read_span(s.root,s.domain.0,s.context,0).is_ok()});
        self.union_views.retain(|v|self.union_states.iter().any(|s|s.id==v.state));
    }
    fn union_state(&mut self,root:ScopedPointer,domain:DomainId,context:u64,region:AggregateRegion,schema:Arc<UnionSchema>,row:usize)->Result<u64,()> {
        let [offset,length,kind]=schema.rows[row];if kind!=2 || offset+length>region.length {return Err(());}
        let at=region.base+offset;
        if let Some(s)=self.union_states.iter().find(|s|s.region.base==at && s.root.words()[0]==root.words()[0] && s.schema.same_union(s.row,&schema,row)) {
            // Same storage cannot acquire a second interpretation by swapping a descriptor.
            if s.region.length!=length || s.root.words()[0]!=root.words()[0]
                || !s.schema.same_union(s.row,&schema,row) {return Err(());}return Ok(s.id);
        }
        let typed_len=(length+15)/16;
        self.union_reserve(1,0,typed_len+schema.rows.len()*40)?;
        let mut typed=Vec::new();typed.try_reserve_exact(typed_len).map_err(|_|())?;typed.resize(typed_len,0);
        let storage=match region.storage {AggregateStorage::Local{object,generation,offset:old}=>AggregateStorage::Local{object,generation,offset:old+offset as u64},
            AggregateStorage::Heap{first,alignment}=>AggregateStorage::Heap{first:first+(alignment+offset)/16,alignment:(alignment+offset)%16}};
        self.next_union_identity+=1;let id=self.next_union_identity;
        self.union_states.push(UnionState{id,root,domain,context,region:AggregateRegion{base:at,length,storage},schema,row,active:None,typed});Ok(id)
    }
    pub(crate) fn union_view(&mut self,root:ScopedPointer,domain:DomainId,context:u64,region:AggregateRegion,bytes:&[u8],member:usize)->Result<ScopedPointer,()> {
        let schema=Arc::new(UnionSchema::decode(bytes,self.structure_limits)?);
        if schema.rows.first()!=Some(&[0,region.length,2]) || schema.ends[0]!=schema.rows.len(){return Err(());}
        let m=schema.member(0,member)?;let length=schema.rows[m][1];
        let p=root.narrow(0,length as u64).map_err(|_|())?;
        self.prune_unions();let before=self.union_states.len();let identity=self.next_union_identity;let state=self.union_state(root,domain,context,region,schema,0)?;
        let parent=root.union_guard();
        if let Some(v)=self.union_views.iter().find(|v|v.state==state && v.member==member && v.parent==parent) {return Ok(p.with_union_guard(v.id));}
        if self.union_reserve(0,1,0).is_err(){self.union_states.truncate(before);self.next_union_identity=identity;return Err(());}self.next_union_identity+=1;let id=self.next_union_identity;
        self.union_views.push(UnionView{id,state,member,parent,start:root.words()[1],length:length as u64});Ok(p.with_union_guard(id))
    }
    pub(crate) fn check_union_access(&self,p:ScopedPointer,length:u64,write:bool,pointer:bool)->Result<(),()> {
        let mut id=p.union_guard();let mut depth=0;
        while id!=0 {
            depth+=1;if depth>self.structure_limits.nesting{return Err(());}
            let v=self.union_views.iter().find(|v|v.id==id).ok_or(())?;
            let s=self.union_states.iter().find(|s|s.id==v.state).ok_or(())?;
            let offset=p.words()[1].checked_sub(v.start).ok_or(())?;
            if offset.checked_add(length).is_none_or(|n|n>v.length){return Err(());}
            if !write && length!=0 {
                let active=s.active.ok_or(())?;
                if active!=v.member {
                    let prefix=s.schema.prefix(s.row,active,v.member);
                    if pointer {if offset+length>prefix as u64{return Err(());}}
                    else if offset+length>prefix as u64 {
                        let m=s.schema.member(s.row,active)?;
                        let start=s.schema.rows[s.row][0]+offset as usize;let end=start+length as usize;
                        if !s.schema.plain_range(m+1,s.schema.ends[m]-1,start,end,s.region.base-s.schema.rows[s.row][0],&self.union_states)? {return Err(());}
                    }
                }
                if !pointer {
                    let m=s.schema.member(s.row,active)?;let start=s.schema.rows[s.row][0]+offset as usize;
                    if !s.schema.plain_range(m+1,s.schema.ends[m]-1,start,start+length as usize,s.region.base-s.schema.rows[s.row][0],&self.union_states)? {return Err(());}
                }
                if pointer && (length!=16 || offset%16!=0 || s.typed.get(offset as usize/16)!=Some(&1)){return Err(());}
            }
            id=v.parent;
        }
        Ok(())
    }
    pub(super) fn invalidate_union_pointer_cells(&mut self,base:usize,length:usize) {
        for s in &mut self.union_states {for (i,valid) in s.typed.iter_mut().enumerate(){let cell=s.region.base+i*16;if base<cell+16 && cell<base+length{*valid=0;}}}
    }
    /// Called only after a successful ordinary write. All required records were
    /// admitted during view derivation; this commit is nonallocating.
    pub(crate) fn commit_union_write(&mut self,p:ScopedPointer,length:u64,pointer:bool) {
        let mut id=p.union_guard();
        while id!=0 {
            let v=*self.union_views.iter().find(|v|v.id==id).expect("preflight union view");
            let index=self.union_states.iter().position(|s|s.id==v.state).expect("preflight union state");
            let region=self.union_states[index].region;let offset=(p.words()[1]-v.start) as usize;
            if self.union_states[index].active!=Some(v.member) {
                // Clear obsolete tail tags too, while retaining the just-written cell.
                let placement=&self.placement;let written=region.base+offset;
                self.pointer_cells.retain(|(obj,_,at),_|placement.get(obj).and_then(|base|base.checked_add(*at)).is_some_and(|at|{
                    let at=at as usize;at+16<=region.base || region.base+region.length<=at || (written<=at && at+16<=written+length as usize)}));
                if let AggregateStorage::Heap{first,alignment}=region.storage {for i in 0..(alignment+region.length+15)/16 {
                    if i * 16 < alignment + offset
                        || alignment + offset + (length as usize) < i * 16 + 16 {
                        self.aggregate_heap_set(first+i,None);
                    }
                }}
                // Switching an enclosing alternative ends nested member lifetimes.
                // Preserve only the states selected by this very write's guard chain.
                for other in 0..self.union_states.len() {
                    let state=&self.union_states[other];
                    if other==index || state.root.words()[0]!=p.words()[0] || state.region.base<region.base
                        || state.region.base+state.region.length>region.base+region.length {continue;}
                    let mut guard=p.union_guard();let mut selected=false;
                    while guard!=0 {let g=self.union_views.iter().find(|g|g.id==guard).expect("checked guard chain");if g.state==state.id{selected=true;break;}guard=g.parent;}
                    if !selected {self.union_states[other].active=None;self.union_states[other].typed.fill(0);}
                }
                self.union_states[index].typed.fill(0);self.union_states[index].active=Some(v.member);
            }
            if pointer && length==16 {self.union_states[index].typed[offset/16]=1;}
            id=v.parent;
        }
    }
}
impl Fabric {
    pub(crate) fn union_aggregate_copy(&mut self,root:ScopedPointer,domain:DomainId,context:u64,dst:AggregateRegion,
        src:Option<AggregateRegion>,bytes:&[u8])->Result<(),()> {
        let schema=Arc::new(UnionSchema::decode(bytes,self.structure_limits)?);
        if dst.length!=schema.size || src.is_some_and(|s|s.length!=schema.size){return Err(());}
        let mut leaves=Vec::new();leaves.try_reserve_exact(schema.rows.len()).map_err(|_|())?;
        schema.leaves(0,schema.rows.len(),src.map_or(dst.base,|s|s.base),&self.union_states,src.is_none(),&mut leaves)?;
        let mut selected=Vec::new();selected.try_reserve_exact(schema.rows.len()).map_err(|_|())?;
        fn collect(schema:&UnionSchema,start:usize,end:usize,base:usize,states:&[UnionState],zero:bool,out:&mut Vec<(usize,usize)>)->Result<(),()> {
            let mut i=start;while i<end {if schema.rows[i][2]==2 {
                let active=if zero{schema.initial[i]}else{states.iter().find(|s|s.region.base==base+schema.rows[i][0] && s.schema.same_union(s.row,schema,i)).and_then(|s|s.active).ok_or(())?};
                out.push((i,active));let m=schema.member(i,active)?;collect(schema,m+1,schema.ends[m]-1,base,states,zero,out)?;
            }i=schema.ends[i];}Ok(())
        }
        collect(&schema,0,schema.rows.len(),src.map_or(dst.base,|s|s.base),&self.union_states,src.is_none(),&mut selected)?;
        // Reserve the complete dynamic shape before the byte/tag commit.
        let scratch=self.aggregate_scratch_bytes(schema.size,schema.rows.len())?.checked_add(bytes.len()).and_then(|n|n.checked_add(schema.rows.len().checked_mul(128)?)).ok_or(())?;
        self.check_aggregate_scratch(scratch)?;
        let mut ids=Vec::new();ids.try_reserve_exact(selected.len()).map_err(|_|())?;
        if let Some(source)=src {for &(row,_) in &selected {
            let state=self.union_states.iter().find(|s|s.region.base==source.base+schema.rows[row][0] && s.schema.same_union(s.row,&schema,row)).ok_or(())?;
            for &(offset,_,pointer) in &leaves {let at=source.base+offset;
                if pointer==1 && state.region.base<=at && at+16<=state.region.base+state.region.length
                    && state.typed.get((at-state.region.base)/16)!=Some(&1){return Err(());}
            }
        }}
        // Roll back newly admitted shadow identities on every precommit denial.
        let before=self.union_states.len();let identity=self.next_union_identity;
        let shape=AggregateShape::union_selection(schema.size,leaves);
        let result=(||->Result<(),()>{
            for &(row,active) in &selected {let id=self.union_state(root,domain,context,dst,Arc::clone(&schema),row)?;ids.push((id,active));}
            self.aggregate_copy(dst,src,&shape)
        })();
        if result.is_err(){self.union_states.truncate(before);self.next_union_identity=identity;return Err(());}
        self.commit_union_copy(root,schema.size,shape.leaves());
        for (id,active) in ids {
            let state=self.union_states.iter_mut().find(|s|s.id==id).unwrap();
            state.active=Some(active);state.typed.fill(0);
            for &(offset,_,pointer) in shape.leaves() {let at=dst.base+offset;if pointer==1 && at>=state.region.base && at+16<=state.region.base+state.region.length {state.typed[(at-state.region.base)/16]=1;}}
        }
        Ok(())
    }
}
impl UnionSchema {
    fn initial_rows(&self)->Result<Vec<(usize,usize)>,()> {
        fn walk(s:&UnionSchema,start:usize,end:usize,out:&mut Vec<(usize,usize)>)->Result<(),()> {
            let mut i=start;while i<end {if s.rows[i][2]==2 {let active=s.initial[i];out.push((i,active));let m=s.member(i,active)?;walk(s,m+1,s.ends[m]-1,out)?;}i=s.ends[i];}Ok(())
        }
        let mut out=Vec::new();out.try_reserve_exact(self.rows.len()).map_err(|_|())?;walk(self,0,self.rows.len(),&mut out)?;Ok(out)
    }
}
impl Fabric {
    pub(crate) fn install_union_recipe(&mut self,root:ScopedPointer,domain:DomainId,context:u64,region:AggregateRegion,bytes:&[u8])->Result<(),()> {
        if bytes.is_empty(){return Ok(());}
        let schema=Arc::new(UnionSchema::decode(bytes,self.structure_limits)?);
        if schema.size!=region.length{return Err(());}
        let rows=schema.initial_rows()?;let cells=schema.initial_pointer_cells()?;
        for (row,active) in rows {
            let id=self.union_state(root,domain,context,region,Arc::clone(&schema),row)?;
            let s=self.union_states.iter_mut().find(|s|s.id==id).unwrap();s.active=Some(active);
            for &offset in &cells {let at=region.base+offset as usize;if at>=s.region.base && at+16<=s.region.base+s.region.length{s.typed[(at-s.region.base)/16]=1;}}
        }
        Ok(())
    }
    pub(crate) fn check_bit_field_union(&self,p:ScopedPointer,length:u64,write:bool)->Result<(),()> {
        let mut id=p.union_guard();let mut depth=0;
        while id!=0 {
            depth+=1;if depth>self.structure_limits.nesting{return Err(());}
            let v=self.union_views.iter().find(|v|v.id==id).ok_or(())?;
            let s=self.union_states.iter().find(|s|s.id==v.state).ok_or(())?;
            let offset=p.words()[1].checked_sub(v.start).ok_or(())?;
            let end=offset.checked_add(length).ok_or(())?;
            let active=s.active.ok_or(())?;
            if end>v.length || (active!=v.member &&
                (write || end>s.schema.prefix(s.row,active,v.member) as u64)){return Err(());}
            id=v.parent;
        }Ok(())
    }
    pub(crate) fn check_union_active(&self,p:ScopedPointer)->Result<(),()> {
        let mut id=p.union_guard();let mut depth=0;
        while id!=0 {depth+=1;if depth>self.structure_limits.nesting{return Err(());}
            let v=self.union_views.iter().find(|v|v.id==id).ok_or(())?;
            let s=self.union_states.iter().find(|s|s.id==v.state).ok_or(())?;
            if s.active!=Some(v.member){return Err(());}id=v.parent;
        }Ok(())
    }
    pub(crate) fn commit_union_copy(&mut self,p:ScopedPointer,size:usize,leaves:&[(usize,usize,usize)]) {
        self.commit_union_write(p,size as u64,false);
        let mut id=p.union_guard();
        while id!=0 {
            let v=*self.union_views.iter().find(|v|v.id==id).unwrap();
            let s=self.union_states.iter_mut().find(|s|s.id==v.state).unwrap();
            let base=(p.words()[1]-v.start) as usize;
            for &(offset,_,pointer) in leaves {if pointer==1{s.typed[(base+offset)/16]=1;}}
            id=v.parent;
        }
    }
}

impl UnionSchema {
    pub(crate) fn validate_static_alias(&self,path:&[crate::anka64::static_storage::StaticUnionGuard],base:u64,length:u64,limits:crate::anka64::structures::StructureLimits)->Result<(),()> {
        let mut start=0;let mut end=self.rows.len();let mut lo=0;let mut hi=self.size;
        for step in path {
            let offset=usize::try_from(step.offset).map_err(|_|())?;
            let supplied=Self::decode(&step.descriptor,limits)?;
            let mut i=start;let mut found=None;
            while i<end {if self.rows[i][2]==2 && self.rows[i][0]==offset && self.same_union(i,&supplied,0){found=Some(i);break;}i=self.ends[i];}
            let row=found.ok_or(())?;let member=self.member(row,step.member)?;
            lo=self.rows[member][0];hi=lo+self.rows[member][1];start=member+1;end=self.ends[member]-1;
        }
        let base=usize::try_from(base).map_err(|_|())?;let length=usize::try_from(length).map_err(|_|())?;
        if base<lo || base.checked_add(length).is_none_or(|n|n>hi){return Err(());}Ok(())
    }
}

impl Fabric {
    // Active member and typed subobject histories cannot be inferred from
    // bytes. Refuse replacement until those histories have a migration rule.
    pub(super) fn heap_has_union_history(&self, root: ScopedPointer) -> bool {
        self.union_states.iter().any(|s| s.root.words()[0] == root.words()[0])
    }
}
