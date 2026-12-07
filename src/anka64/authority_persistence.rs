//! Phase 10.10 reference transition core for the Phase 10.9 T2 model.
//!
//! RR110 uses this core for bounded restart admission; it does not replace
//! general Kernel boot or production credential verification. Context/Access and
//! BootEvidence must come from trusted validators; this module verifies their
//! bindings, not cryptography. Value is an opaque persistent envelope identity,
//! never a Fabric ObjectId or proof of artifact validity. One store instance is
//! scoped to one installation; the backend must reject cross-instance access.
//!
//! Backend atomic commit is a REQUIRED refinement boundary. The included test
//! backend models durable state/faults. The optional host-local file backend
//! implements the contract under explicit Linux/macOS filesystem assumptions.
//! One retained successful outcome is bounded storage: older requests expire and
//! cannot execute again. Exhausted counters fail closed; they never reset.

/// Identity representation is independent of the machine word size. The legacy
/// protocol explicitly uses u64; hosted boot instantiates this core with all
/// 256 bits. No conversion between those domains is provided.
pub(crate) trait Identity: Copy + Eq + core::fmt::Debug {
    const ZERO: Self;
}
impl Identity for u64 { const ZERO: Self = 0; }
impl<const N: usize> Identity for [u8; N] { const ZERO: Self = [0; N]; }

// Existing numeric persistence wire contracts keep their explicit representation.
// The boot path uses Typed*<[u8; 32]> and cannot pass through these aliases.
pub(crate) type Context = TypedContext<u64>;
pub(crate) type Access = TypedAccess<u64>;
pub(crate) type Request = TypedRequest<u64>;
pub(crate) type State = TypedState<u64>;
pub(crate) type Enrollment = TypedEnrollment<u64>;
pub(crate) type Outcome = TypedOutcome<u64>;

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub(crate) enum Verdict { Unknown, Invalid, Valid }
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub(crate) enum Operation { Select, ReserveBoot }

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub(crate) struct TypedContext<I: Identity> {
    pub anchor: I, pub installation: I, pub policy: I,
    pub challenge: I, pub now: u64, pub selected: bool,
}
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub(crate) struct TypedAccess<I: Identity> {
    pub anchor: I, pub installation: I, pub policy: I,
    pub caller: I, pub incarnation: I, pub operation: Operation,
    pub first: u64, pub until: u64, pub authentic: Verdict, pub status: Verdict,
}
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub(crate) struct TypedRequest<I: Identity> {
    pub anchor: I, pub installation: I, pub policy: I,
    pub caller: I, pub incarnation: I, pub sequence: u64,
    pub expected: u64, pub operation: Operation, pub argument: I, pub attempt: I,
}
#[derive(Clone, Debug, PartialEq, Eq)]
pub(crate) struct TypedState<I: Identity> {
    pub revision: u64, pub value: I, pub boot: u64,
    // Immutable namespace binding belongs to the backend envelope. The latest
    // request is persisted with the result, including policy and caller identity.
    pub last: Option<TypedRequest<I>>,
}
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub(crate) struct TypedOutcome<I: Identity> { pub revision: u64, pub value: I, pub boot: u64 }
impl<I: Identity> TypedState<I> {
    fn outcome(&self) -> TypedOutcome<I> { TypedOutcome { revision:self.revision,value:self.value,boot:self.boot } }
    fn sequence(&self) -> u64 { self.last.map_or(0, |r| r.sequence) }
}
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub(crate) enum Error {
    Authority, Conflict, ExpiredRequest, Capacity, Exhausted, InvalidRequest,
    BackendUnavailable, BackendBusy, CorruptRecord, CommitUncertain, BootDenied,
}

/// Implementations must bind the durable record to anchor+installation, serialize
/// compare-and-commit against all writers, and atomically persist the whole State.
/// Ok means recoverable durability, not just visibility. An uncertain error may
/// have committed; the caller must reload, not rollback or blindly issue a new ID.
pub(crate) trait DurableRecord<I: Identity = u64> {
    fn load(&mut self, anchor:I, installation:I) -> Result<TypedState<I>,Error>;
    fn commit(&mut self, anchor:I, installation:I, before:&TypedState<I>, after:&TypedState<I>) -> Result<(),Error>;
}

pub(crate) fn authorized<I: Identity>(c:TypedContext<I>,r:TypedRequest<I>,a:TypedAccess<I>) -> bool {
    c.selected && c.anchor!=I::ZERO && c.installation!=I::ZERO
        && r.anchor==c.anchor && r.installation==c.installation && r.policy==c.policy
        && a.anchor==r.anchor && a.installation==r.installation && a.policy==r.policy
        && r.caller!=I::ZERO && r.incarnation!=I::ZERO
        && a.caller==r.caller && a.incarnation==r.incarnation && a.operation==r.operation
        && a.authentic==Verdict::Valid && a.status==Verdict::Valid
        && a.first<a.until && a.first<=c.now && c.now<a.until
}

