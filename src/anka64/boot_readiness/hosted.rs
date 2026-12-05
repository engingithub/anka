use super::{owner::{Config, Digest, Now, Owner, Query}, Report};
use std::io::{Read, Write};
use std::os::fd::AsRawFd;
use std::os::unix::{ffi::OsStrExt, process::CommandExt};
use std::path::{Path, PathBuf};
use std::process::{Child, Command, Stdio};
use std::sync::atomic::{AtomicBool, Ordering};
use std::time::{Duration, Instant, SystemTime, UNIX_EPOCH};

const PAYLOAD: usize = 536;
const REQUEST_LIMIT: usize = 10000;
const WORKER: &str = include_str!("../../../scripts/boot/readiness.py");
const PREFLIGHT: &str = include_str!("../../../scripts/keycloak/preflight.py");

// Cooperative CLI cancellation. SIGKILL/host loss cannot run cleanup; this
// diagnostic never leaves durable permission or attempt state to recover.
static CANCELLED: AtomicBool = AtomicBool::new(false);
static RUNNING: AtomicBool = AtomicBool::new(false);
extern "C" fn cancel_signal(_: libc::c_int) { CANCELLED.store(true, Ordering::SeqCst); }
pub(in crate::anka64) struct Signals { int: libc::sigaction, term: libc::sigaction }
impl Signals {
    pub(in crate::anka64) fn install() -> Result<Self, ()> {
        if RUNNING.compare_exchange(false, true, Ordering::SeqCst, Ordering::SeqCst).is_err() { return Err(()); }
        CANCELLED.store(false, Ordering::SeqCst);
        unsafe {
            let mut action: libc::sigaction = std::mem::zeroed();
            action.sa_sigaction = cancel_signal as *const () as usize;
            libc::sigemptyset(&mut action.sa_mask);
            let mut int: libc::sigaction = std::mem::zeroed();
            let mut term: libc::sigaction = std::mem::zeroed();
            if libc::sigaction(libc::SIGINT, &action, &mut int) != 0 {
                RUNNING.store(false, Ordering::SeqCst); return Err(());
            }
            if libc::sigaction(libc::SIGTERM, &action, &mut term) != 0 {
                libc::sigaction(libc::SIGINT, &int, std::ptr::null_mut());
                RUNNING.store(false, Ordering::SeqCst); return Err(());
            }
            Ok(Self { int, term })
        }
    }
}
impl Drop for Signals {
    fn drop(&mut self) {
        unsafe {
            libc::sigaction(libc::SIGINT, &self.int, std::ptr::null_mut());
            libc::sigaction(libc::SIGTERM, &self.term, std::ptr::null_mut());
        }
        CANCELLED.store(false, Ordering::SeqCst);
        RUNNING.store(false, Ordering::SeqCst);
    }
}

