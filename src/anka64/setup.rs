//! SU110 preparation and SU111 hosted browser sign-in. Neither grants authority.
use std::path::{Path, PathBuf};

#[cfg(unix)]
mod hosted {
    use super::*;
    use crate::anka64::boot_readiness::hosted::{capture, capture_dialogue, Signals};
    use std::io::Read;
    use std::os::unix::ffi::OsStrExt;
    use std::process::Command;
    use std::time::{Duration, Instant};
    const BOOTSTRAP: &str = include_str!("../../scripts/setup/bootstrap.py");
    const SOURCES: [&str; 13] = [
        include_str!("../../scripts/keycloak/preflight.py"),
        include_str!("../../scripts/setup/hosted.py"),
        include_str!("../../scripts/setup/login.py"),
        include_str!("../../scripts/setup/issuance.py"),
        include_str!("../../scripts/setup/credential.py"),
        include_str!("../../scripts/setup/enrollment.py"),
        include_str!("../../scripts/enrollment_provider/common.py"),
        include_str!("../../scripts/setup/local_permit.py"),
        include_str!("../../scripts/setup/checkpoint.py"),
        include_str!("../../scripts/setup/publication.py"),
        include_str!("../../scripts/setup/handoff.py"),
        include_str!("../../scripts/setup/holder_login.py"),
        include_str!("../../scripts/setup/enrollment_pipe.py"),
    ];
    fn hex(source: &str) -> String {
        use std::fmt::Write;
        let mut value = String::with_capacity(source.len()*2);
        for b in source.as_bytes() { write!(&mut value, "{b:02x}").unwrap(); }
        value
    }
    const PAYLOAD: usize = 112;
    pub(super) struct Options { pub directory: PathBuf, python: PathBuf, openssl: PathBuf, mode: u8, pub json: bool }
    fn executable(names: &[&str]) -> Option<PathBuf> {
        names.iter().map(PathBuf::from).find(|p| p.is_file()).and_then(|p| p.canonicalize().ok())
    }
    pub(super) fn default_directory() -> Option<PathBuf> {
        let home = PathBuf::from(std::env::var_os("HOME")?);
        if !home.is_absolute() { return None; }
        #[cfg(target_os="macos")] let suffix = "Library/Application Support/Anka64";
        #[cfg(not(target_os="macos"))] let suffix = ".local/share/anka64";
        Some(home.join(suffix))
    }
    impl Options {
        pub fn parse(args: &[String]) -> Option<Self> {
            let mut directory = None; let mut python = None; let mut openssl = None;
            let mut mode = 0; let mut json = false; let mut i = 0;
            if let Some(first) = args.first() {
                match first.as_str() { "status" => {mode=1; i=1;}, "login" => {mode=2; i=1;}, "enroll" => {mode=3; i=1;}, "reconcile" => {mode=4; i=1;}, "handoff" => {mode=5; i=1;}, _=>{} }
            }
            while i < args.len() {
                match args[i].as_str() {
                    "--json" if !json => { json = true; i += 1; }
                    "--directory" | "--python" | "--openssl" => {
                        let key = args[i].as_str(); let value = args.get(i+1)?;
                        if value.is_empty() || value.len() > 4096 || value.as_bytes().contains(&0) { return None; }
                        let mut path = PathBuf::from(value);
                        if !path.is_absolute() {
                            if key != "--directory" { return None; }
                            path = std::env::current_dir().ok()?.join(path);
                        }
                        let slot = match key { "--directory" => &mut directory, "--python" => &mut python, _ => &mut openssl };
                        if slot.is_some() { return None; } *slot = Some(path); i += 2;
                    }
                    _ => return None,
                }
            }
            Some(Self { directory: directory.or_else(default_directory)?,
                python: python.or_else(|| executable(&["/usr/bin/python3", "/usr/local/bin/python3", "/opt/homebrew/bin/python3"]))?,
                openssl: openssl.or_else(|| executable(&["/usr/bin/openssl", "/bin/openssl", "/opt/homebrew/bin/openssl"]))?, mode, json })
        }
    }
    fn request(o: &Options, runtime: &Path, nonce: [u8;32]) -> Result<Vec<u8>, ()> {
        if nonce == [0;32] { return Err(()); }
        let mut raw = b"SU110Q1\0".to_vec(); raw.extend(nonce); raw.push(o.mode);
        for path in [o.directory.as_path(), runtime, o.openssl.as_path()] {
            let bytes = path.as_os_str().as_bytes();
            if !path.is_absolute() || bytes.is_empty() || bytes.len() > 4096 || bytes.contains(&0) { return Err(()); }
            raw.extend((bytes.len() as u32).to_le_bytes()); raw.extend(bytes);
        }
        if raw.len() > 10000 { return Err(()); } Ok(raw)
    }
    #[derive(Debug, PartialEq, Eq)]
    pub(super) struct Evidence { pub status: u64, pub reason: u64 }
    fn decode(request: &[u8], raw: &[u8]) -> Result<Evidence, ()> {
        if raw.len() != 8 + request.len() + PAYLOAD || &raw[..8] != b"SU110R1\0" || &raw[8..8+request.len()] != request { return Err(()); }
        let p = &raw[8+request.len()..];
        let status = u64::from_le_bytes(p[..8].try_into().unwrap());
        let reason = u64::from_le_bytes(p[8..16].try_into().unwrap());
        if status == 0 {
            if !(1..=18).contains(&reason) || p[16..].iter().any(|x| *x != 0) { return Err(()); }
        } else if !(1..=12).contains(&status) || reason != 0 || p[16..].chunks(32).any(|x| x.iter().all(|b| *b == 0)) { return Err(()); }
        Ok(Evidence {status, reason})
    }
    pub(super) fn run(o: &Options) -> Result<Evidence, ()> {
        let _signals = Signals::install()?;
        let deadline = Instant::now()+Duration::from_secs(if o.mode>=2 {360} else {75});
        let runtime = std::env::current_exe().and_then(|p| p.canonicalize()).map_err(|_| ())?;
        let mut nonce = [0;32]; std::fs::File::open("/dev/urandom").and_then(|mut f| f.read_exact(&mut nonce)).map_err(|_| ())?;
        let raw = request(o, &runtime, nonce)?;
        let mut command = Command::new(&o.python);
        command.env_clear().env("PATH", "/usr/bin:/bin:/usr/sbin:/sbin").env("OPENSSL_CONF", "/dev/null")
            .arg("-I").arg("-B").arg("-c").arg(BOOTSTRAP);
        if o.mode==5 {command.arg("--private-setup-pipe-v1");}
        command.arg("--source-text-v1");
        for source in SOURCES { command.arg(source); }
        // Desktop session routing for the system browser; no proxy, BROWSER,
        // PYTHONPATH or trust override is inherited.
        for key in ["HOME", "DISPLAY", "WAYLAND_DISPLAY", "XDG_RUNTIME_DIR", "DBUS_SESSION_BUS_ADDRESS"] {
            if let Some(value) = std::env::var_os(key) { command.env(key, value); }
        }
        let reply = if o.mode==5 {
            use crate::anka64::installation_enrollment::setup_bridge::Exchange;
            let mut exchange=Exchange::new(nonce)?;
            capture_dialogue(command,&raw,deadline,|frame| {
                if frame.starts_with(b"SU110R1\0") {
                    let result=decode(&raw,frame)?;
                    if result.status!=0 && (!matches!(result.status,9|10|11|12) || !exchange.complete() || (result.status>=10)!=exchange.permit_checked() || (result.status>=11)!=exchange.checkpoint_checked() || (result.status==12)!=exchange.published()) {return Err(());}
                    Ok(None)
                } else {let answer=exchange.packet(frame)?;Ok(Some((answer,exchange.complete())))}
            })?
        } else {capture(command, &raw, 8+raw.len()+PAYLOAD, deadline)?};
        if Instant::now() >= deadline { return Err(()); }
        let value = decode(&raw, &reply)?;
        let wrong_mode = match o.mode {
            0 => !matches!(value.status, 1 | 2),
            1 => value.status != 3,
            2 => value.status != 4,
            3 => value.status != 5,
            4 => !matches!(value.status, 6 | 7 | 8),
            5 => !matches!(value.status,9|10|11|12),
            _ => true,
        };
        if value.status != 0 && wrong_mode { return Err(()); }
        Ok(value)
    }
    #[cfg(test)]
    mod tests {
        use super::*;
        fn fixture() -> (Vec<u8>, Vec<u8>) {
            let q=b"bound setup request".to_vec(); let mut r=b"SU110R1\0".to_vec(); r.extend(&q);
            r.extend(1u64.to_le_bytes()); r.extend(0u64.to_le_bytes()); r.extend([42;96]); (q,r)
        }
        #[test] fn su110_reply_and_every_truncation() {
            let(q,r)=fixture(); assert_eq!(decode(&q,&r).unwrap().status,1);
            for n in 0..r.len() { assert!(decode(&q,&r[..n]).is_err()); }
            let mut tail=r;tail.push(0);assert!(decode(&q,&tail).is_err());
        }
        #[test] fn su110_echo_and_reserved_status() {
            let(q,mut r)=fixture();
            r[8]^=1;assert!(decode(&q,&r).is_err());r[8]^=1;
            let at=8+q.len();
            // SU116 assigned status 12 to committed enrollment. Decoding its
            // shape is not authorization: run() also requires the exact private
            // exchange's published state and the handoff command mode.
            r[at..at+8].copy_from_slice(&12u64.to_le_bytes());
            assert_eq!(decode(&q,&r).unwrap().status,12);
            for status in [13u64,255,256,u64::MAX] {
                r[at..at+8].copy_from_slice(&status.to_le_bytes());
                assert!(decode(&q,&r).is_err());
            }
        }
        #[test] fn su110_denial_never_carries_identity() {
            let(q,mut r)=fixture();let at=8+q.len();r[at]=0;r[at+8]=3;assert!(decode(&q,&r).is_err());r[at+16..].fill(0);assert_eq!(decode(&q,&r).unwrap().reason,3);
        }
        #[test] fn su110_prepared_reply_requires_all_full_digests() {
            let(q,r)=fixture();for at in [16,48,80] {let mut bad=r.clone();bad[8+q.len()+at..8+q.len()+at+32].fill(0);assert!(decode(&q,&bad).is_err());}
        }
        #[test] fn su110_options_deny_unknown_and_duplicate_arguments() {
            for args in [vec!["--enrolled"],vec!["--directory","/a","--directory","/b"],vec!["--python","relative"],vec!["--json","--json"]] {
                assert!(Options::parse(&args.iter().map(|x|x.to_string()).collect::<Vec<_>>()).is_none());
            }
        }
        #[test] fn su111_login_options_and_no_trust_override() {
            let args=vec!["login".into(),"--directory".into(),"/private/setup".into(),"--json".into(),"--python".into(),"/usr/bin/python3".into(),"--openssl".into(),"/usr/bin/openssl".into()];
            let o=Options::parse(&args).unwrap(); assert_eq!(o.mode,2);
            assert_eq!(request(&o,Path::new("/runtime"),[1;32]).unwrap()[40],2);
            assert!(Options::parse(&["login".into(),"--deployment".into(),"/tmp/untrusted".into()]).is_none());
        }
        #[test] fn su111_embedded_sources_and_authenticated_reply() {
            assert!(SOURCES.iter().all(|s|s.len()*2<100_000));
            let(q,mut r)=fixture();r[8+q.len()]=4;
            assert_eq!(decode(&q,&r).unwrap().status,4);
            r[8+q.len()+8]=1;assert!(decode(&q,&r).is_err());
        }
        #[test] fn su112_modes_and_candidate_replies_remain_distinct() {
            for (name,mode) in [("enroll",3),("reconcile",4)] {
                let args=vec![name.into(),"--directory".into(),"/private/setup".into(),"--python".into(),"/usr/bin/python3".into(),"--openssl".into(),"/usr/bin/openssl".into()];
                let o=Options::parse(&args).unwrap(); assert_eq!(o.mode,mode);
                assert_eq!(request(&o,Path::new("/runtime"),[1;32]).unwrap()[40],mode);
                assert!(Options::parse(&[name.into(),"--issuer".into(),"https://untrusted".into()]).is_none());
            }
            let(q,r)=fixture();
            for status in 5..=8 { let mut v=r.clone();v[8+q.len()]=status;assert_eq!(decode(&q,&v).unwrap().status,status as u64); }
        }
        #[test] fn su113_private_handoff_has_no_public_authority_options() {
            assert_eq!(SOURCES.len(),13);
            assert!(SOURCES[10].contains("class Proposal:"));
            assert!(SOURCES[10].contains("source._handoff_window"));
            for args in [vec!["handoff","--token","saved"],vec!["enroll","--token","saved"],vec!["enroll","--handoff","saved"],vec!["enroll","--provider","saved"]] {
                assert!(Options::parse(&args.iter().map(|s|s.to_string()).collect::<Vec<_>>()).is_none());
            }
        }
        #[test] fn su113_registered_handoff_mode_is_not_enrollment() {
            let args = vec!["handoff".into(), "--directory".into(), "/private/setup".into(),
                "--python".into(), "/usr/bin/python3".into(), "--openssl".into(), "/usr/bin/openssl".into()];
            let o = Options::parse(&args).unwrap();
            assert_eq!(o.mode, 5);
            assert_eq!(request(&o, Path::new("/runtime"), [1;32]).unwrap()[40], 5);
            let (q, mut r) = fixture(); r[8+q.len()] = 9;
            assert_eq!(decode(&q, &r).unwrap().status, 9);
            let mut permitted=r.clone();permitted[8+q.len()]=10;
            assert_eq!(decode(&q,&permitted).unwrap().status,10);
            permitted[8+q.len()]=11;assert_eq!(decode(&q,&permitted).unwrap().status,11);
            for n in 0..r.len() { assert!(decode(&q, &r[..n]).is_err()); }
            r.push(0); assert!(decode(&q, &r).is_err());
        }
        #[test] fn su110_request_refuses_zero_nonce() {
            let o=Options{directory:"/private/setup".into(),python:"/usr/bin/python3".into(),openssl:"/usr/bin/openssl".into(),mode:0,json:false};
            assert!(request(&o,Path::new("/runtime"),[1;32]).is_ok());assert!(request(&o,Path::new("/runtime"),[0;32]).is_err());
        }
    }
}

