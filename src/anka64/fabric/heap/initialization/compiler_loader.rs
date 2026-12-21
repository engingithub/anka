//! Trusted image overlay at FIRST private publication. Source and request are
//! never guest-writable; malloc's existing zero/RW reply path is unchanged.
use super::*;
use crate::anka64::os::CurrentHeapProcess;
use crate::anka64::compiler_adapter::resources::growth::workspace::{
    WorkspaceDirectory, WORKSPACE_DIRECTORY_END, STRUCTURES_REQUEST_BYTES, COMPILER_REQUEST_PROFILE,
};

fn validate_request_profile(payload: &[u8], logical: u64, policy: [u64; 5], sources: [u64; 6], controls: [u64;8], calls: [u64;5]) -> Result<(), HeapError> {
    if payload.len()!=STRUCTURES_REQUEST_BYTES {return Err(HeapError::Configuration);}
    let word = |i: usize| u64::from_le_bytes(payload[i * 8..i * 8 + 8].try_into().unwrap());
    let size = payload.len() as u64;
    if word(13) != size || word(15) != COMPILER_REQUEST_PROFILE || word(70) != size || logical != size
        || word(127)>controls[7]
        || WorkspaceDirectory::decode(&payload[768..WORKSPACE_DIRECTORY_END], word(38)).is_err()
        || (policy.iter().enumerate().any(|(i, &value)| word(128 + i) != value)
            || [133usize,134,135,142,143].into_iter().zip(calls).any(|(i,v)|word(i)!=v)
            || sources.iter().enumerate().any(|(i, &value)| word(136+i) != value)
            || controls.iter().enumerate().any(|(i,&value)|word(144+i)!=value))
    {
        return Err(HeapError::Configuration);
    }
    Ok(())
}

#[cfg(test)]
mod request_profile_tests {
    use super::*;

    fn put(image: &mut [u8], index: usize, value: u64) {
        image[index * 8..index * 8 + 8].copy_from_slice(&value.to_le_bytes());
    }

    fn sources() -> [u64;6] { crate::anka64::compiler_run_config::CompilerRunConfig::default().source_policy().words() }

    fn calls() -> [u64;5] { crate::anka64::compiler_run_config::CompilerRunConfig::default().call_words() }

    fn controls() -> [u64;8] { crate::anka64::compiler_run_config::CompilerRunConfig::default().control_words() }

    fn image(profile: u64, policy: [u64; 5]) -> Vec<u8> {
        let directory = WorkspaceDirectory::new([128, 256, 64, 64, 16, 128, 128], 1 << 20).unwrap();
        let size = if profile == 1 { WORKSPACE_DIRECTORY_END } else { STRUCTURES_REQUEST_BYTES };
        let mut bytes = vec![0; size];
        for (index, value) in [(13, size as u64), (15, profile), (38, directory.capacity()), (70, size as u64)] {
            put(&mut bytes, index, value);
        }
        bytes[768..WORKSPACE_DIRECTORY_END].copy_from_slice(&directory.bytes());
        if profile == 5 {
            for (index, value) in policy.into_iter().enumerate() { put(&mut bytes, 128 + index, value); }
        }
        if profile == 5 { for (i,v) in sources().into_iter().enumerate() { put(&mut bytes,136+i,v); } }
        if profile == 5 { for (i,v) in controls().into_iter().enumerate() { put(&mut bytes,144+i,v); } }
        if profile == 5 { for (i,v) in [133usize,134,135,142,143].into_iter().zip(calls()) { put(&mut bytes,i,v); } }
        bytes
    }

    #[test]
    fn tc135_request_accepts_only_selected_structure_policy() {
        let policy = crate::anka64::structures::StructureLimits::default().compiler_words();
        assert!(validate_request_profile(&[0; 768], 768,policy,sources(),controls(),calls()).is_err());
        for profile in 0..5 {
            let old=image(profile,policy);
            assert!(validate_request_profile(&old,old.len() as u64,policy,sources(),controls(),calls()).is_err());
        }
        for profile in [5] {
            let bytes = image(profile, policy);
            assert!(validate_request_profile(&bytes, bytes.len() as u64, policy, sources(),controls(),calls()).is_ok());
        }
        let mut larger = policy;
        larger[0] *= 2;
        let bytes = image(5, larger);
        assert!(validate_request_profile(&bytes, bytes.len() as u64, larger, sources(),controls(),calls()).is_ok());
        assert!(validate_request_profile(&bytes, bytes.len() as u64, policy, sources(),controls(),calls()).is_err());
    }

