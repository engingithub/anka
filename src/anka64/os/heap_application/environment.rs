//! TC192. The loader lends canonical bytes until publication. Only a
//! process-owned, read-only, non-freeable view crosses the guest boundary.
use super::*;

impl Kernel {
    pub(crate) fn bind_environment(&mut self, key: ProcessKey, bytes: &[u8]) -> Result<(), HeapError> {
        if self.environment.is_some() || !self.application_run.as_ref().is_some_and(|r| r.spawned && !r.socket)
            || !self.processes.get(key.slot).is_some_and(|p| p.core.protected_application())
            || !application_run::valid_environment(bytes) {
            return Err(HeapError::Configuration);
        }
        let owner = self.process_heap_owner(key.slot)?;
        if owner.process != key { return Err(HeapError::Owner); }
        let account = self.application_heap_account(owner)?;
        let size = bytes.len() as u64;
        let reservation = self.fabric.scoped_pointers.reserve_heap(
            account, size, self.fabric.scoped_pointers.revision())?;
        let object = match self.fabric.attach_private_heap(
            reservation, owner, self.fabric.scoped_pointers.revision()) {
            Ok(object) => object,
            Err(error) => {
                self.fabric.scoped_pointers.abort_heap(reservation)?;
                return Err(error);
            }
        };
        let staged = (|| -> Result<ScopedPointer, HeapError> {
            let mut init = self.fabric.private_heap_initialization(
                reservation, owner, object, self.fabric.scoped_pointers.revision())?;
            while !init.is_complete() {
                let chunk = (init.rounded_bytes() - init.initialized_bytes()).min(4096);
                init = self.fabric.initialize_private_heap_chunk(
                    init, owner, chunk, self.fabric.scoped_pointers.revision())?;
            }
            let worker = self.heap_service_ready()?.worker;
            CurrentHeapRetirement::from_processes(&self.processes, worker, object)?;
            let current = CurrentHeapProcess::from_processes(&self.processes, key).ok_or(HeapError::Owner)?;
            // Reuse TC142's immutable first publication without self-relocations.
            let root = self.fabric.publish_locale_snapshot(&current, init, bytes, &[])?;
            root.narrow(0, size).map_err(HeapError::Pointer)
        })();
        match staged {
            Ok(view) => {
                self.environment = Some((owner, view));
                Ok(())
            }
            Err(error) => {
                self.fabric.close_attached_heap(reservation, owner, object)?;
                Err(error)
            }
        }
    }
}
