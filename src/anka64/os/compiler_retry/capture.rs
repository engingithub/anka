//! C2.5a synchronous, quota-reserved capture. No receipt or publication token.
//! The guard retains exclusive Kernel custody and the producer's live account.
//! retain() transfers storage/charges before allowing producer retirement.
use super::*;
use crate::anka64::aom::AomModule;
use crate::anka64::compiler_adapter::RebuildAdmissionRole;
use crate::anka64::pointer_frames::{ValidatedPointerModule, ValidatedPointerProgram};
use crate::anka64::scoped_pointers::heap::HostStorageReservation;

#[derive(Debug, PartialEq, Eq)]
pub(crate) enum CompilerCaptureError {
    Runtime(CompilerRuntimeError),
    Admission,
    Storage,
}
impl From<CompilerRuntimeError> for CompilerCaptureError {
    fn from(error: CompilerRuntimeError) -> Self { Self::Runtime(error) }
}
impl From<HeapError> for CompilerCaptureError {
    fn from(error: HeapError) -> Self { Self::Runtime(error.into()) }
}

pub(crate) enum CompilerCaptureSlice<'k> {
    Running,
    AwaitingCleanup(CompilerRetryPending),
    Captured(CapturedCompilerOutput<'k>),
}

/// Immutable bytes, still in synchronous coordinator custody. Not Clone and
/// no into_bytes(): detaching an uncharged Vec would bypass C2.5b accounting.
/// Holding this guard prevents scheduling, mutation, or cleanup through Kernel.
pub(crate) struct CapturedCompilerOutput<'k> {
    kernel: &'k mut Kernel,
    owner: AllocationOwner,
    reservation: Option<HostStorageReservation>,
    bytes: Vec<u8>,
    context: CompilerReplyContext,
    role: RebuildAdmissionRole,
    publication: Option<super::publication::PublicationKey>,
}
impl CapturedCompilerOutput<'_> {
    pub(crate) fn bytes(&self) -> &[u8] { &self.bytes }
    pub(crate) fn context(&self) -> CompilerReplyContext { self.context }
    pub(crate) fn role(&self) -> RebuildAdmissionRole { self.role }

    /// Move immutable bytes into independently charged runtime custody before
    /// this guard's Drop retires the producer. Failure still discards safely.
    pub(crate) fn retain(mut self) -> Result<super::retained::CompilerCandidateHandle,
        super::retained::CompilerCandidateError>
    {
        self.kernel.retain_compiler_candidate(self.owner, self.context, self.role, self.publication, &mut self.bytes)
    }
}
impl Drop for CapturedCompilerOutput<'_> {
    fn drop(&mut self) {
        // Destroy host staging BEFORE refund. This charge owns no guest backing.
        drop(std::mem::take(&mut self.bytes));
        if let Some(reservation) = self.reservation.take() {
            // A failed release retains the charge; owner death never refunds it.
            let _ = self.kernel.fabric.scoped_pointers.release_host_storage(reservation);
        }
        self.kernel.finish_process(self.owner.process.slot, ProcessResult::Exited(0));
    }
}