pub(super) struct Options { manifest: PathBuf, pin: Digest, python: PathBuf }
impl Options {
    pub fn parse(args: &[String]) -> Option<Self> {
        if args.len() != 6 || args[0] != "--manifest" || args[2] != "--manifest-sha256" ||
            args[4] != "--python" { return None; }
        let manifest = PathBuf::from(&args[1]);
        let python = PathBuf::from(&args[5]);
        if !manifest.is_absolute() || !python.is_absolute() || args[1].len() > 4096 ||
            args[5].len() > 4096 { return None; }
        let text = args[3].as_bytes();
        if text.len() != 64 || !text.iter().all(|b| b.is_ascii_digit() || (b'a'..=b'f').contains(b)) {
            return None;
        }
        let mut pin = [0; 32];
        for (i, out) in pin.iter_mut().enumerate() {
            *out = u8::from_str_radix(&args[3][i*2..i*2+2], 16).ok()?;
        }
        if pin == [0; 32] { return None; }
        Some(Self { manifest, pin, python })
    }
}
fn now(start: Instant) -> Result<Now, ()> {
    let wall = SystemTime::now().duration_since(UNIX_EPOCH).map_err(|_| ())?.as_secs();
    if wall == 0 { return Err(()); }
    Ok(Now { tick: start.elapsed().as_secs(), wall })
}
fn request(options: &Options, runtime: &Path, binding: Digest,
           kind: u64, correlation: [u64; 5]) -> Result<Vec<u8>, ()> {
    let mut bytes = b"BR110Q1\0".to_vec();
    for word in std::iter::once(kind).chain(correlation) { bytes.extend(word.to_le_bytes()); }
    bytes.extend(options.pin); bytes.extend(binding);
    for path in [options.manifest.as_path(), runtime] {
        let raw = path.as_os_str().as_bytes();
        if raw.is_empty() || raw.len() > 4096 { return Err(()); }
        bytes.extend((raw.len() as u32).to_le_bytes()); bytes.extend(raw);
    }
    if bytes.len() > REQUEST_LIMIT { return Err(()); }
    Ok(bytes)
}
#[derive(Clone, Debug, PartialEq, Eq)]
struct Validated {
    outcome: u64, reason: u64, config: Config, binding: Digest,
    work: u64, seconds: u64, bytes: u64,
}
fn decode(request: &[u8], raw: &[u8], pin: Digest) -> Result<Validated, ()> {
    if raw.len() != 8 + request.len() + PAYLOAD || &raw[..8] != b"BR110R1\0" ||
        &raw[8..8+request.len()] != request { return Err(()); }
    let p = &raw[8+request.len()..];
    let word = |i: usize| u64::from_le_bytes(p[i*8..i*8+8].try_into().unwrap());
    if word(0) > 2 || word(1) > 6 || (word(0) == 1 && word(1) != 0) ||
        (word(0) == 2 && word(1) != 3) { return Err(()); }
    let d = |at: usize| -> Digest { p[at..at+32].try_into().unwrap() };
    Ok(Validated { outcome: word(0), reason: word(1), work: word(2), seconds: word(3),
        config: Config { installation: d(56), scope: d(88), inventory: pin,
            revision: word(6), age: word(4), max_bytes: word(5),
            entries: std::array::from_fn(|i| d(152 + i*32)) }, binding: d(120), bytes: raw.len() as u64 })
}
struct Group(Child);
impl Drop for Group {
    fn drop(&mut self) {
        unsafe { libc::kill(-(self.0.id() as i32), libc::SIGKILL); }
        let _ = self.0.wait();
    }
}
fn nonblocking(fd: i32) -> Result<(), ()> {
    let flags = unsafe { libc::fcntl(fd, libc::F_GETFL) };
    if flags < 0 || unsafe { libc::fcntl(fd, libc::F_SETFL, flags | libc::O_NONBLOCK) } < 0 { Err(()) } else { Ok(()) }
}
/// All descendants share a supervised process group. Exact EOF, exact length,
/// successful exit and original deadline are mandatory, including partial IO.
pub(in crate::anka64) fn capture(mut command: Command, input: &[u8], expected: usize, deadline: Instant) -> Result<Vec<u8>, ()> {
    if CANCELLED.load(Ordering::SeqCst) || Instant::now() >= deadline || input.len() > REQUEST_LIMIT || expected > 65536 { return Err(()); }
    command.stdin(Stdio::piped()).stdout(Stdio::piped()).stderr(Stdio::null());
    unsafe { command.pre_exec(|| {
        if libc::setpgid(0, 0) == -1 { Err(std::io::Error::last_os_error()) } else { Ok(()) }
    }); }
    let mut child = Group(command.spawn().map_err(|_| ())?);
    let mut send = Some(child.0.stdin.take().ok_or(())?);
    let mut receive = child.0.stdout.take().ok_or(())?;
    nonblocking(send.as_ref().ok_or(())?.as_raw_fd())?;
    nonblocking(receive.as_raw_fd())?;
    let (mut sent, mut eof) = (0, false);
    let mut bytes = Vec::with_capacity(expected);
    loop {
        if CANCELLED.load(Ordering::SeqCst) || Instant::now() >= deadline { return Err(()); }
        if let Some(pipe) = send.as_mut() {
            match pipe.write(&input[sent..]) {
                Ok(0) if sent < input.len() => return Err(()),
                Ok(n) => sent += n,
                Err(e) if matches!(e.kind(), std::io::ErrorKind::WouldBlock | std::io::ErrorKind::Interrupted) => (),
                Err(_) => return Err(()),
            }
            if sent == input.len() { send.take(); }
        }
        if !eof {
            let mut block = [0; 1024];
            match receive.read(&mut block) {
                Ok(0) => eof = true,
                Ok(n) => { if bytes.len() + n > expected { return Err(()); } bytes.extend_from_slice(&block[..n]); }
                Err(e) if matches!(e.kind(), std::io::ErrorKind::WouldBlock | std::io::ErrorKind::Interrupted) => (),
                Err(_) => return Err(()),
            }
        }
        if let Some(status) = child.0.try_wait().map_err(|_| ())? {
            if !status.success() { return Err(()); }
            if eof { return if sent == input.len() && bytes.len() == expected { Ok(bytes) } else { Err(()) }; }
        }
        std::thread::sleep(Duration::from_millis(2));
    }
}
struct Worker { source: String, remaining: u64 }
impl Worker {
    fn new() -> Self {
        use std::fmt::Write as _;
        let mut hex = String::with_capacity(PREFLIGHT.len()*2);
        for b in PREFLIGHT.as_bytes() { write!(&mut hex, "{b:02x}").unwrap(); }
        // Embedded code is bound to the measured Rust executable. No mutable
        // checkout helper is imported and no secrets appear on the command line.
        Self { source: format!("{WORKER}\nraise SystemExit(main(bytes.fromhex('{hex}')))\n"), remaining: 26 }
    }
    fn call(&mut self, options: &Options, raw: &[u8], deadline: Instant) -> Result<Validated, ()> {
        self.remaining = self.remaining.checked_sub(1).ok_or(())?;
        let mut c = Command::new(&options.python);
        c.env_clear().env("PATH", "/usr/bin:/bin").env("OPENSSL_CONF", "/dev/null")
            .arg("-I").arg("-c").arg(&self.source);
        let output = capture(c, raw, 8 + raw.len() + PAYLOAD, deadline)?;
        decode(raw, &output, options.pin)
    }
}
fn matching(v: &Validated, baseline: &Validated) -> bool {
    v.config == baseline.config && v.binding == baseline.binding &&
    v.work == baseline.work && v.seconds == baseline.seconds &&
    v.bytes <= baseline.config.max_bytes
}
fn reason(v: &Validated) -> &'static str {
    match v.reason {
        1 => "manifest_rejected", 2 => "measurement_changed_or_untrusted",
        3 => "unsupported_supplier", 4 => "identity_unavailable", 5 => "clock_rejected",
        _ => "probe_failed",
    }
}
fn close_failure(owner: &mut Owner, report: &mut Report, start: Instant, slot: usize, why: &'static str) {
    // A failed clock cannot authorize anything; retain high-water marks on close.
    owner.close(now(start).unwrap_or(owner.view().last));
    report.reason = if CANCELLED.load(Ordering::SeqCst) { "cancelled" } else { why };
    if slot != 0 { report.rows[slot-1] = why; }
    report.remaining = owner.view().remaining;
}
pub(super) fn run(options: Options) -> Report {
    let Ok(_signals) = Signals::install() else { return Report::denied("busy_or_signal_setup"); };
    let start = Instant::now();
    let mut report = Report::denied("manifest_or_worker_unavailable");
    let Ok(runtime) = std::env::current_exe().and_then(|p| p.canonicalize()) else { return report; };
    let mut worker = Worker::new();
    let Ok(raw) = request(&options, &runtime, [0; 32], 0, [0; 5]) else { return report; };
    // Bootstrap validation is separately capped, and is included in the same
    // original elapsed deadline once the selected configuration is known.
    let Ok(base) = worker.call(&options, &raw, start + Duration::from_secs(10)) else { return report; };
    if base.outcome != 1 { report.reason = reason(&base); return report; }
    if base.binding == [0; 32] || !(1..=300).contains(&base.seconds) ||
        base.bytes > base.config.max_bytes { return report; }
    let deadline = start + Duration::from_secs(base.seconds);
    let Ok(sample) = now(start) else { return report; };
    let Ok(mut owner) = Owner::new(base.config.clone(), base.work, base.seconds, sample, 0, 0) else { return report; };
    for slot in 1..=12 {
        let view = owner.view();
        let fields = [view.owner, view.incarnation, view.sequence, view.last.tick, slot as u64];
        let prepared = request(&options, &runtime, base.binding, 1, fields)
            .and_then(|raw| worker.call(&options, &raw, deadline.min(start + Duration::from_secs(view.expires))));
        let Ok(prepared) = prepared else {
            close_failure(&mut owner, &mut report, start, slot, "worker_deadline_or_failure"); return report;
        };
        if prepared.outcome != 1 || !matching(&prepared, &base) {
            close_failure(&mut owner, &mut report, start, slot, reason(&prepared)); return report;
        }
        let Ok(sample) = now(start) else {
            close_failure(&mut owner, &mut report, start, slot, "clock_rejected"); return report;
        };
        let Ok(query) = owner.begin(&base.config, slot, sample, true) else {
            close_failure(&mut owner, &mut report, start, slot, "deadline_or_budget"); return report;
        };
        // Owner has no guard/callback outstanding during this external work.
        let expires = owner.view().expires.min(query.started + base.config.age);
        let result = probe(&mut worker, &options, &runtime, base.binding, &query,
            deadline.min(start + Duration::from_secs(expires)));
        let Ok(value) = result else {
            close_failure(&mut owner, &mut report, start, slot, "worker_deadline_or_failure"); return report;
        };
        let Ok(sample) = now(start) else {
            close_failure(&mut owner, &mut report, start, slot, "clock_rejected"); return report;
        };
        if owner.complete(&query, sample.tick, value.bytes, matching(&value, &base),
            value.outcome == 1, 1, sample, matching(&value, &base)).is_err() {
            let why = if value.outcome != 1 { reason(&value) } else { "correlation_freshness_or_budget" };
            close_failure(&mut owner, &mut report, start, slot, why); return report;
        }
        report.rows[slot-1] = "observed";
    }
    // Defense in depth: this path is unreachable with the shipped gap providers.
    // Even a future all-observed profile cannot turn this diagnostic into boot.
    let view = owner.view();
    let current = request(&options, &runtime, base.binding, 3,
        [view.owner, view.incarnation, view.sequence, view.last.tick, 0])
        .and_then(|raw| worker.call(&options, &raw, deadline.min(start + Duration::from_secs(view.expires))))
        .is_ok_and(|v| v.outcome == 1 && matching(&v, &base));
    let sample = now(start);
    let _diagnostic_ready = owner.check(&base.config, view.owner, view.incarnation,
        sample.unwrap_or(view.last), current && sample.is_ok());
    report.remaining = owner.view().remaining;
    report.reason = "production_suppliers_unavailable";
    report
}
fn probe(worker: &mut Worker, options: &Options, runtime: &Path, binding: Digest,
         q: &Query, deadline: Instant) -> Result<Validated, ()> {
    let raw = request(options, runtime, binding, 2,
        [q.owner, q.incarnation, q.sequence, q.started, q.slot as u64])?;
    worker.call(options, &raw, deadline)
}

