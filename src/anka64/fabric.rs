//! Anka64 multi-agent concurrent fabric.
//!
//! Every request carries its context.  There is no global mutable
//! `bus.supervisor` or `bus.active_domain` — those cannot make sense
//! in a multicore machine.
//!
//! The fabric enforces the separation:
//!   - **Authorization** answers: may this domain perform this operation?
//!   - **Translation** answers: where does this object physically reside?
//!   - These are independent (Invariant I3).

mod control_flow;
mod atomics;
pub(crate) use atomics::{AtomicContext, AtomicData, AtomicOperands};
use std::collections::BTreeMap;

use super::state::*;
mod heap;
mod local_frames;
mod structures;
mod unions;
pub(crate) use unions::UnionSchema;
mod static_storage;
pub(crate) use structures::{AggregateRegion, AggregateShape};
mod compiler_trace;
#[cfg(test)]
mod application_trace_tests;
pub(crate) use compiler_trace::CompilerTraceConfig;
pub(crate) use heap::{HeapInitialization, HeapCleanupSnapshot};
pub(crate) use heap::{HeapWorkLimits, HeapWorkTicket};

// ───────────────────────────────────────────────────────────────────
// Authorization result
// ───────────────────────────────────────────────────────────────────

#[derive(Debug)]
pub enum AuthResult {
    Authorized(Generation),
    Denied(FaultReason),
}

// ───────────────────────────────────────────────────────────────────
// Fabric timer — event source (Phase 9.0c)
// ───────────────────────────────────────────────────────────────────

/// Machine-global instruction-step timer.
///
/// Knows only how to advance its own state and report "I fired."
/// Has no knowledge of cores, EventFrames, privilege, trap vectors,
/// or scheduling.  Routing a firing to a core's pending set is
/// the caller's responsibility (tick_devices, Phase 9.0d/9.1a).
///
/// Preserves the Chapter 9 decomposition:
///   generation ≠ routing ≠ pending ≠ delivery.
#[derive(Debug, Clone)]
pub struct FabricTimer {
    /// Ticks between firings.  Period 0 means permanently inert.
    pub period: u64,
    /// Remaining ticks until next firing.  Reloads from `period`.
    pub counter: u64,
    /// Master enable.  Disabled means no countdown and no firing.
    pub enabled: bool,
}

impl FabricTimer {
    pub fn new(period: u64) -> Self {
        Self {
            period,
            counter: period,
            enabled: true,
        }
    }

    /// Advance by one instruction cycle.  Returns true if the timer fires.
    ///
    /// Firing reloads the counter for the next period.
    /// Disabled or period-0 timers never fire and never count down.
    pub fn tick(&mut self) -> bool {
        if !self.enabled || self.period == 0 {
            return false;
        }
        self.counter = self.counter.saturating_sub(1);
        if self.counter == 0 {
            self.counter = self.period;
            true
        } else {
            false
        }
    }
}

// ───────────────────────────────────────────────────────────────────
// Fabric
// ───────────────────────────────────────────────────────────────────

pub struct Fabric {
    atomics: Option<atomics::Directory>,
    pub(crate) scoped_pointers: super::scoped_pointers::ScopedPointers,
    pointer_stack_objects: BTreeMap<ObjectId,(u64,DomainId)>,
    aggregate_init: Vec<structures::AggregateInitialization>,
    union_states: Vec<unions::UnionState>,
    union_views: Vec<unions::UnionView>,
    next_union_identity:u64,
    aggregate_scratch: Option<(u64,usize)>,
    pub(crate) locale_limits: super::os::locales::LocaleLimits,
    pub(crate) stdio_limits: super::os::stdio::StdioLimits,
    pub(crate) structure_limits: super::structures::StructureLimits,
    pub(crate) compiler_run_config: super::compiler_run_config::CompilerRunConfig,
    pub(crate) compiler_source_policy: super::compiler_run_config::CompilerSourcePolicy,
    pointer_cells: BTreeMap<(ObjectId, Generation, u64), super::scoped_pointers::ScopedPointer>,
    pub objects: BTreeMap<ObjectId, Object>,
    pub domains: BTreeMap<DomainId, DomainState>,
    pub agents: BTreeMap<AgentId, AgentState>,
    placement: BTreeMap<ObjectId, u64>,
    memory: Vec<u8>,
    /// A2.3 private heap storage; absent in existing machine profiles.
    private_heap: Option<heap::HeapFabric>,
    pub fault_log: Vec<FaultRecord>,
    transactions: Vec<Transaction>,
    compiler_trace_config: Option<CompilerTraceConfig>,
    next_object_id: u64,
    next_domain_id: u64,
    next_tx_id: u64,
    /// Monotonic AuthorityId counter.  Never reused.
    next_authority_id: u64,
    /// Machine-global timer (Phase 9.0c).  None = no timer configured.
    pub timer: Option<FabricTimer>,
}

impl Fabric {
    pub fn new(mem_size: usize) -> Self {
        Self::from_parts(vec![0u8; mem_size],
            super::scoped_pointers::ScopedPointers::new(4096), None)
    }

    /// Isolated accounted preprocessing profile: bounded pointer metadata and
    /// exact RAM capacity. The caller reserves shared quota before this call.
    pub(crate) fn with_preprocessor_storage(mem_size:usize)->Result<Self,()> {
        let mut memory=Vec::new();memory.try_reserve_exact(mem_size).map_err(|_|())?;
        if memory.capacity()>mem_size {return Err(());}
        memory.resize(mem_size,0);
        let pointers=super::scoped_pointers::ScopedPointers::with_limits(
            super::scoped_pointers::heap::RegistryLimits {slots:4096,scopes:4096,owners:0,
                cleanup:0,global_bytes:2*1024*1024}).map_err(|_|())?;
        Ok(Self::from_parts(memory,pointers,None))
    }

    fn from_parts(memory: Vec<u8>, scoped_pointers: super::scoped_pointers::ScopedPointers,
        private_heap: Option<heap::HeapFabric>) -> Self {
        let compiler_run_config=super::compiler_run_config::CompilerRunConfig::from_environment().expect("invalid compiler policy");
        let compiler_source_policy=compiler_run_config.source_policy();
        compiler_source_policy.validate_preprocessing(super::source_bundle::PreprocessingPolicy::from_environment().expect("preprocessing policy").output_bytes).expect("incoherent source policies");
        Self {
            scoped_pointers,
            atomics: None,
            pointer_stack_objects: Default::default(),
            aggregate_init: Vec::new(),
            union_states:Vec::new(),union_views:Vec::new(),next_union_identity:0,
            aggregate_scratch: None,
            locale_limits:super::os::locales::LocaleLimits::selected().expect("invalid locale policy"),
            stdio_limits:super::os::stdio::StdioLimits::selected().expect("invalid stdio policy"),
            structure_limits: super::structures::StructureLimits::from_environment().expect("invalid structures policy"),
            compiler_source_policy, compiler_run_config,
            pointer_cells: BTreeMap::new(),
            objects: BTreeMap::new(),
            domains: BTreeMap::new(),
            agents: BTreeMap::new(),
            placement: BTreeMap::new(),
            memory,
            private_heap,
            fault_log: Vec::new(),
            transactions: Vec::new(),
            compiler_trace_config: None,
            next_object_id: 0,
            next_domain_id: 0,
            next_tx_id: 0,
            next_authority_id: 0,
            timer: None,
        }
    }

    /// Allocate a fresh AuthorityId.  Monotonic, never reused.
    ///
    /// Returns None if the 64-bit counter has been exhausted.
    /// The caller must treat exhaustion as an installation failure
    /// that preserves both-or-neither semantics.
    pub fn alloc_authority_id(&mut self) -> Option<AuthorityId> {
        let id = AuthorityId(self.next_authority_id);
        self.next_authority_id = self.next_authority_id.checked_add(1)?;
        Some(id)
    }

    /// Read-only preflight: can a fresh AuthorityId be allocated?
    pub fn can_alloc_authority_id(&self) -> bool {
        self.next_authority_id.checked_add(1).is_some()
    }

    /// Force the AuthorityId counter — test-only boundary forcing.
    #[cfg(test)]
    pub fn set_next_authority_id(&mut self, value: u64) {
        self.next_authority_id = value;
    }

    /// Read the AuthorityId counter — test-only boundary verification.
    #[cfg(test)]
    pub fn next_authority_id(&self) -> u64 {
        self.next_authority_id
    }

    // ───────────────── Timer configuration ────────────────────────

    /// Install a machine-global timer that fires every `period` ticks.
    /// Period 0 creates an inert timer.
    pub fn configure_timer(&mut self, period: u64) {
        self.timer = Some(FabricTimer::new(period));
    }

    // ───────────────── Object management ─────────────────────────

    pub fn alloc_object(&mut self, name: &str, size: u64, kind: ObjectKind) -> ObjectId {
        self.try_alloc_object(name, size, kind)
            .expect("Fabric ObjectId namespace exhausted or occupied")
    }

    /// Checked shared namespace for legacy and private heap objects. The
    /// compatibility wrapper above remains infallible; resource-aware callers
    /// can handle identity exhaustion without a wrap or replacement.
    pub fn try_alloc_object(&mut self, name: &str, size: u64, kind: ObjectKind) -> Option<ObjectId> {
        let id = self.next_fresh_object_id()?;
        self.objects.insert(id, Object {
            id,
            generation: Generation(0),
            size,
            state: ObjectState::Active,
            kind,
            name: name.to_string(),
        });
        self.next_object_id = id.0.checked_add(1).expect("preflighted ObjectId");
        Some(id)
    }

    fn next_fresh_object_id(&self) -> Option<ObjectId> {
        self.next_object_id.checked_add(1)?;
        let id = ObjectId(self.next_object_id);
        if self.objects.contains_key(&id) || self.placement.contains_key(&id)
            || self.private_heap.as_ref().is_some_and(|h|
                id.0 < h.object_id_floor || h.contains_object(id))
        { return None; }
        Some(id)
    }

    /// Place an object at a physical address.
    ///
    /// Rejects overlapping placements (I9: every physical memory
    /// effect has exactly one logical object provenance).
    pub fn place_object(&mut self, id: ObjectId, physical_base: u64) -> bool {
        if self.atomic_object_busy(id) {return false;}
        if self.private_heap_object(id) { return false; }
        let obj = match self.objects.get(&id) {
            Some(o) => o,
            None => return false,
        };
        let new_end = match physical_base.checked_add(obj.size) {
            Some(e) => e,
            None => return false, // placement arithmetic overflow
        };
        if self.heap_pool_overlaps(physical_base, obj.size) { return false; }

        for (&existing_id, &existing_base) in &self.placement {
            if existing_id == id { continue; }
            if let Some(existing_obj) = self.objects.get(&existing_id) {
                if !matches!(existing_obj.state, ObjectState::Active | ObjectState::Sealed) {
                    continue;
                }
                let existing_end = match existing_base.checked_add(existing_obj.size) {
                    Some(e) => e,
                    None => continue, // stale placement, skip
                };
                if physical_base < existing_end && new_end > existing_base {
                    return false; // overlap rejected (I9)
                }
            }
        }

        if self.placement.get(&id).copied() != Some(physical_base) {
            self.pointer_cells.retain(|(object, _, _), _| *object != id);
        }
        self.placement.insert(id, physical_base);
        true
    }

    /// Read the current physical base of an object, if placed.
    ///
    /// This exposes translation state without conferring authority.  Phase
    /// 9.3g uses it to keep allocator/Fabric composition transactional.
    pub fn physical_base(&self, id: ObjectId) -> Option<u64> {
        if self.private_heap_object(id) { return None; }
        self.placement.get(&id).copied()
    }

    /// Move an object to a new physical address.
    ///
    /// Authority is unchanged (I3).
    pub fn move_object(&mut self, id: ObjectId, new_base: u64) -> bool {
        // place_object already skips its own old placement. Keep that old
        // translation until all checks pass, including dedicated-pool exclusion.
        self.place_object(id, new_base)
    }

    /// Revoke an object — bump generation, mark Revoked.
    ///
    /// All capabilities minted at the old generation become stale.
    /// Generation is monotonic (I8).
    pub fn revoke(&mut self, id: ObjectId) {
        if !self.private_heap_object(id) {self.retire_atomic_object(id);}
        if self.private_heap_object(id) { return; }
        self.pointer_cells.retain(|(object, _, _), _| *object != id);
        if let Some(obj) = self.objects.get_mut(&id) {
            obj.generation = obj.generation.next();
            obj.state = ObjectState::Revoked;
        }
    }

    /// Seal an object — transition Active → Sealed, bump generation.
    ///
    /// W⊕X structural invariant: once sealed, `grant()` refuses to
    /// create WRITE or ATOMIC capabilities for this object.
    /// All existing capabilities (including RW) become stale.
    ///
    /// Returns false if the object is not Active.
    pub fn seal_object(&mut self, id: ObjectId) -> bool {
        if self.atomic_object_busy(id) {return false;}
        if self.private_heap_object(id) { return false; }
        if let Some(obj) = self.objects.get_mut(&id) {
            if obj.state != ObjectState::Active { return false; }
            obj.generation = obj.generation.next();
            obj.state = ObjectState::Sealed;
            true
        } else {
            false
        }
    }

    /// Total physical memory size of this Fabric.
    pub fn mem_size(&self) -> usize {
        self.memory.len()
    }

    /// Page-aligned end of the highest physically placed object.
    ///
    /// Includes the entire dedicated heap pool when configured. Returns
    /// `Some(0)` if no pool or Active/Sealed placements exist.
    /// Returns `None` on arithmetic overflow (base + size or alignment).
    pub fn physical_high_watermark(&self) -> Option<u64> {
        let mut hwm: u64 = self.private_heap.as_ref().map_or(0, |h| h.end());
        for (&id, &base) in &self.placement {
            if let Some(obj) = self.objects.get(&id) {
                if !matches!(obj.state, ObjectState::Active | ObjectState::Sealed) {
                    continue;
                }
                let end = base.checked_add(obj.size)?;
                let aligned = end.checked_add(0xFFF)? & !0xFFF;
                if aligned > hwm {
                    hwm = aligned;
                }
            }
        }
        Some(hwm)
    }

    /// Final destruction of a privately owned, synchronous isolated realm.
    /// The caller must stop scheduling it and retain no external DMA borrower.
    pub(crate) fn scrub_retired_private_memory(&mut self) {
        self.atomics=None;
        for byte in &mut self.memory { unsafe { std::ptr::write_volatile(byte,0) }; }
    }

    /// Zero the entire physical extent of a placed Active object.
    ///
    /// This guarantees declarative payload semantics: the loader
    /// can zero-fill before initializing contents, ensuring
    /// `initial bytes = contents || 0^(size - |contents|)`
    /// regardless of prior Fabric memory contents.
    ///
    /// Returns false if the object is not Active, not placed, or
    /// the complete [base, base + size) range does not fit in
    /// Fabric memory.
    pub fn zero_object_extent(&mut self, id: ObjectId) -> bool {
        if self.private_heap_object(id) { return false; }
        let obj = match self.objects.get(&id) {
            Some(o) if o.state == ObjectState::Active => o,
            _ => return false,
        };
        let size = obj.size as usize;
        let phys_base = match self.placement.get(&id) {
            Some(&b) => b as usize,
            None => return false,
        };
        let end = match phys_base.checked_add(size) {
            Some(e) if e <= self.memory.len() => e,
            _ => return false,
        };
        if self.atomic_overlap(phys_base as u64,size as u64) || self.heap_pool_overlaps(phys_base as u64, size as u64) { return false; }
        self.clear_pointer_cells_physical(phys_base as u64, size as u64);
        for i in phys_base..end {
            self.memory[i] = 0;
        }
        true
    }

    // ───────────────── Domain management ─────────────────────────

    pub(crate) fn try_create_compiler_domain(&mut self)->Option<DomainId> {
        self.next_domain_id.checked_add(1)?;
        if self.domains.contains_key(&DomainId(self.next_domain_id)) {return None;}
        Some(self.create_domain())
    }

    pub fn create_domain(&mut self) -> DomainId {
        let id = DomainId(self.next_domain_id);
        self.next_domain_id += 1;
        self.domains.insert(id, DomainState {
            id,
            capabilities: Vec::new(),
            device_authorities: Vec::new(),
        });
        id
    }

