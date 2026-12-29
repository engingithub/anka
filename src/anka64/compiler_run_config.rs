//! Trusted per-invocation tool resource policy, independent of application execution.
use std::io::Read;

const DEFAULT_POLICY: &str = include_str!(concat!(env!("CARGO_MANIFEST_DIR"), "/config/compiler-run.conf"));

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub(crate) struct CompilerRunConfig {
    pub quantum: usize,
    pub compile_dispatches: usize,
    pub link_dispatches: usize,
    /// CC_A input ceiling, including the eight-byte source-length envelope.
    pub bootstrap_source_bytes: usize,
    pub producer_source_bytes: usize,
    pub application_source_bytes: usize,
    pub service_source_bytes: usize,
    pub bootstrap_output_bytes: usize,
    pub producer_output_bytes: usize,
    pub application_output_bytes: usize,
    pub large_application_output_bytes: usize,
    pub bootstrap_functions: usize,
    pub bootstrap_fixups: usize,
    pub bootstrap_table_bytes: usize,
    pub bootstrap_aliases: usize,
    pub bootstrap_locals: usize,
    pub bootstrap_enums: usize,
    pub control_depth: usize,
    pub expression_depth: usize,
    pub case_labels: usize,
    pub control_fixups: usize,
    pub control_work: usize,
    pub call_arguments: usize,
    pub call_packet_bytes: usize,
    pub call_signature_bytes: usize,
    pub call_validation_steps: usize,

    pub workspace_bytes: usize,
    pub service_jobs: usize,
    pub service_retries: usize,
    pub service_cleanup_rounds: usize,
    pub service_provenance_objects: usize,
}

impl Default for CompilerRunConfig {
    fn default() -> Self {
        Self::parse(DEFAULT_POLICY).expect("checked-in compiler run policy must be valid")
    }
}