fn help() {
    println!("Usage: anka setup [status | login | enroll | reconcile | handoff] [--directory PATH] [--json] [--python ABSOLUTE_PATH] [--openssl ABSOLUTE_PATH]\n\
        Prepare one private hosted installation key and certificate request.\n\
        Defaults to your user installation directory; existing state is inspected, never overwritten.\n\
        login uses the operator-installed deployment and your browser (PKCE); no token files.\n\
        enroll performs fresh login and selected reference issuance; reconcile reads a retained outcome with fresh login.\n\
        handoff uses the live Rust owner, signed local permit and selected provider to commit enrollment.\n\
        status is offline and read-only. An issuance intent is never an instruction to retry.\n\
        Local preparation reports prepared_not_enrolled; login reports authenticated_not_enrolled. Both remain unenrolled.\n\
        Exit 0: exact enrollment committed. Exit 3: setup incomplete. Exit 1: refused or unavailable.");
}
fn reason(code: u64) -> &'static str {
    match code {1=>"unsafe_path",2=>"invalid_state",3=>"unfinished_setup",4=>"dependency_unavailable",5=>"key_or_csr_check_failed",6=>"input_changed",7=>"io_or_dependency_failure",8=>"runtime_changed",9=>"unsafe_file",10=>"arguments_rejected",11=>"deployment_untrusted_or_changed",12=>"browser_unavailable",13=>"login_callback_rejected",14=>"login_cancelled",15=>"login_identity_rejected",16=>"login_busy",17=>"issuer_selection_or_binding_rejected",18=>"issuance_closed_or_not_authorized",_=>"supervisor_failed"}
}
pub fn command(args: &[String]) -> i32 {
    if args.len()==1 && args[0]=="--help" {help();return 0;}
    #[cfg(unix)] {
        if let Some(o)=hosted::Options::parse(args) {
            let result=hosted::run(&o); let (status, why)=match result {Ok(e)=>(e.status,reason(e.reason)),Err(())=>(0,"supervisor_failed")};
            let label=match status {0=>"refused",4=>"authenticated_not_enrolled",5=>"credential_candidate_not_enrolled",6=>"issuer_outcome_retained",7=>"issuer_reservation_fenced",8=>"issuer_outcome_unknown",9=>"handoff_checked_not_enrolled",10=>"local_permit_checked_not_enrolled",11=>"provider_checkpoint_checked_not_enrolled",12=>"enrolled",_=>"prepared_not_enrolled"};
            if o.json {
                println!("{{\"schema\":1,\"status\":\"{label}\",\"reason\":\"{}\",\"login_verified\":{},\"enrolled\":{},\"boot_authorized\":false,\"attempt_consumed\":false,\"live_admission\":false}}",if status==0 {why} else if status==12 {"enrollment_committed"} else if status==11 {"provider_action_approval_unavailable"} else if status==10 {"provider_checkpoint_unavailable"} else if status==9 {"local_enrollment_authority_unavailable"} else {"production_suppliers_unavailable"}, status>=4,status==12);
            } else if status==0 {
                eprintln!("Setup stopped: {why}. Existing installation material was not intentionally replaced. Preserve incomplete state for inspection.");
            } else if status==12 {
                println!("Installation enrolled: the provider committed the exact live setup record. No boot attempt was consumed. See SETUP.md for the boot workflow.");
            } else if status>=5 {
                println!("Setup result: {label}. No enrollment publication, boot attempt or live admission occurred. Preserve the private installation directory; do not replay an issuance intent. See SETUP.md.");
            } else if status==4 {
                println!("Personal sign-in verified for this setup attempt. Credentials were discarded.\nThis sign-in alone does NOT enroll or boot-authorize the machine. Continue with the operator-prepared setup handoff. See KEYCLOAK_DEPLOYMENT.md.");
            } else {
                println!("Local installation identity {} at {}.\nThis preparation alone does NOT enroll or boot-authorize the machine.\nNext: follow SETUP.md for the operator-prepared live enrollment handoff and hosted boot.\nNo Keycloak realm, client or token was created. See SETUP.md.",if status==1 {"prepared"} else {"verified"},o.directory.display());
            }
            return if status==0 {1} else if status==12 {0} else {3};
        }
    }
    eprintln!("Setup arguments, hosted platform or Python/OpenSSL dependencies are unavailable. Use anka setup --help."); 1
}

/// Hosted boot consumes independently retained authority before guest execution.
pub fn boot_command(args:&[String])->i32 {
    #[cfg(any(target_os="linux",target_os="macos"))]
    {return crate::anka64::hosted_boot::command(args);}
    #[cfg(not(any(target_os="linux",target_os="macos")))]
    {let _=args;eprintln!("Hosted boot requires Linux or macOS.");1}
}
pub fn boot_image_command(args:&[String])->i32 {
    #[cfg(any(target_os="linux",target_os="macos"))]
    {return crate::anka64::hosted_boot::image_command(args);}
    #[cfg(not(any(target_os="linux",target_os="macos")))]
    {let _=args;eprintln!("Hosted image preparation requires Linux or macOS.");1}
}