    pub fn destroy_domain(&mut self, id: DomainId) {
        self.domains.remove(&id);
    }

    /// Number of currently live domains.
    pub fn domain_count(&self) -> usize {
        self.domains.len()
    }

    /// Destroy an object: remove from objects table and placement map.
    /// Does NOT zero physical memory — caller must scrub separately.
    pub fn destroy_object(&mut self, id: ObjectId) {
        if !self.private_heap_object(id) {self.retire_atomic_object(id);}
        if self.private_heap_object(id) { return; }
        self.pointer_stack_objects.remove(&id);
        self.objects.remove(&id);
        self.placement.remove(&id);
    }

    /// Roll back the most-recent fresh object allocation before publication.
    ///
    /// Phase 9.3h uses this only for failed developer-artifact ingress.  It is
    /// deliberately narrower than `destroy_object`: the object must still be
    /// Active, must be the exact most-recent ObjectId, and must not have been
    /// granted into any domain.  Under those conditions the ObjectId was never
    /// architecturally published, so rewinding the allocator restores the exact
    /// pre-attempt Fabric identity state rather than merely leaving an ID hole.
    ///
    /// The placement entry, if any, is removed as part of rollback.  Callers
    /// that composed placement through `PhysicalPlacementManager` must then
    /// release that now-unplaced reservation through the manager's checked
    /// teardown path.
    pub(crate) fn rollback_unpublished_object(&mut self, id: ObjectId) -> bool {
        if self.atomic_object_busy(id) {return false;}
        if self.private_heap.as_ref().is_some_and(|h| id.0 < h.object_id_floor) {
            return false;
        }
        if id.0.checked_add(1) != Some(self.next_object_id) {
            return false;
        }
        let obj = match self.objects.get(&id) {
            Some(obj) if obj.state == ObjectState::Active => obj,
            _ => return false,
        };
        if obj.id != id {
            return false;
        }

        let memory_authority_exists = self.domains.values().any(|domain| {
            domain.capabilities.iter().any(|entry| entry.cap.object() == id)
        });
        let device_authority_exists = self.domains.values().any(|domain| {
            domain.device_authorities.iter().any(|entry| entry.object == id)
        });
        let transaction_exists = self.transactions.iter().any(|tx| tx.request.object == id);
        let fault_record_exists = self.fault_log.iter().any(|fault| fault.object == id);
        if memory_authority_exists
            || device_authority_exists
            || transaction_exists
            || fault_record_exists
        {
            return false;
        }

        self.placement.remove(&id);
        self.objects.remove(&id);
        self.next_object_id = id.0;
        true
    }

    /// Zero physical memory in the range [base..base+size).
    /// Must be called before recycled extents are granted to new domains.
    pub fn zero_physical(&mut self, base: u64, size: u64) {
        if self.atomic_overlap(base,size) || self.heap_pool_overlaps(base, size) { return; }
        let Ok(start) = usize::try_from(base) else { return; };
        let Some(end) = base.checked_add(size).and_then(|end| usize::try_from(end).ok()) else { return; };
        if end <= self.memory.len() {
            self.clear_pointer_cells_physical(base, size);
            self.memory[start..end].fill(0);
        }
    }

    pub fn register_agent(&mut self, id: AgentId, kind: AgentKind, domain: DomainId) {
        self.agents.insert(id, AgentState { id, kind, domain });
    }

    /// Grant a new capability covering a range within an object.
    ///
    /// W⊕X: refuses WRITE or ATOMIC on Sealed objects.
    /// Kind boundary: requires ObjectKind::Memory (not merely "not Device").
    pub fn grant(
        &mut self,
        domain: DomainId,
        object: ObjectId,
        offset: u64,
        length: u64,
        perms: Permissions,
    ) -> Option<Capability64> {
        if self.private_heap_object(object) { return None; }
        if self.pointer_stack_objects.get(&object).is_some_and(|&(_,owner)|owner!=domain) { return None; }
        let obj = self.objects.get(&object)?;
        if obj.kind != ObjectKind::Memory { return None; }
        match obj.state {
            ObjectState::Active => {
                if perms.contains(Permissions::EXECUTE) {
                    return None; // W⊕X: active objects reject execute
                }
            }
            ObjectState::Sealed => {
                if perms.contains(Permissions::WRITE)
                    || perms.contains(Permissions::ATOMIC)
                    || perms.contains(Permissions::SEAL)
                {
                    return None; // W⊕X: sealed objects reject write/atomic/seal
                }
            }
            _ => return None,
        }
        // Overflow-safe range check (Rule 28: match Kleis subtraction form).
        //   Kleis: bvule(cap_len, obj_size) ∧ bvule(cap_off, bvsub(obj_size, cap_len))
        //   Rust:  length <= obj.size       && offset <= obj.size - length
        if length > obj.size { return None; }
        if offset > obj.size - length { return None; }

        let cap = Capability64::new(object, obj.generation, offset, length, perms);
        self.domains.get_mut(&domain)?.capabilities.push(CapabilityEntry {
            cap: cap.clone(),
            authority_id: None,
        });
        Some(cap)
    }

    /// Grant with a specific AuthorityId for capability-table linkage.
    ///
    /// Same validation as `grant`, but the resulting domain entry is
    /// tagged with the provided AuthorityId so it can be removed
    /// precisely by `remove_by_authority_id`.
    ///
    /// Kind boundary: requires ObjectKind::Memory.
    /// AuthorityId uniqueness: rejects an ID already present in the domain
    /// across either memory or device authority collections.
    pub fn grant_with_authority_id(
        &mut self,
        domain: DomainId,
        object: ObjectId,
        offset: u64,
        length: u64,
        perms: Permissions,
        authority_id: AuthorityId,
    ) -> Option<Capability64> {
        if self.private_heap_object(object) { return None; }
        if self.pointer_stack_objects.get(&object).is_some_and(|&(_,owner)|owner!=domain) { return None; }
        let obj = self.objects.get(&object)?;
        if obj.kind != ObjectKind::Memory { return None; }
        // AuthorityId cross-kind uniqueness
        if self.has_authority_id(domain, authority_id) { return None; }
        match obj.state {
            ObjectState::Active => {
                if perms.contains(Permissions::EXECUTE) {
                    return None;
                }
            }
            ObjectState::Sealed => {
                if perms.contains(Permissions::WRITE)
                    || perms.contains(Permissions::ATOMIC)
                    || perms.contains(Permissions::SEAL)
                {
                    return None;
                }
            }
            _ => return None,
        }
        if length > obj.size { return None; }
        if offset > obj.size - length { return None; }

        let cap = Capability64::new(object, obj.generation, offset, length, perms);
        self.domains.get_mut(&domain)?.capabilities.push(CapabilityEntry {
            cap: cap.clone(),
            authority_id: Some(authority_id),
        });
        Some(cap)
    }

    /// Remove the exact authority entry identified by AuthorityId
    /// from a domain.  Returns true if found and removed.
    ///
    /// Searches both memory and device authority collections.
    /// Only removes one entry even if multiple entries have the
    /// same capability value — AuthorityId is unique identity.
    ///
    /// Formal basis: anka_userspace_driver.kleis DROP-2, DROP-3.
    pub fn remove_by_authority_id(
        &mut self,
        domain: DomainId,
        target: AuthorityId,
    ) -> bool {
        let dom = match self.domains.get_mut(&domain) {
            Some(d) => d,
            None => return false,
        };
        if let Some(pos) = dom.capabilities.iter().position(|e| e.authority_id == Some(target)) {
            dom.capabilities.remove(pos);
            true
        } else if let Some(pos) = dom.device_authorities.iter().position(|e| e.authority_id == target) {
            dom.device_authorities.remove(pos);
            true
        } else {
            false
        }
    }

    /// Check whether a specific AuthorityId still exists in a domain.
    ///
    /// Searches both memory (`capabilities`) and device (`device_authorities`)
    /// collections.  AuthorityId is globally unique across kinds.
    ///
    /// Used by resolve_capability() for the full architectural
    /// three-condition check: the cap-table slot says the authority
    /// exists, but the Fabric domain is the ground truth.
    pub fn has_authority_id(&self, domain: DomainId, target: AuthorityId) -> bool {
        match self.domains.get(&domain) {
            Some(d) => {
                d.capabilities.iter().any(|e| e.authority_id == Some(target))
                || d.device_authorities.iter().any(|e| e.authority_id == target)
            }
            None => false,
        }
    }

    /// Cross-domain derivation from an exact AuthorityId.
    ///
    /// Locates the parent capability by AuthorityId in `src_domain`,
    /// validates the subset relationship, and installs a new entry
    /// in `dst_domain` with `new_authority_id`.
    ///
    /// Returns the new Capability64 on success.  Fails if:
    /// - source AuthorityId not found
    /// - subset relationship violated
    /// - destination domain does not exist
    ///
    /// Used by SYS_SEND_CAP for exact-authority derivation.
    pub fn derive_from_authority_id(
        &mut self,
        src_domain: DomainId,
        source_authority_id: AuthorityId,
        dst_domain: DomainId,
        child_offset: u64,
        child_length: u64,
        child_perms: Permissions,
        new_authority_id: AuthorityId,
    ) -> Option<Capability64> {
        // Find the exact parent by AuthorityId
        let parent = {
            let dom = self.domains.get(&src_domain)?;
            let entry = dom.capabilities.iter()
                .find(|e| e.authority_id == Some(source_authority_id))?;
            entry.cap.clone()
        };

        if self.pointer_stack_objects.get(&parent.object()).is_some_and(|&(_,owner)|owner!=dst_domain) { return None; }
        // Kind boundary: require Memory
        let obj = self.objects.get(&parent.object())?;
        if obj.kind != ObjectKind::Memory { return None; }

        // Validate subset relationship
        if !self.validate(&parent) { return None; }
        if !child_perms.is_subset_of(parent.permissions()) { return None; }
        if child_length == 0 { return None; }
        if child_offset < parent.offset() { return None; }
        if child_length > parent.length() { return None; }
        if child_offset - parent.offset() > parent.length() - child_length {
            return None;
        }

        // Enforce AuthorityId uniqueness in destination domain (cross-kind).
        // Normal callers supply a freshly allocated monotonic ID, but this
        // primitive accepts an ID argument and must not manufacture the
        // ambiguity that remove_by_authority_id() assumes cannot exist.
        if self.has_authority_id(dst_domain, new_authority_id) {
            return None;
        }

        let cap = Capability64::new(
            parent.object(),
            parent.generation(),
            child_offset,
            child_length,
            child_perms,
        );
        self.domains.get_mut(&dst_domain)?.capabilities.push(CapabilityEntry {
            cap: cap.clone(),
            authority_id: Some(new_authority_id),
        });
        Some(cap)
    }

    /// Cross-domain device authority derivation from an exact AuthorityId.
    ///
    /// The caller supplies `expected_object`, `expected_generation`, and
    /// `exact_source_rights` from the presented resolved capability slot.
    /// This primitive independently verifies that the backing Fabric entry
    /// matches those values exactly, proving:
    ///
    ///   H_presented = A_backing >= A_child.
    ///
    /// This is the device-kind analogue of `derive_from_authority_id()`.
    /// Device authority is non-spatial: attenuation applies only to rights.
    ///
    /// Returns None if:
    ///   - source AuthorityId does not exist as a device entry in src_domain
    ///   - backing entry does not match expected_object/generation/rights
    ///   - object is not ObjectKind::Device or not ObjectState::Active
    ///   - object generation does not match expected_generation
    ///   - child_rights is not a subset of exact_source_rights
    ///   - new_authority_id already exists in destination domain (cross-kind)
    ///   - destination domain does not exist
    ///
    /// Formal basis: anka_device_capability_transfer.kleis DEVXFER-1..6.
    pub fn derive_device_from_authority_id(
        &mut self,
        src_domain: DomainId,
        source_authority_id: AuthorityId,
        expected_object: ObjectId,
        expected_generation: Generation,
        exact_source_rights: DeviceRights,
        dst_domain: DomainId,
        child_rights: DeviceRights,
        new_authority_id: AuthorityId,
    ) -> Option<(ObjectId, Generation, DeviceRights)> {
        // Find the exact backing entry by AuthorityId in source domain.
        let entry = {
            let dom = self.domains.get(&src_domain)?;
            dom.device_authorities.iter()
                .find(|e| e.authority_id == source_authority_id)?
                .clone()
        };

        // Presented/backing correspondence (Rule 4).
        if entry.object != expected_object { return None; }
        if entry.generation != expected_generation { return None; }
        if entry.rights != exact_source_rights { return None; }

        // Object kind, state, and generation currency.
        let obj = self.objects.get(&expected_object)?;
        if obj.kind != ObjectKind::Device { return None; }
        if obj.state != ObjectState::Active { return None; }
        if obj.generation != expected_generation { return None; }

        // Rights attenuation: child <= source.
        if !child_rights.is_subset_of(exact_source_rights) { return None; }

        // AuthorityId cross-kind uniqueness in destination.
        if self.has_authority_id(dst_domain, new_authority_id) { return None; }

        // Commit: install device authority in destination domain.
        self.domains.get_mut(&dst_domain)?.device_authorities.push(DeviceAuthorityEntry {
            object: expected_object,
            generation: expected_generation,
            rights: child_rights,
            authority_id: new_authority_id,
        });
        Some((expected_object, expected_generation, child_rights))
    }

    /// Derive a child capability from a parent — cannot amplify (I7).
    ///
    /// Kind boundary: parent must name an ObjectKind::Memory object.
    pub fn derive(
        &mut self,
        domain: DomainId,
        parent: &Capability64,
        child_offset: u64,
        child_length: u64,
        child_perms: Permissions,
    ) -> Option<Capability64> {
        if self.pointer_stack_objects.get(&parent.object()).is_some_and(|&(_,owner)|owner!=domain) { return None; }
        // Kind boundary: require Memory
        let obj = self.objects.get(&parent.object())?;
        if obj.kind != ObjectKind::Memory { return None; }
        if !self.validate(parent) { return None; }
        if !child_perms.is_subset_of(parent.permissions()) { return None; }
        if child_offset < parent.offset() { return None; }
        if child_length > parent.length() { return None; }
        if child_offset - parent.offset() > parent.length() - child_length {
            return None;
        }

        let cap = Capability64::new(
            parent.object(),
            parent.generation(),
            child_offset,
            child_length,
            child_perms,
        );
        self.domains.get_mut(&domain)?.capabilities.push(CapabilityEntry {
            cap: cap.clone(),
            authority_id: None,
        });
        Some(cap)
    }

    /// Delegate a narrow DMA span from a source domain into a fresh
    /// DMA domain.
    ///
    /// Proves that `source_domain` has authority over `(object, offset,
    /// length)` with at least `perms`, then creates a new domain and
    /// derives exactly that range into it.  Returns the new domain ID
    /// on success.
    ///
    /// The DMA domain contains only the derived capability — no more.
    /// This realizes the DMA-DELEGATION theorem:
    ///   A_dma ⊆ A_explicitly_delegated.
    ///
    /// Formal basis: anka_block_device.kleis DMA-1..DMA-4.
    /// Kind boundary: requires ObjectKind::Memory.
    pub fn delegate_dma_span(
        &mut self,
        source_domain: DomainId,
        object: ObjectId,
        offset: u64,
        length: u64,
        perms: Permissions,
    ) -> Option<DomainId> {
        if self.pointer_stack_objects.contains_key(&object) { return None; }
        // Kind boundary: require Memory
        let obj = self.objects.get(&object)?;
        if obj.kind != ObjectKind::Memory { return None; }
        let parent = self.find_authorizing_cap(
            source_domain, object, offset, length, perms,
        )?.clone();
        let dma_domain = self.create_domain();
        let result = self.derive(dma_domain, &parent, offset, length, perms);
        if result.is_none() {
            self.destroy_domain(dma_domain);
            return None;
        }
        Some(dma_domain)
    }

    // ───────────────── Device authority (Phase 9.2c) ──────────────