    #[test]
    fn tc135_request_profiles_reject_wrong_geometry_and_malformed_directory() {
        let policy = crate::anka64::structures::StructureLimits::default().compiler_words();
        for size in [0, 767, 768, 769, 1023, 1024, 1025, 1087, 1089] {
            assert!(validate_request_profile(&vec![0; size], size as u64,policy,sources(),controls(),calls()).is_err());
        }
        for profile in [5] {
            let valid = image(profile, policy);
            for index in [13, 15, 38, 70, 96, 97, 98, 99] {
                let mut bad = valid.clone();
                let original = u64::from_le_bytes(bad[index * 8..index * 8 + 8].try_into().unwrap());
                put(&mut bad, index, original ^ 1);
                assert!(validate_request_profile(&bad, bad.len() as u64, policy, sources(),controls(),calls()).is_err(), "profile={profile} word={index}");
            }
            for logical in [valid.len() as u64 - 1, valid.len() as u64 + 1] {
                assert!(validate_request_profile(&valid, logical, policy, sources(),controls(),calls()).is_err());
            }
        }
    }

    #[test]
    fn tc135_request_profile_rejects_changed_policy_and_nonzero_reserved_tail() {
        let policy = crate::anka64::structures::StructureLimits::default().compiler_words();
        let valid = image(5, policy);
        for index in 128..152 {
            let mut bad = valid.clone();
            let original = u64::from_le_bytes(bad[index * 8..index * 8 + 8].try_into().unwrap());
            put(&mut bad, index, original + 1);
            assert!(validate_request_profile(&bad, bad.len() as u64, policy, sources(),controls(),calls()).is_err(), "word={index}");
        }
    }
}

#[derive(Debug, Clone, Copy)]
pub(crate) struct CompilerHeapRegion {
    pub(crate) pointer: ScopedPointer,
    pub(crate) words: [u64; 16],
}

fn rights(role: u64) -> Result<Permissions, HeapError> {
    match role {
        1 | 15 => Ok(Permissions::READ),
        2 | 3 | 16 => Ok(Permissions::RW),
        _ => Err(HeapError::Configuration),
    }
}

impl Fabric {
    pub(crate) fn describe_compiler_region(
        &self,
        current: &CurrentHeapProcess<'_>,
        snapshot: HeapInitialization,
        role: u64,
        valid_bytes: u64,
    ) -> Result<CompilerHeapRegion, HeapError> {
        let plan = self.check_initialization_snapshot(
            snapshot,
            current.owner(),
            self.scoped_pointers.revision(),
        )?;
        let rights = rights(role)?;
        if !snapshot.is_complete() || snapshot.version() == 0 || valid_bytes > plan.row.logical {
            return Err(HeapError::StaleInitialization);
        }
        let pointer = plan.registry.pointer();
        let pair = pointer.words();
        let account = self
            .scoped_pointers
            .heap_account(current.owner())
            .ok_or(HeapError::Owner)?;
        Ok(CompilerHeapRegion {
            pointer,
            words: [
                role,
                if rights == Permissions::READ { 1 } else { 3 },
                plan.row.object.0,
                plan.row.object_generation.0,
                pair[0],
                pair[1],
                plan.row.logical,
                valid_bytes,
                1,
                plan.row.logical,
                plan.row.extents.virtual_extent.base,
                plan.row.extents.physical.size,
                account.serial(),
                plan.row.reservation.incarnation(),
                0,
                0,
            ],
        })
    }

