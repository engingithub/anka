//! Test-only quota diagnostics inside the OS service's account boundary.
use super::*;
use crate::anka64::source_bundle::{SourceBundle,PreprocessGrowthPolicy};

/// Exercise real accounting without constructing the expensive guest lineage.
/// Only the service resolves its private custodian account; callers supply
/// source bundles and profiles, and never receive an account token.
pub(crate) fn preflight(registry:CompilerRegistryConfig,profile:CompilerStorageProfile,
    bundles:&[SourceBundle])->Result<(),String> {
    let (mut k,_boot,_)=realm_with_storage(registry,profile)?;
    let (_,account)=k.compiler_candidate_account().map_err(error)?;
    let maximum=(k.fabric.compiler_source_policy.service-8+4095)&!4095;
    let retries=k.fabric.compiler_run_config.service_retries as u32;
    let table=&mut k.fabric.scoped_pointers;
    // Observed retained custody beyond the original 70-MiB boot reservation.
    // This is historical regression evidence, not a production resource limit.
    let extra=table.reserve_host_storage(account,53_948_416,table.revision()).map_err(error)?;
    let before=table.storage_usage(account).map_err(error)?;
    for b in bundles {
        let growth=PreprocessGrowthPolicy::new(65536.min(maximum),maximum,retries,
            b.policy().dispatch_steps).map_err(error)?;
        let requested=source_bundle::storage::maximum_charge(b,growth).map_err(error)?;
        eprintln!("TH141 storage preflight: profile={profile:?} retained={} transient_request={requested} owner_remaining={} global_remaining={}",
            before.retained_used,before.owner_limit-before.owner_used,before.global_limit-before.global_used);
        let held=table.reserve_transient_host_storage(account,requested,table.revision())
            .map_err(|e|format!("TH141 storage preflight: {e:?}; select an adequate ANKA_COMPILER_STORAGE_CONFIG before bootstrap"))?;
        table.release_host_storage(held).map_err(error)?;
        assert_eq!(table.storage_usage(account).unwrap(),before,"preflight must refund each temporary reservation");
    }
    table.release_host_storage(extra).map_err(error)?;
    Ok(())
}

impl RebuildService {
    /// Resolve the current job inside the service boundary. A successful poll
    /// consumes the handle; callers report completion instead of reading it.
    pub(crate) fn diagnostic_progress(&self,handle:ServiceJobHandle)->String {
        if let Err(e)=self.check(handle) {return format!("job_unavailable={e}");}
        let job=self.jobs[handle.slot].as_ref().unwrap();
        let state=self.kernel.compiler_job_diagnostic(&job.handle)
            .unwrap_or_else(|e|format!("diagnostic_unavailable={e:?}"));
        format!("polls={} retries={} {state}",job.polls,job.retries)
    }

    /// Read the complete charged-usage vector without exposing the account token.
    /// Order: owner total, retained, transient, global. Test evidence only.
    pub(crate) fn storage_counts(&mut self,label:&str)->Result<[u64;4],String> {
        let (_,account)=self.kernel.compiler_candidate_account().map_err(error)?;
        let usage=self.kernel.fabric.scoped_pointers.storage_usage(account).map_err(error)?;
        eprintln!("{label}: {usage:?}");
        Ok([usage.owner_used,usage.retained_used,usage.transient_used,usage.global_used])
    }

    /// Log read-only counters and return only the live transient byte count.
    /// Resolving the account may initialize it, so this requires mutable custody.
    pub(crate) fn storage_checkpoint(&mut self,label:&str)->Result<u64,String> {
        let (_,account)=self.kernel.compiler_candidate_account().map_err(error)?;
        let usage=self.kernel.fabric.scoped_pointers.storage_usage(account).map_err(error)?;
        eprintln!("{label}: {usage:?}");
        Ok(usage.transient_used)
    }
}