#[cfg(test)]
#[path = "hosted_tests.rs"]
mod tests;

/// One supervised duplex setup exchange. Every frame is bounded; callbacks can
/// answer (with an explicit close-input-after-send bit) or mark a final reply.
/// Closing input after the last acknowledgement lets the worker verify real EOF
/// before producing its final report. No frame starts a new deadline.
/// The worker's entire process group is killed on every exit path.
pub(in crate::anka64) fn capture_dialogue<F>(mut command:Command,input:&[u8],deadline:Instant,
    mut respond:F)->Result<Vec<u8>,()>
where F:FnMut(&[u8])->Result<Option<(Vec<u8>,bool)>,()> {
    const LIMIT:usize=16384;
    if CANCELLED.load(Ordering::SeqCst) || Instant::now()>=deadline || input.is_empty() || input.len()>REQUEST_LIMIT {return Err(());}
    let frame=|v:&[u8]| {let mut b=(v.len() as u32).to_le_bytes().to_vec();b.extend_from_slice(v);b};
    command.stdin(Stdio::piped()).stdout(Stdio::piped()).stderr(Stdio::null());
    unsafe {command.pre_exec(|| {
        if libc::setpgid(0,0)==-1 {Err(std::io::Error::last_os_error())} else {Ok(())}
    });}
    let mut child=Group(command.spawn().map_err(|_| ())?);
    let mut send=Some(child.0.stdin.take().ok_or(())?);
    let mut receive=child.0.stdout.take().ok_or(())?;
    nonblocking(send.as_ref().ok_or(())?.as_raw_fd())?;nonblocking(receive.as_raw_fd())?;
    let mut outgoing=frame(input);let mut sent=0;let mut close_after_send=false;
    let mut incoming=Vec::new();let mut eof=false;let mut final_reply=None;let mut frames=0;
    loop {
        if CANCELLED.load(Ordering::SeqCst) || Instant::now()>=deadline {return Err(());}
        if sent<outgoing.len() {
            let pipe=send.as_mut().ok_or(())?;
            match pipe.write(&outgoing[sent..]) {
                Ok(0)=>return Err(()),Ok(n)=>sent+=n,
                Err(e) if matches!(e.kind(),std::io::ErrorKind::WouldBlock|std::io::ErrorKind::Interrupted)=>(),
                Err(_)=>return Err(()),
            }
        }
        if close_after_send && sent==outgoing.len() {send.take();}
        if !eof {
            let mut block=[0;1024];
            match receive.read(&mut block) {
                Ok(0)=>eof=true,
                Ok(n)=> {
                    if final_reply.is_some() || incoming.len()+n>LIMIT+4 {return Err(());}
                    incoming.extend_from_slice(&block[..n]);
                },
                Err(e) if matches!(e.kind(),std::io::ErrorKind::WouldBlock|std::io::ErrorKind::Interrupted)=>(),
                Err(_)=>return Err(()),
            }
        }
        if incoming.len()>=4 {
            let size=u32::from_le_bytes(incoming[..4].try_into().unwrap()) as usize;
            if size==0 || size>LIMIT || incoming.len()>size+4 {return Err(());}
            if incoming.len()==size+4 {
                if sent!=outgoing.len() || final_reply.is_some() || frames==4 {return Err(());}
                frames+=1;
                let body=incoming[4..].to_vec();incoming.clear();
                match respond(&body)? {
                    Some((answer,close))=> {
                        if answer.is_empty() || answer.len()>LIMIT || frames==4 {return Err(());}
                        if send.is_none() {return Err(());}
                        outgoing=frame(&answer);sent=0;close_after_send=close;
                    },
                    None=> {final_reply=Some(body);send.take();},
                }
            }
        }
        if let Some(status)=child.0.try_wait().map_err(|_| ())? {
            if !status.success() {return Err(());}
            if eof {
                if sent!=outgoing.len() || !incoming.is_empty() {return Err(());}
                return final_reply.ok_or(());
            }
        }
        if eof && final_reply.is_none() {return Err(());}
        std::thread::sleep(Duration::from_millis(2));
    }
}
#[cfg(test)]
#[path="dialogue_tests.rs"] mod dialogue_tests;

pub(in crate::anka64) fn cancelled()->bool {CANCELLED.load(Ordering::SeqCst)}
