//! IE110 bounded owner and hosted candidate observations. No public publication
//! endpoint, caller-supplied verdicts, local-disk freshness or boot authority.
#![allow(dead_code)] // Reference transitions await concrete trusted providers.
mod types;
mod owner;
#[cfg(unix)] pub(in crate::anka64) mod setup_bridge;
#[cfg(unix)] mod hosted;
#[cfg(unix)] mod provider;
struct Report { reason: &'static str, candidate: bool, identity: bool, remaining: u64 }
impl Report {
    fn denied(reason: &'static str) -> Self { Self { reason,candidate:false,identity:false,remaining:0 } }
    fn print(&self) {
        println!("{{\"schema\":1,\"status\":\"not_enrolled\",\"reason\":\"{}\",\"candidate_observed\":{},\"identity_observed\":{},\"remaining_work\":{},\"missing_suppliers\":[\"authenticated_installation_authority\",\"local_enrollment_entitlement\",\"independent_record_provider\"],\"published\":false,\"boot_authorized\":false,\"attempt_consumed\":false,\"live_admission\":false}}",
            self.reason,self.candidate,self.identity,self.remaining);
    }
}
pub fn command(args: &[String]) -> i32 {
    if args.len() == 1 && args[0] == "--help" {
        println!("Usage: anka installation-enrollment --candidate ABSOLUTE_PRIVATE_JSON --candidate-sha256 TRUSTED_SHA256 --python ABSOLUTE_PYTHON\n\
            Bounded read-only candidate, file, key-custody and identity observations.\n\
            Exit 1: not enrolled; production authority/record providers are unavailable.\n\
            No publication, key generation, journal write, boot grant or attempt consumption.\n\
            Pins require a trusted launcher; they cannot authenticate their own root.");
        return 0;
    }
    #[cfg(unix)]
    if let Some(options) = hosted::Options::parse(args) {
        hosted::run(options).print(); return 1;
    }
    Report::denied("arguments_or_platform").print(); 2
}

/// Explicit acceptance boundary; never registers the production enrollment command.
pub fn provider_command(args: &[String]) -> i32 {
    #[cfg(unix)] { provider::command(args) }
    #[cfg(not(unix))] { let _=args; eprintln!("EP110 acceptance requires a supported hosted platform"); 2 }
}
