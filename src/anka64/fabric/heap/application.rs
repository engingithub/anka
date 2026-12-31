//! Guest integration uses private heap rows; no raw-address or legacy grant path.
use super::*;
use crate::anka64::scoped_pointers::heap::HeapJob;
use crate::anka64::state::{AccessKind, AgentId, MemoryRequest};

// Application-only policy. Loader and compiler-service profiles stay independent.
fn application_limit(name: &str, default: u64) -> Result<u64, HeapError> {
    let value = match std::env::var(name) {
        Ok(s) => s.parse::<u64>().map_err(|_|HeapError::Configuration)?,
        Err(std::env::VarError::NotPresent) => default,
        Err(_) => return Err(HeapError::Configuration),
    };
    if value==0 || value>i64::MAX as u64 { return Err(HeapError::Configuration); }
    Ok(value)
}

impl Fabric {
    /// One checked transfer, independent of the logical path length.
    pub(crate) const HEAP_APPLICATION_WINDOW: usize = 4096;

    /// Snapshot a stopped compiler's reply through its exact live heap tokens.
    /// The caller holds Kernel exclusively and has checked the real exit trap.
    /// Outstanding registered work blocks the snapshot, including terminal but
    /// unconsumed work. No bytes, tags, reservations or authority change here.
    pub(crate) fn read_compiler_capacity_reply(
        &mut self,
        owner: AllocationOwner,
        agent: AgentId,
        output: ScopedPointer,
        reply: ScopedPointer,
        capacity: u64,
    ) -> Result<[u8; 128], HeapError> {
        let out = self.checked_live_heap(owner, agent, output)?;
        let report = self.checked_live_heap(owner, agent, reply)?;
        if out.pointer.position() != 0 || report.pointer.position() != 0
            || out.row.logical != capacity || report.row.logical != 128
            || out.row.object == report.row.object
            || out.row.planned_rights != Permissions::RW
            || report.row.planned_rights != Permissions::RW
        {
            return Err(HeapError::Size);
        }
        for live in [&out, &report] {
            let closure = self.scoped_pointers
                .prepare_attached_heap_closure(live.row.reservation, owner)?;
            self.check_heap_cleanup_drain(&closure, live.row.object)?;
        }
        let mut bytes = [0; 128];
        self.read_heap_bytes(owner, agent, reply, &mut bytes)?;
        Ok(bytes)
    }

    /// Actual owner release, not a timeout or a caller-supplied drain flag.
    /// Closed accounts disappear only after exact returns/refunds, and private
    /// rows disappear only after the cleanup service's complete byte/tag scrub.
    pub(crate) fn compiler_heap_owner_released(&self, owner: AllocationOwner) -> bool {
        self.private_heap.as_ref().is_some_and(|heap|
            heap.rows.iter().flatten().all(|row| row.owner != owner))
            && self.scoped_pointers.heap_account(owner).is_none()
    }