#[derive(Clone, Debug, PartialEq, Eq)]
enum Decision<I: Identity> { Replay(TypedOutcome<I>), Commit(TypedState<I>) }
fn prepare<I: Identity>(c:TypedContext<I>,s:&TypedState<I>,r:TypedRequest<I>,a:TypedAccess<I>,capacity:bool) -> Result<Decision<I>,Error> {
    if !authorized(c,r,a) {return Err(Error::Authority)}
    if s.last==Some(r) && r.sequence!=0 {return Ok(Decision::Replay(s.outcome()))}
    if r.sequence<s.sequence() {return Err(Error::ExpiredRequest)}
    if r.sequence==s.sequence() {return Err(Error::Conflict)}
    let sequence=s.sequence().checked_add(1).ok_or(Error::Exhausted)?;
    let revision=s.revision.checked_add(1).ok_or(Error::Exhausted)?;
    if r.sequence!=sequence || r.expected!=s.revision {return Err(Error::Conflict)}
    if !capacity {return Err(Error::Capacity)}
    if r.argument==I::ZERO {return Err(Error::InvalidRequest)}
    let (value,boot)=match r.operation {
        Operation::Select if r.attempt==I::ZERO => (r.argument,s.boot),
        Operation::ReserveBoot if r.attempt!=I::ZERO && r.argument==s.value =>
            (s.value,s.boot.checked_add(1).ok_or(Error::Exhausted)?),
        _ => return Err(Error::InvalidRequest),
    };
    Ok(Decision::Commit(TypedState {revision,value,boot,last:Some(r)}))
}

/// Each invocation obtains current trusted evidence and reloads durable state.
/// A result says committed/recovered; a missing response never means rollback.
/// The caller must keep validation and commit in one authority-serialized lane.
pub(crate) fn transact<I: Identity,B:DurableRecord<I>>(b:&mut B,c:TypedContext<I>,r:TypedRequest<I>,a:TypedAccess<I>,capacity:bool)
    -> Result<TypedOutcome<I>,Error>
{
    // Reject unauthorized requests before accessing the store at all.
    if !authorized(c,r,a) {return Err(Error::Authority)}
    let before=b.load(c.anchor,c.installation)?;
    match prepare(c,&before,r,a,capacity)? {
        Decision::Replay(o)=>Ok(o),
        Decision::Commit(after)=>{
            b.commit(c.anchor,c.installation,&before,&after)?;
            Ok(after.outcome())
        }
    }
}

#[derive(Clone,Copy,Debug)]
pub(crate) struct TypedEnrollment<I: Identity> {
    pub anchor:I,pub installation:I,pub person:I,pub revision:u64,pub enrolled:bool,
}
#[derive(Clone,Copy,Debug)]
pub(crate) struct BootEvidence {
    pub head:u64,pub boot:u64,pub freshness:Verdict,pub artifact:Verdict,
}
/// RR110: a new sequence may not reuse the retained boot attempt. Exact lost
/// reply recovery still uses transact's one-outcome replay window. This helper
/// does not activate a Kernel; BootLatch and current external freshness follow.
pub(crate) fn reserve_restart_boot<I: Identity,B:DurableRecord<I>>(b:&mut B,c:TypedContext<I>,r:TypedRequest<I>,a:TypedAccess<I>)
    ->Result<TypedOutcome<I>,Error>
{
    if !authorized(c,r,a) || r.operation!=Operation::ReserveBoot
        || c.challenge==I::ZERO || r.attempt!=c.challenge {return Err(Error::BootDenied)}
    let head=b.load(c.anchor,c.installation)?;
    if head.last.is_some_and(|old|old!=r && old.attempt==r.attempt) {return Err(Error::BootDenied)}
    transact(b,c,r,a,true)
}
/// Volatile execution latch. A crash drops it. A replacement latch alone cannot
/// justify boot: the trusted challenge must change across restart/snapshot restore.
#[derive(Default)]
pub(crate) struct BootLatch { active:Option<u64> }
impl BootLatch {
    pub(crate) fn admit<I: Identity>(&mut self,c:TypedContext<I>,s:&TypedState<I>,r:TypedRequest<I>,a:TypedAccess<I>,e:TypedEnrollment<I>,f:BootEvidence)
        -> Result<u64,Error>
    {
        if self.active.is_some() || !authorized(c,r,a) || s.last!=Some(r) || r.sequence==0
            || r.operation!=Operation::ReserveBoot
            || !e.enrolled || e.revision==0 || e.person==I::ZERO || e.anchor!=c.anchor || e.installation!=c.installation
            || s.revision!=f.head || s.boot!=f.boot || f.boot==0
            || c.challenge==I::ZERO || r.attempt!=c.challenge || s.value!=r.argument || s.value==I::ZERO
            || f.freshness!=Verdict::Valid || f.artifact!=Verdict::Valid {
            return Err(Error::BootDenied)
        }
        self.active=Some(s.boot);
        Ok(s.boot)
    }
    pub(crate) fn accepts_saved_context(&self,boot:u64)->bool {
        boot!=0 && self.active==Some(boot)
    }
}

#[cfg(test)]
#[path="authority_persistence/tests.rs"]
mod tests;

#[cfg(any(target_os="linux", target_os="macos"))]
#[path="authority_persistence/file_backend.rs"]
pub(crate) mod file_backend;

#[path="authority_persistence/protocol.rs"]
pub(crate) mod protocol;

/// Technology-neutral trusted evidence admission (E1/E2); no credential parser.
#[path="authority_persistence/evidence.rs"]
pub(crate) mod evidence;

/// AS110 bounded host-file artifact staging/publication reference.
#[cfg(any(target_os="linux", target_os="macos"))]
#[path="authority_persistence/artifact.rs"]
pub(crate) mod artifact;

/// Full-width hosted boot vocabulary and durable format; no legacy ID conversion.
#[cfg(any(target_os="linux", target_os="macos"))]
pub(crate) mod boot;

// OF128-R1 trusted host ordinary-byte service; guest binding is separate.
pub(crate) mod ordinary_file;
