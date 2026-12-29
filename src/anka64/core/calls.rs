//! TC144 call transport. Immutable snapshots never turn payload words into authority.
use super::*;
use crate::anka64::calls::{Value,Invocation,Contract,Callable,Cursor,ArgumentLayout,Location,TypeRef,pointer_type,aggregate_argument};
use crate::anka64::compiler_adapter::interfaces::TypeWork;
use crate::anka64::pointer_frames::FrameError;
use crate::anka64::scoped_pointers::ScopedPointer;

// Compare allocation generations as well as exact roots. An alias in
// another lane could be narrowed or positioned inside the scratch object.
fn isolated_carrier(p: ScopedPointer, locals: &[ScopedPointer], packet: Option<ScopedPointer>,
                    args: &[Value], index: usize) -> bool {
    let same = |q: ScopedPointer| p.words()[0] == q.words()[0];
    p.is_root_view() && p.words()[1] == 0 && locals.contains(&p)
        && !packet.is_some_and(same)
        && !args.iter().enumerate().any(|(i, v)| {
            i != index && matches!(v, Value::Pointer(Some(other)) if same(*other))
        })
}

#[test]
fn tc170_carrier_must_be_an_isolated_whole_local() {
    let mut table = crate::anka64::scoped_pointers::ScopedPointers::new(2);
    let scope = table.enter_scope().unwrap();
    let p = table.register(scope, 1, 0, 16, true).unwrap();
    let q = table.register(scope, 1, 32, 16, true).unwrap();
    let member = p.narrow(0, 8).unwrap();
    let arg = Value::Pointer(Some(p));
    assert!(isolated_carrier(p, &[p], Some(q), &[arg], 0));
    assert!(!isolated_carrier(p, &[q], None, &[arg], 0));
    assert!(!isolated_carrier(p, &[p], Some(p), &[arg], 0));
    assert!(!isolated_carrier(member, &[p], None, &[Value::Pointer(Some(member))], 0));
    assert!(!isolated_carrier(p, &[p], None, &[arg, Value::Pointer(Some(member))], 0));
    assert!(!isolated_carrier(p, &[p], None, &[arg, arg], 1));
}

fn control()->PointerMachineError{PointerMachineError::Frame(FrameError::Control)}
fn capacity()->PointerMachineError{PointerMachineError::Frame(FrameError::Capacity)}
// TC158. Both spellings use the TC137 scalar kind. Validate the whole
// transport word before admitting the snapshot, including spilled arguments.
fn canonical_bool_argument(ty: &TypeRef, value: Value) -> bool {
    if pointer_type(ty) || ty[..8] != 5u64.to_le_bytes() {
        return true;
    }
    matches!(value, Value::Scalar(0 | 1))
}

#[test]
fn tc158_boolean_argument_words() {
    let mut ty: TypeRef = [0; crate::anka64::compiler_adapter::interfaces::REF_BYTES];
    ty[..8].copy_from_slice(&5u64.to_le_bytes());
    for bits in [0, 1, 2, 255, 256, 1 << 63, u64::MAX] {
        assert_eq!(canonical_bool_argument(&ty, Value::Scalar(bits)), bits < 2);
    }
    assert!(!canonical_bool_argument(&ty, Value::Pointer(None)));
    ty[8..16].copy_from_slice(&1u64.to_le_bytes());
    assert!(canonical_bool_argument(&ty, Value::Pointer(None)));
    ty[8..16].fill(0);
    ty[..8].copy_from_slice(&1u64.to_le_bytes());
    assert!(canonical_bool_argument(&ty, Value::Scalar(256)));
}

