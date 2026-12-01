//! BR110 hosted dependency diagnostics. Public entry point only; no boot,
//! execute, local grant, storage mutation, enrollment or attempt-consumption API.
//! The launcher, OS, Python startup and authenticated manifest are the trust root.
//! Production suppliers for roles 10-12 remain unavailable and must deny.
mod owner;
#[cfg(unix)]
pub(super) mod hosted;

const ROLES: [&str; 12] = ["runtime", "helpers", "crypto", "clocks", "entropy",
    "credentials", "local_policy", "network_tls", "external_identity",
    "artifact_service", "attempt_service", "persistent_recovery"];

/// Only fixed vocabulary crosses stdout; input paths, keys and tokens never do.
struct Report { rows: [&'static str; 12], reason: &'static str, remaining: u64 }
impl Report {
    fn denied(reason: &'static str) -> Self {
        let mut rows = ["not_checked"; 12];
        rows[9..].fill("unsupported_supplier");
        Self { rows, reason, remaining: 0 }
    }
    fn print(&self) {
        print!("{{\"schema\":1,\"status\":\"not_ready\",\"reason\":\"{}\",\"remaining_work\":{},\"roles\":[", self.reason, self.remaining);
        for (i, (role, status)) in ROLES.iter().zip(self.rows).enumerate() {
            if i != 0 { print!(","); }
            print!("{{\"role\":\"{}\",\"status\":\"{}\"}}", role, status);
        }
        println!("],\"live_admission\":false,\"boot_authorized\":false,\"attempt_consumed\":false}}");
    }
}

pub fn command(args: &[String]) -> i32 {
    if args.len() == 1 && args[0] == "--help" {
        println!("Usage: anka boot-readiness --manifest ABSOLUTE_PRIVATE_JSON --manifest-sha256 TRUSTED_SHA256 --python ABSOLUTE_PYTHON\n\
            Read-only hosted dependency diagnostics; exit 1 means not ready.\n\
            The manifest pin must come from the trusted installation/launcher.\n\
            Roles 10-12 have no production readiness suppliers in this slice.\n\
            No guest execution, Keycloak administration or boot-attempt consumption.");
        return 0;
    }
    #[cfg(unix)]
    if let Some(options) = hosted::Options::parse(args) {
        hosted::run(options).print();
        return 1; // This shipped profile cannot claim complete readiness.
    }
    Report::denied("arguments_or_platform").print();
    2
}
