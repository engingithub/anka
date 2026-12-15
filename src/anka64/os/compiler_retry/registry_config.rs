//! Explicit, immutable compiler registry reservation policy. This is not a C
//! function-table limit or a grant. Fabric still charges actual retained storage.
use crate::anka64::scoped_pointers::heap::RegistryLimits;
use crate::anka64::structures::StructureLimits;

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub(crate) struct CompilerRegistryConfig {
    slots: usize,
    scopes: usize,
    global_bytes: u64,
}
impl CompilerRegistryConfig {
    pub(crate) fn new(slots: usize, scopes: usize, global_bytes: u64) -> Result<Self, String> {
        if !(1..=262144).contains(&slots) || !(1..=65536).contains(&scopes)
            || !(1..=4294967296).contains(&global_bytes)
        {
            return Err("compiler registry: slots must be 1..262144, scopes 1..65536, bytes 1..4294967296".into());
        }
        Ok(Self { slots, scopes, global_bytes })
    }
    pub(crate) fn application() -> Self {
        Self::new(4096, 4096, 64 * 1024 * 1024).unwrap()
    }
    /// A direct compiler needs the same live-local allowance as one admitted
    /// service job, plus shared heap identities. This is a reservation selected
    /// before execution, not a retry or an increase in application authority.
    pub(crate) fn single_job(global_bytes: u64) -> Result<Self, String> {
        let p=StructureLimits::from_environment()?;
        let slots=p.compiler_live_locals.checked_add(4096).ok_or("compiler registry slots overflow")?;
        let scopes=p.call_depth.checked_add(1).ok_or("compiler registry scopes overflow")?.max(4096);
        Self::new(slots, scopes, global_bytes)
    }
    pub(crate) fn service() -> Self {
        Self::service_for_policy(StructureLimits::from_environment().expect("invalid structures policy"),
            crate::anka64::compiler_run_config::CompilerRunConfig::from_environment().expect("invalid compiler policy").service_jobs)
            .expect("compiler service registry cannot cover selected frame policy")
    }
    fn service_for_policy(p:StructureLimits,jobs:usize)->Result<Self,String> {
        let (slots,scopes)=Self::service_minimum(p,jobs)?;
        Self::new(slots,scopes.max(4096),512*1024*1024)
    }
    fn service_minimum(p:StructureLimits,jobs:usize)->Result<(usize,usize),String> {
        if jobs==0 {return Err("service_jobs must be positive".into());}
        let slots=p.compiler_live_locals.checked_mul(jobs).and_then(|n|n.checked_add(4096))
            .ok_or("compiler service registry slots overflow")?;
        let scopes=p.call_depth.checked_mul(jobs).and_then(|n|n.checked_add(1))
            .ok_or("compiler service registry scopes overflow")?;
        Ok((slots,scopes))
    }
    pub(crate) fn validate_service(self) -> Result<Self, String> {
        let (slots,scopes)=Self::service_minimum(StructureLimits::from_environment()?,
            crate::anka64::compiler_run_config::CompilerRunConfig::from_environment()?.service_jobs)?;
        if self.slots < slots || self.scopes < scopes {
            return Err(format!("compiler service registry requires at least {slots} slots and {scopes} scopes for the selected frame policy"));
        }
        Ok(self)
    }
    pub(crate) fn limits(self) -> RegistryLimits {
        RegistryLimits { slots: self.slots, scopes: self.scopes, owners: 64, cleanup: 512,
            global_bytes: self.global_bytes }
    }
    // Only the laptop acceptance harness reads environment variables. Production
    // constructors receive this typed profile explicitly before allocating a realm.
    #[cfg(test)]
    pub(crate) fn with_test_overrides(self, prefix: &str) -> Result<Self, String> {
        self.with_lookup(prefix, |name| match std::env::var(name) {
            Ok(value) => Ok(Some(value)),
            Err(std::env::VarError::NotPresent) => Ok(None),
            Err(_) => Err(format!("{name}: value is not valid Unicode")),
        })
    }
    #[cfg(test)]
    fn with_lookup(self, prefix: &str, mut lookup: impl FnMut(&str) -> Result<Option<String>, String>)
        -> Result<Self, String>
    {
        let mut read = |suffix: &str, fallback: u64| -> Result<u64, String> {
            let name = format!("{prefix}_{suffix}");
            match lookup(&name)? {
                None => Ok(fallback),
                Some(value) if !value.is_empty() && value.bytes().all(|b| b.is_ascii_digit()) =>
                    value.parse().map_err(|_| format!("{name}: decimal value overflows u64")),
                Some(_) => Err(format!("{name}: expected a nonempty unsigned decimal integer")),
            }
        };
        let slots = usize::try_from(read("SLOTS", self.slots as u64)?).map_err(|_| "registry slots overflow usize")?;
        let scopes = usize::try_from(read("SCOPES", self.scopes as u64)?).map_err(|_| "registry scopes overflow usize")?;
        Self::new(slots, scopes, read("BYTES", self.global_bytes)?)
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::anka64::scoped_pointers::ScopedPointers;

    #[test]
    fn tc122_registry_configuration_is_bounded_and_explicit() {
        let small = CompilerRegistryConfig::application();
        assert_eq!(small.with_lookup("TEST", |_| Ok(None)).unwrap(), small);
        for (slots, scopes, bytes) in [(0,4096,1), (262145,4096,1), (1,0,1),
            (1,65537,1), (1,1,0), (1,1,4294967297)] {
            assert!(CompilerRegistryConfig::new(slots,scopes,bytes).is_err());
        }
        assert!(small.validate_service().is_err());
        assert!(CompilerRegistryConfig::service().validate_service().is_ok());
        assert!(CompilerRegistryConfig::new(36864,256,536870912).unwrap().validate_service().is_err());
        // Invalid input is never silently replaced with a default.
        for value in ["", "-1", "+4", "1.5", " 4096", "18446744073709551616"] {
            assert!(small.with_lookup("TEST", |_| Ok(Some(value.into()))).is_err());
        }
        let configured = small.with_lookup("TEST", |name| Ok(match name {
            "TEST_SLOTS" => Some("16384".into()),
            "TEST_SCOPES" => Some("8192".into()),
            "TEST_BYTES" => Some("134217728".into()),
            _ => None,
        })).unwrap();
        assert_eq!(configured, CompilerRegistryConfig::new(16384,8192,134217728).unwrap());
    }

    #[test]
    fn tc135_two_job_registry_covers_selected_simultaneous_peaks() {
        let mut p=StructureLimits::default();
        p.compiler_live_locals=32768;p.call_depth=4096;
        let selected=CompilerRegistryConfig::service_for_policy(p,2).unwrap();
        assert_eq!(selected.slots,2*32768+4096);
        assert_eq!(selected.scopes,2*4096+1);
        let registry=ScopedPointers::with_limits(selected.limits()).unwrap();
        assert!(registry.fixed_metadata_bytes()>0);
        p.compiler_live_locals=usize::MAX;
        assert!(CompilerRegistryConfig::service_for_policy(p,2).is_err());
    }

    #[test]
    fn tc138_selected_job_count_reserves_each_simultaneous_frame_allowance() {
        let p=StructureLimits::default();
        for jobs in [1,3,5] {
            let selected=CompilerRegistryConfig::service_for_policy(p,jobs).unwrap();
            assert_eq!(selected.slots,jobs*p.compiler_live_locals+4096);
            assert_eq!(selected.scopes,(jobs*p.call_depth+1).max(4096));
        }
        assert!(CompilerRegistryConfig::service_for_policy(p,0).is_err());
        assert!(CompilerRegistryConfig::service_for_policy(p,usize::MAX).is_err());
    }

    #[test]
    fn tc122_registry_configuration_charges_actual_storage() {
        let small = ScopedPointers::with_limits(CompilerRegistryConfig::application().limits()).unwrap();
        let larger = ScopedPointers::with_limits(
            CompilerRegistryConfig::new(8192,8192,67108864).unwrap().limits()).unwrap();
        assert!(larger.fixed_metadata_bytes() > small.fixed_metadata_bytes());
        let unpaid = CompilerRegistryConfig::new(8192,8192,1).unwrap();
        assert!(ScopedPointers::with_limits(unpaid.limits()).is_err());
    }

    #[test]
    fn tc122_selected_laptop_profiles_are_valid() {
        let compiler = CompilerRegistryConfig::single_job(64 * 1024 * 1024).unwrap()
            .with_test_overrides("ANKA_COMPILER_REGISTRY").unwrap();
        let service = CompilerRegistryConfig::service().with_test_overrides("ANKA_SERVICE_REGISTRY")
            .unwrap().validate_service().unwrap();
        eprintln!("TC122 selected direct compiler registry: {compiler:?}");
        eprintln!("TC122 selected service registry: {service:?}");
        // Fail before CC2 construction if a persisted override cannot hold the
        // measured TC122 nested fixture (4,323 locals plus five ABI identities).
        ScopedPointers::with_limits(compiler.limits()).unwrap().preflight_frame(4328)
            .expect("selected ANKA_COMPILER_REGISTRY_SLOTS cannot hold the TC122 fixture; choose a larger explicit compiler reservation");
    }

    #[test]
    fn tc134_compiler_registry_nested_frames_fit_and_retire() {
        use crate::anka64::scoped_pointers::PointerError;
        // Exact active frame counts at the sixth laptop run's q7 PFRAME.
        // The native call-trace regression derives these from the real producer.
        let parents = [299,190,74,170,43,522,127,115,585,127,127,115,127,127,115,585,155,43];
        assert_eq!(parents.iter().sum::<usize>(), 3646);
        for (config, fits) in [
            (CompilerRegistryConfig::application(), false),
            (CompilerRegistryConfig::single_job(64 * 1024 * 1024).unwrap(), true),
        ] {
            let mut table = ScopedPointers::with_limits(config.limits()).unwrap();
            for _ in 0..2 {
                let mut scopes = Vec::new();
                // Five ABI regions occupy identities too; use local records to
                // reserve those identities in this registry-only witness.
                for count in std::iter::once(5).chain(parents) {
                    table.preflight_frame(count).unwrap();
                    let scope = table.enter_scope().unwrap();
                    for i in 0..count {
                        table.register(scope, 1, i as u64 * 8, 8, true).unwrap();
                    }
                    scopes.push(scope);
                }
                let before = format!("{table:?}");
                assert_eq!(table.preflight_frame(647), if fits { Ok(()) } else { Err(PointerError::Exhausted) });
                assert_eq!(format!("{table:?}"), before, "preflight must not mutate the registry");
                if fits {
                    for count in [647, 30] { // q7, then its qptr callee
                        table.preflight_frame(count).unwrap();
                        let scope = table.enter_scope().unwrap();
                        for i in 0..count {
                            table.register(scope, 1, i as u64 * 8, 8, true).unwrap();
                        }
                        scopes.push(scope);
                    }
                }
                for scope in scopes.into_iter().rev() { table.leave_scope(scope).unwrap(); }
                table.preflight_frame(config.slots).expect("all local identities were returned");
            }
        }
    }

    #[test]
    fn tc134_compiler_registry_reservation_is_charged_and_configurable() {
        let default = CompilerRegistryConfig::single_job(64 * 1024 * 1024).unwrap();
        assert_eq!(default.slots, StructureLimits::from_environment().unwrap().compiler_live_locals + 4096);
        let application = ScopedPointers::with_limits(CompilerRegistryConfig::application().limits()).unwrap();
        let compiler = ScopedPointers::with_limits(default.limits()).unwrap();
        assert!(compiler.fixed_metadata_bytes() > application.fixed_metadata_bytes());
        assert!(ScopedPointers::with_limits(CompilerRegistryConfig::single_job(1).unwrap().limits()).is_err());
        let selected = default.with_lookup("TEST", |name| Ok(match name {
            "TEST_SLOTS" => Some("32768".into()),
            "TEST_SCOPES" => Some("8192".into()),
            "TEST_BYTES" => Some("134217728".into()),
            _ => None,
        })).unwrap();
        assert_eq!(selected, CompilerRegistryConfig::new(32768,8192,134217728).unwrap());
        let deliberately_small = default.with_lookup("TEST", |name|
            Ok((name == "TEST_SLOTS").then(|| "4096".into()))).unwrap();
        assert_eq!(deliberately_small.slots, 4096, "never silently enlarge an explicit selection");
    }
}
