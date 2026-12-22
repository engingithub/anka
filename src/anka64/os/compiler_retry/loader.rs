//! C2.3 five-region ABI-2 entry loader for an already admitted, fresh protected
//! executable. Tool/source provenance still belongs to its trusted coordinator.
use super::*;
use crate::anka64::fabric::HeapInitialization;
use crate::anka64::scoped_pointers::heap::OwnerAccount;

use crate::anka64::compiler_adapter::resources::growth::workspace::{WorkspaceDirectory, STRUCTURES_REQUEST_BYTES};


impl Kernel {
    fn compiler_region_storage(
        &mut self,
        owner: AllocationOwner,
        account: OwnerAccount,
        size: u64,
    ) -> Result<HeapInitialization, HeapError> {
        let r = self.fabric.scoped_pointers.reserve_heap(
            account,
            size,
            self.fabric.scoped_pointers.revision(),
        )?;
        let object =
            match self
                .fabric
                .attach_private_heap(r, owner, self.fabric.scoped_pointers.revision())
            {
                Ok(object) => object,
                Err(error) => {
                    self.fabric.scoped_pointers.abort_heap(r)?;
                    return Err(error);
                }
            };
        let mut init = self.fabric.private_heap_initialization(
            r,
            owner,
            object,
            self.fabric.scoped_pointers.revision(),
        )?;
        while !init.is_complete() {
            init = self.fabric.initialize_private_heap_chunk(
                init,
                owner,
                (init.rounded_bytes() - init.initialized_bytes()).min(4096),
                self.fabric.scoped_pointers.revision(),
            )?;
        }
        Ok(init)
    }

    /// The admitted producer must speak ABI 2. No ABI-1 compiler is silently
    /// upgraded. Payload is the exact effective source supplied by the frozen
    /// coordinator record, with zero logical padding for its last word fetch.
    pub(crate) fn load_compiler_request(
        &mut self,
        key: ProcessKey,
        budget: OutputRetryBudget,
        source: &[u8],
    ) -> Result<CompilerOutputAttempt, CompilerRuntimeError> {
        self.load_compiler_request_layout(key,budget,source,None)
    }

    pub(crate) fn load_compiler_request_with_workspace(
        &mut self,key: ProcessKey,budget: OutputRetryBudget,source: &[u8],directory: WorkspaceDirectory,
    ) -> Result<CompilerOutputAttempt,CompilerRuntimeError> {
        self.load_compiler_request_layout(key,budget,source,Some(directory))
    }

