//! BR110 state machine. Values here come only from the trusted hosted adapter.
//! A non-Clone owner and exclusive &mut transitions serialize the lane. No
//! transition invokes external code; probes happen between begin and complete.
use std::sync::atomic::{AtomicU64, Ordering};

pub(super) type Digest = [u8; 32];
static OWNERS: AtomicU64 = AtomicU64::new(1);

#[derive(Clone, Debug, PartialEq, Eq)]
pub(super) struct Config {
    pub installation: Digest, pub scope: Digest, pub inventory: Digest,
    pub revision: u64, pub age: u64, pub max_bytes: u64,
    pub entries: [Digest; 12],
}
impl Config {
    fn valid(&self) -> bool {
        self.installation != [0; 32] && self.scope != [0; 32] &&
        self.inventory != [0; 32] && self.revision != 0 &&
        (1..=300).contains(&self.age) && (1..=65536).contains(&self.max_bytes) &&
        self.entries.iter().all(|d| *d != [0; 32])
    }
}
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub(super) struct Now { pub tick: u64, pub wall: u64 }
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub(super) enum Mode { Scan, Pending, Candidate, Closed }
#[derive(Clone, Debug, PartialEq, Eq)]
pub(super) struct Query {
    pub config: Config, pub owner: u64, pub incarnation: u64,
    pub sequence: u64, pub started: u64, pub slot: usize, pub entry: Digest,
}
#[derive(Clone, Debug, PartialEq, Eq)]
pub(super) struct View {
    pub owner: u64, pub incarnation: u64, pub mode: Mode, pub done: usize,
    pub remaining: u64, pub deadline: u64, pub expires: u64,
    pub last: Now, pub sequence: u64, pub pending: Option<Query>,
    pub boot: u64, pub consumed: u64,
}
pub(super) struct Owner { config: Config, state: View }
impl Owner {
    pub fn new(config: Config, work: u64, deadline: u64, now: Now,
               boot: u64, consumed: u64) -> Result<Self, ()> {
        if !config.valid() || !(25..=4096).contains(&work) || now.wall == 0 ||
            deadline <= now.tick || deadline - now.tick > 300 { return Err(()); }
        let owner = OWNERS.fetch_update(Ordering::SeqCst, Ordering::SeqCst,
            |n| n.checked_add(1)).map_err(|_| ())?;
        if owner == 0 { return Err(()); }
        // Uniqueness is process-local only. This is NOT durable boot freshness.
        Ok(Self { config, state: View { owner, incarnation: owner,
            mode: Mode::Scan, done: 0, remaining: work, deadline, expires: deadline,
            last: now, sequence: 0, pending: None, boot, consumed } })
    }
    pub fn view(&self) -> View { self.state.clone() }
    fn live(&self, config: &Config, now: Now, current: bool) -> bool {
        current && config == &self.config && now.wall != 0 &&
        now.wall >= self.state.last.wall && now.tick >= self.state.last.tick &&
        self.state.remaining != 0 && now.tick < self.state.deadline &&
        now.tick < self.state.expires && self.state.mode != Mode::Closed
    }
    pub fn close(&mut self, now: Now) {
        if self.state.mode == Mode::Closed { return; }
        self.state.remaining = self.state.remaining.saturating_sub(1);
        self.state.mode = Mode::Closed;
        self.state.done = 0;
        self.state.pending = None;
        self.state.expires = 0;
        self.state.last.tick = self.state.last.tick.max(now.tick);
        self.state.last.wall = self.state.last.wall.max(now.wall);
    }
    pub fn begin(&mut self, config: &Config, slot: usize, now: Now,
                 current: bool) -> Result<Query, ()> {
        if !self.live(config, now, current) || self.state.mode != Mode::Scan ||
            self.state.done >= 12 || slot != self.state.done + 1 ||
            self.state.sequence == u64::MAX || now.tick.checked_add(config.age).is_none() {
            self.close(now); return Err(());
        }
        self.state.remaining -= 1;
        self.state.sequence += 1;
        let q = Query { config: config.clone(), owner: self.state.owner,
            incarnation: self.state.incarnation, sequence: self.state.sequence,
            started: now.tick, slot, entry: config.entries[slot - 1] };
        self.state.last = now;
        self.state.mode = Mode::Pending;
        self.state.pending = Some(q.clone());
        Ok(q)
    }
    // checked covers the ENTIRE private result, never a peer-supplied ready bit.
    pub fn complete(&mut self, q: &Query, observed: u64, bytes: u64,
                    checked: bool, available: bool, source: u64,
                    now: Now, current: bool) -> Result<(), ()> {
        let expiry = q.started.checked_add(self.config.age);
        if !self.live(&q.config, now, current) || self.state.mode != Mode::Pending ||
            self.state.pending.as_ref() != Some(q) || !checked || !available || source != 1 ||
            bytes == 0 || bytes > self.config.max_bytes || observed < q.started || observed > now.tick ||
            !expiry.is_some_and(|e| now.tick < e) {
            self.close(now); return Err(());
        }
        self.state.remaining -= 1;
        self.state.done += 1;
        self.state.expires = self.state.expires.min(expiry.unwrap());
        self.state.last = now;
        self.state.pending = None;
        self.state.mode = if self.state.done == 12 { Mode::Candidate } else { Mode::Scan };
        Ok(())
    }
    pub fn check(&mut self, config: &Config, owner: u64, incarnation: u64,
                 now: Now, current: bool) -> bool {
        let ready = self.live(config, now, current) && self.state.mode == Mode::Candidate &&
            self.state.done == 12 && self.state.pending.is_none() &&
            owner == self.state.owner && incarnation == self.state.incarnation;
        self.close(now);
        ready
    }
}

#[cfg(test)]
#[path = "owner_tests.rs"]
mod tests;
