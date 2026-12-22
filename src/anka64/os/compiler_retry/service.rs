//! Ordinary trusted rebuild coordinator. No test helpers or fabricated replies.
pub(crate) mod frame_port;
use super::*;
use super::jobs::{CompilerJobHandle,CompilerJobProgress};
use super::inputs::{CompilerInputHandle,CompilerInputRole};
use super::publication::{PublicationInputs,publication_profile};
use crate::anka64::{ankald,cc2_fixed_point,compiler_adapter,dev_runner,source_bundle};
use crate::anka64::compiler_adapter::resources::{CompilerResourceBindings,CompilerReplyContext,OutputGrowthSupport,OutputRetryPolicy};
use crate::anka64::compiler_adapter::resources::growth::workspace::WorkspaceDirectory;
use crate::anka64::scoped_pointers::heap::{HeapPlacementLimits,HostStorageReservation};
#[cfg(test)]
use crate::anka64::scoped_pointers::heap::RegistryLimits;
use crate::anka64::placement::{PhysicalExtent,VirtualExtent};
use crate::anka64::fabric::{HeapWorkLimits,CompilerTraceConfig};
use crate::anka64::dev_runner::DeveloperExecutionAuthority;
use crate::anka64::compiler_adapter::RebuildPublicationAuthority;
use crate::anka64::ankald::LinkedArtifactKey;
fn error(e:impl std::fmt::Debug)->String {format!("{e:?}")}
use super::registry_config::CompilerRegistryConfig;
use super::storage_profile::CompilerStorageProfile;
const POOL_START:u64=0x400000;
mod memory;
#[cfg(test)]
pub(crate) mod storage_checks;
fn provenance_end(k:&Kernel)->Result<u64,String> {
    k.fabric.scoped_pointers.heap_physical_pool().map(|p|p.base).ok_or("service heap placement is missing".into())
}
#[derive(Clone,Copy,Debug,PartialEq,Eq)]
pub(crate) struct ServiceJobHandle {realm:u64,slot:usize,serial:u64}
struct ActiveJob {
    serial:u64,handle:CompilerJobHandle,process:ProcessKey,polls:u64,retries:u32,
    #[cfg(test)] old:(AllocationOwner,AgentId,ScopedPointer),
}
/// Boot capacities remain charged until this entire owned realm is destroyed.
/// Completed source/tool/plan objects remain immutable for receipt validation.
pub(crate) struct RebuildService {
    pub(crate) kernel:Kernel,
    _storage:HostStorageReservation,
    _job_storage:HostStorageReservation,
    storage_profile:CompilerStorageProfile,
    identity:u64,cursor:u64,objects:u32,next_serial:u64,
    compiler:LinkedArtifactKey,preprocessor:LinkedArtifactKey,linker:LinkedArtifactKey,
    profile:LinkedArtifactKey,dependencies:[LinkedArtifactKey;2],
    pp:CompilerInputHandle,jobs:Vec<Option<ActiveJob>>,
    run_config:dev_runner::DevelopmentRunConfig,
}
impl RebuildService {
    /// Both cold construction and immutable producer reuse select the same
    /// pinned storage/registry policy before creating any realm or producer.
    pub(crate) fn selected_profiles()->Result<(CompilerRegistryConfig,CompilerTraceConfig,CompilerStorageProfile),String> {
        let storage=CompilerStorageProfile::from_environment()?;
        let registry=Self::registry_for_storage(storage)?;
        #[cfg(test)]
        let registry = registry.with_test_overrides("ANKA_SERVICE_REGISTRY")?;
        // An explicit registry override must agree, not silently replace the
        // selected global storage ceiling.
        storage.validate_registry(registry).map_err(|e|format!(
            "{e}; ANKA_SERVICE_REGISTRY_BYTES must agree with the selected storage profile global_bytes"))?;
        let trace=CompilerTraceConfig::default();
        #[cfg(test)]
        let trace=trace.with_test_override()?;
        Ok((registry,trace,storage))
    }
    fn registry_for_storage(storage:CompilerStorageProfile)->Result<CompilerRegistryConfig,String> {
        let base=CompilerRegistryConfig::service().limits();
        CompilerRegistryConfig::new(base.slots,base.scopes,storage.global_bytes())
    }
    pub(crate) fn new(lineage:&cc2_fixed_point::Cc2FixedPointWitness,
        authority:&DeveloperExecutionAuthority)->Result<Self,String> {
        let (registry,trace,storage)=Self::selected_profiles()?;
        Self::new_with_profiles(lineage,authority,registry,trace,storage,None)
    }
    /// Reuse only immutable producer bytes; all realm custody is freshly built.
    pub(crate) fn new_with_prepared_producer(lineage:&cc2_fixed_point::Cc2FixedPointWitness,
        authority:&DeveloperExecutionAuthority,producer:&compiler_adapter::producer::PreparedProducer<'_>)
        ->Result<Self,String> {
        let (registry,trace,storage)=Self::selected_profiles()?;
        Self::new_with_profiles(lineage,authority,registry,trace,storage,Some(producer))
    }
    pub(crate) fn new_with_registry(lineage: &cc2_fixed_point::Cc2FixedPointWitness,
        authority: &DeveloperExecutionAuthority, registry: CompilerRegistryConfig) -> Result<Self, String> {
        Self::new_with_resources(lineage,authority,registry,CompilerTraceConfig::default())
    }
    pub(crate) fn new_with_resources(lineage:&cc2_fixed_point::Cc2FixedPointWitness,
        authority:&DeveloperExecutionAuthority,registry:CompilerRegistryConfig,trace:CompilerTraceConfig)
        ->Result<Self,String> {
        let storage=CompilerStorageProfile::default().with_global(registry.limits().global_bytes)?;
        Self::new_with_profiles(lineage,authority,registry,trace,storage,None)
    }
    pub(crate) fn new_with_storage(lineage:&cc2_fixed_point::Cc2FixedPointWitness,
        authority:&DeveloperExecutionAuthority,storage:CompilerStorageProfile)->Result<Self,String> {
        let registry=Self::registry_for_storage(storage)?;
        Self::new_with_profiles(lineage,authority,registry,CompilerTraceConfig::default(),storage,None)
    }
    fn new_with_profiles(lineage:&cc2_fixed_point::Cc2FixedPointWitness,
        authority:&DeveloperExecutionAuthority,registry:CompilerRegistryConfig,trace:CompilerTraceConfig,
        storage:CompilerStorageProfile,prepared:Option<&compiler_adapter::producer::PreparedProducer<'_>>)
        ->Result<Self,String> {
        // Reject mismatched provenance/policy before reserving a new realm.
        if let Some(producer)=prepared { producer.image_for(lineage)?; }
        let run_config=dev_runner::DevelopmentRunConfig::from_environment()?;
        storage.validate_registry(registry)?;
        #[cfg(test)]
        eprintln!("compiler service storage profile: {storage:?}; trace records={} charge={:?}",trace.records(),trace.storage_charge());
        let (mut k,held,identity)=realm_with_storage(registry,storage)?;
        let job_count=k.fabric.compiler_run_config.service_jobs;
        let (jobs,job_storage)=reserve_job_slots(&mut k,job_count)?;
        let built;
        let image=if let Some(producer)=prepared {
            producer.check_realm_policy(k.fabric.compiler_run_config,k.fabric.structure_limits,k.fabric.stdio_limits)?;
            producer.image_for(lineage)?
        } else {
            built=compiler_adapter::producer::build(lineage,authority).map_err(error)?;
            &built
        };
        let (cc,pp,ld)=lineage.application_tools().map_err(error)?;
        let compiler=k.configure_compiler_admission_with_trace(image,0x10000,job_count,Some(authority),trace).map_err(error)?;
        let pp_handle=k.ingest_compiler_input(CompilerInputRole::Tool,&pp.bytes).map_err(error)?;
        let mut cursor=POOL_START.max(k.compiler_admission_end().map_err(error)?);let mut objects=0;
        if cursor>=provenance_end(&k)?{return Err("selected compiler backing leaves no service input arena".into());}
        let preprocessor=seal(&mut k,&mut cursor,&mut objects,&pp.bytes)?;
        let linker=seal(&mut k,&mut cursor,&mut objects,&ld.bytes)?;
        let profile_bytes=publication_profile(k.fabric.structure_limits,k.fabric.compiler_source_policy,k.fabric.compiler_run_config,k.fabric.locale_limits,k.fabric.stdio_limits);
        let profile=seal(&mut k,&mut cursor,&mut objects,&profile_bytes)?;
        let dependencies=[seal(&mut k,&mut cursor,&mut objects,&cc.bytes)?,
            seal(&mut k,&mut cursor,&mut objects,compiler_adapter::producer::SOURCE)?];
        Ok(Self {kernel:k,_storage:held,_job_storage:job_storage,storage_profile:storage,identity,cursor,objects,next_serial:1,
            compiler,preprocessor,linker,profile,dependencies,pp:pp_handle,jobs,run_config})
    }
    pub(crate) fn submit(&mut self,bundle:&source_bundle::SourceBundle,initial_output:u64,
        work:u64,execution:&DeveloperExecutionAuthority,publication:&RebuildPublicationAuthority)
        ->Result<ServiceJobHandle,String> {
        let slot=self.jobs.iter().position(Option::is_none).ok_or("selected service_jobs allowance is full")?;
        if work==0 || work>self.kernel.fabric.compiler_run_config.compile_dispatches as u64 {return Err("invalid finite work budget".into());}
        let serial=self.next_serial;self.next_serial=serial.checked_add(1).ok_or("service serial exhausted")?;
        let bundle_key=seal_bundle(&mut self.kernel,&mut self.cursor,&mut self.objects,bundle)?;
        // This consumer has the current compiler directory-source envelope;
        // standalone PP136 can use its larger independently selected ceiling.
        self.kernel.fabric.compiler_source_policy.validate_preprocessing(bundle.policy().output_bytes)?;
        let maximum=(self.kernel.fabric.compiler_source_policy.service - 8 + 4095)&!4095;
        if maximum>bundle.policy().output_bytes {return Err("preprocessing output policy cannot reserve compiler source pages".into());}
        let policy=source_bundle::PreprocessGrowthPolicy::new(65536.min(maximum),maximum,self.kernel.fabric.compiler_run_config.service_retries as u32,
            bundle.policy().dispatch_steps).map_err(error)?;
        let source=self.kernel.preprocess_compiler_source(&self.pp,bundle,policy,Some(execution)).map_err(error)?;
        let mut process=None;
        let result=(||->Result<ActiveJob,String> {
            let n=self.kernel.compiler_input(&source.input,CompilerInputRole::EffectiveSource).map_err(error)?.len();
            let source_key=seal_input(&mut self.kernel,&mut self.cursor,&mut self.objects,&source.input)?;
            let map_key=seal_source_map(&mut self.kernel,&mut self.cursor,&mut self.objects,&source.input)?;
            let mut budget=OutputRetryPolicy::new(self.kernel.fabric.compiler_run_config.application_output_bytes as u64,self.kernel.fabric.compiler_run_config.service_retries as u64,work).map_err(error)?.start(
                CompilerReplyContext::new(serial,1,CompilerResourceBindings{
                    source:binding_id(source_key.object)?,tools:binding_id(self.compiler.object)?,profile:binding_id(self.profile.object)?,
                    dependencies:binding_id(self.dependencies[0].object)?,plan:serial},n as u64,initial_output,
                    OutputGrowthSupport::CompilerOutput).map_err(error)?).map_err(error)?;
            let directory=WorkspaceDirectory::compiler_with_limit(self.kernel.fabric.compiler_run_config.workspace_bytes as u64).map_err(error)?;
            budget.bind_workspace(Some(directory)).map_err(error)?;
            let (plan,n)=plan_bytes(budget.publication_plan_words(),Some(directory.binding_words()));
            let plan=seal(&mut self.kernel,&mut self.cursor,&mut self.objects,&plan[..n])?;
            let key=self.kernel.admit_compiler_process(Some(execution)).map_err(error)?;process=Some(key);
            let attempt=self.kernel.load_compiler_request_from_input(key,budget,&source.input).map_err(error)?;
            #[cfg(test)] let old=(attempt.owner,attempt.agent,attempt.output);
            let inputs=PublicationInputs{bundle:bundle_key,source:source_key,compiler:self.compiler,
                preprocessor:self.preprocessor,linker:self.linker,profile:self.profile,plan,
                dependencies:self.dependencies.iter().copied().chain([map_key]).collect()};
            let handle=self.kernel.begin_compiler_job_from_input(attempt,inputs,&source.input,Some(publication)).map_err(error)?;
            Ok(ActiveJob{serial,handle,process:key,polls:0,retries:0,#[cfg(test)] old})
        })();
        let discarded=self.kernel.discard_compiler_input(&source.input).map_err(error);
        match result {
            Ok(job)=>{
                self.jobs[slot]=Some(job);
                let h=ServiceJobHandle{realm:self.identity,slot,serial};
                if let Err(e)=discarded {let _=self.cancel(h);return Err(e);}
                Ok(h)
            },
            Err(e)=>{if let Some(p)=process {let _=self.retire(p,true);} Err(e)},
        }
    }
    fn check(&self,h:ServiceJobHandle)->Result<(),String> {
        if h.realm!=self.identity || self.jobs.get(h.slot).and_then(Option::as_ref)
            .is_none_or(|j|j.serial!=h.serial) {return Err("stale or foreign service job".into());}Ok(())
    }
    fn retire(&mut self,key:ProcessKey,abort:bool)->Result<(),String> {
        if abort && self.kernel.processes.get(key.slot).is_some_and(|p|p.generation==key.generation && !p.exited()) {
            self.kernel.finish_process(key.slot,ProcessResult::ProtectionFault);
        }
        for _ in 0..self.kernel.fabric.compiler_run_config.service_cleanup_rounds {
            match self.kernel.retire_admitted_compiler(key) {
                Ok(())=>return Ok(()),
                Err(super::admission::CompilerAdmissionError::Busy)=>{self.kernel.advance_heap_cleanup();},
                Err(e)=>return Err(error(e)),
            }
        }
        Err("cleanup incomplete; compiler slot remains charged and quarantined".into())
    }
    pub(crate) fn cancel(&mut self,h:ServiceJobHandle)->Result<(),String> {
        self.check(h)?;let j=self.jobs[h.slot].take().unwrap();
        let cancelled=self.kernel.cancel_compiler_job(&j.handle).map_err(error);
        let retired=self.retire(j.process,true);cancelled.and(retired)
    }
    /// One bounded compile slice; different handles may be polled round-robin.
    /// Success consumes the handle, leaving the published artifact in custody.
    pub(crate) fn poll(&mut self,h:ServiceJobHandle,execution:&DeveloperExecutionAuthority,
        publication:&RebuildPublicationAuthority)->Result<Option<u64>,String> {
        self.check(h)?;let mut j=self.jobs[h.slot].take().unwrap();
        let result=(||->Result<Option<u64>,String> {
            j.polls=j.polls.checked_add(1).ok_or("poll counter exhausted")?;
            if j.polls>(self.kernel.fabric.compiler_run_config.compile_dispatches as u64/256).saturating_add(self.kernel.fabric.compiler_run_config.service_cleanup_rounds as u64) {return Err("finite coordinator budget exhausted".into());}
            match self.kernel.advance_compiler_job(&j.handle,256,Some(publication)).map_err(error)? {
                CompilerJobProgress::Running=>Ok(None),
                CompilerJobProgress::NeedsProcess=>{
                    let (w,d)=self.kernel.compiler_job_retry_plan(&j.handle).map_err(error)?;
                    let (bytes,n)=plan_bytes(w,d);
                    let plan=seal(&mut self.kernel,&mut self.cursor,&mut self.objects,&bytes[..n])?;
                    self.retire(j.process,false)?;
                    j.process=self.kernel.admit_compiler_process(Some(execution)).map_err(error)?;
                    self.kernel.resume_compiler_job(&j.handle,j.process,plan,Some(publication)).map_err(error)?;
                    j.retries+=1;Ok(None)
                },
                CompilerJobProgress::Published(epoch)=>{
                    self.kernel.cancel_compiler_job(&j.handle).map_err(error)?;
                    self.retire(j.process,false)?;Ok(Some(epoch))
                },
                CompilerJobProgress::Closed=>Err("compiler job closed without publication".into()),
            }
        })();
        match result {
            Ok(None)=>{self.jobs[h.slot]=Some(j);Ok(None)},
            Ok(Some(e))=>Ok(Some(e)),
            Err(e)=>{let _=self.kernel.cancel_compiler_job(&j.handle);let _=self.retire(j.process,true);Err(e)},
        }
    }
    pub(crate) fn run(&mut self,epoch:u64,execution:&DeveloperExecutionAuthority,
        output:impl FnOnce(&[u8])->Result<(),String>)->Result<ProcessResult,String> {
        let report=self.kernel.run_linked_compiler_publication(epoch,Some(execution),
            self.run_config).map_err(error)?;
        output(&report.execution().byte_output)?;
        Ok(report.execution().child_result.clone())
    }
    pub(crate) fn run_with_directories(&mut self,epoch:u64,execution:&DeveloperExecutionAuthority,
        binding:crate::anka64::os::guest_directories::Binding,
        output:impl FnOnce(&[u8])->Result<(),String>)->Result<ProcessResult,String>{
        let report=self.kernel.run_linked_compiler_publication_with_directories(epoch,execution,self.run_config,binding).map_err(error)?;
        output(&report.execution().byte_output)?;Ok(report.execution().child_result.clone())
    }
    pub(crate) fn run_with_input(&mut self,epoch:u64,execution:&DeveloperExecutionAuthority,
        input_authority:&dev_runner::DeveloperInputAuthority,input:&[u8],
        output:impl FnOnce(&[u8])->Result<(),String>)->Result<ProcessResult,String> {
        let report=self.kernel.run_linked_compiler_publication_with_input(epoch,Some(execution),
            Some(input_authority),input,self.run_config).map_err(error)?;
        output(&report.execution().byte_output)?;
        Ok(report.execution().child_result.clone())
    }
    pub(crate) fn run_with_socket(&mut self,epoch:u64,execution:&DeveloperExecutionAuthority,
        stream:dev_runner::OrderedStream<'_>,output:impl FnOnce(&[u8])->Result<(),String>)
        ->Result<(ProcessResult,dev_runner::StreamProgress),String> {
        let report=self.kernel.run_linked_compiler_publication_with_socket(epoch,execution,stream,
            self.run_config).map_err(error)?;
        let run=report.execution();
        output(&run.byte_output)?;
        Ok((run.child_result.clone(),run.stream.ok_or("missing socket run report")?))
    }
    pub(crate) fn link(&mut self,epochs:&[u64],execution:&DeveloperExecutionAuthority,
        publication:&RebuildPublicationAuthority)->Result<u64,String> {
        let prior=self.kernel.compiler_publication_epoch();
        self.kernel.borrow_compiler_publication_modules(epochs,ankald::ApplicationLinkProfile::Large)
            .map_err(error)?.link(Some(execution)).map_err(error)?.publish(prior,Some(publication)).map_err(error)
    }
}
// Fresh accounted custodian only; no compiler, linker, or guest code runs here.
pub(crate) fn realm()->Result<(Kernel,HostStorageReservation,u64),String> {
    realm_with_registry(CompilerRegistryConfig::service())
}
pub(crate) fn realm_with_registry(registry: CompilerRegistryConfig)
    -> Result<(Kernel,HostStorageReservation,u64),String> {
        realm_with_optional_storage(registry,None)
}
pub(crate) fn realm_with_storage(registry:CompilerRegistryConfig,storage:CompilerStorageProfile)
    ->Result<(Kernel,HostStorageReservation,u64),String> {
    storage.validate_registry(registry)?;
    realm_with_optional_storage(registry,Some(storage))
}
fn realm_with_optional_storage(registry:CompilerRegistryConfig,storage:Option<CompilerStorageProfile>)
    ->Result<(Kernel,HostStorageReservation,u64),String> {
        let registry = registry.validate_service()?;
        let memory=memory::ServiceMemory::selected()?;
        let allowance=storage.unwrap_or_default();
        if memory.charge>allowance.custodian().retained() || memory.charge>allowance.custodian().total() {
            return Err("selected service RAM/provenance exceeds custodian storage allowance".into());
        }
        let fabric=Fabric::with_private_heap_cpu_work(memory.ram,
            // Every selected concurrent job has a bounded local-frame allowance.
            // Heap identities retain 4096 slots of headroom. with_limits charges
            // the actual retained table capacities before either job is admitted.
            registry.limits(),
            HeapPlacementLimits{physical_pool:PhysicalExtent{base:memory.pool_end,size:memory.heap_bytes},physical_claims:512,
                virtual_window:VirtualExtent{base:0x40000000,size:memory.heap_bytes},per_owner_claims:128},
            1,HeapWorkLimits{tickets:16,requests:16}).map_err(error)?;
        let mut k=Kernel::new(fabric);
        match storage {
            Some(profile)=>k.enable_heap_service_with_storage(profile.compiler_owner_bytes(),profile.custodian()),
            None=>k.enable_heap_service(0x10000000),
        }.map_err(error)?;
        let (owner,account)=k.compiler_candidate_account().map_err(error)?;
        if owner.context==0 {return Err("zero service identity".into());}
        // Fixed RAM and bounded provenance/grant/job metadata. Canonical bundle
        // staging, shared heap and compiler arena have separate charges.
        let storage=k.fabric.scoped_pointers.reserve_host_storage(account,memory.charge,
            k.fabric.scoped_pointers.revision()).map_err(error)?;
        Ok((k,storage,owner.context))
}
// Reserve retained custody before allocating the selected job table. All
// failure paths destroy staged storage before releasing its reservation.
fn reserve_job_slots(k:&mut Kernel,count:usize)
    ->Result<(Vec<Option<ActiveJob>>,HostStorageReservation),String> {
    let bytes=count.checked_mul(std::mem::size_of::<Option<ActiveJob>>())
        .filter(|&n|n>0).ok_or("service job table size overflow")?;
    let (_,account)=k.compiler_candidate_account().map_err(error)?;
    let held=k.fabric.scoped_pointers.reserve_host_storage(account,bytes as u64,
        k.fabric.scoped_pointers.revision()).map_err(error)?;
    let mut jobs=Vec::new();
    if jobs.try_reserve_exact(count).is_err() || jobs.capacity()!=count {
        drop(jobs);k.fabric.scoped_pointers.release_host_storage(held).map_err(error)?;
        return Err("service job table allocation refused".into());
    }
    jobs.resize_with(count,||None);
    Ok((jobs,held))
}
// ObjectId(0) is valid; ABI binding labels are required to be nonzero.
// These checked labels identify frozen records and confer no authority.
fn binding_id(object:ObjectId)->Result<u64,String> {
    object.0.checked_add(1).ok_or_else(||"binding identity exhausted".into())
}
fn plan_bytes(words:[u64;22],directory:Option<[u64;35]>)->([u8;456],usize) {
    let mut bytes=[0;456];let mut n=0;
    for w in words.into_iter().chain(directory.into_iter().flatten()) {
        bytes[n..n+8].copy_from_slice(&w.to_le_bytes());n+=8;
    }(bytes,n)
}
fn allocate(k:&mut Kernel,cursor:&mut u64,objects:&mut u32,n:usize)->Result<LinkedArtifactKey,String> {
    if *cursor<POOL_START || *cursor%4096!=0 || n==0 || *objects>=k.fabric.compiler_run_config.service_provenance_objects as u32 {return Err("provenance capacity exceeded".into());}
    let limit=provenance_end(k)?;
    let rounded=(n as u64).checked_add(4095).map(|n|n&!4095).ok_or("provenance size overflow")?;
    let at=*cursor;let end=at.checked_add(rounded).filter(|&e|e<=limit)
        .ok_or("provenance backing exhausted")?;
    // Monotonic prepaid arena: even failed attempts cannot reuse old evidence.
    *cursor=end;*objects+=1;
    let object=k.fabric.try_alloc_object("rebuild-provenance",n as u64,ObjectKind::Memory).ok_or("object identity exhausted")?;
    if !k.fabric.place_object(object,at) || !k.fabric.zero_object_extent(object) {
        k.fabric.destroy_object(object);return Err("provenance placement denied".into());
    }
    Ok(LinkedArtifactKey{object,generation:k.fabric.objects[&object].generation})
}
fn finish_seal(k:&mut Kernel,key:LinkedArtifactKey)->Result<LinkedArtifactKey,String> {
    let owner=k.compiler_candidate_custodian().map_err(error)?;
    let size=k.fabric.objects[&key.object].size;
    if !k.fabric.seal_object(key.object) || k.fabric.grant(owner.domain,key.object,0,size,Permissions::READ).is_none() {
        k.fabric.destroy_object(key.object);return Err("sealed provenance grant denied".into());
    }
    Ok(LinkedArtifactKey{generation:k.fabric.objects[&key.object].generation,..key})
}
fn seal(k:&mut Kernel,cursor:&mut u64,objects:&mut u32,bytes:&[u8])->Result<LinkedArtifactKey,String> {
    let key=allocate(k,cursor,objects,bytes.len())?;
    if !k.fabric.initialize_object(key.object,0,bytes) {k.fabric.destroy_object(key.object);return Err("provenance initialization denied".into());}
    finish_seal(k,key)
}
fn seal_input(k:&mut Kernel,cursor:&mut u64,objects:&mut u32,h:&CompilerInputHandle)->Result<LinkedArtifactKey,String> {
    let n=k.compiler_input(h,CompilerInputRole::EffectiveSource).map_err(error)?.len();
    let key=allocate(k,cursor,objects,n)?;let mut scratch=[0;4096];
    for offset in (0..n).step_by(4096) {
        let len=(n-offset).min(4096);
        scratch[..len].copy_from_slice(&k.compiler_input(h,CompilerInputRole::EffectiveSource).map_err(error)?[offset..offset+len]);
        if !k.fabric.initialize_object(key.object,offset as u64,&scratch[..len]) {
            k.fabric.destroy_object(key.object);return Err("source initialization denied".into());
        }
    }finish_seal(k,key)
}
fn seal_source_map(k:&mut Kernel,cursor:&mut u64,objects:&mut u32,h:&CompilerInputHandle)->Result<LinkedArtifactKey,String> {
    let n=k.compiler_source_map(h).map_err(error)?.len();
    let key=allocate(k,cursor,objects,n)?;let mut scratch=[0;4096];
    for offset in (0..n).step_by(4096) {
        let len=(n-offset).min(4096);
        scratch[..len].copy_from_slice(&k.compiler_source_map(h).map_err(error)?[offset..offset+len]);
        if !k.fabric.initialize_object(key.object,offset as u64,&scratch[..len]) {
            k.fabric.destroy_object(key.object);return Err("source map initialization denied".into());
        }
    }finish_seal(k,key)
}
fn canonical_bundle(bundle:&source_bundle::SourceBundle)->Result<Vec<u8>,String> {
    bundle.canonical_bytes().map_err(error)
}

fn seal_bundle(k:&mut Kernel,cursor:&mut u64,objects:&mut u32,bundle:&source_bundle::SourceBundle)
    ->Result<LinkedArtifactKey,String> {
    // Canonical metadata includes policy and all bindings. Reserve actual
    // staging bytes before copying; the old fixed 1-MiB assumption is gone.
    let bytes=u64::try_from(bundle.canonical_size().map_err(error)?).map_err(error)?;
    let (_,account)=k.compiler_candidate_account().map_err(error)?;
    let held=k.fabric.scoped_pointers.reserve_transient_host_storage(account,bytes,
        k.fabric.scoped_pointers.revision()).map_err(error)?;
    let frozen=(|| {
        let bundle_bytes=canonical_bundle(bundle)?;
        seal(k,cursor,objects,&bundle_bytes)
    })();
    // The Vec has been dropped before either success or failure is refunded.
    k.fabric.scoped_pointers.release_host_storage(held).map_err(error)?;
    frozen
}

#[cfg(test)]
mod tests;

#[cfg(test)]
mod static_storage_tests;