    /// Explicit software application profile. Runtime/loader objects live outside
    /// this pool; physical_high_watermark also includes it. Policy, not a C limit.
    pub(crate) fn with_application_heap(mem_size: usize) -> Result<Self, HeapError> {
        let policy=crate::anka64::structures::StructureLimits::from_environment()
            .map_err(|_|HeapError::Configuration)?;
        Self::with_application_frame_policy(mem_size,policy)
    }
    fn with_application_frame_policy(mem_size:usize,policy:crate::anka64::structures::StructureLimits)
        ->Result<Self,HeapError> {
        let scopes=policy.call_depth.checked_add(1).ok_or(HeapError::Configuration)?.max(4096);
        let count = |name,default| usize::try_from(application_limit(name,default)?)
            .map_err(|_|HeapError::Configuration);
        let mut fabric=Self::with_application_pool(mem_size, RegistryLimits {
            slots: policy.application_live_locals.max(4096), scopes, owners: 64,
            cleanup: count("ANKA_APP_HEAP_CLEANUP",512)?,
            global_bytes: application_limit("ANKA_APP_HEAP_GLOBAL_BYTES",64*1024*1024)?,
        }, application_limit("ANKA_APP_HEAP_POOL_BYTES",0x200000)?,
            count("ANKA_APP_HEAP_CLAIMS",512)?, count("ANKA_APP_HEAP_OWNER_CLAIMS",128)?)?;
        fabric.structure_limits=policy;
        Ok(fabric)
    }
    /// Trusted caller selects a bounded registry before any heap or frame exists.
    /// The existing allocator validates and charges actual retained capacities.
    pub(crate) fn with_application_heap_registry(mem_size: usize, registry: RegistryLimits)
        -> Result<Self, HeapError>
    {
        Self::with_application_pool(mem_size,registry,0x200000,512,128)
    }
    fn with_application_pool(mem_size:usize,registry:RegistryLimits,bytes:u64,
        physical_claims:usize,per_owner_claims:usize) -> Result<Self,HeapError> {
        Self::with_private_heap_cpu_work(
            mem_size,
            registry,
            HeapPlacementLimits {
                physical_pool: PhysicalExtent {
                    base: 0x800000,
                    size: bytes,
                },
                physical_claims,
                virtual_window: VirtualExtent {
                    base: 0x40000000,
                    size: bytes,
                },
                per_owner_claims,
            },
            1,
            work::HeapWorkLimits {
                tickets: 16,
                requests: 16,
            },
        )
    }
    pub(crate) fn has_private_heap(&self) -> bool {
        self.private_heap.is_some()
    }
    /// Observation for the concurrent C acceptance test; this confers no access.
    #[cfg(test)]
    pub(crate) fn diagnostic_heap_extents(&self, owner: AllocationOwner) -> Vec<PhysicalExtent> {
        self.private_heap
            .iter()
            .flat_map(|h| h.rows.iter().flatten())
            .filter(|r| r.owner == owner)
            .map(|r| r.extents.physical)
            .collect()
    }
    pub(crate) fn heap_job_object(&self, job: HeapJob) -> Option<ObjectId> {
        self.private_heap
            .as_ref()?
            .rows
            .iter()
            .flatten()
            .find(|r| r.reservation == job.reservation && r.owner == job.owner)
            .map(|r| r.object)
    }
    pub(crate) fn heap_cleanup_snapshot(&self, job: HeapJob) -> Option<HeapCleanupSnapshot> {
        let row = *self
            .private_heap
            .as_ref()?
            .rows
            .iter()
            .flatten()
            .find(|r| r.reservation == job.reservation && r.owner == job.owner)?;
        Some(workers::cleanup_snapshot(row, job.progress?))
    }
    pub(crate) fn heap_object_for_pointer(
        &self,
        owner: AllocationOwner,
        agent: AgentId,
        pointer: ScopedPointer,
    ) -> Result<ObjectId, HeapError> {
        Ok(self.checked_live_heap(owner, agent, pointer)?.row.object)
    }
    pub(crate) fn authenticate_heap_token(
        &self,
        owner: AllocationOwner,
        agent: AgentId,
        pointer: ScopedPointer,
    ) -> Result<(), HeapError> {
        self.checked_live_heap(owner, agent, pointer).map(|_| ())
    }
    pub(crate) fn check_heap_application_span(
        &self,
        owner: AllocationOwner,
        agent: AgentId,
        pointer: ScopedPointer,
        length: u64,
        write: bool,
    ) -> Result<(), HeapError> {
        let live = self.checked_live_heap(owner, agent, pointer)?;
        if write && live.row.planned_rights != Permissions::RW {
            return Err(HeapError::Pointer(crate::anka64::scoped_pointers::PointerError::Rights));
        }
        let base=live.row.extents.physical.base.checked_add(live.pointer.position()).ok_or(HeapError::Size)?;
        if self.atomic_overlap(base,length) {return Err(HeapError::Busy);}
        if length > Self::HEAP_APPLICATION_WINDOW as u64 || length > live.pointer.available() {
            return Err(HeapError::Size);
        }
        Ok(())
    }
    /// File transport accepts plain bytes, never an overlap with protected kind.
    /// Keep scalar VM loads/stores separate: their tag-erasure semantics are not
    /// permission to serialize a pointer or overwrite one through file input.
    pub(crate) fn check_heap_file_buffer(
        &self,
        owner: AllocationOwner,
        agent: AgentId,
        pointer: ScopedPointer,
        length: u64,
        write: bool,
    ) -> Result<(), HeapError> {
        self.check_heap_application_span(owner, agent, pointer, length, write)?;
        let live = self.checked_live_heap(owner, agent, pointer)?;
        let span = self.checked_heap_span(&live, length, false)?;
        let heap = self.private_heap.as_ref().ok_or(HeapError::Configuration)?;
        if heap.shadow[span.shadow].iter().any(Option::is_some) {
            return Err(HeapError::Pointer(crate::anka64::scoped_pointers::PointerError::Rights));
        }
        Ok(())
    }
    /// Strings admit the full logical span, independently of the 4096-byte I/O
    /// transfer window. Scan existing shadow storage in bounded chunks; no copy,
    /// allocation, tag removal or byte access occurs during admission.
    pub(crate) fn check_heap_string_span(&self, owner: AllocationOwner, agent: AgentId,
        pointer: ScopedPointer, length: u64, write: bool) -> Result<(ObjectId,u64),HeapError> {
        let live=self.checked_live_heap(owner,agent,pointer)?;
        let position=live.pointer.position();
        if length>i64::MAX as u64 || position>live.row.logical || length>live.pointer.available() {
            return Err(HeapError::Size);
        }
        if length!=0 && write && live.row.planned_rights!=Permissions::RW {
            return Err(HeapError::Pointer(crate::anka64::scoped_pointers::PointerError::Rights));
        }
        let heap=self.private_heap.as_ref().ok_or(HeapError::Configuration)?;
        let mut done=0;
        while done<length {
            let n=(length-done).min(Self::HEAP_APPLICATION_WINDOW as u64);
            let span=self.checked_heap_backing_span(live.row.logical,live.row.extents,position+done,n,false)?;
            if heap.shadow[span.shadow].iter().any(Option::is_some) {
                return Err(HeapError::Pointer(crate::anka64::scoped_pointers::PointerError::Rights));
            }
            done+=n;
        }
        Ok((live.row.object,position))
    }
    pub(crate) fn read_heap_bytes(
        &self,
        owner: AllocationOwner,
        agent: AgentId,
        pointer: ScopedPointer,
        bytes: &mut [u8],
    ) -> Result<(), HeapError> {
        let live = self.checked_live_heap(owner, agent, pointer)?;
        if bytes.is_empty() {
            return Ok(());
        }
        let span = self.checked_heap_span(&live, bytes.len() as u64, false)?;
        bytes.copy_from_slice(&self.memory[span.bytes]);
        Ok(())
    }
    pub(crate) fn store_heap_token_in_local(
        &mut self,
        request: MemoryRequest,
        owner: AllocationOwner,
        pointer: ScopedPointer,
    ) -> Result<(), crate::anka64::state::FaultRecord> {
        if request.context.domain != owner.domain
            || self
                .authenticate_heap_token(owner, request.context.agent, pointer)
                .is_err()
        {
            return Err(
                self.pointer_cell_fault(&request, crate::anka64::state::FaultReason::NoCapability)
            );
        }
        let key = self.checked_pointer_cell(&request, AccessKind::Write)?;
        let words = pointer.words();
        let mut bytes = words[0].to_le_bytes().to_vec();
        bytes.extend_from_slice(&words[1].to_le_bytes());
        self.execute_write(request, bytes)?;
        self.pointer_cells.insert(key, pointer);
        Ok(())
    }
}

#[cfg(test)]
mod structure_policy_tests {
    use super::*;
    #[test]
    fn tc135_application_registry_reserves_selected_frame_identities() {
        let mut policy=crate::anka64::structures::StructureLimits::default();
        let small=Fabric::with_application_frame_policy(12*1024*1024,policy).unwrap();
        policy.application_live_locals=8192;policy.call_depth=8192;
        let larger=Fabric::with_application_frame_policy(12*1024*1024,policy).unwrap();
        assert_eq!(larger.structure_limits,policy);
        assert!(small.scoped_pointers.preflight_frame(8192).is_err());
        assert!(larger.scoped_pointers.preflight_frame(8192).is_ok());
        assert!(larger.scoped_pointers.fixed_metadata_bytes()>small.scoped_pointers.fixed_metadata_bytes());
    }
}