    /// Grant device authority to a domain with a specific AuthorityId.
    ///
    /// Kind boundary: requires ObjectKind::Device.
    /// AuthorityId uniqueness: rejects an ID already present in the domain
    /// across either memory or device authority collections.
    pub fn grant_device_with_authority_id(
        &mut self,
        domain: DomainId,
        object: ObjectId,
        rights: DeviceRights,
        authority_id: AuthorityId,
    ) -> Option<()> {
        if self.private_heap_object(object) { return None; }
        let obj = self.objects.get(&object)?;
        if obj.kind != ObjectKind::Device { return None; }
        if !matches!(obj.state, ObjectState::Active) { return None; }
        // AuthorityId cross-kind uniqueness
        if self.has_authority_id(domain, authority_id) { return None; }

        let obj_gen = obj.generation;
        self.domains.get_mut(&domain)?.device_authorities.push(DeviceAuthorityEntry {
            object,
            generation: obj_gen,
            rights,
            authority_id,
        });
        Some(())
    }

    /// Validate that a device authority entry in a domain matches
    /// the expected parameters exactly.
    ///
    /// Two distinct rights predicates:
    ///   1. A_fabric.rights == exact_slot_rights  (backing matches cap-table)
    ///   2. exact_slot_rights.contains(required_rights)  (sufficient for operation)
    ///
    /// Also verifies: AuthorityId, object, generation, object generation
    /// currency, and ObjectKind::Device.
    pub fn validate_device_authority(
        &self,
        domain: DomainId,
        authority_id: AuthorityId,
        expected_object: ObjectId,
        expected_generation: Generation,
        exact_slot_rights: DeviceRights,
        required_rights: DeviceRights,
    ) -> bool {
        if self.private_heap_object(expected_object) { return false; }
        let dom = match self.domains.get(&domain) {
            Some(d) => d,
            None => return false,
        };
        let entry = match dom.device_authorities.iter()
            .find(|e| e.authority_id == authority_id) {
            Some(e) => e,
            None => return false,
        };

        // Object and generation must match the cap-table slot
        if entry.object != expected_object { return false; }
        if entry.generation != expected_generation { return false; }

        // Rights predicate 1: backing entry rights == slot rights
        if entry.rights != exact_slot_rights { return false; }

        // Rights predicate 2: slot rights contain the required operation right
        if !exact_slot_rights.contains(required_rights) { return false; }

        // Object generation currency
        let obj = match self.objects.get(&expected_object) {
            Some(o) => o,
            None => return false,
        };
        if obj.kind != ObjectKind::Device { return false; }
        if obj.generation != expected_generation { return false; }

        true
    }

    /// Delegate a narrow DMA span from an exact authority entry
    /// (identified by AuthorityId) into a fresh DMA domain.
    ///
    /// Unlike `delegate_dma_span()` which searches the ambient domain,
    /// this primitive locates a specific memory authority by its
    /// AuthorityId and validates that it covers the requested span.
    ///
    /// Independently re-verifies the entry's object/generation and
    /// the underlying object's current generation before creating the
    /// DMA domain — makes the primitive independently safe rather
    /// than relying on its caller's earlier resolve.
    ///
    /// Kind boundary: the located authority must name an ObjectKind::Memory object.
    pub fn delegate_dma_span_from_authority_id(
        &mut self,
        source_domain: DomainId,
        source_authority_id: AuthorityId,
        object: ObjectId,
        offset: u64,
        length: u64,
        perms: Permissions,
    ) -> Option<DomainId> {
        if self.pointer_stack_objects.contains_key(&object) { return None; }
        // Find the exact authority entry
        let parent = {
            let dom = self.domains.get(&source_domain)?;
            let entry = dom.capabilities.iter()
                .find(|e| e.authority_id == Some(source_authority_id))?;
            entry.cap.clone()
        };

        // Independent re-verification: entry names expected object
        if parent.object() != object { return None; }

        // Kind boundary: require Memory
        let obj = self.objects.get(&object)?;
        if obj.kind != ObjectKind::Memory { return None; }

        // Independent re-verification: object generation is current
        if parent.generation() != obj.generation { return None; }

        // Validate the parent capability is still valid
        if !self.validate(&parent) { return None; }

        // Validate the requested span is within the parent
        if !parent.covers(object, offset, length, perms) { return None; }

        // Create narrow DMA domain with exactly the requested span
        let dma_domain = self.create_domain();
        let result = self.derive(dma_domain, &parent, offset, length, perms);
        if result.is_none() {
            self.destroy_domain(dma_domain);
            return None;
        }
        Some(dma_domain)
    }

    /// Write bytes into an Active object (bounds-checked, object-relative).
    ///
    /// This is the formal initialization path for objects that will
    /// later be sealed and become executable.  Once sealed, not even
    /// this method can modify the object's bytes (Active-only check).
    ///
    /// `write_physical()` remains for test bootstrap only.
    pub fn initialize_object(&mut self, id: ObjectId, offset: u64, data: &[u8]) -> bool {
        if self.private_heap_object(id) { return false; }
        let obj = match self.objects.get(&id) {
            Some(o) if o.state == ObjectState::Active => o,
            _ => return false,
        };
        let len = data.len() as u64;
        if len > obj.size { return false; }
        if offset > obj.size - len { return false; }
        let phys_base = match self.placement.get(&id) {
            Some(&b) => b,
            None => return false,
        };
        let Some(base) = phys_base.checked_add(offset).and_then(|p| usize::try_from(p).ok()) else { return false; };
        let Some(end) = base.checked_add(data.len()).filter(|e| *e <= self.memory.len()) else { return false; };
        if self.atomic_overlap(base as u64,len) || self.heap_pool_overlaps(base as u64, len) { return false; }
        self.clear_pointer_cells_physical(base as u64, len);
        self.memory[base..end].copy_from_slice(data);
        true
    }

    // ───────────────── Authorization ─────────────────────────────

    /// Validate a capability against the object table.
    ///
    /// Checks: object alive (Active or Sealed), generation match,
    /// range ⊆ object.  A Sealed object is still alive — it accepts
    /// READ/EXECUTE operations but no WRITE (enforced by `grant()`).
    pub fn validate(&self, cap: &Capability64) -> bool {
        if self.private_heap_object(cap.object()) { return false; }
        if let Some(obj) = self.objects.get(&cap.object()) {
            matches!(obj.state, ObjectState::Active | ObjectState::Sealed)
                && cap.generation() == obj.generation
                && cap.length() <= obj.size
                && cap.offset() <= obj.size - cap.length()
        } else {
            false
        }
    }

    /// Find a valid capability in a domain that covers a specific range
    /// with the required permissions.
    ///
    /// This is the range-exact authority check. The old object-level
    /// `has_authority()` asked only "does the domain have *some* capability
    /// on this object?" — that lets narrow authority amplify to whole-object
    /// authority, violating attenuation (I7).
    ///
    /// This method answers the stronger question:
    ///   ∃ C ∈ D : valid(C) ∧ C ⊢ (O, offset, length, permission)
    pub fn find_authorizing_cap(
        &self,
        domain: DomainId,
        object: ObjectId,
        offset: u64,
        length: u64,
        required: Permissions,
    ) -> Option<&Capability64> {
        self.domains.get(&domain)?.capabilities.iter()
            .map(|e| &e.cap)
            .find(|cap| {
                self.validate(cap)
                    && cap.covers(object, offset, length, required)
            })
    }

    /// Authorize a memory request against a domain's capabilities.
    ///
    /// Set semantics: ∃ C ∈ D : valid(C) ∧ C ⊢ R.
    ///
    /// The function signature takes (domain, request).
    /// It does NOT take AgentId or CoreId (I1, I2).
    pub fn authorize(&self, request: &MemoryRequest) -> AuthResult {
        if let Some(&(_,owner))=self.pointer_stack_objects.get(&request.object) {
            if owner!=request.context.domain || !self.agents.get(&request.context.agent)
                .is_some_and(|a|a.domain==owner && matches!(a.kind,AgentKind::Cpu(_))) {
                return AuthResult::Denied(FaultReason::WrongPermission);
            }
        }
        let domain = match self.domains.get(&request.context.domain) {
            Some(d) => d,
            None => return AuthResult::Denied(FaultReason::NoCapability),
        };

        let required = request.kind.required_permission();
        let length = request.length;
        let mut stale = false;

        for entry in &domain.capabilities {
            if entry.cap.covers(request.object, request.offset, length, required) {
                if self.validate(&entry.cap) {
                    return AuthResult::Authorized(entry.cap.generation());
                }
                stale = true;
            }
        }

        let reason = if stale {
            FaultReason::StaleGeneration
        } else if domain.capabilities.iter().any(|e| {
            e.cap.object() == request.object && self.validate(&e.cap)
        }) {
            FaultReason::WrongPermission
        } else {
            FaultReason::NoCapability
        };

        AuthResult::Denied(reason)
    }

    // ───────────────── Translation ───────────────────────────────

    /// Translate (object, offset) → physical address.
    ///
    /// Knows nothing about whether the caller is allowed.
    /// That decision has already happened (I3).
    ///
    /// Uses checked arithmetic: `base + offset` overflow returns `None`
    /// rather than wrapping.
    pub fn translate(&self, object: ObjectId, offset: u64) -> Option<u64> {
        if self.private_heap_object(object) { return None; }
        let physical = self.placement.get(&object)?.checked_add(offset)?;
        (!self.heap_pool_overlaps(physical, 1)).then_some(physical)
    }

    // ───────────────── Transaction lifecycle ─────────────────────

    /// Submit a request, returning its transaction index.
    ///
    /// Rejects zero-length spans and spans whose `offset + length`
    /// overflows `u64`.  These produce an immediately-faulted
    /// transaction with `InvalidSpan`.
    pub fn submit(
        &mut self,
        request: MemoryRequest,
        write_data: Option<Vec<u8>>,
    ) -> usize {
        let id = TransactionId(self.next_tx_id);
        self.next_tx_id += 1;

        // Validate nonzero, representable span.
        let invalid_span = request.length == 0
            || request.offset.checked_add(request.length).is_none();

        let initial_state = if invalid_span {
            TxState::Requested  // will be faulted immediately below
        } else {
            TxState::Requested
        };

        let tx = Transaction {
            id,
            request,
            state: initial_state,
            auth_generation: None,
            physical_address: None,
            write_data,
            read_data: None,
            scalar_read: false,
            fault: None,
        };
        self.transactions.push(tx);
        let idx = self.transactions.len() - 1;

        if invalid_span {
            self.fault_transaction(idx, FaultReason::InvalidSpan);
        }

        idx
    }

    /// Advance a transaction to its next phase.
    pub fn advance(&mut self, idx: usize) {
        let state = self.transactions[idx].state;
        match state {
            TxState::Requested => self.phase_authorize(idx),
            TxState::Authorized => self.phase_translate(idx),
            TxState::Prepared => self.phase_commit(idx),
            TxState::Committed | TxState::Faulted => {}
        }
    }

    fn phase_authorize(&mut self, idx: usize) {
        let request = self.transactions[idx].request;
        match self.authorize(&request) {
            AuthResult::Authorized(g) => {
                self.transactions[idx].auth_generation = Some(g);
                self.transactions[idx].state = TxState::Authorized;
            }
            AuthResult::Denied(reason) => {
                self.fault_transaction(idx, reason);
            }
        }
    }

    fn phase_translate(&mut self, idx: usize) {
        let request = self.transactions[idx].request;
        match self.translate(request.object, request.offset) {
            Some(phys) => {
                self.transactions[idx].physical_address = Some(phys);
                self.transactions[idx].state = TxState::Prepared;
            }
            None => {
                self.fault_transaction(idx, FaultReason::TranslationFault);
            }
        }
    }

    /// Precommit gate — every mutating Fabric operation crosses this.
    ///
    /// Validates (in order):
    ///   1. Generation revalidation (I5)
    ///   2. Physical address present
    ///   3. Physical span fits in memory (checked arithmetic)
    ///   4. For Write/Atomic: payload present and data.len() == declared length
    ///
    /// Returns `Ok((phys_base, phys_end))` on success.
    /// On failure, faults the transaction and returns `Err(())`.
    /// No memory is read or written before this gate passes.
    fn validate_precommit(&mut self, idx: usize) -> Result<(usize, usize), ()> {
        let request = self.transactions[idx].request;

        // COMMIT-TIME REVALIDATION (I5)
        match self.authorize(&request) {
            AuthResult::Authorized(_gen) => {}
            AuthResult::Denied(reason) => {
                self.fault_transaction(idx, reason);
                return Err(());
            }
        }

        let phys = match self.transactions[idx].physical_address {
            Some(p) => p,
            None => {
                self.fault_transaction(idx, FaultReason::TranslationFault);
                return Err(());
            }
        };

        let length = request.length as usize;

        // Verify physical span fits in memory (checked arithmetic).
        let phys_end = match (phys as usize).checked_add(length) {
            Some(end) if end <= self.memory.len() => end,
            _ => {
                self.fault_transaction(idx, FaultReason::InvalidSpan);
                return Err(());
            }
        };
        // Cover the complete prepared span, including DMA/atomic and a span
        // whose first byte lies outside the dedicated heap pool.
        if self.atomic_overlap(phys,request.length) || self.heap_pool_overlaps(phys, request.length) {
            self.fault_transaction(idx, FaultReason::TranslationFault);
            return Err(());
        }

        if matches!(request.kind,AccessKind::Read|AccessKind::Atomic)
            && !self.aggregate_initialized(phys as usize,length) {
            self.fault_transaction(idx,FaultReason::NoCapability);return Err(());
        }
        // For Write/Atomic: payload must be present and length-matched.
        match request.kind {
            AccessKind::Write | AccessKind::Atomic => {
                match self.transactions[idx].write_data {
                    Some(ref data) if data.len() == length => {}
                    Some(_) => {
                        self.fault_transaction(idx, FaultReason::LengthMismatch);
                        return Err(());
                    }
                    None => {
                        self.fault_transaction(idx, FaultReason::LengthMismatch);
                        return Err(());
                    }
                }
            }
            AccessKind::Read | AccessKind::Fetch => {}
        }

        Ok((phys as usize, phys_end))
    }

    /// Commit phase — all-or-nothing DMA span semantics.
    ///
    /// The write pipeline:
    ///   1. Validate nonzero/representable span (done at submit)
    ///   2. Revalidate generation (I5)
    ///   3. Verify physical bounds (checked arithmetic)
    ///   4. For Write/Atomic: verify payload present, data.len() == declared length
    ///   5. Mutate bytes
    ///
    /// No write occurs before step 5.  Any failure in steps 1-4
    /// produces a fault with zero memory mutation.
    fn phase_commit(&mut self, idx: usize) {
        let (base, end) = match self.validate_precommit(idx) {
            Ok(span) => span,
            Err(()) => return,
        };

        match self.transactions[idx].request.kind {
            AccessKind::Write | AccessKind::Atomic => {
                // Payload presence and length already validated by precommit.
                self.clear_pointer_cells_physical(base as u64, (end - base) as u64);
                let data = self.transactions[idx].write_data.as_ref().unwrap();
                self.memory[base..end].copy_from_slice(data);
            }
            AccessKind::Read | AccessKind::Fetch => {
                // Capture the authorized committed observation.  This must
                // happen inside the commit phase so an asynchronous bus master
                // never has to bypass Fabric and peek at physical memory later.
                let bytes = &self.memory[base..end];
                let payload = if self.transactions[idx].scalar_read {
                    ReadPayload::scalar(bytes)
                } else {
                    ReadPayload::Heap(bytes.to_vec())
                };
                self.transactions[idx].read_data = Some(payload);
            }
        }

        self.transactions[idx].state = TxState::Committed;
    }

    fn fault_transaction(&mut self, idx: usize, reason: FaultReason) {
        let tx = &mut self.transactions[idx];
        tx.state = TxState::Faulted;
        let record = FaultRecord {
            agent: tx.request.context.agent,
            domain: tx.request.context.domain,
            privilege: tx.request.context.privilege,
            transaction: tx.id,
            object: tx.request.object,
            generation: tx.auth_generation,
            offset: tx.request.offset,
            width: tx.request.width,
            length: tx.request.length,
            kind: tx.request.kind,
            pc: None,
            reason,
        };
        tx.fault = Some(record.clone());
        self.fault_log.push(record);
    }