impl Anka64Core {
    /// The kernel has already selected and sealed this exact exit launcher.
    /// Startup receives no user-selected packet and accepts only a zero-argument,
    /// nonvariadic C entry. The ordinary CALL still mints return authority.
    pub(crate) fn select_pointer_process_launcher(&mut self,fabric:&Fabric,pc:u64,target:u64)->Result<(),PointerMachineError>{
        let state=self.frame_current(fabric)?;
        if self.halted||!self.event_frames.is_empty()||!self.return_stack.is_empty()
            ||self.pc!=state.code_base||state.pending_entry!=Some(state.code_base)
            ||!state.active.is_empty()||state.startup_call.is_some(){return Err(control());}
        let offset=target.checked_sub(state.code_base).ok_or_else(control)?;
        if !state.program.frames.iter().any(|f|f.entry==offset){return Err(control());}
        if !state.program.calls.modules.is_empty(){
            let (m,i)=state.program.calls.entry(offset).ok_or_else(control)?;
            let mut work=TypeWork::new(state.calls.policy.call_validation_steps as u64);
            let types=state.program.calls.modules[m].evidence(&mut work).map_err(PointerMachineError::Frame)?;
            let (signature,variadic)=types.function_signature(i,&mut work).map_err(|_|control())?;
            if signature.len()!=1||variadic{return Err(control());}
        }
        let (object,at)=self.checked_pointer_mapping(pc,16)?;
        let obj=fabric.objects.get(&object).filter(|o|o.state==ObjectState::Sealed).ok_or_else(control)?;
        let generation=obj.generation;
        let request=self.make_request(object,at,Width::Word,AccessKind::Fetch);
        if !matches!(fabric.authorize(&request),crate::anka64::fabric::AuthResult::Authorized(_)){return Err(control());}
        self.pointer_frames.as_mut().unwrap().startup_call=Some((pc,target,object,generation));self.pc=pc;Ok(())
    }
    fn checked_launcher_call(&self,fabric:&Fabric,target:u64)->Result<bool,PointerMachineError>{
        let Some(state)=&self.pointer_frames else{return Ok(false);};
        let Some((pc,entry,object,generation))=state.startup_call else{return Ok(false);};
        if self.pc!=pc{return Ok(false);}
        if target!=entry||self.privilege!=Privilege::User||state.context!=self.context_id||state.domain!=self.domain
            ||!self.return_stack.is_empty()||!state.active.is_empty()
            ||!fabric.objects.get(&object).is_some_and(|o|o.state==ObjectState::Sealed&&o.generation==generation)
            ||!fabric.objects.get(&state.code_object).is_some_and(|o|o.state==ObjectState::Sealed&&o.generation==state.code_generation){return Err(control());}
        let (mapped,at)=self.checked_pointer_mapping(pc,4)?;
        if mapped!=object{return Err(control());}
        let offset=target.checked_sub(state.code_base).ok_or_else(control)?;
        let (code,code_at)=self.checked_pointer_mapping(target,4)?;
        if code!=state.code_object||Some(code_at)!=state.code_offset.checked_add(offset){return Err(control());}
        for (object,at) in [(object,at),(code,code_at)]{
            let request=self.make_request(object,at,Width::Word,AccessKind::Fetch);
            if !matches!(fabric.authorize(&request),crate::anka64::fabric::AuthResult::Authorized(_)){return Err(control());}
        }
        Ok(true)
    }

