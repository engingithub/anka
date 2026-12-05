//! IE110 reference transition lane. No blocking I/O or callbacks inside transitions.
//! Publication is a reference atomic CAS; a production independent provider must
//! serialize current authorization and durable CAS at the same boundary.
use super::types::*;
use std::sync::atomic::{AtomicU64, Ordering};
static NEXT: AtomicU64 = AtomicU64::new(1);
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub(super) enum Phase { Open, Staged, Pending, Closed }
#[derive(Clone, Debug, PartialEq, Eq)]
pub(super) struct View {
    pub phase: Phase, pub work: u64, pub start: u64, pub deadline: u64, pub last: Now,
}
/// Non-Clone/non-serializable owner; only a trusted new-operation allocation may
/// construct another. Random process session plus nonwrapping counter correlates
/// worker replies; it does NOT establish durable antirollback or boot freshness.
pub(super) struct Owner {
    pub(super) config: Config, pub(super) intent: Intent, pub(super) binding: Binding,
    state: View, size: u64, wallfloor: u64, ceiling: Option<u64>,
}
impl Owner {
    pub fn new(config: Config, intent: Intent, session: Digest, work: u64,
               deadline: u64, now: Now, size: u64) -> Result<Self, ()> {
        if !intent.valid(&config) || session == ZERO || !(1..=4096).contains(&work) ||
            now.wall == 0 || deadline <= now.tick || deadline-now.tick > 300 ||
            size == 0 || size > config.bytes { return Err(()); }
        let id = NEXT.fetch_update(Ordering::SeqCst,Ordering::SeqCst,|n| n.checked_add(1)).map_err(|_| ())?;
        if id == 0 { return Err(()); }
        let binding = Binding { session, owner:local_handle(id), incarnation:local_handle(id), query:local_handle(id),
            installation:config.installation, platform:config.platform };
        Ok(Self { config,intent,binding,size,wallfloor:now.wall,ceiling:None,state:View {phase:Phase::Open,work,start:now.tick,deadline,last:now} })
    }
    /// Private live SU113 import. Preserve full binding and supplied original
    /// microsecond clock coordinates; do not allocate a new ID, work or deadline.
    pub fn from_setup(config: Config, intent: Intent, binding: Binding, state: View,
                      size: u64, wallfloor: u64, ceiling: u64) -> Result<Self, ()> {
        if !intent.valid(&config) || intent.operation != Operation::Enroll ||
            config.snapshot != intent.candidate.bundle || !binding.valid() ||
            binding.installation != config.installation || binding.platform != config.platform ||
            state.phase != Phase::Open || !(3..=4096).contains(&state.work) ||
            state.start > state.last.tick || state.last.tick >= state.deadline ||
            state.deadline.checked_sub(state.start).is_none_or(|n| n > 300_000_000) ||
            wallfloor == 0 || wallfloor > state.last.wall || state.last.wall >= ceiling ||
            !(1..=5).contains(&config.age) || size == 0 || size > config.bytes {
            return Err(());
        }
        Ok(Self {config,intent,binding,state,size,wallfloor,ceiling:Some(ceiling)})
    }
    /// Fresh worker recheck may narrow but never replenish the imported lane.
    pub fn sync_setup(&mut self, work: u64, deadline: u64, ceiling: u64, now: Now) -> Result<(), ()> {
        if self.ceiling.is_none() || !self.live(&self.config,now) || work == 0 ||
            work > self.state.work || deadline > self.state.deadline || now.tick >= deadline ||
            ceiling > self.ceiling.unwrap_or(0) || now.wall >= ceiling {
            self.close(now); return Err(());
        }
        self.state.work = work; self.state.deadline = deadline;
        self.ceiling = Some(ceiling); self.state.last = now; Ok(())
    }
    pub fn view(&self) -> View { self.state.clone() }
    fn live(&self, c: &Config, now: Now) -> bool {
        c == &self.config && self.state.phase != Phase::Closed && self.state.work != 0 &&
        now.tick >= self.state.last.tick && now.wall >= self.state.last.wall &&
            now.wall >= self.wallfloor && self.ceiling.is_none_or(|until| now.wall < until) &&
        now.tick < self.state.deadline && self.size != 0 && self.size <= c.bytes
    }
    fn advance(&mut self, phase: Phase, now: Now) {
        self.state.work = self.state.work.saturating_sub(1);
        self.state.phase = phase;
        self.state.last.tick = self.state.last.tick.max(now.tick);
        self.state.last.wall = self.state.last.wall.max(now.wall);
    }
    pub fn close(&mut self, now: Now) { self.advance(Phase::Closed,now); }
    /// Extra hosted I/O reservation narrows the formal budget. No phase advances
    /// and no supplier observation is promoted to authority by this reservation.
    pub fn reserve_probe(&mut self, c: &Config, now: Now) -> Result<Binding, ()> {
        if !self.live(c,now) || self.state.phase != Phase::Open { self.close(now); return Err(()); }
        self.advance(Phase::Open,now); Ok(self.binding.clone())
    }
    fn approved(&self, c: &Config, a: &Approval, k: &Checkpoint, now: Now) -> bool {
        if !self.live(c,now) || !self.intent.valid(c) || a.config != *c || a.intent != self.intent ||
            a.binding != self.binding || a.root != self.intent.root(c) || a.person != self.intent.candidate.person ||
            !window(a.first,a.until,now.wall) || !fresh(a.observed,a.until,c.age,now.wall) ||
            [a.identity,a.entitlement,a.authentic,a.current,a.possession,a.custody].iter().any(|v| *v != Verdict::Valid) ||
            k.record != self.intent.baseline || k.provider != c.provider ||
            !fresh(k.observed,k.until,c.age,now.wall) ||
            [k.authentic,k.current,k.independent].iter().any(|v| *v != Verdict::Valid) { return false; }
        if self.intent.operation != Operation::Enroll { return a.initial.is_none(); }
        let Some(p) = &a.initial else { return false; };
        self.initial_allowed(c,p,now)
    }
    fn initial_allowed(&self,c:&Config,p:&InitialPermit,now:Now)->bool {
        p.root == c.bootstrap && p.installation == c.installation && p.person == self.intent.candidate.person &&
        p.policy == self.intent.candidate.policy && p.query == self.binding.query && p.observed_wall == now.wall &&
        p.person_kind == 1 && p.enroll && window(p.first,p.until,now.wall) &&
        [p.selected,p.identity,p.possession,p.identity_current,p.authentic,p.current].iter().all(|v| *v == Verdict::Valid)
    }
    /// Check only the selected local initial permit. No checkpoint, staging or
    /// publication follows from this check; full Approval remains separate.
    pub fn inspect_initial(&mut self,p:&InitialPermit,now:Now)->bool {
        let ok=self.live(&self.config,now) && self.state.phase==Phase::Open &&
            self.intent.operation==Operation::Enroll && self.initial_allowed(&self.config,p,now);
        self.advance(if ok {Phase::Open} else {Phase::Closed},now);ok
    }

