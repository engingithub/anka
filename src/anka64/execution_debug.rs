//! Opt-in diagnostics for host-driven guest tests. No guest authority is added.
use std::time::{Duration, Instant};
use super::os::Kernel;

#[derive(Clone, Copy, Debug)]
struct Policy {
    enabled: bool,
    interval: Duration,
    timeout: Option<Duration>,
}

impl Policy {
    fn read(mut get: impl FnMut(&str) -> Result<Option<String>, String>) -> Result<Self, String> {
        let enabled = match get("ANKA_EXECUTION_DEBUG")?.as_deref() {
            None | Some("0") => false,
            Some("1") => true,
            _ => return Err("ANKA_EXECUTION_DEBUG must be 0 or 1".into()),
        };
        let mut seconds = |key: &str, default: u64| -> Result<u64, String> {
            match get(key)? {
                None => Ok(default),
                Some(s) if !s.is_empty() && s.bytes().all(|b| b.is_ascii_digit()) =>
                    s.parse::<u64>().map_err(|_| format!("{key} is too large")),
                _ => Err(format!("{key} must be a nonnegative integer in seconds")),
            }
        };
        let interval = seconds("ANKA_DEBUG_INTERVAL_SECS", 5)?;
        if interval == 0 { return Err("ANKA_DEBUG_INTERVAL_SECS must be positive".into()); }
        let timeout = seconds("ANKA_DEBUG_TIMEOUT_SECS", 300)?;
        Ok(Self { enabled, interval: Duration::from_secs(interval),
            timeout: (timeout != 0).then(|| Duration::from_secs(timeout)) })
    }
    fn decision(self, elapsed: Duration, last: Duration) -> (bool, bool) {
        let expired = self.enabled && self.timeout.is_some_and(|limit| elapsed >= limit);
        (self.enabled && (expired || elapsed.saturating_sub(last) >= self.interval), expired)
    }
}

/// Poll between bounded scheduler rounds, never from inside the emulated ISA.
/// A separate host-process watchdog handles stalls that do not return here.
pub(crate) struct ExecutionDebug {
    phase: &'static str,
    policy: Policy,
    started: Instant,
    last: Duration,
    timed_out: bool,
}

impl ExecutionDebug {
    pub(crate) fn new(phase: &'static str) -> Result<Self, String> {
        let policy = Policy::read(|key| match std::env::var(key) {
            Ok(value) => Ok(Some(value)),
            Err(std::env::VarError::NotPresent) => Ok(None),
            Err(_) => Err(format!("{key} is not valid Unicode")),
        })?;
        if policy.enabled {
            eprintln!("[DEBUG guest] phase={phase} begin interval={:?} timeout={:?}",
                policy.interval, policy.timeout);
        }
        Ok(Self { phase, policy, started: Instant::now(), last: Duration::ZERO, timed_out: false })
    }
    pub(crate) fn enabled(&self) -> bool { self.policy.enabled }

    pub(crate) fn check(&mut self, kernel: &Kernel, rounds: usize,
        detail: impl FnOnce() -> String) -> Result<(), String> {
        if !self.enabled() { return Ok(()); }
        let elapsed = self.started.elapsed();
        let (report, expired) = self.policy.decision(elapsed, self.last);
        if !report { return Ok(()); }
        self.last = elapsed;
        eprintln!("[DEBUG guest] phase={} elapsed={:.3}s scheduler_rounds={rounds} {}",
            self.phase, elapsed.as_secs_f64(), detail());
        let (retained, next_id) = kernel.fabric.diagnostic_transaction_counts();
        eprintln!("[DEBUG guest] phase={} trace_retained={retained} next_transaction_id={next_id}", self.phase);
        for (slot, process) in kernel.processes.iter().enumerate() {
            let (frames, locals) = process.core.diagnostic_frame_usage();
            eprintln!("[DEBUG guest] phase={} slot={slot} pid={} state={:?} pc={:#x} frames={frames} locals={locals} result={:?}",
                self.phase, process.pid, process.state, process.core.pc, process.result);
            if let Some([identity, position]) = process.core.diagnostic_pointer_words(2) {
                eprintln!("[DEBUG guest] phase={} slot={slot} captured_r2_pointer={identity:#x} byte_offset={position}", self.phase);
            }
            if expired { process.core.diagnostic_compiler_frames(); }
        }
        if expired {
            self.timed_out = true;
            let message = format!("phase={} exceeded ANKA_DEBUG_TIMEOUT_SECS={} after {:.3}s; see preceding process/frame diagnostics",
                self.phase, self.policy.timeout.unwrap().as_secs(), elapsed.as_secs_f64());
            eprintln!("[DEBUG guest] TIMEOUT {message}");
            Err(message)
        } else { Ok(()) }
    }
}