    // ───────────────── Deterministic scheduler ───────────────────

    pub fn run_schedule(&mut self, events: &[Event]) {
        for event in events {
            match event {
                Event::Advance(idx) => self.advance(*idx),
                Event::Revoke(id) => self.revoke(*id),
                Event::Move(id, base) => { self.move_object(*id, *base); }
            }
        }
    }

    // ───────────────── Core integration ─────────────────────────

    /// Execute a complete read transaction, returning data or fault.
    ///
    /// The full lifecycle runs: submit → authorize → translate → commit.
    /// On success, data is read from the translated physical address.
    /// Uses `request.length` (not `width`) for the byte span.
    pub fn execute_read(
        &mut self,
        request: MemoryRequest,
    ) -> Result<Vec<u8>, FaultRecord> {
        let length = request.length as usize;
        let idx = self.submit(request, None);
        self.advance(idx); // authorize
        self.advance(idx); // translate
        self.advance(idx); // commit
        match self.transactions[idx].state {
            TxState::Committed => {
                let data = self.transactions[idx].read_data.as_ref()
                    .expect("committed read transaction must retain read_data").to_vec();
                debug_assert_eq!(data.len(), length);
                Ok(data)
            }
            TxState::Faulted => {
                Err(self.transactions[idx].fault.clone().unwrap())
            }
            _ => unreachable!("transaction not terminal after 3 advances"),
        }
    }

    /// SC110: explicit trusted CPU call site, not inferred from guest AgentId.
    /// Every request still crosses the ordinary submit/authorize/translate/commit
    /// stages. Non-scalar spans keep the general owned snapshot representation.
    fn submit_cpu_read(&mut self, request: MemoryRequest) -> usize {
        let scalar = matches!(request.kind, AccessKind::Read | AccessKind::Fetch)
            && request.length == request.width.bytes();
        let idx = self.submit(request, None);
        self.transactions[idx].scalar_read = scalar;
        idx
    }

    pub(crate) fn execute_cpu_read(&mut self, request: MemoryRequest)
        -> Result<ReadPayload, FaultRecord>
    {
        // All callers construct Read/Fetch. Misuse must not perform a write.
        assert!(matches!(request.kind, AccessKind::Read | AccessKind::Fetch));
        let idx = self.submit_cpu_read(request);
        self.advance(idx);
        self.advance(idx);
        self.advance(idx);
        match self.transactions[idx].state {
            TxState::Committed => Ok(self.transactions[idx].read_data.as_ref()
                .expect("committed CPU read must retain its observation").clone()),
            TxState::Faulted => Err(self.transactions[idx].fault.clone().unwrap()),
            _ => unreachable!("transaction not terminal after 3 advances"),
        }
    }

    /// Execute a complete write transaction, or return a fault.
    pub fn execute_write(
        &mut self,
        request: MemoryRequest,
        data: Vec<u8>,
    ) -> Result<(), FaultRecord> {
        let idx = self.submit(request, Some(data));
        self.advance(idx);
        self.advance(idx);
        self.advance(idx);
        match self.transactions[idx].state {
            TxState::Committed => Ok(()),
            TxState::Faulted => {
                Err(self.transactions[idx].fault.clone().unwrap())
            }
            _ => unreachable!("transaction not terminal after 3 advances"),
        }
    }

    /// Execute an atomic exchange: read old value, write new value,
    /// one indivisible transaction.  Under SC this is guaranteed
    /// atomic because only one core steps at a time.
    ///
    /// Both the old-value read and the new-value write cross the
    /// same `validate_precommit` gate.  No memory is accessed before
    /// all precommit checks pass.
    pub fn execute_atomic_xchg(
        &mut self,
        request: MemoryRequest,
        new_value: Vec<u8>,
    ) -> Result<Vec<u8>, FaultRecord> {
        let idx = self.submit(request, Some(new_value));
        self.advance(idx); // authorize
        self.advance(idx); // translate -> Prepared

        if self.transactions[idx].state == TxState::Faulted {
            return Err(self.transactions[idx].fault.clone().unwrap());
        }

        // Run the full precommit gate BEFORE reading memory.
        // This validates generation, physical bounds, and payload length.
        let (base, end) = match self.validate_precommit(idx) {
            Ok(span) => span,
            Err(()) => {
                return Err(self.transactions[idx].fault.clone().unwrap());
            }
        };

        // Precommit passed — safe to read old value.
        let old_value = self.memory[base..end].to_vec();

        // Write new value. Payload and kind invalidation commit together.
        self.clear_pointer_cells_physical(base as u64, (end - base) as u64);
        let data = self.transactions[idx].write_data.as_ref().unwrap();
        self.memory[base..end].copy_from_slice(data);
        self.transactions[idx].state = TxState::Committed;

        Ok(old_value)
    }


    pub(crate) fn can_protect_pointer_stack(&self, object:ObjectId,owner:u64,domain:DomainId) -> bool {
        if self.pointer_stack_objects.get(&object).is_some_and(|&binding|binding!=(owner,domain)) {return false;}
        if self.domains.values().any(|d|d.id!=domain&&d.capabilities.iter().any(|e|e.cap.object()==object)) {return false;}
        // Existing exported/device authority cannot be retroactively declared drained.
        for agent in self.agents.values() {
            if !matches!(agent.kind,AgentKind::Cpu(_)) {
                if self.domains.get(&agent.domain).is_some_and(|d| d.capabilities.iter().any(|e| e.cap.object()==object)) { return false; }
            }
        }
        if self.domains.values().any(|d| d.capabilities.iter().any(|e|
            e.cap.object()==object && !self.agents.values().any(|a| a.domain==d.id && matches!(a.kind,AgentKind::Cpu(_))))) { return false; }
        true
    }

    pub(crate) fn protect_pointer_stack(&mut self, object:ObjectId,owner:u64,domain:DomainId) -> bool {
        if !self.can_protect_pointer_stack(object,owner,domain) {return false;}
        self.pointer_stack_objects.insert(object,(owner,domain));
        true
    }

    pub(crate) fn retire_pointer_frame(&mut self, scope:super::scoped_pointers::Scope,
        locals:&[super::scoped_pointers::ScopedPointer]) -> Result<(),super::core::PointerMachineError> {
        self.scoped_pointers.leave_scope(scope).map_err(super::core::PointerMachineError::Pointer)?;
        self.prune_aggregate_initialization();
        // Escaped register/cell tokens remain opaque but lifetime authentication
        // rejects them. Remove kind only in cells belonging to retiring storage.
        for pointer in locals {
            self.retire_atomic_local(*pointer);
            let length=self.scoped_pointers.storage_span(*pointer).map(|(_,n)| n).unwrap_or(0);
            if let Some(super::scoped_pointers::PointerBacking { object, generation, offset }) = self.scoped_pointers.take_backing(*pointer) {
                self.pointer_cells.retain(|(o,g,at),_| *o!=object||*g!=generation||
                    !(*at>=offset && *at-offset<length));
            }
        }
        Ok(())
    }

    /// Trusted scoped registration binds the lifetime to actual Fabric identity.
    pub(crate) fn register_scoped_pointer(&mut self, scope: super::scoped_pointers::Scope,
        request: MemoryRequest, address: u64, writable: bool)
        -> Result<super::scoped_pointers::ScopedPointer, super::core::PointerMachineError> {
        let backing = self.checked_local_backing(&request, writable)?;
        let pointer = self.scoped_pointers.register(scope, request.context.domain.0, address, request.length, writable)
            .map_err(super::core::PointerMachineError::Pointer)?;
        self.scoped_pointers.bind_backing(pointer, backing);
        Ok(pointer)
    }

    fn checked_local_backing(&self, request: &MemoryRequest, writable: bool)
        -> Result<super::scoped_pointers::PointerBacking, super::core::PointerMachineError> {
        use super::core::PointerMachineError as E;
        if request.length == 0 { return Err(E::Pointer(super::scoped_pointers::PointerError::InvalidRange)); }
        let mut checked = request.clone();
        checked.kind = AccessKind::Read;
        let generation = match self.authorize(&checked) {
            AuthResult::Authorized(generation) => generation,
            AuthResult::Denied(reason) => return Err(E::Fabric(self.pointer_cell_fault(&checked, reason))),
        };
        if writable {
            checked.kind = AccessKind::Write;
            if let AuthResult::Denied(reason) = self.authorize(&checked) {
                return Err(E::Fabric(self.pointer_cell_fault(&checked, reason)));
            }
        }
        let phys = self.translate(request.object, request.offset).ok_or(E::Unmapped)?;
        if phys.checked_add(request.length).is_none_or(|end| end > self.memory.len() as u64) { return Err(E::Unmapped); }
        Ok(super::scoped_pointers::PointerBacking { object: request.object, generation, offset: request.offset })
    }

    pub(crate) fn scoped_pointer_backing(&self, pointer: super::scoped_pointers::ScopedPointer, domain: DomainId)
        -> Result<(ObjectId, u64), super::core::PointerMachineError> {
        use super::core::PointerMachineError as E;
        self.scoped_pointers.add(pointer, domain.0, 0).map_err(E::Pointer)?;
        let super::scoped_pointers::PointerBacking { object, generation, offset } =
            self.scoped_pointers.backing(pointer).ok_or(E::MissingKind)?;
        if self.objects.get(&object).is_none_or(|o| o.generation != generation || !matches!(o.state, ObjectState::Active | ObjectState::Sealed)) {
            return Err(E::Pointer(super::scoped_pointers::PointerError::Stale));
        }
        Ok((object, offset.checked_add(pointer.words()[1]).ok_or(E::Unmapped)?))
    }

    /// One generation-current READ grant covers the complete output range.
    /// Empty ranges validate the point inclusively without weakening covers(),
    /// which intentionally rejects zero-width memory transactions elsewhere.
    pub(crate) fn authorize_pointer_output(&self, agent: AgentId, domain: DomainId,
        object: ObjectId, offset: u64, length: u64) -> bool {
        self.authorize_pointer_span(agent, domain, object, offset, length, AccessKind::Read)
    }

    pub(crate) fn authorize_pointer_input(&self, agent: AgentId, domain: DomainId,
        object: ObjectId, offset: u64, length: u64) -> bool {
        self.authorize_pointer_span(agent, domain, object, offset, length, AccessKind::Write)
    }

    fn authorize_pointer_span(&self, agent: AgentId, domain: DomainId,
        object: ObjectId, offset: u64, length: u64, kind: AccessKind) -> bool {
        if !self.agents.get(&agent).is_some_and(|a|
            a.domain == domain && matches!(a.kind, AgentKind::Cpu(_))) { return false; }
        if self.pointer_stack_objects.get(&object).is_some_and(|(_, owner)| *owner != domain) {
            return false;
        }
        if length != 0 {
            if self.atomics.is_some() && self.translate(object,offset).is_some_and(|p|self.atomic_overlap(p,length)) {return false;}
            let req = MemoryRequest { context: AccessContext { agent, domain,
                privilege: Privilege::Supervisor }, object, offset,
                width: Width::Byte, length, kind };
            return matches!(self.authorize(&req), AuthResult::Authorized(_));
        }
        let Some(obj) = self.objects.get(&object) else { return false; };
        if offset > obj.size { return false; }
        self.domains.get(&domain).is_some_and(|d| d.capabilities.iter().any(|entry| {
            let cap = &entry.cap;
            cap.object() == object && self.validate(cap)
                && cap.permissions().contains(kind.required_permission())
                && offset >= cap.offset() && offset - cap.offset() <= cap.length()
        }))
    }

    /// Additional file-transport check after authenticating a nonheap span.
    /// Compare physical ranges so aliases cannot hide an overlapping pointer
    /// cell. Inspect kind even when the pointer held in that cell is stale.
    /// This is a predicate, not an access grant; caller retains exclusive custody.
    pub(crate) fn file_buffer_has_no_pointer_cells(&self, object: ObjectId,
        offset: u64, length: u64) -> bool {
        if length == 0 { return false; }
        let Some(base) = self.translate(object, offset) else { return false; };
        let Some(end) = base.checked_add(length).filter(|&n| n <= self.memory.len() as u64)
            else { return false; };
        !self.atomic_overlap(base,length) && self.pointer_cells.keys().all(|(object, _, offset)| {
            let Some(cell) = self.translate(*object, *offset) else { return false; };
            let Some(cell_end) = cell.checked_add(16) else { return false; };
            end <= cell || cell_end <= base
        })
    }

    /// All successful byte writers, including DMA/atomic/bootstrap, share this barrier.
    fn clear_pointer_cells_physical(&mut self, base: u64, length: u64) {
        if length == 0 { return; }
        let end = base.checked_add(length).expect("validated physical span");
        self.mark_aggregate_initialized(base, length);
        self.invalidate_union_pointer_cells(base as usize,length as usize);
        let placement = &self.placement;
        self.pointer_cells.retain(|(object, _, offset), _| {
            let Some(cell) = placement.get(object).and_then(|p| p.checked_add(*offset)) else { return false; };
            let Some(cell_end) = cell.checked_add(16) else { return false; };
            !(base < cell_end && cell < end)
        });
    }

    /// Serialized coherent pointer store. Source kind is an opaque trusted token.
    /// Ordinary writes can clear kind but cannot create it.
    pub(crate) fn store_pointer_cell(&mut self, request: MemoryRequest,
        pointer: Option<super::scoped_pointers::ScopedPointer>) -> Result<(), FaultRecord> {
        if let Some(pointer) = pointer {
            if !self.scoped_pointers.opaque_owner(pointer).is_some_and(|o|o.domain==request.context.domain) {
                self.scoped_pointer_backing(pointer, request.context.domain).map_err(|_| self.pointer_cell_fault(&request, FaultReason::NoCapability))?;
            }
        }
        let key = self.checked_pointer_cell(&request, AccessKind::Write)?;
        let words = pointer.map(|p| p.words()).unwrap_or([0, 0]);
        let mut bytes = words[0].to_le_bytes().to_vec();
        bytes.extend_from_slice(&words[1].to_le_bytes());
        self.execute_write(request, bytes)?;
        if let Some(pointer) = pointer { self.pointer_cells.insert(key, pointer); }
        Ok(())
    }

    /// Payload and protected kind are observed under the same exclusive Fabric borrow.
    pub(crate) fn load_pointer_cell(&mut self, request: MemoryRequest)
        -> Result<Option<super::scoped_pointers::ScopedPointer>, FaultRecord> {
        let key = self.checked_pointer_cell(&request, AccessKind::Read)?;
        let bytes = self.execute_read(request.clone())?;
        if let Some(pointer) = self.pointer_cells.get(&key).copied() {
            let words = pointer.words();
            if bytes[..8] == words[0].to_le_bytes() && bytes[8..] == words[1].to_le_bytes() {
                return Ok(Some(pointer));
            }
        } else if bytes.iter().all(|b| *b == 0) { return Ok(None); }
        Err(self.pointer_cell_fault(&request, FaultReason::NoCapability))
    }

    fn checked_pointer_cell(&self, request: &MemoryRequest, kind: AccessKind)
        -> Result<(ObjectId, Generation, u64), FaultRecord> {
        if request.kind != kind || request.length != 16 || request.offset % 16 != 0 {
            return Err(self.pointer_cell_fault(request, FaultReason::InvalidSpan));
        }
        let object = self.objects.get(&request.object)
            .ok_or_else(|| self.pointer_cell_fault(request, FaultReason::InvalidObject))?;
        Ok((request.object, object.generation, request.offset))
    }

    fn pointer_cell_fault(&self, request: &MemoryRequest, reason: FaultReason) -> FaultRecord {
        FaultRecord { agent: request.context.agent, domain: request.context.domain,
            privilege: request.context.privilege, transaction: TransactionId(0),
            object: request.object, generation: self.objects.get(&request.object).map(|o| o.generation),
            offset: request.offset, width: request.width, length: request.length,
            kind: request.kind, pc: None, reason }
    }

    // ───────────────── Observation ───────────────────────────────

    /// Sealed publication inputs may include tools that have executed. Require
    /// completed transactions, without applying the output-only no-FETCH rule.
    pub(crate) fn compiler_provenance_quiescent(&self) -> bool {
        self.transactions.iter().all(|tx| tx.state.is_terminal())
    }