impl Kernel {
    pub(crate) fn run_compiler_capture_slice<'k>(
        &'k mut self, attempt: &mut CompilerOutputAttempt, quantum: usize,
        role: RebuildAdmissionRole,
    ) -> Result<CompilerCaptureSlice<'k>, CompilerCaptureError> {
        let Some(budget) = self.drive_compiler_attempt(attempt, quantum)? else {
            return Ok(CompilerCaptureSlice::Running);
        };
        let context = budget.context();
        let decoded = self.fabric.read_compiler_capacity_reply(
            attempt.owner, attempt.agent, attempt.output, attempt.reply,
            context.output_capacity(),
        ).map_err(CompilerRuntimeError::from)
            .and_then(|bytes| budget.decode(&bytes).map_err(CompilerRuntimeError::from));
        let used = match decoded {
            Ok(CompilerReplyMetadata::SuccessMetadata { used_output }) => used_output,
            other => {
                let result = match other {
                    Ok(CompilerReplyMetadata::NeedOutputCapacity(need)) =>
                        budget.propose_retry(&need).map_err(CompilerRuntimeError::from),
                    Ok(CompilerReplyMetadata::NeedWorkspaceCapacity(need)) =>
                        budget.propose_workspace_retry(&need).map_err(CompilerRuntimeError::from),
                    Ok(metadata) => Err(CompilerRuntimeError::TerminalMetadata(metadata)),
                    Err(error) => Err(error),
                };
                self.finish_process(attempt.owner.process.slot, ProcessResult::Exited(0));
                return Ok(CompilerCaptureSlice::AwaitingCleanup(CompilerRetryPending {
                    owner: attempt.owner, proposal: Some(result?),
                }));
            }
        };
        // The read above checks actual token geometry, live current custody,
        // and drain state. The exclusive borrow fences all emulator writers.
        // The authentic ABI-2 attempt capacity bounds capture (C3/C4 pending).
        let reserve = (|| -> Result<_, CompilerCaptureError> {
            if role == RebuildAdmissionRole::LinkedImage {
                return Err(CompilerCaptureError::Admission);
            }
            // Conservative staging + bounded parser-payload allowance; rounded
            // and charged by the existing shared service, not a second ledger.
            // The geometry preflight below prevents repeated-frame scan fanout.
            let charge = capture_charge(used, context.output_capacity())
                .ok_or(CompilerCaptureError::Storage)?;
            let account = self.fabric.scoped_pointers.heap_account(attempt.owner)
                .ok_or(CompilerRuntimeError::Process)?;
            Ok(self.fabric.scoped_pointers.reserve_transient_host_storage(
                account, charge, self.fabric.scoped_pointers.revision())?)
        })();
        let reservation = match reserve {
            Ok(reservation) => reservation,
            Err(error) => {
                self.finish_process(attempt.owner.process.slot, ProcessResult::Exited(0));
                return Err(error);
            }
        };
        // Construct the cleanup guard before any allocation, copy or validator.
        // Every subsequent error drops bytes and queues producer cleanup.
        let mut capture = CapturedCompilerOutput {
            kernel: self, owner: attempt.owner, reservation: Some(reservation),
            bytes: Vec::new(), context, role, publication: attempt.publication,
        };
        let length = usize::try_from(used).map_err(|_| CompilerCaptureError::Storage)?;
        capture.bytes.try_reserve_exact(length).map_err(|_| CompilerCaptureError::Storage)?;
        if capture.bytes.capacity() > length { return Err(CompilerCaptureError::Storage); }
        capture.bytes.resize(length, 0);
        for (index, chunk) in capture.bytes.chunks_mut(4096).enumerate() {
            let offset = i64::try_from(index * 4096).map_err(|_| CompilerCaptureError::Storage)?;
            let pointer = capture.kernel.fabric.scoped_pointers.add_heap_pointer(
                attempt.output, attempt.owner, offset)?;
            capture.kernel.fabric.read_heap_bytes(attempt.owner, attempt.agent, pointer, chunk)?;
        }
        admit(&capture.bytes, role, context.output_capacity())?;
        Ok(CompilerCaptureSlice::Captured(capture))
    }
}

// Mirrors pub108_capture_budget's geometry/arithmetic guards. Shared owner,
// global and identity reservations are enforced by reserve_transient_host_storage.
fn capture_charge(used: u64, capacity: u64) -> Option<u64> {
    if used < 112 || used % 8 != 0 || used > capacity || capacity > i64::MAX as u64 {
        return None;
    }
    used.checked_mul(32)?.checked_add(4096).filter(|n| *n <= i64::MAX as u64)
}