impl CompilerRunConfig {
    pub(crate) fn parse(text: &str) -> Result<Self, String> {
        if text.len() > 4096 { return Err("compiler run config exceeds 4096 bytes".into()); }
        let names = ["version", "quantum", "compile_dispatches", "link_dispatches", "bootstrap_source_bytes", "producer_source_bytes", "application_source_bytes", "service_source_bytes", "bootstrap_output_bytes", "producer_output_bytes", "application_output_bytes", "large_application_output_bytes", "bootstrap_functions", "bootstrap_fixups", "bootstrap_table_bytes", "bootstrap_aliases", "bootstrap_locals", "bootstrap_enums", "control_depth", "expression_depth", "case_labels", "control_fixups", "control_work", "workspace_bytes", "service_jobs", "service_retries", "service_cleanup_rounds", "service_provenance_objects", "call_arguments", "call_packet_bytes", "call_signature_bytes", "call_validation_steps"];
        let mut values = [None; 32];
        for line in text.lines() {
            if line.is_empty() || line.starts_with('#') { continue; }
            let (key, value) = line.split_once('=').ok_or("compiler run config: expected key=unsigned_decimal")?;
            let i = names.iter().position(|name| *name == key)
                .ok_or_else(|| format!("compiler run config: unknown key {key}"))?;
            if values[i].is_some() { return Err(format!("compiler run config: duplicate {key}")); }
            if value.is_empty() || !value.bytes().all(|b| b.is_ascii_digit()) {
                return Err(format!("compiler run config: {key} must be unsigned decimal without whitespace"));
            }
            values[i] = Some(value.parse::<usize>()
                .map_err(|_| format!("compiler run config: {key} overflows usize"))?);
        }
        if values.iter().any(Option::is_none) {
            return Err("compiler run config: all thirty-two keys are required (version=5)".into());
        }
        let [version, quantum, compile_dispatches, link_dispatches, bootstrap_source_bytes, producer_source_bytes, application_source_bytes, service_source_bytes, bootstrap_output_bytes, producer_output_bytes, application_output_bytes, large_application_output_bytes, bootstrap_functions, bootstrap_fixups, bootstrap_table_bytes, bootstrap_aliases, bootstrap_locals, bootstrap_enums, control_depth, expression_depth, case_labels, control_fixups, control_work, workspace_bytes, service_jobs, service_retries, service_cleanup_rounds, service_provenance_objects, call_arguments, call_packet_bytes, call_signature_bytes, call_validation_steps] = values.map(Option::unwrap);
        if version != 5 { return Err("compiler run config: expected version=5".into()); }
        if quantum == 0 || compile_dispatches == 0 || link_dispatches == 0 {
            return Err("compiler run config: quantum and dispatch allowances must be positive".into());
        }
        if bootstrap_source_bytes <= 8 || i64::try_from(bootstrap_source_bytes).is_err() {
            return Err("compiler run config: bootstrap_source_bytes must be in 9..=i64::MAX, including the 8-byte envelope".into());
        }
        let config = Self { quantum, compile_dispatches, link_dispatches, bootstrap_source_bytes,
            producer_source_bytes, application_source_bytes, service_source_bytes, bootstrap_output_bytes, producer_output_bytes, application_output_bytes, large_application_output_bytes, bootstrap_functions, bootstrap_fixups, bootstrap_table_bytes, bootstrap_aliases, bootstrap_locals, bootstrap_enums, control_depth, expression_depth, case_labels, control_fixups, control_work, workspace_bytes, service_jobs, service_retries, service_cleanup_rounds, service_provenance_objects, call_arguments, call_packet_bytes, call_signature_bytes, call_validation_steps };
        config.source_policy().validate()?;
        for n in [bootstrap_output_bytes,producer_output_bytes,application_output_bytes,large_application_output_bytes] {
            if n<4096 || n%4096!=0 || n>i64::MAX as usize-4095 {
                return Err("compiler output capacity must be positive page-aligned representable bytes".into());
            }
        }
        if bootstrap_table_bytes < 4096 || bootstrap_table_bytes % 4096 != 0 || bootstrap_table_bytes > 0x1000000 {
            return Err("bootstrap_table_bytes must be page aligned and fit the mapped geometry".into());
        }
        super::dev_compiler::bootstrap_tables::BootstrapTables::new(
            bootstrap_functions as u64, bootstrap_fixups as u64, bootstrap_table_bytes as u64,
        ).and_then(|t| t.structured_capacity([
            bootstrap_aliases as u64, bootstrap_locals as u64, bootstrap_enums as u64,
        ])).map_err(|_| format!("bootstrap counts must fit 1..=4096 and bootstrap_table_bytes={bootstrap_table_bytes}"))?;
        if workspace_bytes<24576 || workspace_bytes%4096!=0 || workspace_bytes>i64::MAX as usize-4095 {
            return Err("workspace_bytes must be page-aligned representable storage above the fixed prefix".into());
        }
        if service_jobs==0 || service_jobs>u32::MAX as usize || service_retries==0 || service_retries>u32::MAX as usize || service_cleanup_rounds==0
            || service_provenance_objects==0 || service_provenance_objects>u32::MAX as usize {
            return Err("service budgets must be positive and counters representable".into());
        }
        if config.control_words()[2..].iter().any(|&n| n==0 || n>i64::MAX as u64) {
            return Err("TC138 control budgets must be positive signed-representable counts".into());
        }
        if config.call_words()[1..].iter().any(|&n| n == 0 || n > i64::MAX as u64)
            || call_packet_bytes % 16 != 0 || call_signature_bytes % 8 != 0
            || call_arguments.checked_mul(32).is_none_or(|n| n > i64::MAX as usize)
        { return Err("TC144 call limits must be positive, representable and correctly aligned".into()); }
        Ok(config)
    }

    /// Request words 133..135 and 142..143; frozen with the producer profile.
    pub(crate) fn call_words(self) -> [u64;5] {
        [144, self.call_arguments as u64, self.call_packet_bytes as u64,
            self.call_signature_bytes as u64, self.call_validation_steps as u64]
    }

    pub(crate) fn control_words(self) -> [u64;8] {
        [138,1,self.control_depth as u64,self.expression_depth as u64,self.case_labels as u64,self.control_fixups as u64,self.control_work as u64,self.workspace_bytes as u64]
    }

    pub(crate) fn source_policy(self) -> CompilerSourcePolicy {
        CompilerSourcePolicy { bootstrap: self.bootstrap_source_bytes as u64,
            producer: self.producer_source_bytes as u64, application: self.application_source_bytes as u64,
            service: self.service_source_bytes as u64 }
    }