    /// Checked before each compiler trace collection, including the final round.
    /// Even a faulted attempt to fetch generated output invalidates compile-only.
    pub(crate) fn compiler_trace_safe(&self, output: ObjectId) -> bool {
        self.transactions.iter().all(|tx| tx.state.is_terminal()
            && !(tx.request.object == output && tx.request.kind == AccessKind::Fetch))
    }

    /// Reserve a terminal CPU-only trace directory before accounted execution.
    /// The caller separately excludes devices and bounds instructions per slice.
    pub(crate) fn collect_admitted_compiler_trace(&mut self)->bool {
        #[cfg(test)]
        if self.transactions.iter().any(|tx|!tx.state.is_terminal())
            || self.transactions.capacity()>self.compiler_trace_records() || self.fault_log.capacity()>CompilerTraceConfig::FAULTS {
            self.diagnostic_compiler_trace();
        }
        if !self.discard_completed_compiler_trace() {return false;}
        // Caller excludes devices/non-CPU agents: no controller retains indices.
        self.fault_log.clear();
        self.transactions.capacity()<=self.compiler_trace_records() && self.fault_log.capacity()<=CompilerTraceConfig::FAULTS
    }

    #[cfg(test)]
    pub(crate) fn diagnostic_compiler_trace(&self) {
        eprintln!("compiler diagnostic: transactions len={} capacity={} nonterminal={} faults len={} capacity={} configured_records={}",
            self.transactions.len(),self.transactions.capacity(),
            self.transactions.iter().filter(|tx|!tx.state.is_terminal()).count(),
            self.fault_log.len(),self.fault_log.capacity(),self.compiler_trace_records());
        for fault in self.fault_log.iter().rev().take(8) {
            eprintln!("compiler diagnostic: fabric fault {fault:?}");
        }
    }

    #[cfg(test)]
    pub(crate) fn diagnostic_transaction_counts(&self)->(usize,u64) {
        (self.transactions.len(),self.next_tx_id)
    }

    pub(crate) fn application_run_storage_ok(&self)->bool {
        self.memory.capacity()<=0x1000000
            && self.scoped_pointers.fixed_metadata_bytes()<=64*1024*1024
    }
    pub(crate) fn collect_application_run_trace(&mut self,capacity:usize)->bool {
        if !self.discard_completed_compiler_trace() {return false;}
        self.fault_log.clear();
        self.transactions.capacity()<=capacity && self.fault_log.capacity()<=1
    }

    /// Charge the selected transaction directory and scalar/pointer payloads.
    /// The one fault slot is the realm's stop-on-first-fault protocol.
    pub(crate) fn application_trace_storage_bytes(records:usize)->Result<u64,String> {
        let stride=std::mem::size_of::<Transaction>().checked_add(32)
            .ok_or("application trace stride overflows")?;
        let bytes=records.checked_mul(stride)
            .and_then(|n|n.checked_add(std::mem::size_of::<FaultRecord>()))
            .filter(|n|records!=0 && *n<=isize::MAX as usize)
            .ok_or("application trace_records must be nonzero and its storage must fit isize")?;
        u64::try_from(bytes).map_err(|_|"application trace storage overflows u64".into())
    }

    /// CPU-only phase transition after publication/provenance validation.
    /// A cleared Vec retains the linker's old allocation. Replace that empty
    /// history with the application's selected capacity, rather than raising
    /// the limit or silently retaining a larger allocation. Allocate first:
    /// live work, faults and allocation failures leave existing evidence intact.
    pub(crate) fn prepare_application_trace(&mut self,capacity:usize)->Result<(),String> {
        Self::application_trace_storage_bytes(capacity)?;
        if self.compiler_trace_config.is_some() || self.timer.is_some()
            || self.agents.values().any(|a|!matches!(a.kind,AgentKind::Cpu(_)))
            || !self.compiler_provenance_quiescent() || !self.fault_log.is_empty() {
            return Err(format!("application trace handoff requires quiescent CPU-only history without faults or an installed compiler trace profile; retained={} capacity={} faults={}",
                self.transactions.len(),self.transactions.capacity(),self.fault_log.len()));
        }
        let mut transactions=Vec::new();
        transactions.try_reserve_exact(capacity).map_err(|_|format!("application trace reservation failed: requested_records={capacity}"))?;
        let mut faults=Vec::new();
        faults.try_reserve_exact(1).map_err(|_|"application fault-slot reservation failed".to_string())?;
        if transactions.capacity()!=capacity || faults.capacity()!=1 {
            return Err("application trace allocator exceeded selected capacity".into());
        }
        #[cfg(test)]
        eprintln!("application trace handoff: retired={} previous_capacity={} selected_records={} next_transaction_id={}",
            self.transactions.len(),self.transactions.capacity(),capacity,self.next_tx_id);
        self.transactions=transactions;
        self.fault_log=faults;
        Ok(())
    }

    pub(crate) fn prepare_preprocessor_trace(&mut self,capacity:usize)->Result<(),()> {
        if !self.discard_completed_compiler_trace() || !self.fault_log.is_empty() {return Err(());}
        self.transactions.try_reserve_exact(capacity).map_err(|_|())?;
        self.fault_log.try_reserve_exact(1).map_err(|_|())?;
        if self.transactions.capacity()>capacity || self.fault_log.capacity()>1 {return Err(());}
        Ok(())
    }
    pub(crate) fn preprocessor_trace_within_bounds(&self,capacity:usize)->bool {
        self.transactions.len()<=capacity && self.transactions.capacity()<=capacity
            && self.fault_log.capacity()<=1
    }

    /// CPU-only transient compiler harness: no device ledger retains vector
    /// indices. Drop terminal diagnostic history, preserving monotonic Tx IDs.
    pub(crate) fn discard_completed_compiler_trace(&mut self) -> bool {
        if self.transactions.iter().any(|t| !t.state.is_terminal()) {return false;}
        self.transactions.clear();true
    }

    pub fn transaction(&self, idx: usize) -> &Transaction {
        &self.transactions[idx]
    }

    pub fn read_physical(&self, addr: u64, len: u64) -> &[u8] {
        self.try_read_physical(addr, len).expect("physical read outside accessible RAM")
    }

    /// Trusted diagnostics/bootstrap do not bypass the dedicated heap pool.
    pub fn try_read_physical(&self, addr: u64, len: u64) -> Option<&[u8]> {
        if self.heap_pool_overlaps(addr, len) { return None; }
        let a = usize::try_from(addr).ok()?;
        let end = usize::try_from(addr.checked_add(len)?).ok()?;
        self.memory.get(a..end)
    }

    pub fn write_physical(&mut self, addr: u64, data: &[u8]) {
        assert!(self.try_write_physical(addr, data), "physical write outside accessible RAM");
    }

    pub fn try_write_physical(&mut self, addr: u64, data: &[u8]) -> bool {
        if self.atomic_overlap(addr,data.len() as u64) || self.heap_pool_overlaps(addr, data.len() as u64) { return false; }
        let Ok(a) = usize::try_from(addr) else { return false; };
        let Some(end) = a.checked_add(data.len()).filter(|end| *end <= self.memory.len()) else { return false; };
        self.clear_pointer_cells_physical(addr, data.len() as u64);
        self.memory[a..end].copy_from_slice(data);
        true
    }

    fn mem4(&self, addr: u64) -> [u8; 4] {
        let s = self.read_physical(addr, 4);
        [s[0], s[1], s[2], s[3]]
    }
}

// ───────────────────────────────────────────────────────────────────
// Helper: build a MemoryRequest
// ───────────────────────────────────────────────────────────────────

/// Build a CPU-style MemoryRequest where `length` is derived from `width`.
pub fn request(
    agent: AgentId,
    domain: DomainId,
    object: ObjectId,
    offset: u64,
    width: Width,
    kind: AccessKind,
) -> MemoryRequest {
    MemoryRequest {
        context: AccessContext {
            agent,
            domain,
            privilege: Privilege::User,
        },
        object,
        offset,
        width,
        length: width.bytes(),
        kind,
    }
}

/// Build a DMA-span MemoryRequest with explicit byte length.
///
/// `width` is set to `Width::Byte` as an ISA placeholder — the Fabric
/// uses `length`, not `width`, for authorization and commit.
pub fn dma_request(
    agent: AgentId,
    domain: DomainId,
    object: ObjectId,
    offset: u64,
    length: u64,
    kind: AccessKind,
) -> MemoryRequest {
    MemoryRequest {
        context: AccessContext {
            agent,
            domain,
            privilege: Privilege::User,
        },
        object,
        offset,
        width: Width::Byte,
        length,
        kind,
    }
}

// ═══════════════════════════════════════════════════════════════════
// Tests — invariants I1–I9 and exit criterion
// ═══════════════════════════════════════════════════════════════════

#[cfg(test)]
mod tests {
    use super::*;

    const CPU0: AgentId = AgentId(0);
    const CPU1: AgentId = AgentId(1);
    const DMA0: AgentId = AgentId(2);

    const SENTINEL: [u8; 4] = [0xCA, 0xFE, 0xBA, 0xBE];
    const PAYLOAD_A: [u8; 4] = [0xDE, 0xAD, 0xBE, 0xEF];
    const PAYLOAD_B: [u8; 4] = [0x11, 0x22, 0x33, 0x44];

    fn setup_basic() -> (Fabric, ObjectId, DomainId) {
        let mut f = Fabric::new(0x100000);
        let obj = f.alloc_object("buffer", 0x1000, ObjectKind::Memory);
        f.place_object(obj, 0x4000);
        f.write_physical(0x4000, &SENTINEL);
        let dom = f.create_domain();
        f.grant(dom, obj, 0, 0x1000, Permissions::RW);
        (f, obj, dom)
    }

    fn write_req(agent: AgentId, domain: DomainId, obj: ObjectId, off: u64) -> MemoryRequest {
        request(agent, domain, obj, off, Width::Word, AccessKind::Write)
    }

    fn read_req(agent: AgentId, domain: DomainId, obj: ObjectId, off: u64) -> MemoryRequest {
        request(agent, domain, obj, off, Width::Word, AccessKind::Read)
    }

    // ═══════════════════════════════════════════════════════════
    // Basic operations
    // ═══════════════════════════════════════════════════════════

    #[test]
    fn gf130_local_file_buffer_check_covers_partial_and_stale_cells() {
        let (mut f, object, domain) = setup_basic();
        f.register_agent(CPU0, AgentKind::Cpu(CoreId(0)), domain);
        assert!(f.protect_pointer_stack(object,7,domain));
        let mut req = read_req(CPU0, domain, object, 0); req.length = 16;
        let (scope, locals) = f.issue_pointer_frame(7, req.clone(), 0x8000,
            vec![(req.clone(), 0x8000, true)]).unwrap();
        let mut cell = req.clone(); cell.offset = 16; cell.kind = AccessKind::Write;
        f.store_pointer_cell(cell.clone(), Some(locals[0])).unwrap();
        let tags = f.pointer_cells.clone();let bytes = f.read_physical(0x4000, 48).to_vec();
        for (offset,length) in [(15,2),(16,16),(17,1),(31,1)] {
            assert!(!f.file_buffer_has_no_pointer_cells(object,offset,length));
        }
        assert!(f.file_buffer_has_no_pointer_cells(object,0,16));
        assert!(f.file_buffer_has_no_pointer_cells(object,32,16));
        assert!(!f.file_buffer_has_no_pointer_cells(object,u64::MAX,2));
        assert_eq!(f.pointer_cells,tags);assert_eq!(f.read_physical(0x4000,48),bytes);
        // The cell is outside the retiring local's storage; its stale kind
        // remains protected from file transport until an ordinary store clears it.
        f.retire_pointer_frame(scope,&locals).unwrap();
        assert!(!f.file_buffer_has_no_pointer_cells(object,16,1));
        f.execute_write(cell,vec![0;16]).unwrap();
        assert!(f.file_buffer_has_no_pointer_cells(object,16,16));
    }

    #[test]
    fn a21_frame_preflight_rejection_preserves_identity_backing_tags_and_payload() {
        let (mut f, object, domain) = setup_basic();
        f.register_agent(CPU0, AgentKind::Cpu(CoreId(0)), domain);
        assert!(f.protect_pointer_stack(object,7,domain));
        f.scoped_pointers = super::super::scoped_pointers::ScopedPointers::new(4);
        let mut request = read_req(CPU0, domain, object, 0);
        request.length = 16;
        let (scope, locals) = f.issue_pointer_frame(7, request.clone(), 0x8000, vec![(request.clone(), 0x8000, true)]).unwrap();
        let pointer = locals[0];
        // A real previously issued pointer tag must survive a late bad entry,
        // including when an earlier candidate overlaps its physical storage.
        let mut cell = request; cell.kind = AccessKind::Write;
        f.store_pointer_cell(cell, Some(pointer)).unwrap();
        let before = format!("{:?}", f.scoped_pointers);
        let tags = f.pointer_cells.clone();
        let bytes = f.read_physical(0x4000, 16).to_vec();
        let mut denied = request.clone();
        denied.offset = 0x1000;
        assert!(f.issue_pointer_frame(7, request.clone(), 0x8000, vec![(request.clone(), 0x8000, true), (denied, 0x8020, true)]).is_err());
        assert_eq!(format!("{:?}", f.scoped_pointers), before);
        assert_eq!(f.pointer_cells, tags);
        assert_eq!(f.read_physical(0x4000, 16), bytes);
        assert_eq!(f.scoped_pointer_backing(pointer, domain).unwrap(), (object, 0));
        // Capacity and overflow denial also happen before the first mutation.
        assert!(f.issue_pointer_frame(7, request.clone(), 0x8000, vec![(request.clone(), 0x8000, true); 4]).is_err());
        assert!(f.issue_pointer_frame(7, request.clone(), 0x8000, vec![(request.clone(), u64::MAX, true)]).is_err());
        assert_eq!(format!("{:?}", f.scoped_pointers), before);
        f.retire_pointer_frame(scope, &locals).unwrap();
        assert!(f.pointer_cells.is_empty());
        assert!(f.scoped_pointer_backing(pointer, domain).is_err());
        let (_, next) = f.issue_pointer_frame(7, request.clone(), 0x8000, vec![(request, 0x8000, true)]).unwrap();
        assert_eq!(next[0].words()[0] as u32, pointer.words()[0] as u32);
        assert_ne!(next[0].words()[0], pointer.words()[0]);
        assert_eq!(f.scoped_pointer_backing(next[0], domain).unwrap(), (object, 0));
    }

    #[test]
    fn protected_stack_refuses_later_sharing_and_device_access() {
        let (mut fabric,object,domain)=setup_basic();
        fabric.register_agent(CPU0,AgentKind::Cpu(CoreId(0)),domain);
        assert!(fabric.protect_pointer_stack(object,7,domain));
        let parent=fabric.find_authorizing_cap(domain,object,0,8,Permissions::READ).unwrap().clone();
        let other=fabric.create_domain();
        assert!(fabric.grant(other,object,0,8,Permissions::READ).is_none());
        assert!(fabric.derive(other,&parent,0,8,Permissions::READ).is_none());
        assert!(fabric.delegate_dma_span(domain,object,0,8,Permissions::READ).is_none());
        fabric.register_agent(AgentId(99),AgentKind::Dma,domain);
        assert!(matches!(fabric.authorize(&read_req(AgentId(99),domain,object,0)),AuthResult::Denied(_)));
        assert!(matches!(fabric.authorize(&read_req(CPU0,domain,object,0)),AuthResult::Authorized(_)));
    }

    #[test]
    fn compiler_trace_collection_preserves_active_transactions_and_ids() {
        let mut fabric=Fabric::new(4096);
        let object=fabric.alloc_object("trace",8,ObjectKind::Memory);
        fabric.place_object(object,0);
        let domain=fabric.create_domain();fabric.grant(domain,object,0,8,Permissions::RW);
        let request=read_req(CPU0,domain,object,0);
        let index=fabric.submit(request,None);let first=fabric.transaction(index).id;
        assert!(!fabric.compiler_trace_safe(object));
        assert!(!fabric.compiler_provenance_quiescent());
        assert!(!fabric.discard_completed_compiler_trace());
        fabric.advance(index);fabric.advance(index);fabric.advance(index);
        assert!(fabric.compiler_trace_safe(object));
        assert!(fabric.compiler_provenance_quiescent());
        assert!(fabric.discard_completed_compiler_trace());
        let next=fabric.submit(request,None);
        assert!(fabric.transaction(next).id.0>first.0);
        assert_eq!(fabric.read_physical(0,8),&[0;8]);
    }

