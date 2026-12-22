//! Current linked receipt -> charged isolated realm -> charged output guard.
use super::*;
use crate::anka64::dev_runner::{self, DevelopmentRunConfig, DevelopmentRunReport};
use crate::anka64::dev_shell::DevelopmentArtifactRegistry;
use crate::anka64::placement::PhysicalPlacementManager;
use crate::anka64::os::application_run::{OUTPUT_BYTES,INPUT_BYTES};
use crate::anka64::dev_runner::DeveloperInputAuthority;
const INPUT_CHARGE:u64=2*INPUT_BYTES as u64+4096;
const REPORT_CHARGE:u64=OUTPUT_BYTES as u64+4096;

/// The borrowed result keeps output quota alive. No owned output Vec can be
/// extracted from this interface; drop destroys it before refund. Its artifact
/// key belongs to the destroyed isolated realm, not the shared Kernel.
pub(crate) struct LinkedCompilerRunReport<'k> {
    pub(crate) publication_epoch:u64,
    pub(crate) profile:ApplicationLinkProfile,
    pub(super) execution:DevelopmentRunReport,
    pub(super) kernel:&'k mut Kernel,
    pub(super) reservation:Option<HostStorageReservation>,
}
impl LinkedCompilerRunReport<'_> {
    pub(crate) fn execution(&self)->&DevelopmentRunReport {&self.execution}
}
impl Drop for LinkedCompilerRunReport<'_> {
    fn drop(&mut self) {
        crate::anka64::os::typed_socket::select::download::scrub(&mut self.execution.byte_output);
        drop(std::mem::take(&mut self.execution.byte_output));
        if let Some(r)=self.reservation.take() {
            let _=self.kernel.fabric.scoped_pointers.release_host_storage(r);
        }
    }
}
pub(super) fn machine_charge(image:usize,config:DevelopmentRunConfig)->Result<u64,CompilerLinkError> {
    let policy=crate::anka64::compiler_run_config::CompilerRunConfig::from_environment().map_err(|_|CompilerLinkError::Binding)?;
    if image==0 || image>policy.large_application_output_bytes.max(policy.application_output_bytes) || config.quantum==0 || config.max_rounds==0
        || config.dispatch_budget().is_err()
        || config.virtual_limit==0 || config.virtual_limit>0x1000000 || config.virtual_limit%4096!=0
        || config.supervisor_stack_size==0 || config.supervisor_stack_size%4096!=0 || config.supervisor_stack_size>=config.virtual_limit
        || config.child_stack_size==0 || config.child_stack_size%4096!=0 || config.child_stack_size>=config.virtual_limit {
        return Err(CompilerLinkError::Binding);
    }
    // Reserve the ENTIRE 64-MiB isolated registry quota, including its fixed
    // tables, heap/shadow/work storage and payload budget, before construction.
    // Separate allowances: 16-MiB RAM, 16-MiB bounded nonheap state (three
    // processes, stacks/cells and output staging), 32*image for parser,
    // registry and core program copies. The configurable trace directory is
    // charged separately before construction. Conservative quota, not host RSS.
    let trace=config.trace_storage_bytes().map_err(|_|CompilerLinkError::Binding)?;
    (image as u64).checked_mul(32).and_then(|n|n.checked_add(96*1024*1024))
        .and_then(|n|n.checked_add(trace)).ok_or(CompilerLinkError::Binding)
}
impl Kernel {
    pub(crate) fn run_linked_compiler_publication(&mut self,epoch:u64,
        authority:Option<&DeveloperExecutionAuthority>,config:DevelopmentRunConfig)
        ->Result<LinkedCompilerRunReport<'_>,CompilerLinkError> {
        self.run_linked_compiler_publication_inner(epoch,authority,config,None,None,None,None)
    }
    pub(crate) fn run_linked_compiler_publication_with_input(&mut self,epoch:u64,
        authority:Option<&DeveloperExecutionAuthority>,input_authority:Option<&DeveloperInputAuthority>,
        input:&[u8],config:DevelopmentRunConfig)->Result<LinkedCompilerRunReport<'_>,CompilerLinkError> {
        let input_authority=input_authority.ok_or(CompilerLinkError::Authority)?;
        if input.len()>INPUT_BYTES {return Err(CompilerLinkError::Binding);}
        self.run_linked_compiler_publication_inner(epoch,authority,config,Some((input_authority,input)),None,None,None)
    }
    pub(crate) fn run_linked_compiler_publication_with_socket(&mut self,epoch:u64,
        authority:&DeveloperExecutionAuthority,stream:dev_runner::OrderedStream<'_>,
        config:DevelopmentRunConfig)->Result<LinkedCompilerRunReport<'_>,CompilerLinkError> {
        self.run_linked_compiler_publication_inner(epoch,Some(authority),config,None,Some(stream),None,None)
    }

    pub(crate) fn run_linked_compiler_publication_with_select(&mut self,epoch:u64,
        authority:&DeveloperExecutionAuthority,
        select:crate::anka64::os::compiler_retry::service::frame_port::tcp::outbound::SelectStream<'_>,
        config:DevelopmentRunConfig)->Result<LinkedCompilerRunReport<'_>,CompilerLinkError> {
        self.run_linked_compiler_publication_inner(epoch,Some(authority),config,None,None,Some(select),None)
    }

    pub(crate) fn run_linked_compiler_publication_with_directories(&mut self,epoch:u64,
        authority:&DeveloperExecutionAuthority,config:DevelopmentRunConfig,
        directories:crate::anka64::os::guest_directories::Binding)->Result<LinkedCompilerRunReport<'_>,CompilerLinkError>{
        self.run_linked_compiler_publication_inner(epoch,Some(authority),config,None,None,None,Some(directories))
    }
    fn run_linked_compiler_publication_inner(&mut self,epoch:u64,
        authority:Option<&DeveloperExecutionAuthority>,config:DevelopmentRunConfig,
        input:Option<(&DeveloperInputAuthority,&[u8])>,stream:Option<dev_runner::OrderedStream<'_>>,
        select:Option<crate::anka64::os::compiler_retry::service::frame_port::tcp::outbound::SelectStream<'_>>,
        directories:Option<crate::anka64::os::guest_directories::Binding>)
        ->Result<LinkedCompilerRunReport<'_>,CompilerLinkError> {
        let authority=authority.ok_or(CompilerLinkError::Authority)?;
        self.validate_linked_compiler_publication(epoch)?;
        let record=&self.compiler_publications.links[&epoch];
        let image=record.image.as_ref().ok_or(CompilerLinkError::Binding)?;
        let profile=record.profile;
        let limit=profile.module_limit();
        if image.entry>=image.code_size || image.entry%4!=0 || image.code_size==0 || image.code_size.checked_add(7).map(|n|n & !7)!=Some(image.lit_start)
            || image.lit_start>=image.bytes.len() as u64 || image.bytes.len() as u64>limit {
            return Err(CompilerLinkError::Binding);
        }
        // The concrete outbound adapter owns an isolated NIC/driver in addition
        // to the ordinary application realm. Charge it before either is built.
        let charge=machine_charge(image.bytes.len(),config)?
            .checked_add(if select.is_some(){12*1024*1024}else{0}).ok_or(CompilerLinkError::Binding)?
            .checked_add(if input.is_some() || select.as_ref().is_some_and(|s|s.artifact_input()){INPUT_CHARGE}else{0})
            .ok_or(CompilerLinkError::Binding)?;
        let (_,account)=self.compiler_candidate_account()?;
        let report=self.fabric.scoped_pointers.reserve_transient_host_storage(account,REPORT_CHARGE,
            self.fabric.scoped_pointers.revision())?;
        let machine=match self.fabric.scoped_pointers.reserve_transient_host_storage(account,charge,
            self.fabric.scoped_pointers.revision()) {
            Ok(r)=>r,
            Err(e)=>{let _=self.fabric.scoped_pointers.release_host_storage(report);return Err(e.into());}
        };
        let result=std::panic::catch_unwind(std::panic::AssertUnwindSafe(||->Result<DevelopmentRunReport,CompilerLinkError> {
            let image=self.compiler_publications.links[&epoch].image.as_ref().ok_or(CompilerLinkError::Binding)?;
            let mut fabric=Fabric::with_application_heap(0x1000000)?;
            if !fabric.application_run_storage_ok() {return Err(CompilerLinkError::Storage);}
            let mut placement=PhysicalPlacementManager::new(0x10000,0x700000)
                .map_err(|_|CompilerLinkError::Binding)?;
            let artifact=ankald::publish_linked_image(&mut fabric,&mut placement,
                "compiler-publication-run",image).map_err(CompilerLinkError::Executable)?;
            let mut registry=DevelopmentArtifactRegistry::new();
            registry.register_linked_application(&fabric,&artifact).map_err(CompilerLinkError::Register)?;
            let run=if let Some(directories)=directories {
                if select.is_some() || stream.is_some() || input.is_some(){return Err(CompilerLinkError::Binding)}
                dev_runner::run_accounted_c_application_with_directories(&registry,authority,&mut fabric,&mut placement,config,directories)
            } else if let Some(select)=select {
                if stream.is_some() || input.is_some() {return Err(CompilerLinkError::Binding);}
                dev_runner::run_accounted_c_application_with_select(&registry,authority,&mut fabric,&mut placement,config,select)
            } else {match (stream,input) {
                (Some(stream),None)=>dev_runner::run_accounted_c_application_with_socket(
                    &registry,authority,&mut fabric,&mut placement,config,stream),
                (Some(_),Some(_))=>return Err(CompilerLinkError::Binding),
                (None,Some((input_authority,bytes)))=>dev_runner::run_accounted_c_application_with_input(
                    &registry,authority,Some(input_authority),&mut fabric,&mut placement,config,bytes),
                (None,None)=>dev_runner::run_accounted_c_application(&registry,authority,&mut fabric,&mut placement,config),
            }};
            // The synchronous child/driver are gone. Erase the entire private
            // physical backing before releasing this realm's reservation.
            fabric.scrub_retired_private_memory();
            let run=run.map_err(CompilerLinkError::Run)?;
            if run.byte_output.capacity()>OUTPUT_BYTES {return Err(CompilerLinkError::Storage);}
            Ok(run)
        }));
        let result=match result{Ok(result)=>result,Err(payload)=>{
            // Provider unwind destroys the isolated realm before refunding its
            // backing. Do not leak the enclosing Kernel reservations on panic.
            let _=self.fabric.scoped_pointers.release_host_storage(machine);
            let _=self.fabric.scoped_pointers.release_host_storage(report);
            std::panic::resume_unwind(payload)
        }};
        // The closure has destroyed Fabric, placement, registry and all CPU /
        // cleanup state, including on timeout/fault. No device exists to retain
        // an external borrow. Report output has a separate live reservation.
        let released=self.fabric.scoped_pointers.release_host_storage(machine);
        match result {
            Err(e)=>{let _=self.fabric.scoped_pointers.release_host_storage(report);Err(e)},
            Ok(execution)=>{
                if let Err(e)=released {
                    drop(execution);
                    let _=self.fabric.scoped_pointers.release_host_storage(report);
                    return Err(e.into());
                }
                Ok(LinkedCompilerRunReport {publication_epoch:epoch,profile,execution,
                    kernel:self,reservation:Some(report)})
            }
        }
    }
}
#[cfg(test)]
mod tests;