    /// Refuse before constructing or booting CC_A. This is an admission ceiling;
    /// backing is reserved separately from the checked actual source size.
    pub(crate) fn admit_bootstrap_source(self, source_bytes: usize) -> Result<u64, String> {
        let required = source_bytes.checked_add(8)
            .ok_or("bootstrap source length plus 8-byte envelope overflows usize")?;
        if required > self.bootstrap_source_bytes {
            return Err(format!("bootstrap source requires {required} bytes ({source_bytes} payload + 8 envelope), \
                bootstrap_source_bytes={} policy=ANKA_COMPILER_RUN_CONFIG", self.bootstrap_source_bytes));
        }
        Ok(self.bootstrap_source_bytes as u64)
    }

    pub(crate) fn load(path: impl AsRef<std::path::Path>) -> Result<Self, String> {
        let mut bytes = Vec::new();
        std::fs::File::open(path).map_err(|e| format!("compiler run config: {e}"))?
            .take(4097).read_to_end(&mut bytes).map_err(|e| format!("compiler run config: {e}"))?;
        Self::parse(std::str::from_utf8(&bytes).map_err(|_| "compiler run config: expected UTF-8")?)
    }

    pub(crate) fn from_environment() -> Result<Self, String> {
        match std::env::var_os("ANKA_COMPILER_RUN_CONFIG") {
            None => Ok(Self::default()),
            Some(path) if path.is_empty() => Err("ANKA_COMPILER_RUN_CONFIG must name a policy file".into()),
            Some(path) => Self::load(path),
        }
    }

    pub(crate) fn compile(self) -> DispatchBudget { DispatchBudget::new(self.quantum, self.compile_dispatches) }
    pub(crate) fn link(self) -> DispatchBudget { DispatchBudget::new(self.quantum, self.link_dispatches) }
}

/// Immutable TC137 source policy. All four ceilings include an eight-byte envelope.
/// This descriptor is sealed with the language profile and copied into Fabric custody.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub(crate) struct CompilerSourcePolicy {
    pub bootstrap: u64, pub producer: u64, pub application: u64, pub service: u64,
}
impl CompilerSourcePolicy {
    pub(crate) fn words(self) -> [u64; 6] {
        [137, 1, self.bootstrap, self.producer, self.application, self.service]
    }
    pub(crate) fn validate(self) -> Result<(), String> {
        for n in [self.bootstrap, self.producer, self.application, self.service] {
            if n <= 8 || n > i64::MAX as u64 - 4095 || usize::try_from(n).is_err() {
                return Err("compiler source ceiling must include envelope and permit checked page rounding".into());
            }
        }
        Ok(())
    }
    pub(crate) fn admit(self, ceiling: u64, payload: usize) -> Result<(), String> {
        self.validate()?;
        if ![self.bootstrap,self.producer,self.application,self.service].contains(&ceiling)
            || (payload as u64).checked_add(8).is_none_or(|n|n>ceiling) {
            return Err(format!("TC137 source requires {} payload bytes plus 8 envelope; selected ceiling={ceiling}",payload));
        }
        Ok(())
    }
    pub(crate) fn validate_preprocessing(self, output: u64) -> Result<(), String> {
        self.validate()?;
        if [self.bootstrap,self.producer,self.application,self.service].into_iter().any(|n|n-8>output) {
            return Err(format!("TC137 compiler source selection exceeds preprocessing output_bytes={output}; select coherent policies"));
        }
        Ok(())
    }
    pub(crate) fn selected() -> Result<Self,String> {
        let p=CompilerRunConfig::from_environment()?.source_policy();
        p.validate_preprocessing(super::source_bundle::PreprocessingPolicy::from_environment()?.output_bytes)?;
        Ok(p)
    }
}

/// Charge before dispatch. The final slice is shortened, never rounded up.
/// The same budget is retained across every scheduler round and transport slice.
#[derive(Debug)]
pub(crate) struct DispatchBudget {
    quantum: usize,
    limit: usize,
    remaining: usize,
    rounds: usize,
}