impl Drop for ExecutionDebug {
    fn drop(&mut self) {
        if self.enabled() {
            // This is a scope exit, not a claim that the operation succeeded.
            eprintln!("[DEBUG guest] phase={} scope-ended elapsed={:.3}s timed_out={}",
                self.phase, self.started.elapsed().as_secs_f64(), self.timed_out);
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    fn policy(values: &[(&str, &str)]) -> Result<Policy, String> {
        Policy::read(|key| Ok(values.iter().find(|(k, _)| *k == key).map(|(_, v)| (*v).into())))
    }
    #[test]
    fn tc134_debug_deadline_and_cadence_are_independent() {
        let p = policy(&[("ANKA_EXECUTION_DEBUG", "1"), ("ANKA_DEBUG_INTERVAL_SECS", "10"),
            ("ANKA_DEBUG_TIMEOUT_SECS", "3")]).unwrap();
        assert_eq!(p.decision(Duration::from_secs(2), Duration::ZERO), (false, false));
        assert_eq!(p.decision(Duration::from_secs(3), Duration::ZERO), (true, true));
        let p = policy(&[("ANKA_EXECUTION_DEBUG", "1"), ("ANKA_DEBUG_TIMEOUT_SECS", "0")]).unwrap();
        assert_eq!(p.decision(Duration::from_secs(5), Duration::ZERO), (true, false));
        assert_eq!(p.decision(Duration::from_secs(6), Duration::from_secs(5)), (false, false));
        assert_eq!(p.decision(Duration::from_secs(9000), Duration::ZERO), (true, false));
        let p = policy(&[]).unwrap();
        assert_eq!(p.decision(Duration::from_secs(9000), Duration::ZERO), (false, false));
    }
    #[test]
    fn tc134_debug_policy_rejects_invalid_configuration() {
        for (key, value) in [("ANKA_EXECUTION_DEBUG", "yes"), ("ANKA_DEBUG_INTERVAL_SECS", "0"),
            ("ANKA_DEBUG_TIMEOUT_SECS", "-1"), ("ANKA_DEBUG_TIMEOUT_SECS", ""),
            ("ANKA_DEBUG_TIMEOUT_SECS", "18446744073709551616")] {
            assert!(policy(&[(key, value)]).is_err(), "{key}={value}");
        }
    }
    #[test]
    fn tc134_debug_timeout_returns_phase_diagnostic() {
        let mut watch = ExecutionDebug { phase: "timeout-regression", policy:
            policy(&[("ANKA_EXECUTION_DEBUG", "1"), ("ANKA_DEBUG_TIMEOUT_SECS", "1")]).unwrap(),
            started: Instant::now().checked_sub(Duration::from_secs(2)).unwrap(),
            last: Duration::ZERO, timed_out: false };
        let kernel = Kernel::new(super::super::fabric::Fabric::new(0));
        let error = watch.check(&kernel, 7, || "test cursor=9".into()).unwrap_err();
        assert!(error.contains("timeout-regression"));
        assert!(watch.timed_out);
    }
}