    /// Read-only provider evidence is not local action approval or a journal.
    pub fn inspect_checkpoint(&mut self,k:&Checkpoint,now:Now)->bool {
        let ok=self.live(&self.config,now) && self.state.phase==Phase::Open &&
            k.record==self.intent.baseline && k.provider==self.config.provider &&
            fresh(k.observed,k.until,self.config.age,now.wall) &&
            [k.authentic,k.current,k.independent].iter().all(|v| *v==Verdict::Valid);
        self.advance(if ok {Phase::Open} else {Phase::Closed},now);ok
    }

    pub fn prepare(&mut self, c: &Config, proof: Option<(&Approval,&Checkpoint)>, now: Now) -> bool {
        let ok = self.state.phase == Phase::Open && proof.is_some_and(|(a,k)| self.approved(c,a,k,now));
        self.advance(if ok {Phase::Staged} else {Phase::Closed},now); ok
    }
    fn journal(&self, j: &Journal) -> bool {
        j.intent == self.intent && j.binding == self.binding && j.durable == Verdict::Valid
    }
    pub fn inspect_journal(&mut self,j:&Journal,now:Now)->bool {
        let ok=self.live(&self.config,now) && self.state.phase==Phase::Open && self.journal(j);
        self.advance(if ok {Phase::Open} else {Phase::Closed},now);ok
    }
    pub fn submit(&mut self, c: &Config, a: &Approval, k: &Checkpoint, j: &Journal, now: Now) -> bool {
        let ok = self.state.phase == Phase::Staged && self.approved(c,a,k,now) && self.journal(j);
        self.advance(if ok {Phase::Pending} else {Phase::Closed},now); ok
    }
    pub fn publish(&mut self, c: &Config, s: &mut Store, a: &Approval, k: &Checkpoint, j: &Journal, now: Now) -> Outcome {
        let ok = self.state.phase == Phase::Pending && self.approved(c,a,k,now) && self.journal(j) &&
            s.record == self.intent.baseline && s.last.as_ref().is_none_or(|v| v.transaction != self.intent.transaction);
        self.close(now); // Also fence denial and preserve the exact pending intent.
        if !ok { return Outcome::Unknown; }
        s.record = Some(self.intent.candidate.clone()); s.last = Some(self.intent.clone());
        Outcome::Committed // Boot, consumed and grants are deliberately untouched.
    }
    /// Complete only an already-submitted live owner after the trusted adapter
    /// validates the exact durable provider result. This does not write a local
    /// shadow Store or make a receipt reusable as authority.
    pub fn complete_external(&mut self,c:&Config,a:&Approval,k:&Checkpoint,j:&Journal,
                             committed:&Record,now:Now)->bool {
        let ok=self.state.phase==Phase::Pending && self.approved(c,a,k,now) &&
            self.journal(j) && committed==&self.intent.candidate;
        self.close(now);ok
    }
    pub fn reconcile(&mut self, old: &Owner, c: &Config, q: &Receipt, now: Now) -> Outcome {
        let ok = old.state.phase == Phase::Closed && self.state.phase == Phase::Open && self.live(c,now) &&
            self.intent == old.intent && old.config == *c &&
            self.binding != old.binding && self.binding.query != old.binding.query &&
            q.intent == old.intent && q.binding == self.binding && q.provider == c.provider &&
            fresh(q.observed,q.until,c.age,now.wall) &&
            [q.authentic,q.current,q.independent].iter().all(|v| *v == Verdict::Valid);
        self.close(now);
        if !ok { return Outcome::Unknown; }
        if q.store.record.as_ref() == Some(&old.intent.candidate) && q.store.last.as_ref() == Some(&old.intent) {
            Outcome::Committed
        } else if q.store.record == old.intent.baseline && q.absent == Verdict::Valid &&
            q.store.last.as_ref().is_none_or(|v| v.transaction != old.intent.transaction) {
            Outcome::Uncommitted
        } else { Outcome::Unknown }
        // No &mut Store is accepted: classification cannot install any snapshot.
    }
}
#[cfg(test)]
#[path="tests.rs"] mod tests;