    #[test]
    fn basic_commit() {
        let (mut f, obj, dom) = setup_basic();
        let idx = f.submit(write_req(CPU0, dom, obj, 0), Some(PAYLOAD_A.to_vec()));
        f.advance(idx); // Authorize
        f.advance(idx); // Translate
        f.advance(idx); // Commit
        assert_eq!(f.transaction(idx).state, TxState::Committed);
        assert_eq!(f.mem4(0x4000), PAYLOAD_A);
    }

    #[test]
    fn no_capability_denied() {
        let (mut f, obj, _dom) = setup_basic();
        let empty_dom = f.create_domain();
        let idx = f.submit(write_req(CPU0, empty_dom, obj, 0), Some(PAYLOAD_A.to_vec()));
        f.advance(idx);
        assert_eq!(f.transaction(idx).state, TxState::Faulted);
        assert_eq!(f.transaction(idx).fault.as_ref().unwrap().reason, FaultReason::NoCapability);
        assert_eq!(f.mem4(0x4000), SENTINEL, "denied write corrupted memory");
    }

    // ═══════════════════════════════════════════════════════════
    // I1: Authority is independent of AgentId
    // ═══════════════════════════════════════════════════════════

    #[test]
    fn i1_authority_independent_of_agent() {
        let (f, obj, dom) = setup_basic();

        let req_cpu0 = write_req(CPU0, dom, obj, 0);
        let req_cpu1 = write_req(CPU1, dom, obj, 0);
        let req_dma0 = write_req(DMA0, dom, obj, 0);

        let r0 = matches!(f.authorize(&req_cpu0), AuthResult::Authorized(_));
        let r1 = matches!(f.authorize(&req_cpu1), AuthResult::Authorized(_));
        let r2 = matches!(f.authorize(&req_dma0), AuthResult::Authorized(_));

        assert_eq!(r0, r1, "I1: same domain, different agents, different result");
        assert_eq!(r1, r2, "I1: CPU vs DMA with same domain diverged");
    }

    // ═══════════════════════════════════════════════════════════
    // I2: Authority is independent of CoreId
    // ═══════════════════════════════════════════════════════════

    #[test]
    fn i2_domain_migration_preserves_authority() {
        let (mut f, obj, dom) = setup_basic();

        // Agent initially on Core 0
        f.register_agent(CPU0, AgentKind::Cpu(CoreId(0)), dom);
        let req = write_req(CPU0, dom, obj, 0);
        let before = matches!(f.authorize(&req), AuthResult::Authorized(_));

        // "Migrate" domain to Core 3 (just change agent's core metadata)
        f.agents.get_mut(&CPU0).unwrap().kind = AgentKind::Cpu(CoreId(3));
        let after = matches!(f.authorize(&req), AuthResult::Authorized(_));

        assert_eq!(before, after, "I2: domain migration changed authorization");
    }

    // ═══════════════════════════════════════════════════════════
    // I3: Authority is independent of placement
    // ═══════════════════════════════════════════════════════════

    #[test]
    fn i3_move_object_preserves_authority() {
        let (mut f, obj, dom) = setup_basic();

        let req = write_req(CPU0, dom, obj, 0);
        let before = matches!(f.authorize(&req), AuthResult::Authorized(_));

        // Move object to a completely different physical address
        f.move_object(obj, 0x80000);
        let after = matches!(f.authorize(&req), AuthResult::Authorized(_));

        assert_eq!(before, after, "I3: moving object changed authorization");

        // Translation changed, but authority didn't
        assert_eq!(f.translate(obj, 0), Some(0x80000));
    }

    // ═══════════════════════════════════════════════════════════
    // I4: Every memory effect has an authorized transaction witness
    // ═══════════════════════════════════════════════════════════

    #[test]
    fn i4_committed_transaction_was_authorized() {
        let (mut f, obj, dom) = setup_basic();
        let idx = f.submit(write_req(CPU0, dom, obj, 0), Some(PAYLOAD_A.to_vec()));

        f.advance(idx); // Authorize
        assert_eq!(f.transaction(idx).state, TxState::Authorized);
        assert!(f.transaction(idx).auth_generation.is_some(),
            "I4: authorized transaction has no generation witness");

        f.advance(idx); // Translate
        f.advance(idx); // Commit
        assert_eq!(f.transaction(idx).state, TxState::Committed);

        // The committed transaction carried authorization from gen 0
        assert_eq!(f.transaction(idx).auth_generation, Some(Generation(0)));
    }

    // ═══════════════════════════════════════════════════════════
    // I5: Every committed transaction was valid at commit
    // ═══════════════════════════════════════════════════════════

    #[test]
    fn i5_commit_time_revalidation() {
        let (mut f, obj, dom) = setup_basic();
        let idx = f.submit(write_req(CPU0, dom, obj, 0), Some(PAYLOAD_A.to_vec()));

        f.advance(idx); // Authorize at gen 0
        assert_eq!(f.transaction(idx).auth_generation, Some(Generation(0)));

        f.revoke(obj); // gen → 1

        f.advance(idx); // Translate (succeeds — translation doesn't check gen)
        f.advance(idx); // Commit → Faulted (revalidation fails)

        assert_eq!(f.transaction(idx).state, TxState::Faulted);
        assert_eq!(f.transaction(idx).fault.as_ref().unwrap().reason,
            FaultReason::StaleGeneration);
        assert_eq!(f.mem4(0x4000), SENTINEL, "I5: stale commit wrote to memory");
    }

    // ═══════════════════════════════════════════════════════════
    // I6: Faulted transactions have no ordinary side effects (N8c)
    // ═══════════════════════════════════════════════════════════

    #[test]
    fn i6_concurrent_noninterference() {
        // Scenario A: revoke only
        let (mut fa, obj_a, _dom_a) = setup_basic();
        fa.revoke(obj_a);
        let mem_a = fa.mem4(0x4000);
        let gen_a = fa.objects[&obj_a].generation;
        let faults_a = fa.fault_log.len();

        // Scenario B: authorize → revoke → attempt commit
        let (mut fb, obj_b, dom_b) = setup_basic();
        let idx = fb.submit(write_req(CPU0, dom_b, obj_b, 0), Some(PAYLOAD_A.to_vec()));
        fb.advance(idx); // Authorize
        fb.revoke(obj_b); // Revoke
        fb.advance(idx); // Translate
        fb.advance(idx); // Commit → Faulted

        let mem_b = fb.mem4(0x4000);
        let gen_b = fb.objects[&obj_b].generation;

        assert_eq!(mem_a, mem_b, "I6/N8c: stale transaction altered memory");
        assert_eq!(gen_a, gen_b, "I6/N8c: generation diverged");
        assert_eq!(faults_a, 0);
        assert!(fb.fault_log.len() >= 1);
    }

    // ═══════════════════════════════════════════════════════════
    // I7: Delegation cannot amplify authority
    // ═══════════════════════════════════════════════════════════

    #[test]
    fn i7_derive_cannot_widen_range() {
        let (mut f, obj, dom) = setup_basic();
        let parent = f.grant(dom, obj, 0x100, 0x200, Permissions::RW).unwrap();

        // Try to derive a child wider than parent → None
        let child = f.derive(dom, &parent, 0x100, 0x300, Permissions::RW);
        assert!(child.is_none(), "I7: derive widened range");
    }

    #[test]
    fn i7_derive_cannot_escalate_permissions() {
        let (mut f, obj, dom) = setup_basic();
        let parent = f.grant(dom, obj, 0, 0x1000, Permissions::READ).unwrap();

        let child = f.derive(dom, &parent, 0, 0x1000, Permissions::RW);
        assert!(child.is_none(), "I7: derive escalated permissions");
    }

    #[test]
    fn i7_valid_derive() {
        let (mut f, obj, dom) = setup_basic();
        let parent = f.grant(dom, obj, 0, 0x1000, Permissions::RW).unwrap();

        let child = f.derive(dom, &parent, 0x100, 0x200, Permissions::READ);
        assert!(child.is_some(), "I7: valid derive rejected");
        let c = child.unwrap();
        assert_eq!(c.offset(), 0x100);
        assert_eq!(c.length(), 0x200);
        assert_eq!(c.permissions(), Permissions::READ);
    }

    // ═══════════════════════════════════════════════════════════
    // I8: Revocation cannot resurrect authority
    // ═══════════════════════════════════════════════════════════

    #[test]
    fn i8_generation_monotonic() {
        let (mut f, obj, _dom) = setup_basic();
        let g0 = f.objects[&obj].generation;
        f.revoke(obj);
        let g1 = f.objects[&obj].generation;
        f.revoke(obj);
        let g2 = f.objects[&obj].generation;

        assert!(g1 > g0, "I8: revocation didn't advance generation");
        assert!(g2 > g1, "I8: double revocation didn't advance");
    }

    #[test]
    fn i8_stale_capability_stays_dead() {
        let (mut f, obj, dom) = setup_basic();

        f.revoke(obj);

        // Re-activate with new generation (simulate object recycling)
        f.objects.get_mut(&obj).unwrap().state = ObjectState::Active;

        // Old capability (gen 0) is still dead
        let req = write_req(CPU0, dom, obj, 0);
        assert!(matches!(f.authorize(&req), AuthResult::Denied(FaultReason::StaleGeneration)),
            "I8: stale capability resurrected after recycling");
    }

    // ═══════════════════════════════════════════════════════════
    // I9: Every physical memory effect has exactly one object provenance
    // ═══════════════════════════════════════════════════════════

    #[test]
    fn i9_overlapping_placement_rejected() {
        let mut f = Fabric::new(0x100000);

        let obj_a = f.alloc_object("A", 0x1000, ObjectKind::Memory);
        let obj_b = f.alloc_object("B", 0x1000, ObjectKind::Memory);

        assert!(f.place_object(obj_a, 0x4000));
        assert!(!f.place_object(obj_b, 0x4800), // overlaps A
            "I9: overlapping placement accepted");
    }

    // ═══════════════════════════════════════════════════════════
    // W⊕X structural invariant: Sealed objects reject WRITE
    // ═══════════════════════════════════════════════════════════

    #[test]
    fn wx1_sealed_object_rejects_write_grant() {
        let (mut f, obj, _dom) = setup_basic();

        // Seal the object
        assert!(f.seal_object(obj));
        assert_eq!(f.objects[&obj].state, ObjectState::Sealed);

        // Try to grant WRITE — must fail
        let new_dom = f.create_domain();
        assert!(f.grant(new_dom, obj, 0, 0x1000, Permissions::WRITE).is_none(),
            "W⊕X: sealed object accepted WRITE grant");

        // Try to grant RW — must fail (contains WRITE)
        assert!(f.grant(new_dom, obj, 0, 0x1000, Permissions::RW).is_none(),
            "W⊕X: sealed object accepted RW grant");

        // Try to grant ATOMIC — must fail
        assert!(f.grant(new_dom, obj, 0, 0x1000, Permissions::ATOMIC).is_none(),
            "W⊕X: sealed object accepted ATOMIC grant");

        // Grant READ — must succeed
        assert!(f.grant(new_dom, obj, 0, 0x1000, Permissions::READ).is_some(),
            "W⊕X: sealed object rejected READ grant");

        // Grant RX — must succeed
        assert!(f.grant(new_dom, obj, 0, 0x1000, Permissions::RX).is_some(),
            "W⊕X: sealed object rejected RX grant");

        eprintln!("WX1: Sealed(O) ⇒ ¬∃C: valid(C,O) ∧ W ∈ C.perms ✓");
    }

    #[test]
    fn wx2_sealed_object_denies_write_transaction() {
        let (mut f, obj, dom) = setup_basic();

        // Write before seal — should succeed
        let idx1 = f.submit(write_req(CPU0, dom, obj, 0), Some(PAYLOAD_A.to_vec()));
        f.advance(idx1); f.advance(idx1); f.advance(idx1);
        assert_eq!(f.transaction(idx1).state, TxState::Committed);

        // Seal the object
        assert!(f.seal_object(obj));

        // Grant RX at new generation for read access
        let rx_dom = f.create_domain();
        f.grant(rx_dom, obj, 0, 0x1000, Permissions::RX);

        // Write after seal — old cap is stale, no new WRITE cap possible
        let idx2 = f.submit(write_req(CPU0, dom, obj, 0), Some(PAYLOAD_B.to_vec()));
        f.advance(idx2);
        assert_eq!(f.transaction(idx2).state, TxState::Faulted);
        assert_eq!(f.transaction(idx2).fault.as_ref().unwrap().reason,
            FaultReason::StaleGeneration);

        // Read after seal — should succeed with new RX cap
        let read_idx = f.submit(read_req(CPU0, rx_dom, obj, 0), None);
        f.advance(read_idx); f.advance(read_idx); f.advance(read_idx);
        assert_eq!(f.transaction(read_idx).state, TxState::Committed);

        // Verify data unchanged (PAYLOAD_A from before seal)
        assert_eq!(f.mem4(0x4000), PAYLOAD_A);

        eprintln!("WX2: write transaction on sealed object → StaleGeneration ✓");
    }

    #[test]
    fn wx3_seal_only_from_active() {
        let (mut f, obj, _) = setup_basic();

        // Seal works on Active
        assert!(f.seal_object(obj), "seal should succeed on Active");
        assert_eq!(f.objects[&obj].state, ObjectState::Sealed);

        // Double-seal fails — already Sealed, not Active
        assert!(!f.seal_object(obj), "seal should fail on already-Sealed");

        // Revoke the sealed object
        f.revoke(obj);
        assert_eq!(f.objects[&obj].state, ObjectState::Revoked);

        // Seal on Revoked fails
        assert!(!f.seal_object(obj), "seal should fail on Revoked");
    }

    #[test]
    fn wx4_active_object_rejects_execute_grant() {
        let (mut f, obj, _dom) = setup_basic();

        // Object is Active — try to grant EXECUTE
        assert_eq!(f.objects[&obj].state, ObjectState::Active);

        let exec_dom = f.create_domain();
        assert!(f.grant(exec_dom, obj, 0, 0x1000, Permissions::EXECUTE).is_none(),
            "W⊕X: active object accepted EXECUTE grant");

        // RX also contains EXECUTE — must fail
        assert!(f.grant(exec_dom, obj, 0, 0x1000, Permissions::RX).is_none(),
            "W⊕X: active object accepted RX grant");

        // WRITE on Active — must succeed
        assert!(f.grant(exec_dom, obj, 0, 0x1000, Permissions::WRITE).is_some(),
            "Active object rejected WRITE grant");

        // READ on Active — must succeed
        assert!(f.grant(exec_dom, obj, 0, 0x1000, Permissions::READ).is_some(),
            "Active object rejected READ grant");

        eprintln!("WX4: Active(O) ⇒ ¬∃C: valid(C,O) ∧ X ∈ C.perms ✓");
    }

    #[test]
    fn wx4b_initialize_object() {
        let (mut f, obj, _dom) = setup_basic();

        // Active → initialize succeeds
        assert!(f.initialize_object(obj, 0, &[1, 2, 3, 4]));

        // Bounds check: offset + length > size fails
        assert!(!f.initialize_object(obj, 0x1000, &[1]),
            "initialize_object should reject out-of-bounds write");

        // Seal → initialize fails
        assert!(f.seal_object(obj));
        assert!(!f.initialize_object(obj, 0, &[1]),
            "initialize_object should reject Sealed object");

        eprintln!("WX4b: initialize_object: Active ✓, bounds ✓, Sealed ✗ ✓");
    }