impl DispatchBudget {
    fn new(quantum: usize, limit: usize) -> Self {
        Self { quantum, limit, remaining: limit, rounds: 0 }
    }
    pub(crate) fn take(&mut self) -> Option<usize> {
        let n = self.quantum.min(self.remaining);
        if n == 0 { return None; }
        self.remaining -= n;
        self.rounds += 1;
        Some(n)
    }
    #[cfg(test)]
    pub(crate) fn rounds(&self) -> usize { self.rounds }
    pub(crate) fn detail(&self, phase: &str) -> String {
        format!("{phase}_dispatches={}/{} quantum={} scheduler_rounds={} policy=ANKA_COMPILER_RUN_CONFIG",
            self.limit - self.remaining, self.limit, self.quantum, self.rounds)
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn tc171_bootstrap_counts_and_byte_reservation_are_independent() {
        let profile = |functions: usize, bytes: usize| DEFAULT_POLICY.lines().map(|line| {
            if line.starts_with("bootstrap_functions=") { format!("bootstrap_functions={functions}") }
            else if line.starts_with("bootstrap_table_bytes=") { format!("bootstrap_table_bytes={bytes}") }
            else if line.starts_with("bootstrap_fixups=") { "bootstrap_fixups=4096".into() }
            else if line.starts_with("bootstrap_aliases=") { "bootstrap_aliases=256".into() }
            else if line.starts_with("bootstrap_locals=") { "bootstrap_locals=2048".into() }
            else if line.starts_with("bootstrap_enums=") { "bootstrap_enums=1024".into() }
            else { line.to_owned() }
        }).collect::<Vec<_>>().join("\n");
        let selected = CompilerRunConfig::parse(&profile(512, 344064)).unwrap();
        assert_eq!(selected.bootstrap_functions, 512);
        assert!(CompilerRunConfig::parse(&profile(512, 339968)).is_err());
        assert!(CompilerRunConfig::parse(&profile(384, 339968)).is_ok());
        assert!(CompilerRunConfig::parse(&profile(4097, 1048576)).is_err());
        assert!(CompilerRunConfig::parse(&profile(0, 1048576)).is_err());
    }

    #[test]
    fn tc144_call_policy_is_independent_exact_and_never_clamped(){
        let p=CompilerRunConfig::default();
        for (key,old,new) in [("call_arguments",p.call_arguments,2048),
            ("call_packet_bytes",p.call_packet_bytes,131072),("call_signature_bytes",p.call_signature_bytes,2097152),
            ("call_validation_steps",p.call_validation_steps,2000000)]{
            let from=format!("{key}={old}");
            let q=CompilerRunConfig::parse(&DEFAULT_POLICY.replace(&from,&format!("{key}={new}"))).unwrap();
            assert_ne!(q.call_words(),p.call_words());assert!(q.call_words().contains(&(new as u64)));
            assert_eq!(q.source_policy(),p.source_policy());assert_eq!(q.control_words(),p.control_words());
            for bad in [String::new(),format!("{key}=0"),format!("{key}=18446744073709551615")]{
                assert!(CompilerRunConfig::parse(&DEFAULT_POLICY.replace(&from,&bad)).is_err());
            }
        }
    }

    #[test]
    fn tc143_large_application_budget_is_required_and_independent() {
        let default=CompilerRunConfig::default();
        let old=format!("large_application_output_bytes={}",default.large_application_output_bytes);
        for selected in [4096usize,8*1024*1024] {
            let config=CompilerRunConfig::parse(&DEFAULT_POLICY.replace(&old,&format!("large_application_output_bytes={selected}"))).unwrap();
            assert_eq!(config.large_application_output_bytes,selected);
            assert_eq!(config.application_output_bytes,default.application_output_bytes);
            assert_eq!(config.producer_output_bytes,default.producer_output_bytes);
        }
        for replacement in ["","large_application_output_bytes=0","large_application_output_bytes=4097",
            "large_application_output_bytes=18446744073709551615"] {
            assert!(CompilerRunConfig::parse(&DEFAULT_POLICY.replace(&old,replacement)).is_err());
        }
    }

    #[test]
    fn tc135_selected_compiler_run_policy_is_valid_before_guest_bootstrap() {
        let selected = CompilerRunConfig::from_environment().expect("invalid ANKA_COMPILER_RUN_CONFIG");
        eprintln!("TC135 compiler run configuration: {selected:?}");
    }

    #[test]
    fn pp136_bootstrap_compiler_run_policy_is_strict_and_independently_configurable() {
        let p = CompilerRunConfig::default();
        assert!(p.compile_dispatches > 0 && p.link_dispatches > 0 && p.quantum > 0);
        // Keep malformed-policy fixtures independent of operator-edited defaults.
        const FIXTURE: &str = "version=5\nquantum=7\ncompile_dispatches=3\nlink_dispatches=20\nbootstrap_source_bytes=131072\nproducer_source_bytes=262144\napplication_source_bytes=1048576\nservice_source_bytes=4194304\nbootstrap_output_bytes=1048576\nproducer_output_bytes=4194304\napplication_output_bytes=1048576\nlarge_application_output_bytes=2097152\nbootstrap_functions=256\nbootstrap_fixups=4096\ncontrol_depth=256\nexpression_depth=256\ncase_labels=8192\ncontrol_fixups=32768\ncontrol_work=10000000\nbootstrap_table_bytes=1048576\nbootstrap_aliases=256\nbootstrap_locals=2048\nbootstrap_enums=1024\nworkspace_bytes=1048576\nservice_jobs=2\nservice_retries=8\nservice_cleanup_rounds=65536\nservice_provenance_objects=256\ncall_arguments=1024\ncall_packet_bytes=65536\ncall_signature_bytes=1048576\ncall_validation_steps=1000000\n";
        for bad in [FIXTURE.replace("version=5", "version=1"),
            FIXTURE.replace("version=5", ""), FIXTURE.replace("quantum=7", "quantum=0"),
            FIXTURE.replace("compile_dispatches=3", "compile_dispatches=0"),
            FIXTURE.replace("link_dispatches=20", "link_dispatches=0"),
            FIXTURE.replace("bootstrap_source_bytes=131072", ""),
            FIXTURE.replace("bootstrap_source_bytes=131072", "bootstrap_source_bytes=0"),
            FIXTURE.replace("bootstrap_source_bytes=131072", "bootstrap_source_bytes=8"),
            FIXTURE.replace("bootstrap_source_bytes=131072", "bootstrap_source_bytes=9223372036854775808"),
            format!("{FIXTURE}\nquantum=1"), format!("{FIXTURE}\nunknown=1"),
            FIXTURE.replace("quantum=7", "quantum=+1"),
            FIXTURE.replace("quantum=7", "quantum= 1"),
            FIXTURE.replace("quantum=7", "quantum=18446744073709551616"), "#".repeat(4097)] {
            assert!(CompilerRunConfig::parse(&bad).is_err(), "{bad}");
        }
        assert!(CompilerRunConfig::load("/anka-no-such-profile/compiler-run.conf").is_err());
        let custom = CompilerRunConfig::parse(FIXTURE).unwrap();
        let mut compiler = custom.compile();
        assert_eq!(compiler.take(), Some(3));
        assert_eq!(compiler.take(), None);
        let mut linker = custom.link();
        assert_eq!([linker.take(), linker.take(), linker.take(), linker.take()],
            [Some(7), Some(7), Some(6), None]);
        assert_eq!(linker.rounds(), 3);
        assert!(linker.detail("link").contains("link_dispatches=20/20"));
    }

    #[test]
    fn pp136_bootstrap_source_policy_checks_exact_envelope_and_overflow() {
        let config = CompilerRunConfig { bootstrap_source_bytes: 131072, ..CompilerRunConfig::default() };
        assert_eq!(config.admit_bootstrap_source(131064), Ok(131072));
        let error = config.admit_bootstrap_source(131065).unwrap_err();
        assert!(error.contains("requires 131073 bytes"), "{error}");
        assert!(error.contains("bootstrap_source_bytes=131072"), "{error}");
        assert!(config.admit_bootstrap_source(usize::MAX).is_err());
        let larger = CompilerRunConfig { bootstrap_source_bytes: 262144, ..config };
        assert_eq!(larger.admit_bootstrap_source(131065), Ok(262144));
    }

    #[test]
    fn tc135_tool_dispatch_budget_never_restarts_or_overflows() {
        for (quantum, limit) in [(1, 1), (7, 20), (usize::MAX, usize::MAX), (usize::MAX, 1)] {
            let mut budget = DispatchBudget::new(quantum, limit);
            let mut total = 0usize;
            while let Some(n) = budget.take() {
                assert!(n > 0 && n <= quantum);
                total = total.checked_add(n).unwrap();
                assert!(total <= limit);
            }
            assert_eq!(total, limit);
            assert_eq!(budget.take(), None);
        }
    }
}

#[cfg(test)]
mod tc137_tests {
    use super::*;
    #[test]
    fn tc137_source_policy_boundaries_coherence_and_roles() {
        let p=CompilerSourcePolicy{bootstrap:65544,producer:131080,application:1048584,service:4194312};
        assert!(p.validate_preprocessing(4194304).is_ok());
        assert!(p.validate_preprocessing(4194303).is_err());
        for cap in [p.bootstrap,p.producer,p.application,p.service] {
            assert!(p.admit(cap,(cap-8) as usize).is_ok());
            assert!(p.admit(cap,(cap-7) as usize).is_err());
            assert!(p.admit(cap,usize::MAX).is_err());
        }
        assert!(p.admit(123456,16).is_err());
        for cap in [0,8,i64::MAX as u64,u64::MAX] {
            assert!(CompilerSourcePolicy{service:cap,..p}.validate().is_err());
        }
        let mut changed=p;changed.service+=8;assert_ne!(p.words(),changed.words());
    }
    #[test]
    fn tc137_all_configuration_fields_are_required_and_bound() {
        let p=CompilerRunConfig::default();
        let lines:Vec<_>=DEFAULT_POLICY.lines().filter(|l|!l.starts_with('#')&&!l.is_empty()).collect();
        for i in 0..lines.len() {
            let without=lines.iter().enumerate().filter(|(j,_)|*j!=i).map(|(_,l)|*l).collect::<Vec<_>>().join("\n");
            assert!(CompilerRunConfig::parse(&without).is_err(),"missing {}",lines[i]);
            assert!(CompilerRunConfig::parse(&format!("{DEFAULT_POLICY}\n{}",lines[i])).is_err());
        }
        let source=p.source_policy();let shape=crate::anka64::structures::StructureLimits::from_environment().unwrap();
        let before=crate::anka64::compiler_adapter::profile_bytes_for_policy(shape,source,p,crate::anka64::os::locales::LocaleLimits::selected().unwrap(),crate::anka64::os::stdio::StdioLimits::selected().unwrap());
        let mut next=p;next.application_source_bytes+=8;
        assert_ne!(before,crate::anka64::compiler_adapter::profile_bytes_for_policy(shape,next.source_policy(),next,crate::anka64::os::locales::LocaleLimits::selected().unwrap(),crate::anka64::os::stdio::StdioLimits::selected().unwrap()));
        next=p;next.producer_output_bytes+=4096;
        assert_ne!(before,crate::anka64::compiler_adapter::profile_bytes_for_policy(shape,source,next,crate::anka64::os::locales::LocaleLimits::selected().unwrap(),crate::anka64::os::stdio::StdioLimits::selected().unwrap()));
    }
}

#[cfg(test)]
mod control_tests {
    use super::*;
    #[test]
    fn tc138_control_and_bootstrap_selections_are_required_and_bound() {
        let p=CompilerRunConfig::default();
        let shape=crate::anka64::structures::StructureLimits::default();
        let binding=|p:CompilerRunConfig|crate::anka64::compiler_adapter::profile_bytes_for_policy(shape,p.source_policy(),p,crate::anka64::os::locales::LocaleLimits::selected().unwrap(),crate::anka64::os::stdio::StdioLimits::selected().unwrap());
        for key in ["control_depth","expression_depth","case_labels","control_fixups","control_work",
            "bootstrap_table_bytes","bootstrap_aliases","bootstrap_locals","bootstrap_enums","workspace_bytes","service_jobs","service_retries","service_cleanup_rounds","service_provenance_objects"] {
            let line=DEFAULT_POLICY.lines().find(|l|l.starts_with(&format!("{key}="))).unwrap();
            assert!(CompilerRunConfig::parse(&DEFAULT_POLICY.replace(line,&format!("{key}=0"))).is_err());
            let value=line.split_once('=').unwrap().1.parse::<usize>().unwrap();
            let bigger=value+if key=="bootstrap_table_bytes" || key=="workspace_bytes" {4096}else{1};
            let next=CompilerRunConfig::parse(&DEFAULT_POLICY.replace(line,&format!("{key}={bigger}"))).unwrap();
            assert_ne!(binding(p),binding(next),"{key}");
        }
    }
}
