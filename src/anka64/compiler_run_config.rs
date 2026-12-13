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
}

impl Default for CompilerRunConfig {
    fn default() -> Self {
        Self::parse(DEFAULT_POLICY).expect("checked-in compiler run policy must be valid")
    }
}

impl CompilerRunConfig {
    pub(crate) fn parse(text: &str) -> Result<Self, String> {
        if text.len() > 4096 { return Err("compiler run config exceeds 4096 bytes".into()); }
        let names = ["version", "quantum", "compile_dispatches", "link_dispatches", "bootstrap_source_bytes"];
        let mut values = [None; 5];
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
            return Err("compiler run config: all five keys are required (version=2)".into());
        }
        let [version, quantum, compile_dispatches, link_dispatches, bootstrap_source_bytes] = values.map(Option::unwrap);
        if version != 2 { return Err("compiler run config: expected version=2".into()); }
        if quantum == 0 || compile_dispatches == 0 || link_dispatches == 0 {
            return Err("compiler run config: quantum and dispatch allowances must be positive".into());
        }
        if bootstrap_source_bytes <= 8 || i64::try_from(bootstrap_source_bytes).is_err() {
            return Err("compiler run config: bootstrap_source_bytes must be in 9..=i64::MAX, including the 8-byte envelope".into());
        }
        Ok(Self { quantum, compile_dispatches, link_dispatches, bootstrap_source_bytes })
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
    fn tc135_selected_compiler_run_policy_is_valid_before_guest_bootstrap() {
        let selected = CompilerRunConfig::from_environment().expect("invalid ANKA_COMPILER_RUN_CONFIG");
        eprintln!("TC135 compiler run configuration: {selected:?}");
    }

    #[test]
    fn pp136_bootstrap_compiler_run_policy_is_strict_and_independently_configurable() {
        let p = CompilerRunConfig::default();
        assert!(p.compile_dispatches > 0 && p.link_dispatches > 0 && p.quantum > 0);
        // Keep malformed-policy fixtures independent of operator-edited defaults.
        const FIXTURE: &str = "version=2\nquantum=7\ncompile_dispatches=3\nlink_dispatches=20\nbootstrap_source_bytes=131072\n";
        for bad in [FIXTURE.replace("version=2", "version=1"),
            FIXTURE.replace("version=2", ""), FIXTURE.replace("quantum=7", "quantum=0"),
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