    fn call_target(&self,fabric:&Fabric,target:u64)->Result<(),PointerMachineError>{
        let state=self.frame_current(fabric)?;
        let offset=target.checked_sub(state.code_base).ok_or_else(control)?;
        if state.program.calls.entry(offset).is_none(){return Err(control());}
        let (object,at)=self.checked_pointer_mapping(target,4)?;
        if object!=state.code_object||Some(at)!=state.code_offset.checked_add(offset){return Err(control());}
        let request=self.make_request(object,at,Width::Word,AccessKind::Fetch);
        if !matches!(fabric.authorize(&request),crate::anka64::fabric::AuthResult::Authorized(_)){return Err(control());}Ok(())
    }
    pub(super) fn pointer_function(&mut self,fabric:&mut Fabric,target:u64)->Result<(),PointerMachineError>{
        self.call_target(fabric,target)?;
        let state=self.pointer_frames.as_mut().unwrap();
        if let Some(f)=state.calls.functions.iter().find(|f|f.entry==target){let p=f.token;return self.install_pointer(4,Some(p));}
        if !state.calls.can_retain(1,std::mem::size_of::<Callable>(),fabric.structure_limits.tracked_objects,fabric.structure_limits.tracked_bytes){return Err(capacity());}
        state.calls.functions.try_reserve(1).map_err(|_|capacity())?;
        let owner=self.heap_owner().map_err(PointerMachineError::Heap)?;
        let token=fabric.scoped_pointers.issue_opaque(owner).map_err(PointerMachineError::Pointer)?;
        self.pointer_frames.as_mut().unwrap().calls.functions.push(Callable{token,entry:target});
        self.pointer_frames.as_mut().unwrap().calls.live_bytes+=std::mem::size_of::<Callable>();
        self.install_pointer(4,Some(token))
    }
    pub(super) fn pointer_call_target(&self,fabric:&Fabric)->Result<u64,PointerMachineError>{
        let pointer=self.authenticated_pointer(fabric,8)?.ok_or_else(control)?;
        let state=self.frame_current(fabric)?;
        let target=state.calls.functions.iter().find(|f|f.token==pointer).ok_or_else(control)?.entry;
        self.call_target(fabric,target)?;Ok(target)
    }
    fn call_contract(&mut self,fabric:&Fabric,target:u64)->Result<Contract,PointerMachineError>{
        self.call_target(fabric,target)?;
        let state=self.frame_current(fabric)?;let pc=self.pc-state.code_base;let local_target=target-state.code_base;
        if let Some(c)=state.calls.contracts.iter().find(|c|c.pc==pc&&c.target==local_target){return Ok(c.clone());}
        let meta=&state.program.calls;let (m,site)=meta.site(pc).ok_or_else(control)?;
        if site.kind!=0{return Err(control());}
        let (tm,ti)=meta.entry(local_target).ok_or_else(control)?;
        let mut work=TypeWork::new(state.calls.policy.call_validation_steps as u64);
        let source=meta.modules[m].evidence(&mut work).map_err(PointerMachineError::Frame)?;
        let dest=meta.modules[tm].evidence(&mut work).map_err(PointerMachineError::Frame)?;
        let (expected,var)=source.callable_signature(&site.expected,&mut work).map_err(|_|control())?;
        let (actual,tvar)=dest.function_signature(ti,&mut work).map_err(|_|control())?;
        if var!=tvar||expected.len()!=actual.len(){return Err(control());}
        for (a,b) in expected.iter().zip(&actual){if !source.same_reference(a,&dest,b,&mut work).map_err(|_|control())?{return Err(control());}}
        let fixed=actual.len()-1;
        let layout=ArgumentLayout::new(&site.arguments,fixed,state.calls.policy).map_err(PointerMachineError::Frame)?;
        let contract=Contract{pc,target:local_target,module:m,fixed,variadic:var,layout};
        let calls=&mut self.pointer_frames.as_mut().unwrap().calls;
        let charge=contract.layout.locations.len().checked_mul(std::mem::size_of::<Location>())
            .and_then(|n|n.checked_add(std::mem::size_of::<Contract>())).ok_or_else(capacity)?;
        if !calls.can_retain(1,charge,fabric.structure_limits.tracked_objects,fabric.structure_limits.tracked_bytes){return Err(capacity());}
        calls.contracts.try_reserve(1).map_err(|_|capacity())?;calls.contracts.push(contract.clone());calls.live_bytes+=charge;Ok(contract)
    }
    fn call_values(&self,fabric:&mut Fabric,types:&[TypeRef],layout:&ArgumentLayout,packet:Option<crate::anka64::scoped_pointers::ScopedPointer>)->Result<Vec<Value>,PointerMachineError>{
        let mut values=Vec::new();values.try_reserve_exact(types.len()).map_err(|_|capacity())?;
        for (r,location) in types.iter().zip(&layout.locations){
            let aggregate=aggregate_argument(r);
            let pointer=pointer_type(r) || aggregate;
            let value=match *location {
                Location::Register(lane)=>if pointer{Value::Pointer(self.authenticated_pointer(fabric,lane)?)}else{
                    let i=lane as usize;
                    if self.pointer_pairs[i/2].is_some(){return Err(control());}
                    let kind=u64::from_le_bytes(r[..8].try_into().unwrap());
                    if kind==19 {
                        if i>=7 || self.pointer_pairs[(i+1)/2].is_some(){return Err(control());}
                        Value::Wide(self.r[i],self.r[i+1])
                    }else{
                        if (kind==16 && self.r[i]>u16::MAX as u64) || (kind==17 && self.r[i]>u32::MAX as u64){return Err(control());}
                        Value::Scalar(self.r[i])
                    }
                },
                Location::Packet(offset)=>{
                    let base=packet.ok_or_else(control)?;
                    let p=fabric.scoped_pointers.add(base,self.domain.0,offset as i64).map_err(PointerMachineError::Pointer)?;
                    let width=if pointer{16}else{8};
                    let address=fabric.scoped_pointers.resolve(p,self.domain.0,width,false).map_err(PointerMachineError::Pointer)?;
                    let (object,at)=self.checked_pointer_mapping(address,width)?;
                    if fabric.scoped_pointer_backing(p,self.domain)?!=(object,at){return Err(control());}
                    if pointer{
                        let request=self.pointer_cell_request(address,AccessKind::Read)?;
                        let p=fabric.load_pointer_cell(request).map_err(PointerMachineError::Fabric)?;
                        if let Some(p)=p{self.check_application_pointer(fabric,p)?;}Value::Pointer(p)
                    }else{
                        if !fabric.file_buffer_has_no_pointer_cells(object,at,8){return Err(control());}
                        let request=self.make_request(object,at,Width::Double,AccessKind::Read);
                        let bytes=fabric.execute_cpu_read(request).map_err(PointerMachineError::Fabric)?;
                        Value::Scalar(u64::from_le_bytes(bytes[..].try_into().unwrap()))
                    }
                },
            };
            if !canonical_bool_argument(r, value) { return Err(control()); }
            values.push(value);
        }Ok(values)
    }
    fn validate_callable_values(&self,fabric:&Fabric,module:usize,types:&[TypeRef],values:&[Value],packet:Option<ScopedPointer>)->Result<(),PointerMachineError>{
        let state=self.frame_current(fabric)?;
        // Ordinary scalar/data-pointer calls (including the producer's int **cx)
        // do not need a fresh parse of every function/type in the module. Still
        // reject a callable token in an ordinary data-pointer position.
        let mut needs_types=false;
        for (ty,value) in types.iter().zip(values){
            if aggregate_argument(ty) {
                if !matches!(value, Value::Pointer(Some(_))) { return Err(control()); }
                needs_types = true;
                continue;
            }
            let Value::Pointer(Some(token))=value else{continue;};
            let descriptor_pointer=u64::from_le_bytes(ty[..8].try_into().unwrap())==4
                &&u64::from_le_bytes(ty[8..16].try_into().unwrap())==1;
            if descriptor_pointer{needs_types=true;}
            else if state.calls.functions.iter().any(|f|f.token==*token){return Err(control());}
        }
        if !needs_types{return Ok(());}
        let mut work=TypeWork::new(state.calls.policy.call_validation_steps as u64);
        let source=state.program.calls.modules[module].evidence(&mut work).map_err(PointerMachineError::Frame)?;
        for (i, (ty, value)) in types.iter().zip(values).enumerate() {
            let Value::Pointer(Some(token))=value else{continue;};
            if aggregate_argument(ty) {
                // TC170. Require a whole local of the calling frame. A heap
                // pointer, subview, packet fragment or borrowed ancestor fails.
                let frame = state.active.last()
                    .filter(|f| f.call_depth == self.return_stack.len()).ok_or_else(control)?;
                let size = source.record_parameter_size(ty, &mut work).map_err(|_| control())?;
                work.take(frame.locals.len() as u64).map_err(|_| capacity())?;
                work.take(values.len() as u64).map_err(|_| capacity())?;
                if !isolated_carrier(*token, &frame.locals, packet, values, i)
                    || fabric.scoped_pointers.storage_span(*token).map(|(_, n)| n) != Some(size)
                {
                    return Err(control());
                }
                fabric.scoped_pointers.read_span(*token, self.domain.0, self.context_id, size)
                    .map_err(|_| control())?;
                continue;
            }
            let expected_callable=source.callable_reference(ty,&mut work).map_err(|_|control())?;
            let target=state.calls.functions.iter().find(|f|f.token==*token);
            if expected_callable!=target.is_some(){return Err(control());}
            if let Some(target)=target{
                self.call_target(fabric,target.entry)?;
                let (m,i)=state.program.calls.entry(target.entry-state.code_base).ok_or_else(control)?;
                let dest=state.program.calls.modules[m].evidence(&mut work).map_err(PointerMachineError::Frame)?;
                let (a,av)=source.callable_signature(ty,&mut work).map_err(|_|control())?;
                let (b,bv)=dest.function_signature(i,&mut work).map_err(|_|control())?;
                if av!=bv||a.len()!=b.len(){return Err(control());}
                for (a,b) in a.iter().zip(&b){if !source.same_reference(a,&dest,b,&mut work).map_err(|_|control())?{return Err(control());}}
            }
        }Ok(())
    }
    pub(super) fn prepare_call_snapshot(&mut self,fabric:&mut Fabric,target:u64)->Result<Option<Invocation>,PointerMachineError>{
        let Some(state)=&self.pointer_frames else{return Ok(None);};
        if self.checked_launcher_call(fabric,target)?{return Ok(None);}
        if state.program.calls.modules.is_empty(){return Ok(None);}
        let c=self.call_contract(fabric,target)?;
        let state=self.frame_current(fabric)?;let (_,site)=state.program.calls.site(c.pc).ok_or_else(control)?;
        let packet=if let Some(i)=site.packet_local{
            let frame=state.active.last().filter(|f|f.call_depth==self.return_stack.len()).ok_or_else(control)?;
            let p=*frame.locals.get(i).ok_or_else(control)?;
            if self.authenticated_pointer(fabric,10)?!=Some(p){return Err(control());}Some(p)
        }else{if self.authenticated_pointer(fabric,10)?.is_some(){return Err(control());}None};
        let charge=site.arguments.len().checked_mul(std::mem::size_of::<Value>()).and_then(|n|n.checked_add(std::mem::size_of::<Invocation>())).ok_or_else(capacity)?;
        if state.calls.invocations.len()>=fabric.structure_limits.call_depth
            || !state.calls.can_retain(1,charge,fabric.structure_limits.tracked_objects,fabric.structure_limits.tracked_bytes)
            || state.calls.next_lease==u64::MAX {return Err(capacity());}
        let values=self.call_values(fabric,&site.arguments,&c.layout,packet)?;
        self.validate_callable_values(fabric,c.module,&site.arguments,&values,packet)?;
        let call=Invocation{depth:self.return_stack.len()+1,lease:state.calls.next_lease,module:c.module,site:Some(c.pc),fixed:c.fixed,variadic:c.variadic,values,charge};
        self.pointer_frames.as_mut().unwrap().calls.invocations.try_reserve(1).map_err(|_|capacity())?;Ok(Some(call))
    }
    pub(super) fn commit_call_snapshot(&mut self,call:Option<Invocation>){
        if let Some(state)=self.pointer_frames.as_mut(){
            if state.startup_call.is_some_and(|(pc,_,_,_)|pc==self.pc){state.startup_call=None;}
        }
        if let Some(call)=call{let state=&mut self.pointer_frames.as_mut().unwrap().calls;
            state.next_lease+=1;state.live_bytes+=call.charge;state.invocations.push(call);
            // The private snapshot is the callee's only packet authority.
            self.write_register(10,0);self.write_register(11,0);
        }
    }
    pub(super) fn prepare_root_arguments(&mut self,fabric:&mut Fabric)->Result<Option<Invocation>,PointerMachineError>{
        let state=self.frame_current(fabric)?;
        if !self.return_stack.is_empty()||state.program.calls.modules.is_empty(){return Ok(None);}
        if state.calls.invocations.iter().any(|c|c.depth==0){return Err(control());}
        let (m,i)=state.program.calls.entry(self.pc-state.code_base).ok_or_else(control)?;
        let mut work=TypeWork::new(state.calls.policy.call_validation_steps as u64);
        let types=state.program.calls.modules[m].evidence(&mut work).map_err(PointerMachineError::Frame)?;
        let (signature,var)=types.function_signature(i,&mut work).map_err(|_|control())?;
        if var{return Err(control());}
        let layout=ArgumentLayout::new(&signature[1..],signature.len()-1,state.calls.policy).map_err(PointerMachineError::Frame)?;
        if layout.packet_bytes!=0{return Err(control());}
        let charge=signature.len().checked_mul(std::mem::size_of::<Value>()).and_then(|n|n.checked_add(std::mem::size_of::<Invocation>())).ok_or_else(capacity)?;
        if !state.calls.can_retain(1,charge,fabric.structure_limits.tracked_objects,fabric.structure_limits.tracked_bytes)||state.calls.next_lease==u64::MAX{return Err(capacity());}
        let values=self.call_values(fabric,&signature[1..],&layout,None)?;
        self.validate_callable_values(fabric,m,&signature[1..],&values,None)?;
        let call=Invocation{depth:0,lease:state.calls.next_lease,module:m,site:None,fixed:signature.len()-1,variadic:false,values,charge};
        self.pointer_frames.as_mut().unwrap().calls.invocations.try_reserve(1).map_err(|_|capacity())?;Ok(Some(call))
    }
    pub(super) fn pointer_argument(&mut self,fabric:&Fabric,rd:u8,index:usize)->Result<(),PointerMachineError>{
        let state=self.frame_current(fabric)?;
        let c=state.calls.invocations.last().filter(|c|c.depth==self.return_stack.len()).ok_or_else(control)?;
        if index>=c.fixed{return Err(control());}let value=*c.values.get(index).ok_or_else(control)?;
        self.install_call_value(fabric,rd,value)
    }
    fn install_call_value(&mut self,fabric:&Fabric,rd:u8,value:Value)->Result<(),PointerMachineError>{
        match value {Value::Wide(lo,hi)=>{
            if rd>=12{return Err(control());}
            self.write_register(rd as usize,lo);
            self.write_register(rd as usize+1,hi);
            Ok(())
        },Value::Scalar(v)=>{self.write_register(rd as usize,v);Ok(())},Value::Pointer(p)=>{
            if let Some(p)=p{self.check_application_pointer(fabric,p)?;}self.install_pointer(rd,p)
        }}
    }
    pub(super) fn pointer_va(&mut self,fabric:&mut Fabric,rd:u8,rs:u8,mode:u32)->Result<(),PointerMachineError>{
        let owner=self.heap_owner().map_err(PointerMachineError::Heap)?;
        let state=self.frame_current(fabric)?;
        let source=if mode==0{None}else{Some(self.authenticated_pointer(fabric,rs)?.ok_or_else(control)?)};
        let (lease,index)=if let Some(p)=source{
            let cursor=state.calls.cursors.iter().find(|c|c.token==p).ok_or_else(control)?;
            (cursor.lease,cursor.index)
        }else{
            let call=state.calls.invocations.last().filter(|c|c.depth==self.return_stack.len()&&c.variadic).ok_or_else(control)?;
            (call.lease,call.fixed)
        };
        let call=state.calls.invocations.iter().find(|c|c.lease==lease).ok_or_else(control)?;
        if mode==1{
            let value=*call.values.get(index).ok_or_else(control)?;
            let meta=&state.program.calls;let (m,site)=meta.site(self.pc-state.code_base).ok_or_else(control)?;
            if site.kind!=1{return Err(control());}
            let (_,origin)=meta.site(call.site.ok_or_else(control)?).ok_or_else(control)?;
            let actual=origin.arguments.get(index).ok_or_else(control)?;
            let mut work=TypeWork::new(state.calls.policy.call_validation_steps as u64);
            let a=meta.modules[m].evidence(&mut work).map_err(PointerMachineError::Frame)?;
            let b=meta.modules[call.module].evidence(&mut work).map_err(PointerMachineError::Frame)?;
            if !a.same_reference(&site.expected,&b,actual,&mut work).map_err(|_|control())?{return Err(control());}
            // Destination validation precedes cursor advance.
            self.install_call_value(fabric,rd,value)?;
            let c=self.pointer_frames.as_mut().unwrap().calls.cursors.iter_mut().find(|c|Some(c.token)==source).unwrap();c.index+=1;return Ok(());
        }
        if mode==3{
            let token=source.ok_or_else(control)?;
            fabric.scoped_pointers.retire_opaque(token,owner).map_err(PointerMachineError::Pointer)?;
            self.pointer_frames.as_mut().unwrap().calls.cursors.retain(|c|c.token!=token);
            self.pointer_frames.as_mut().unwrap().calls.live_bytes-=std::mem::size_of::<Cursor>();return Ok(());
        }
        let calls=&mut self.pointer_frames.as_mut().unwrap().calls;
        if !calls.can_retain(1,std::mem::size_of::<Cursor>(),fabric.structure_limits.tracked_objects,fabric.structure_limits.tracked_bytes){return Err(capacity());}
        calls.cursors.try_reserve(1).map_err(|_|capacity())?;
        let token=fabric.scoped_pointers.issue_opaque(owner).map_err(PointerMachineError::Pointer)?;
        calls.cursors.push(Cursor{token,lease,index});calls.live_bytes+=std::mem::size_of::<Cursor>();self.install_pointer(rd,Some(token))
    }
}