// Allocation-free preflight: cap the SUM of scanned frame lengths before the
// existing parser constructs exits for each frame. Full validators still decide
// format/partition/rights/instructions; this cannot mint admission by itself.
pub(super) fn bounded_manifest(bytes: &[u8]) -> Option<()> {
    fn word(bytes: &[u8], at: usize) -> Option<u64> {
        Some(u64::from_le_bytes(bytes.get(at..at.checked_add(8)?)?.try_into().ok()?))
    }
    let code = word(bytes, 40)?;
    let start = usize::try_from(word(bytes, 56)?).ok()?;
    let size = usize::try_from(word(bytes, 64)?).ok()?;
    let metadata = bytes.get(start..start.checked_add(size)?)?;
    let version = word(metadata, 8)?;
    if word(metadata, 0)? != 1345400887 || !matches!(version, 2 | 3 | 5)
        || word(metadata, 16)? != code { return None; }
    let count = word(metadata, 24)?;
    if (count == 0 && (version!=5 || code!=0)) || count > metadata.len() as u64/32 { return None; }
    let mut cursor = 32usize;
    let mut scanned = 0u64;
    for _ in 0..count {
        let start = word(metadata, cursor)?;
        let end = word(metadata, cursor.checked_add(8)?)?;
        scanned = scanned.checked_add(end.checked_sub(start)?)?;
        if scanned > code { return None; }
        let locals = word(metadata, cursor.checked_add(24)?)?;
        if locals > metadata.len() as u64/32 { return None; }
        cursor = cursor.checked_add(32)?.checked_add(usize::try_from(locals).ok()?.checked_mul(32)?)?;
        if cursor > metadata.len() { return None; }
    }
    // Version 3 appends a bounded literal pool after the frame records. The
    // full validator below still checks sites, instruction bindings, NULs and
    // padding. Preflight must consume this tail without allocating or treating
    // literal bytes as more frame records. Version 2 permits no such tail.
    if version >= 3 {
        let literals = word(metadata, cursor)?;
        if (literals == 0 && version!=5) || literals > metadata.len() as u64/24 { return None; }
        cursor = cursor.checked_add(8)?;
        for _ in 0..literals {
            let length = word(metadata, cursor.checked_add(8)?)?;
            if length == 0 || length > 65535 { return None; }
            let padded = usize::try_from(length).ok()?.checked_add(7)? & !7;
            cursor = cursor.checked_add(16)?.checked_add(padded)?;
            if cursor > metadata.len() { return None; }
        }
    }
    if version==5 {
        crate::anka64::static_storage::StaticManifest::image_backing_bytes(metadata,crate::anka64::structures::StructureLimits::from_environment().ok()?).ok()?;
        return Some(());
    }
    if cursor != metadata.len() { return None; }
    Some(())
}

fn admit(bytes: &[u8], role: RebuildAdmissionRole, capacity: u64) -> Result<(), CompilerCaptureError> {
    if bytes.len() as u64 > capacity { return Err(CompilerCaptureError::Admission); }
    bounded_manifest(bytes).ok_or(CompilerCaptureError::Admission)?;
    match role {
        RebuildAdmissionRole::ClosedTranslationUnit => {
            let module = AomModule::parse(bytes).map_err(|_| CompilerCaptureError::Admission)?;
            if !module.relocations.is_empty() || module.symbols.iter().any(|s| s.is_import())
                || ValidatedPointerModule::from_aom_with_limit(bytes,capacity).is_err() {
                return Err(CompilerCaptureError::Admission);
            }
        }
        RebuildAdmissionRole::RelocatableModule => {
            ValidatedPointerModule::from_aom_with_limit(bytes, capacity).map_err(|_| CompilerCaptureError::Admission)?;
        }
        RebuildAdmissionRole::LinkedImage => return Err(CompilerCaptureError::Admission),
    }
    Ok(())
}

#[cfg(test)]
pub(super) mod tests;
