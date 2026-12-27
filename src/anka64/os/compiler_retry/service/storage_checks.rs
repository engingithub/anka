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

/// Test-only custody simulation. Use the selected service realm and its real
/// ledger. A synthetic retained charge stands in for still-live publications.
/// These estimates never affect an actual job, receipt or production quota.
pub(crate) fn preflight_publication_batch(
    bundles: &[SourceBundle],
    retained_above_boot: u64,
    link_extra: u64,
    run_transient: u64,
) -> Result<(), String> {
    let (registry, _, profile) = RebuildService::selected_profiles()?;
    let (mut kernel, _boot, _) = realm_with_storage(registry, profile)?;
    let (_, account) = kernel.compiler_candidate_account().map_err(error)?;
    let run = kernel.fabric.compiler_run_config;
    // Sealed tools, profile and dependencies, then bundle, input, map and plan.
    // This counts the no-retry trace. Retries can require additional plans.
    let objects = bundles.len().checked_mul(4).and_then(|n| n.checked_add(5))
        .ok_or("provenance object count overflow")?;
    if objects > run.service_provenance_objects {
        return Err(format!("batch needs at least {objects} provenance objects, selected {}",
                           run.service_provenance_objects));
    }
    let maximum = (kernel.fabric.compiler_source_policy.service - 8 + 4095) & !4095;
    let mut peak = 0;
    for bundle in bundles {
        let growth = PreprocessGrowthPolicy::new(65536.min(maximum), maximum,
            run.service_retries as u32, bundle.policy().dispatch_steps).map_err(error)?;
        peak = peak.max(source_bundle::storage::maximum_charge(bundle, growth).map_err(error)?);
    }
    let table = &mut kernel.fabric.scoped_pointers;
    let boot = table.storage_usage(account).map_err(error)?;
    let linked = retained_above_boot.checked_add(link_extra).ok_or("link estimate overflow")?;
    for (phase, retained, transient) in [
        ("compile", retained_above_boot, peak),
        ("linked execution", linked, run_transient),
    ] {
        eprintln!("batch {phase}: modules={} minimum_objects={objects} boot={boot:?} additional_retained={retained} transient={transient}", bundles.len());
        let held = table.reserve_host_storage(account, retained, table.revision())
            .map_err(|e|format!("{phase} retained reservation: {e:?}"))?;
        let baseline = table.storage_usage(account).map_err(error)?;
        let request = table.reserve_transient_host_storage(account, transient, table.revision());
        if let Ok(token) = &request {
            eprintln!("batch {phase} peak: {:?}", table.storage_usage(account).map_err(error)?);
            table.release_host_storage(*token).map_err(error)?;
        }
        assert_eq!(table.storage_usage(account).map_err(error)?, baseline);
        table.release_host_storage(held).map_err(error)?;
        assert_eq!(table.storage_usage(account).map_err(error)?, boot);
        request.map_err(|e|format!("{phase} transient reservation: {e:?}"))?;
    }
    Ok(())
}
