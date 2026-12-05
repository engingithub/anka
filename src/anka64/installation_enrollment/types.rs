//! Private evidence vocabulary. None of these records can be deserialized from
//! public JSON as authority. Provider integrations must verify complete records.
pub(super) type Digest = [u8; 32];
pub(super) const ZERO: Digest = [0; 32];
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub(super) enum Verdict { Unknown, Invalid, Valid }
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub(super) enum Operation { Enroll, RotateCredential, RotateTrust, RecoverCredential }
#[derive(Clone, Debug, PartialEq, Eq)]
pub(super) struct Record {
    pub installation: Digest, pub revision: u64, pub root: Digest,
    pub issuer: Digest, pub trust: Digest, pub credential: Digest, pub policy: Digest,
    pub bundle: Digest, pub person: Digest, pub platform: u64,
}
impl Record {
    pub fn valid(&self) -> bool {
        self.revision != 0 && matches!(self.platform, 1 | 2) &&
        [self.installation,self.root,self.issuer,self.trust,self.credential,
         self.policy,self.bundle,self.person].iter().all(|x| *x != ZERO)
    }
    fn same_trust(&self, b: &Self) -> bool {
        self.root == b.root && self.issuer == b.issuer && self.trust == b.trust && self.policy == b.policy
    }
}
#[derive(Clone, Debug, PartialEq, Eq)]
pub(super) struct Config {
    pub installation: Digest, pub bootstrap: Digest, pub issuer: Digest,
    pub platform: u64, pub provider: Digest, pub snapshot: Digest,
    pub age: u64, pub bytes: u64,
}
impl Config {
    pub fn valid(&self) -> bool {
        [self.installation,self.bootstrap,self.issuer,self.provider,self.snapshot].iter().all(|x| *x != ZERO) &&
        matches!(self.platform, 1 | 2) && (1..=300).contains(&self.age) && (1..=65536).contains(&self.bytes)
    }
}
#[derive(Clone, Debug, PartialEq, Eq)]
pub(super) struct Intent {
    pub operation: Operation, pub transaction: Digest, pub provider: Digest,
    pub baseline: Option<Record>, pub candidate: Record,
}
impl Intent {
    pub fn valid(&self, c: &Config) -> bool {
        let n = &self.candidate;
        if !c.valid() || self.transaction == ZERO || self.provider != c.provider || !n.valid() ||
            n.installation != c.installation || n.platform != c.platform { return false; }
        match (&self.operation, &self.baseline) {
            (Operation::Enroll, None) => n.revision == 1 && n.root == c.bootstrap && n.issuer == c.issuer,
            (Operation::Enroll, Some(_)) | (_, None) => false,
            (op, Some(b)) => b.valid() && b.installation == c.installation && b.platform == c.platform &&
                b.revision.checked_add(1) == Some(n.revision) && b.bundle != n.bundle && b.person == n.person &&
                if *op == Operation::RotateTrust { b.trust != n.trust && b.credential == n.credential }
                else { b.same_trust(n) && b.credential != n.credential },
        }
    }
    pub fn root(&self, c: &Config) -> Digest { self.baseline.as_ref().map(|b| b.root).unwrap_or(c.bootstrap) }
}
#[derive(Clone, Debug, PartialEq, Eq)]
pub(super) struct Binding {
    pub session: Digest, pub owner: Digest, pub incarnation: Digest, pub query: Digest,
    pub installation: Digest, pub platform: u64,
}
impl Binding {
    pub fn valid(&self) -> bool {
        self.platform == 1 && [self.session,self.owner,self.incarnation,self.query,self.installation]
            .iter().all(|d| *d != ZERO)
    }
    /// Legacy observation protocol accepts only locally allocated numeric handles.
    /// Imported full-width setup identifiers must never be truncated into this ABI.
    pub fn legacy_words(&self) -> Option<[u64; 4]> {
        let mut result = [1,0,0,0];
        for (i,d) in [self.owner,self.incarnation,self.query].iter().enumerate() {
            if d[8..].iter().any(|b| *b != 0) { return None; }
            result[i+1] = u64::from_le_bytes(d[..8].try_into().ok()?);
            if result[i+1] == 0 { return None; }
        }
        Some(result)
    }
}
pub(super) fn local_handle(value: u64) -> Digest {
    let mut out = ZERO; out[..8].copy_from_slice(&value.to_le_bytes()); out
}
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub(super) struct Now { pub tick: u64, pub wall: u64 }
pub(super) fn window(first: u64, until: u64, wall: u64) -> bool { first <= wall && wall < until }
pub(super) fn fresh(observed: u64, until: u64, age: u64, wall: u64) -> bool {
    window(observed,until,wall) && wall - observed <= age
}
/// T1 derivation must be made by a trusted local verifier, not from an OIDC role.
/// The exact intent is additionally authenticated by Approval.
#[derive(Clone, Debug)]
pub(super) struct InitialPermit {
    pub root: Digest, pub installation: Digest, pub person: Digest, pub policy: Digest,
    pub query: Digest, pub observed_wall: u64, pub first: u64, pub until: u64,
    pub person_kind: u64, pub selected: Verdict, pub identity: Verdict,
    pub possession: Verdict, pub identity_current: Verdict, pub enroll: bool,
    pub authentic: Verdict, pub current: Verdict,
}
#[derive(Clone, Debug)]
pub(super) struct Approval {
    pub config: Config, pub intent: Intent, pub binding: Binding, pub root: Digest, pub person: Digest,
    pub first: u64, pub until: u64, pub observed: u64,
    pub identity: Verdict, pub entitlement: Verdict, pub authentic: Verdict,
    pub current: Verdict, pub possession: Verdict, pub custody: Verdict,
    pub initial: Option<InitialPermit>,
}
#[derive(Clone, Debug)]
pub(super) struct Checkpoint {
    pub record: Option<Record>, pub provider: Digest, pub observed: u64, pub until: u64,
    pub authentic: Verdict, pub current: Verdict, pub independent: Verdict,
}
#[derive(Clone, Debug)]
pub(super) struct Journal { pub intent: Intent, pub binding: Binding, pub durable: Verdict }
/// Reference provider state only. No disk image of this type establishes freshness.
#[derive(Clone, Debug, PartialEq, Eq)]
pub(super) struct Store {
    pub record: Option<Record>, pub last: Option<Intent>,
    pub boot: u64, pub consumed: u64, pub grants: u64,
}
#[derive(Clone, Debug)]
pub(super) struct Receipt {
    pub intent: Intent, pub binding: Binding, pub store: Store, pub provider: Digest,
    pub observed: u64, pub until: u64, pub authentic: Verdict, pub current: Verdict,
    pub independent: Verdict, pub absent: Verdict,
}
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub(super) enum Outcome { Unknown, Committed, Uncommitted }