    #[test]
    fn wx5_full_wx_lifecycle() {
        // Complete lifecycle: alloc Active → write → seal → grant RX
        let (mut f, obj, _dom) = setup_basic();

        // Step 1: Active object can be written
        let w_dom = f.create_domain();
        assert!(f.grant(w_dom, obj, 0, 0x1000, Permissions::WRITE).is_some());

        // Step 2: Seal the object
        assert!(f.seal_object(obj));

        // Step 3: Sealed object can be granted RX
        let rx_dom = f.create_domain();
        assert!(f.grant(rx_dom, obj, 0, 0x1000, Permissions::RX).is_some());

        // Step 4: No domain has WRITE + EXECUTE on same object
        // - w_dom's cap is stale (generation bumped by seal)
        // - rx_dom's cap has no WRITE
        let w_cap = f.find_authorizing_cap(w_dom, obj, 0, 0x1000, Permissions::WRITE);
        assert!(w_cap.is_none(), "stale write cap should not validate");

        let rx_cap = f.find_authorizing_cap(rx_dom, obj, 0, 0x1000, Permissions::EXECUTE);
        assert!(rx_cap.is_some(), "post-seal RX cap should validate");

        eprintln!("WX5: full W⊕X lifecycle: Active(W) → Sealed(RX), no overlap ✓");
    }

    #[test]
    fn i9_adjacent_placement_ok() {
        let mut f = Fabric::new(0x100000);

        let obj_a = f.alloc_object("A", 0x1000, ObjectKind::Memory);
        let obj_b = f.alloc_object("B", 0x1000, ObjectKind::Memory);

        assert!(f.place_object(obj_a, 0x4000));
        assert!(f.place_object(obj_b, 0x5000), // adjacent, not overlapping
            "I9: adjacent placement rejected");
    }

    // ═══════════════════════════════════════════════════════════
    // Phase 1 exit criterion
    //
    //   CPU0 / Domain A  ──read──▶ Object X
    //   CPU1 / Domain B  ──write─▶ Object Y
    //   DMA0 / Domain C  ──write─▶ Object X
    //                              │
    //   CPU1 ─────────── revoke X ─┘
    //
    // Deterministic scheduling.  All outcomes defined.
    // ═══════════════════════════════════════════════════════════

    #[test]
    fn exit_criterion_multiagent_revocation() {
        let mut f = Fabric::new(0x100000);

        // Objects
        let obj_x = f.alloc_object("X", 0x1000, ObjectKind::Memory);
        let obj_y = f.alloc_object("Y", 0x1000, ObjectKind::Memory);
        f.place_object(obj_x, 0x10000);
        f.place_object(obj_y, 0x20000);

        // Sentinels
        f.write_physical(0x10000, &SENTINEL);
        f.write_physical(0x20000, &SENTINEL);

        // Domains
        let dom_a = f.create_domain();
        let dom_b = f.create_domain();
        let dom_c = f.create_domain();

        // Grant capabilities
        f.grant(dom_a, obj_x, 0, 0x1000, Permissions::READ);  // A reads X
        f.grant(dom_b, obj_y, 0, 0x1000, Permissions::RW);    // B writes Y
        f.grant(dom_b, obj_x, 0, 0x1000, Permissions::RW);    // B can revoke X
        f.grant(dom_c, obj_x, 0, 0x1000, Permissions::WRITE); // C writes X

        // Register agents
        f.register_agent(CPU0, AgentKind::Cpu(CoreId(0)), dom_a);
        f.register_agent(CPU1, AgentKind::Cpu(CoreId(1)), dom_b);
        f.register_agent(DMA0, AgentKind::Dma, dom_c);

        // Submit transactions
        let tx_read_x = f.submit(
            read_req(CPU0, dom_a, obj_x, 0),
            None,
        );
        let tx_write_y = f.submit(
            write_req(CPU1, dom_b, obj_y, 0),
            Some(PAYLOAD_A.to_vec()),
        );
        let tx_dma_x = f.submit(
            write_req(DMA0, dom_c, obj_x, 0),
            Some(PAYLOAD_B.to_vec()),
        );

        // ─── Schedule: CPU0 reads X, CPU1 writes Y, then
        //               CPU1 revokes X, DMA0 attempts write X ───
        let schedule = [
            // CPU0 reads X — full lifecycle before revocation
            Event::Advance(tx_read_x),   // Authorize
            Event::Advance(tx_read_x),   // Translate
            Event::Advance(tx_read_x),   // Commit (read)

            // CPU1 writes Y — full lifecycle (unaffected by X revocation)
            Event::Advance(tx_write_y),  // Authorize
            Event::Advance(tx_write_y),  // Translate
            Event::Advance(tx_write_y),  // Commit

            // DMA0 starts writing X — authorized at gen 0
            Event::Advance(tx_dma_x),    // Authorize (gen 0 ✓)
            Event::Advance(tx_dma_x),    // Translate

            // CPU1 REVOKES X — generation bumps to 1
            Event::Revoke(obj_x),

            // DMA0 tries to commit — DENIED (gen 0 ≠ gen 1)
            Event::Advance(tx_dma_x),    // Commit → Faulted
        ];

        f.run_schedule(&schedule);

        // ─── Verify all outcomes ───

        // CPU0's read of X committed (before revocation)
        assert_eq!(f.transaction(tx_read_x).state, TxState::Committed,
            "CPU0 read of X should have committed");

        // CPU1's write to Y committed (Y was never revoked)
        assert_eq!(f.transaction(tx_write_y).state, TxState::Committed,
            "CPU1 write to Y should have committed");
        assert_eq!(f.mem4(0x20000), PAYLOAD_A,
            "Y should contain CPU1's write");

        // DMA0's write to X FAULTED (stale generation)
        assert_eq!(f.transaction(tx_dma_x).state, TxState::Faulted,
            "DMA0 write to X should have faulted");
        assert_eq!(
            f.transaction(tx_dma_x).fault.as_ref().unwrap().reason,
            FaultReason::StaleGeneration,
            "DMA0 fault reason should be StaleGeneration"
        );

        // X's memory unchanged — sentinel intact (N8c)
        assert_eq!(f.mem4(0x10000), SENTINEL,
            "Object X memory should be unchanged after denied DMA write");

        // Object X is now revoked with generation 1
        assert_eq!(f.objects[&obj_x].generation, Generation(1));
        assert_eq!(f.objects[&obj_x].state, ObjectState::Revoked);

        // Object Y is unaffected
        assert_eq!(f.objects[&obj_y].generation, Generation(0));
        assert_eq!(f.objects[&obj_y].state, ObjectState::Active);

        // Exactly one fault in the log (the DMA write)
        assert_eq!(f.fault_log.len(), 1);
        assert_eq!(f.fault_log[0].agent, DMA0);
        assert_eq!(f.fault_log[0].object, obj_x);

        eprintln!("Exit criterion: 2 CPUs + 1 DMA, revocation race");
        eprintln!("  CPU0 read X:  {:?}", f.transaction(tx_read_x).state);
        eprintln!("  CPU1 write Y: {:?}", f.transaction(tx_write_y).state);
        eprintln!("  DMA0 write X: {:?} ({})",
            f.transaction(tx_dma_x).state,
            f.transaction(tx_dma_x).fault.as_ref().unwrap().reason);
        eprintln!("  X memory:     {:02X?} (sentinel intact)", f.mem4(0x10000));
        eprintln!("  Y memory:     {:02X?} (CPU1 write landed)", f.mem4(0x20000));
        eprintln!("  faults:       {}", f.fault_log.len());
    }

    // ═══════════════════════════════════════════════════════════
    // Exhaustive phase × revocation (Anka64 version)
    // ═══════════════════════════════════════════════════════════

    #[test]
    fn exhaustive_revocation_timing_64() {
        struct Case {
            name: &'static str,
            revoke_after_step: Option<usize>,
            expect: TxState,
            expect_mem: [u8; 4],
        }

        let cases = [
            Case { name: "no revocation", revoke_after_step: None,
                   expect: TxState::Committed, expect_mem: PAYLOAD_A },
            Case { name: "revoke before authorize", revoke_after_step: Some(0),
                   expect: TxState::Faulted, expect_mem: SENTINEL },
            Case { name: "revoke between authorize and translate", revoke_after_step: Some(1),
                   expect: TxState::Faulted, expect_mem: SENTINEL },
            Case { name: "revoke between translate and commit", revoke_after_step: Some(2),
                   expect: TxState::Faulted, expect_mem: SENTINEL },
            Case { name: "revoke after commit", revoke_after_step: Some(3),
                   expect: TxState::Committed, expect_mem: PAYLOAD_A },
        ];

        for case in &cases {
            let (mut f, obj, dom) = setup_basic();
            let idx = f.submit(write_req(CPU0, dom, obj, 0), Some(PAYLOAD_A.to_vec()));

            for step in 0..3 {
                if case.revoke_after_step == Some(step) {
                    f.revoke(obj);
                }
                f.advance(idx);
            }
            if case.revoke_after_step == Some(3) {
                f.revoke(obj);
            }

            assert_eq!(f.transaction(idx).state, case.expect,
                "case '{}': expected {:?}, got {:?}",
                case.name, case.expect, f.transaction(idx).state);
            assert_eq!(f.mem4(0x4000), case.expect_mem,
                "case '{}': memory mismatch", case.name);

            eprintln!("  ✓ {}: {:?}", case.name, f.transaction(idx).state);
        }
    }

    // ═══════════════════════════════════════════════════════════════
    // Phase 9.0c — FabricTimer source-local tests
    //
    // These test the timer as an isolated event source.  No core,
    // no EventFrame, no delivery — pure generation semantics.
    // ═══════════════════════════════════════════════════════════════

    /// Period N fires exactly on the N-th tick, not before.
    #[test]
    fn p90c_timer_fires_on_period() {
        let mut timer = FabricTimer::new(5);
        for i in 1..5 {
            assert!(!timer.tick(), "tick {} must not fire (period 5)", i);
        }
        assert!(timer.tick(), "tick 5 must fire");
    }

    /// After firing, counter reloads and fires again after another N.
    #[test]
    fn p90c_timer_reloads_after_fire() {
        let mut timer = FabricTimer::new(3);
        // First period
        assert!(!timer.tick());
        assert!(!timer.tick());
        assert!(timer.tick(), "first fire at tick 3");
        // Second period
        assert!(!timer.tick());
        assert!(!timer.tick());
        assert!(timer.tick(), "second fire at tick 6");
        // Third period
        assert!(!timer.tick());
        assert!(!timer.tick());
        assert!(timer.tick(), "third fire at tick 9");
    }

    /// Period 1 fires every single tick.
    #[test]
    fn p90c_timer_period_one() {
        let mut timer = FabricTimer::new(1);
        for _ in 0..10 {
            assert!(timer.tick(), "period 1 must fire every tick");
        }
    }

    /// Disabled timer never fires and never counts down.
    #[test]
    fn p90c_timer_disabled() {
        let mut timer = FabricTimer::new(2);
        timer.enabled = false;
        for _ in 0..20 {
            assert!(!timer.tick(), "disabled timer must never fire");
        }
        assert_eq!(timer.counter, 2, "counter must not change while disabled");
    }

    /// Period 0 is permanently inert — never fires regardless of state.
    #[test]
    fn p90c_timer_period_zero() {
        let mut timer = FabricTimer::new(0);
        for _ in 0..20 {
            assert!(!timer.tick(), "period 0 must never fire");
        }
    }

    /// Timer generation does not modify any core state.
    ///
    /// This witnesses the critical boundary:
    ///   timer generation alone cannot cause control transfer.
    #[test]
    fn p90c_timer_no_core_mutation() {
        use super::super::core::Anka64Core;

        let mut fabric = Fabric::new(0x1000);
        fabric.configure_timer(3);

        let core = Anka64Core::new(AgentId(0), DomainId(0));
        let snapshot_pc = core.pc;
        let snapshot_priv = core.privilege;
        let snapshot_enabled = core.interrupts_enabled;
        let snapshot_pending_timer = core.pending.timer;
        let snapshot_pending_device = core.pending.device;
        let snapshot_frames = core.event_frames.len();

        // Tick the timer through multiple firings.
        let timer = fabric.timer.as_mut().unwrap();
        for _ in 0..9 {
            timer.tick();
        }

        // Core is completely untouched.
        assert_eq!(core.pc, snapshot_pc);
        assert_eq!(core.privilege, snapshot_priv);
        assert_eq!(core.interrupts_enabled, snapshot_enabled);
        assert_eq!(core.pending.timer, snapshot_pending_timer);
        assert_eq!(core.pending.device, snapshot_pending_device);
        assert_eq!(core.event_frames.len(), snapshot_frames);
    }

    /// Fabric::configure_timer() installs the timer correctly.
    #[test]
    fn p90c_fabric_configure_timer() {
        let mut fabric = Fabric::new(0x1000);
        assert!(fabric.timer.is_none(), "no timer by default");

        fabric.configure_timer(10);
        let timer = fabric.timer.as_ref().unwrap();
        assert_eq!(timer.period, 10);
        assert_eq!(timer.counter, 10);
        assert!(timer.enabled);
    }

    /// Disabling mid-countdown freezes the counter; re-enabling resumes.
    #[test]
    fn p90c_timer_disable_reenable() {
        let mut timer = FabricTimer::new(5);
        assert!(!timer.tick()); // counter: 4
        assert!(!timer.tick()); // counter: 3
        timer.enabled = false;
        for _ in 0..10 {
            assert!(!timer.tick());
        }
        assert_eq!(timer.counter, 3, "counter frozen while disabled");
        timer.enabled = true;
        assert!(!timer.tick()); // counter: 2
        assert!(!timer.tick()); // counter: 1
        assert!(timer.tick(),   "fires after re-enable completes remaining countdown");
    }

    // ═══════════════════════════════════════════════════════════════
    // Phase 9.1-pre — DMA span transaction tests
    //
    // The block device demanded the Fabric express authority in bytes,
    // not ISA widths.  These tests validate all-or-nothing commit
    // semantics and the LengthMismatch protection boundary.
    // ═══════════════════════════════════════════════════════════════

    fn setup_dma_span() -> (Fabric, ObjectId, DomainId) {
        let mut f = Fabric::new(0x100000);
        let obj = f.alloc_object("dma_buffer", 0x1000, ObjectKind::Memory);
        f.place_object(obj, 0x4000);
        let dom = f.create_domain();
        f.grant(dom, obj, 0, 0x1000, Permissions::RW);
        // Fill entire object with sentinel pattern.
        for i in 0..0x1000usize {
            f.memory[0x4000 + i] = 0xAA;
        }
        (f, obj, dom)
    }

    /// 512-byte authorized DMA span succeeds and writes exactly 512 bytes.
    #[test]
    fn p91pre_dma_span_512_succeeds() {
        let (mut f, obj, dom) = setup_dma_span();
        let data: Vec<u8> = (0..512).map(|i| (i & 0xFF) as u8).collect();
        let req = dma_request(DMA0, dom, obj, 0, 512, AccessKind::Write);
        let result = f.execute_write(req, data.clone());
        assert!(result.is_ok(), "512-byte DMA span should succeed");
        assert_eq!(f.read_physical(0x4000, 512), &data[..]);
        // Bytes beyond the span are unchanged.
        assert_eq!(f.memory[0x4000 + 512], 0xAA,
            "byte beyond DMA span should be sentinel");
    }

    /// Capability covers only 256 bytes; 512-byte DMA span is denied.
    /// Zero memory mutation.
    #[test]
    fn p91pre_dma_span_exceeds_capability() {
        let mut f = Fabric::new(0x100000);
        let obj = f.alloc_object("narrow_buf", 0x1000, ObjectKind::Memory);
        f.place_object(obj, 0x4000);
        let dom = f.create_domain();
        // Only 256 bytes of authority.
        f.grant(dom, obj, 0, 256, Permissions::RW);
        for i in 0..0x1000usize {
            f.memory[0x4000 + i] = 0xBB;
        }
        let snapshot: Vec<u8> = f.memory[0x4000..0x4000 + 0x1000].to_vec();

        let data = vec![0x42u8; 512];
        let req = dma_request(DMA0, dom, obj, 0, 512, AccessKind::Write);
        let result = f.execute_write(req, data);
        assert!(result.is_err(), "512-byte span with 256-byte cap must fail");
        // A valid cap exists on the object but does not cover the requested range.
        assert_eq!(result.unwrap_err().reason, FaultReason::WrongPermission);
        assert_eq!(&f.memory[0x4000..0x4000 + 0x1000], &snapshot[..],
            "denied DMA span must leave zero memory mutation");
    }