    pub(super) fn load_compiler_request_layout(
        &mut self,key: ProcessKey,mut budget: OutputRetryBudget,source: &[u8],directory: Option<WorkspaceDirectory>,
    ) -> Result<CompilerOutputAttempt,CompilerRuntimeError> {
        let directory=match (budget.workspace_directory(),directory) {
            (Some(bound),Some(selected)) if bound!=selected => return Err(
                CompilerResourceError::ReplyBindings.into()),
            (Some(bound),_)=>bound,
            (None,selected)=>match selected {Some(d)=>d,None=>WorkspaceDirectory::compiler_with_limit(self.fabric.compiler_run_config.workspace_bytes as u64).map_err(|_|CompilerResourceError::InvalidConfiguration)?},
        };
        if directory.capacity_limit()>self.fabric.compiler_run_config.workspace_bytes as u64 {return Err(CompilerResourceError::CapacityBudgetDenied.into());}
        budget.bind_workspace(Some(directory))?;
        let workspace_bytes=directory.capacity();
        let request_bytes=STRUCTURES_REQUEST_BYTES as u64;
        let owner = self.compiler_owner(key)?;
        let core = &self.processes[key.slot].core;
        if !core.compiler_entry_ready(&self.fabric)
            || !self.processes[key.slot].is_schedulable()
            || source.len() as u64 > self.fabric.compiler_source_policy.service - 8
            || source.len() as u64 != budget.context().source_length()
            || self.fabric.scoped_pointers.heap_account(owner).is_some()
        {
            return Err(CompilerRuntimeError::Process);
        }
        let agent = core.agent;
        let account = self.compiler_heap_account(key)?;
        let loaded = (|| -> Result<_, CompilerRuntimeError> {
            let source_size = ((source.len() as u64 + 7) & !7).max(8);
            let s = self.compiler_region_storage(owner, account, source_size)?;
            let w = self.compiler_region_storage(owner, account, workspace_bytes)?;
            let o =
                self.compiler_region_storage(owner, account, budget.context().output_capacity())?;
            let q = self.compiler_region_storage(owner, account, request_bytes)?;
            let r = self.compiler_region_storage(owner, account, 128)?;
            let current = CurrentHeapProcess::from_processes(&self.processes, key)
                .ok_or(CompilerRuntimeError::Process)?;
            // Intermediate private tokens never reach the process registers.
            let source = self
                .fabric
                .publish_compiler_region(&current, s, 1, source, &[])?;
            let workspace = self
                .fabric
                .publish_compiler_region(&current, w, 2, &[], &[])?;
            let output = self
                .fabric
                .publish_compiler_region(&current, o, 3, &[], &[])?;
            let reply = self
                .fabric
                .publish_compiler_region(&current, r, 16, &[], &[])?;
            let request = self
                .fabric
                .describe_compiler_region(&current, q, 15, request_bytes)?;
            let regions = [source, workspace, output, request, reply];
            let mut bytes = [0u8; STRUCTURES_REQUEST_BYTES];
            for (word, dest) in budget
                .context()
                .request_header(account.serial())
                .into_iter()
                .zip(bytes.chunks_exact_mut(8))
            {
                dest.copy_from_slice(&word.to_le_bytes());
            }
            for (i, region) in regions.iter().enumerate() {
                for (word, dest) in region
                    .words
                    .iter()
                    .zip(bytes[128 + i * 128..256 + i * 128].chunks_exact_mut(8))
                {
                    dest.copy_from_slice(&word.to_le_bytes());
                }
            }
            {
                let d=directory;
                bytes[13*8..14*8].copy_from_slice(&request_bytes.to_le_bytes());
                for (i,value) in self.fabric.structure_limits.compiler_words().into_iter().enumerate() {
                    bytes[(128+i)*8..(129+i)*8].copy_from_slice(&value.to_le_bytes());
                }
                for (i,value) in self.fabric.compiler_source_policy.words().into_iter().enumerate() {
                    bytes[(136+i)*8..(137+i)*8].copy_from_slice(&value.to_le_bytes());
                }
                for (index,value) in [133usize,134,135,142,143].into_iter()
                    .zip(self.fabric.compiler_run_config.call_words()) {
                    bytes[index*8..(index+1)*8].copy_from_slice(&value.to_le_bytes());
                }
                for (i,value) in self.fabric.compiler_run_config.control_words().into_iter().enumerate() {
                    bytes[(144+i)*8..(145+i)*8].copy_from_slice(&value.to_le_bytes());
                }
                bytes[768..1024].copy_from_slice(&d.bytes());
            }
            let cells =
                std::array::from_fn::<_, 5, _>(|i| (160 + i as u64 * 128, regions[i].pointer));
            let request = self
                .fabric
                .publish_compiler_region(&current, q, 15, &bytes[..request_bytes as usize], &cells)?;
            // All fallible storage work has finished before entry installation.
            // Readiness cannot change during this exclusive Kernel call.
            let core = &mut self.processes[key.slot].core;
            core.install_pointer(R0, Some(request.pointer))
                .map_err(|_| CompilerRuntimeError::Buffers)?;
            core.install_pointer(R2, Some(reply.pointer))
                .map_err(|_| CompilerRuntimeError::Buffers)?;
            Ok(CompilerOutputAttempt {
                owner,
                agent,
                output: output.pointer,
                reply: reply.pointer,
                budget: Some(budget),
                loaded_source: Some(source.pointer),
                structure_policy: Some(self.fabric.structure_limits),
                source_policy: Some(self.fabric.compiler_source_policy),
                run_policy: Some(self.fabric.compiler_run_config),
                locale_policy: Some(self.fabric.locale_limits),
                stdio_policy: Some(self.fabric.stdio_limits),
                #[cfg(test)]
                diagnostic_workspace: Some(workspace.pointer),
                workspace_directory: Some(directory),
                publication: None,
            })
        })();
        if loaded.is_err() {
            // Fence every partially attached/published region. Charges remain
            // until ordinary cleanup, and no partial request is executed.
            self.finish_process(key.slot, ProcessResult::ProtectionFault);
        }
        loaded
    }
}

#[cfg(test)]
pub(super) mod tests;