    /// Data and typed cells are checked before the first write. All fallible
    /// work precedes a single exclusive publication; no scheduler can see a
    /// partially constructed image. This does not reuse write_private_heap,
    /// whose arbitrary dirty staging writes still invalidate initialization.
    pub(crate) fn publish_compiler_region(
        &mut self,
        current: &CurrentHeapProcess<'_>,
        snapshot: HeapInitialization,
        role: u64,
        payload: &[u8],
        cells: &[(u64, ScopedPointer)],
    ) -> Result<CompilerHeapRegion, HeapError> {
        let owner = current.owner();
        let rights = rights(role)?;
        let region =
            self.describe_compiler_region(current, snapshot, role, payload.len() as u64)?;
        let mut plan =
            self.check_initialization_snapshot(snapshot, owner, self.scoped_pointers.revision())?;
        if (role == 1 && payload.len() as u64 > self.compiler_source_policy.service - 8)
            || cells.len() > 5
            || (role != 15 && !cells.is_empty())
            || (role == 15 && cells.len() != 5)
            || (matches!(role, 2 | 3 | 16) && !payload.is_empty())
            || !self.agents.get(&current.agent()).is_some_and(|a| {
                a.domain == owner.domain
                    && matches!(a.kind, crate::anka64::state::AgentKind::Cpu(_))
            })
        {
            return Err(HeapError::Configuration);
        }
        if role == 15 {
            validate_request_profile(payload, plan.row.logical, self.structure_limits.compiler_words(), self.compiler_source_policy.words(),self.compiler_run_config.control_words(),self.compiler_run_config.call_words())?;
        }
        let closure = self
            .scoped_pointers
            .prepare_attached_heap_closure(plan.row.reservation, owner)?;
        self.check_heap_cleanup_drain(&closure, plan.row.object)?;
        let mut shadow = [0usize; 5];
        for (i, &(offset, pointer)) in cells.iter().enumerate() {
            // Exactly one typed pair in each declared region record.
            if offset != 160 + i as u64 * 128 {
                return Err(HeapError::Size);
            }
            let span = self.checked_heap_backing_span(
                plan.row.logical,
                plan.row.extents,
                offset,
                16,
                true,
            )?;
            let start = usize::try_from(offset).map_err(|_| HeapError::Size)?;
            let pair = pointer.words();
            let mut words = [0u8; 16];
            words[..8].copy_from_slice(&pair[0].to_le_bytes());
            words[8..].copy_from_slice(&pair[1].to_le_bytes());
            if payload.get(start..start + 16) != Some(words.as_slice()) {
                return Err(HeapError::MissingKind);
            }
            if i == 3 {
                // The directory's self-reference becomes live in this SAME
                // commit. A different reserved token cannot use this exception.
                if pointer != region.pointer {
                    return Err(HeapError::MissingKind);
                }
            } else {
                self.checked_live_heap(owner, current.agent(), pointer)?;
            }
            shadow[i] = span.shadow.start;
        }
        plan.row.initialization_version = plan
            .row
            .initialization_version
            .checked_add(1)
            .ok_or(HeapError::Capacity(Resource::Identity))?;
        plan.row.planned_rights = rights;
        let slot = plan.registry.slot();
        let start = plan.row.extents.physical.base as usize;
        // Registry/layout preflight established backing containment. Remaining
        // padding stays zero, and every cell not listed here stays untyped.
        self.memory[start..start + payload.len()].copy_from_slice(payload);
        let heap = self.private_heap.as_mut().unwrap();
        for (i, &(_, pointer)) in cells.iter().enumerate() {
            heap.shadow[shadow[i]] = Some(pointer);
        }
        heap.set_row(slot,plan.row);
        let pointer = self
            .scoped_pointers
            .commit_heap_image_publication(plan.registry, rights == Permissions::RW);
        debug_assert_eq!(pointer, region.pointer);
        Ok(region)
    }
}

impl Fabric {
    /// Dedicated final artifact seal: exact initialized logical length, no typed
    /// cells, READ-only first publication. The returned kind stays Kernel-private
    /// until the complete artifact/receipt record is committed. No RW interval.
    /// Size is bounded by the exact quota-reserved, initialized allocation below,
    /// not the legacy ABI-1 compiler envelope. The coordinator already admitted
    /// the exact AOM under its authentic ABI-2 attempt capacity.
    pub(crate) fn publish_compiler_artifact(
        &mut self, current: &CurrentHeapProcess<'_>, snapshot: HeapInitialization,
        payload: &[u8],
    ) -> Result<(ObjectId, ScopedPointer), HeapError> {
        let owner = current.owner();
        let mut plan = self.check_initialization_snapshot(snapshot, owner, self.scoped_pointers.revision())?;
        if !snapshot.is_complete() || snapshot.version() == 0 || payload.is_empty()
            || payload.len() as u64 != plan.row.logical
            || !self.agents.get(&current.agent()).is_some_and(|a| a.domain == owner.domain
                && matches!(a.kind, crate::anka64::state::AgentKind::Cpu(_))) {
            return Err(HeapError::Configuration);
        }
        let closure = self.scoped_pointers.prepare_attached_heap_closure(plan.row.reservation, owner)?;
        self.check_heap_cleanup_drain(&closure, plan.row.object)?;
        plan.row.initialization_version = plan.row.initialization_version.checked_add(1)
            .ok_or(HeapError::Capacity(Resource::Identity))?;
        plan.row.planned_rights = Permissions::READ;
        let slot = plan.registry.slot();
        let object = plan.row.object;
        let start = plan.row.extents.physical.base as usize;
        self.memory[start..start+payload.len()].copy_from_slice(payload);
        self.private_heap.as_mut().unwrap().set_row(slot,plan.row);
        let pointer = self.scoped_pointers.commit_heap_image_publication(plan.registry, false);
        Ok((object, pointer))
    }
}