#[test]
fn tc163_pcall_refuses_retired_and_unregistered_tokens_before_dispatch() {
    let mut fabric = Fabric::new(4096);
    let mut core = Anka64Core::new(AgentId(1), fabric.create_domain());
    core.bind_heap_process(ProcessKey { slot: 1, generation: 1 });
    let owner = core.heap_owner().unwrap();
    let issued = fabric.scoped_pointers.issue_opaque(owner).unwrap();
    core.install_pointer(8, Some(issued)).unwrap();
    assert_eq!(core.authenticated_pointer(&fabric, 8).unwrap(), Some(issued));
    // Valid opaque transport alone cannot establish a declared entry.
    assert!(core.pointer_call_target(&fabric).is_err());
    let before = (core.pc, core.r, core.pointer_pairs);
    fabric.scoped_pointers.retire_opaque(issued, owner).unwrap();
    let fresh = fabric.scoped_pointers.issue_opaque(owner).unwrap();
    assert_ne!(issued, fresh);
    assert!(core.authenticated_pointer(&fabric, 8).is_err());
    assert!(core.pointer_call_target(&fabric).is_err());
    assert_eq!((core.pc, core.r, core.pointer_pairs), before);
    core.install_pointer(8, Some(fresh)).unwrap();
    assert_eq!(core.authenticated_pointer(&fabric, 8).unwrap(), Some(fresh));
    fabric.scoped_pointers.retire_opaque(fresh, owner).unwrap();
}