    /// The exact bug the block device discovered: authorize 8 bytes
    /// (Width::Double), hand 512 bytes of data.  Before 9.1-pre this
    /// would have written all 512.  Now: LengthMismatch, zero mutation.
    #[test]
    fn p91pre_declared_8_data_512_length_mismatch() {
        let (mut f, obj, dom) = setup_dma_span();
        let snapshot: Vec<u8> = f.memory[0x4000..0x4000 + 0x1000].to_vec();

        // CPU-style request: width = Double (8 bytes), length = 8.
        let req = request(CPU0, dom, obj, 0, Width::Double, AccessKind::Write);
        assert_eq!(req.length, 8, "CPU request should derive length from width");
        let data = vec![0x42u8; 512]; // 512-byte payload with 8-byte declared span
        let result = f.execute_write(req, data);
        assert!(result.is_err(), "8-byte declared span with 512-byte payload must fail");
        assert_eq!(result.unwrap_err().reason, FaultReason::LengthMismatch);
        assert_eq!(&f.memory[0x4000..0x4000 + 0x1000], &snapshot[..],
            "LengthMismatch must produce zero memory mutation");
    }

    /// Declared 512, data 511: too short.  LengthMismatch, zero mutation.
    #[test]
    fn p91pre_declared_512_data_511_mismatch() {
        let (mut f, obj, dom) = setup_dma_span();
        let snapshot: Vec<u8> = f.memory[0x4000..0x4000 + 0x1000].to_vec();

        let req = dma_request(DMA0, dom, obj, 0, 512, AccessKind::Write);
        let data = vec![0x42u8; 511];
        let result = f.execute_write(req, data);
        assert!(result.is_err());
        assert_eq!(result.unwrap_err().reason, FaultReason::LengthMismatch);
        assert_eq!(&f.memory[0x4000..0x4000 + 0x1000], &snapshot[..],
            "short payload must produce zero memory mutation");
    }

    /// Declared 512, data 513: too long.  LengthMismatch, zero mutation.
    #[test]
    fn p91pre_declared_512_data_513_mismatch() {
        let (mut f, obj, dom) = setup_dma_span();
        let snapshot: Vec<u8> = f.memory[0x4000..0x4000 + 0x1000].to_vec();

        let req = dma_request(DMA0, dom, obj, 0, 512, AccessKind::Write);
        let data = vec![0x42u8; 513];
        let result = f.execute_write(req, data);
        assert!(result.is_err());
        assert_eq!(result.unwrap_err().reason, FaultReason::LengthMismatch);
        assert_eq!(&f.memory[0x4000..0x4000 + 0x1000], &snapshot[..],
            "oversized payload must produce zero memory mutation");
    }

    /// Generation changes between authorize and commit: stale DMA
    /// produces zero memory mutation.
    #[test]
    fn p91pre_dma_stale_generation_zero_mutation() {
        let (mut f, obj, dom) = setup_dma_span();
        let snapshot: Vec<u8> = f.memory[0x4000..0x4000 + 0x1000].to_vec();

        let data = vec![0x42u8; 512];
        let req = dma_request(DMA0, dom, obj, 0, 512, AccessKind::Write);
        let idx = f.submit(req, Some(data));
        f.advance(idx); // authorize at gen 0
        assert_eq!(f.transaction(idx).state, TxState::Authorized);

        f.revoke(obj); // gen -> 1

        f.advance(idx); // translate
        f.advance(idx); // commit -> faulted (stale generation)
        assert_eq!(f.transaction(idx).state, TxState::Faulted);
        assert_eq!(f.transaction(idx).fault.as_ref().unwrap().reason,
            FaultReason::StaleGeneration);
        assert_eq!(&f.memory[0x4000..0x4000 + 0x1000], &snapshot[..],
            "stale DMA must produce zero memory mutation");
    }

    /// Physical-end overrun: physical_base + offset + length extends
    /// beyond Fabric memory.  The object itself is large enough
    /// (authorization succeeds) but the physical placement is near
    /// the end of available RAM.
    #[test]
    fn p91pre_physical_overrun_zero_mutation() {
        // Object is 0x1000 bytes, placed at phys 0x4800 in a 0x5000-byte
        // Fabric.  phys end = 0x5800, but Fabric only has 0x5000.
        // A 512-byte write at object offset 0 is authorized (cap covers it)
        // but phys 0x4800 + 512 = 0x4A00 fits.  Writing at offset 0x900
        // hits phys 0x5100 which overruns.
        let mut f = Fabric::new(0x5000);
        let obj = f.alloc_object("edge_buf", 0x1000, ObjectKind::Memory);
        f.place_object(obj, 0x4800); // phys [0x4800..0x5800) but only 0x5000 avail
        let dom = f.create_domain();
        f.grant(dom, obj, 0, 0x1000, Permissions::RW);
        for i in 0..0x5000usize { f.memory[i] = 0xCC; }
        let snapshot: Vec<u8> = f.memory.clone();

        // 512 bytes at offset 0x900: phys = 0x4800+0x900 = 0x5100.
        // 0x5100 + 512 = 0x5300 > 0x5000 (phys memory size).
        // Authorization passes (cap covers [0,0x1000) and 0x900+512 <= 0x1000).
        // Physical bounds check in phase_commit catches the overrun.
        let req = dma_request(DMA0, dom, obj, 0x900, 512, AccessKind::Write);
        let data = vec![0x42u8; 512];
        let result = f.execute_write(req, data);
        assert!(result.is_err());
        assert_eq!(result.unwrap_err().reason, FaultReason::InvalidSpan);
        assert_eq!(f.memory, snapshot,
            "physical overrun must produce zero memory mutation");
    }

    /// Arithmetic overflow span: offset + length wraps u64.
    /// InvalidSpan at submit, zero mutation.
    #[test]
    fn p91pre_arithmetic_overflow_span() {
        let (mut f, obj, dom) = setup_dma_span();
        let snapshot: Vec<u8> = f.memory[0x4000..0x4000 + 0x1000].to_vec();

        let req = dma_request(DMA0, dom, obj, u64::MAX - 10, 512, AccessKind::Write);
        let data = vec![0x42u8; 512];
        let result = f.execute_write(req, data);
        assert!(result.is_err());
        assert_eq!(result.unwrap_err().reason, FaultReason::InvalidSpan);
        assert_eq!(&f.memory[0x4000..0x4000 + 0x1000], &snapshot[..],
            "arithmetic overflow span must produce zero memory mutation");
    }

    /// Zero-length span is rejected.
    #[test]
    fn p91pre_zero_length_rejected() {
        let (mut f, obj, dom) = setup_dma_span();
        let req = dma_request(DMA0, dom, obj, 0, 0, AccessKind::Write);
        let data = vec![];
        let result = f.execute_write(req, data);
        assert!(result.is_err());
        assert_eq!(result.unwrap_err().reason, FaultReason::InvalidSpan);
    }

    /// Existing scalar CPU paths (1/2/4/8 bytes) remain behaviorally identical.
    #[test]
    fn p91pre_scalar_paths_unchanged() {
        let (mut f, obj, dom) = setup_basic();

        // 4-byte write via CPU-style request.
        let req = request(CPU0, dom, obj, 0, Width::Word, AccessKind::Write);
        assert_eq!(req.length, 4);
        let result = f.execute_write(req, PAYLOAD_A.to_vec());
        assert!(result.is_ok(), "4-byte CPU write should succeed");
        assert_eq!(f.mem4(0x4000), PAYLOAD_A);

        // 4-byte read via CPU-style request.
        let req = request(CPU0, dom, obj, 0, Width::Word, AccessKind::Read);
        assert_eq!(req.length, 4);
        let data = f.execute_read(req).unwrap();
        assert_eq!(data, PAYLOAD_A.to_vec());

        // 8-byte (Double) write.
        let req = request(CPU0, dom, obj, 8, Width::Double, AccessKind::Write);
        assert_eq!(req.length, 8);
        let double_data = vec![0x11, 0x22, 0x33, 0x44, 0x55, 0x66, 0x77, 0x88];
        let result = f.execute_write(req, double_data.clone());
        assert!(result.is_ok(), "8-byte CPU write should succeed");
        assert_eq!(f.read_physical(0x4008, 8), &double_data[..]);

        // 1-byte write.
        let req = request(CPU0, dom, obj, 16, Width::Byte, AccessKind::Write);
        assert_eq!(req.length, 1);
        let result = f.execute_write(req, vec![0xFF]);
        assert!(result.is_ok(), "1-byte CPU write should succeed");
        assert_eq!(f.memory[0x4010], 0xFF);

        // 2-byte write.
        let req = request(CPU0, dom, obj, 20, Width::Half, AccessKind::Write);
        assert_eq!(req.length, 2);
        let result = f.execute_write(req, vec![0xAB, 0xCD]);
        assert!(result.is_ok(), "2-byte CPU write should succeed");
        assert_eq!(f.read_physical(0x4014, 2), &[0xAB, 0xCD]);
    }

    /// DMA read of 512 bytes through the full span pipeline.
    #[test]
    fn p91pre_dma_read_512() {
        let (mut f, obj, dom) = setup_dma_span();
        // Write known pattern into the object.
        let pattern: Vec<u8> = (0..512).map(|i| (i & 0xFF) as u8).collect();
        for (i, &b) in pattern.iter().enumerate() {
            f.memory[0x4000 + i] = b;
        }

        let req = dma_request(DMA0, dom, obj, 0, 512, AccessKind::Read);
        let result = f.execute_read(req);
        assert!(result.is_ok(), "512-byte DMA read should succeed");
        assert_eq!(result.unwrap(), pattern);
    }

    /// The dma_request helper correctly sets Width::Byte and explicit length.
    #[test]
    fn p91pre_dma_request_helper() {
        let req = dma_request(DMA0, DomainId(0), ObjectId(0), 100, 512, AccessKind::Write);
        assert_eq!(req.width, Width::Byte, "DMA placeholder width should be Byte");
        assert_eq!(req.length, 512, "DMA length should be explicit");
        assert_eq!(req.offset, 100);
    }

    /// Write transaction with no payload faults with LengthMismatch,
    /// zero memory mutation.  Before this fix, absence of payload
    /// bypassed the length check and the Fabric reported a successful
    /// write that wrote nothing.
    #[test]
    fn p91pre_write_no_payload_faults() {
        let (mut f, obj, dom) = setup_dma_span();
        let snapshot: Vec<u8> = f.memory[0x4000..0x4000 + 0x1000].to_vec();

        let req = dma_request(DMA0, dom, obj, 0, 512, AccessKind::Write);
        let result = f.execute_write(req, vec![]);
        assert!(result.is_err(), "write with empty payload must fail");
        assert_eq!(result.unwrap_err().reason, FaultReason::LengthMismatch);
        assert_eq!(&f.memory[0x4000..0x4000 + 0x1000], &snapshot[..],
            "write with no payload must leave zero memory mutation");

        // Also test submit with None directly via the transaction API.
        let req2 = dma_request(DMA0, dom, obj, 0, 512, AccessKind::Write);
        let idx = f.submit(req2, None);
        f.advance(idx); // authorize
        f.advance(idx); // translate
        f.advance(idx); // commit
        assert_eq!(f.transaction(idx).state, TxState::Faulted);
        assert_eq!(f.transaction(idx).fault.as_ref().unwrap().reason,
            FaultReason::LengthMismatch);
        assert_eq!(&f.memory[0x4000..0x4000 + 0x1000], &snapshot[..],
            "write with None payload must leave zero memory mutation");
    }

    /// Placement arithmetic overflow: placing a huge object at a high
    /// base address that wraps u64 must be rejected.
    /// Translation arithmetic overflow: translating with an offset that
    /// wraps must produce TranslationFault, not a panic.
    #[test]
    fn p91pre_placement_translation_overflow() {
        let mut f = Fabric::new(0x10000);

        // Object at base near u64::MAX — base + size would overflow.
        let obj = f.alloc_object("overflow_obj", 0x1000, ObjectKind::Memory);
        let placed = f.place_object(obj, u64::MAX - 0x100);
        assert!(!placed, "placement with base + size overflow must be rejected");

        // Place it validly, then test translation overflow.
        let placed = f.place_object(obj, 0x2000);
        assert!(placed);

        // Translate with offset that would overflow: base(0x2000) + offset(MAX-1)
        let result = f.translate(obj, u64::MAX - 1);
        assert!(result.is_none(),
            "translate with arithmetic overflow must return None, not panic/wrap");
    }

    /// Atomic exchange on an invalid physical span must produce
    /// InvalidSpan, never panic, zero mutation.  Before this fix,
    /// execute_atomic_xchg read memory before the precommit gate.
    #[test]
    fn p91pre_atomic_invalid_span_no_panic() {
        // Object placed so that offset 0x900 + 512 overruns physical memory.
        let mut f = Fabric::new(0x5000);
        let obj = f.alloc_object("atomic_buf", 0x1000, ObjectKind::Memory);
        f.place_object(obj, 0x4800);
        let dom = f.create_domain();
        f.grant(dom, obj, 0, 0x1000, Permissions::ATOMIC);
        for i in 0..0x5000usize { f.memory[i] = 0xDD; }
        let snapshot: Vec<u8> = f.memory.clone();

        // Atomic exchange at offset 0x900: phys = 0x5100, end = 0x5300 > 0x5000.
        let mut req = dma_request(DMA0, dom, obj, 0x900, 512, AccessKind::Atomic);
        req.context.privilege = Privilege::User;
        let new_val = vec![0x42u8; 512];
        let result = f.execute_atomic_xchg(req, new_val);
        assert!(result.is_err(), "atomic on invalid physical span must fail");
        assert_eq!(result.unwrap_err().reason, FaultReason::InvalidSpan);
        assert_eq!(f.memory, snapshot,
            "atomic on invalid span must produce zero memory mutation");
    }

    /// Phase 9.3e.4b: a committed asynchronous READ retains the exact bytes
    /// observed at commit so a bus master can consume them without bypassing
    /// Fabric with a later physical-memory peek.
    #[test]
    fn p93e4b_async_read_retains_committed_observation() {
        let mut f = Fabric::new(0x20000);
        let obj = f.alloc_object("async_read", 0x1000, ObjectKind::Memory);
        assert!(f.place_object(obj, 0x4000));
        let data: Vec<u8> = (0..64).map(|i| (i as u8).wrapping_mul(5)).collect();
        assert!(f.initialize_object(obj, 0x20, &data));
        let dom = f.create_domain();
        f.grant(dom, obj, 0x20, data.len() as u64, Permissions::READ);

        let req = dma_request(DMA0, dom, obj, 0x20, data.len() as u64, AccessKind::Read);
        let idx = f.submit(req, None);
        f.advance(idx);
        f.advance(idx);
        assert!(f.transaction(idx).read_data.is_none(),
            "READ bytes must not be exposed before commit");
        f.advance(idx);

        assert_eq!(f.transaction(idx).state, TxState::Committed);
        assert_eq!(f.transaction(idx).read_data.as_deref(), Some(data.as_slice()));
    }

    #[test]
    fn p93e4b_faulted_async_read_retains_no_bytes() {
        let mut f = Fabric::new(0x20000);
        let obj = f.alloc_object("faulted_async_read", 0x1000, ObjectKind::Memory);
        assert!(f.place_object(obj, 0x5000));
        assert!(f.initialize_object(obj, 0, &[0xAB; 32]));
        let dom = f.create_domain();
        f.grant(dom, obj, 0, 32, Permissions::READ);

        let req = dma_request(DMA0, dom, obj, 0, 32, AccessKind::Read);
        let idx = f.submit(req, None);
        f.advance(idx); // Authorized
        f.advance(idx); // Prepared
        f.revoke(obj);
        f.advance(idx); // commit-time revalidation -> Faulted

        assert_eq!(f.transaction(idx).state, TxState::Faulted);
        assert!(f.transaction(idx).read_data.is_none(),
            "faulted READ must reveal no committed observation");
    }

}

#[cfg(test)]
mod scalar_read_tests;
