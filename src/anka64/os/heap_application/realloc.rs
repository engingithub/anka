//! TC162. Scalar request words are never authority. R2:R3 is the only
//! pointer argument and must match the frozen hidden kind exactly.
use super::*;
use crate::anka64::scoped_pointers::heap::{OwnerAccount,StorageAllowance};

fn selected(name: &str, default: u64) -> Result<u64,HeapError> {
    match std::env::var(name) {
        Ok(s) => s.parse::<u64>().map_err(|_|HeapError::Configuration),
        Err(std::env::VarError::NotPresent) => Ok(default),
        Err(_) => Err(HeapError::Configuration),
    }
}

fn layout_fits(n: u64, a: u64) -> bool {
    n!=0 && a.is_power_of_two() && n.checked_add(a-1)
        .is_some_and(|end| (end & !(a-1)) <= i64::MAX as u64)
}

impl Kernel {
    /// Select once at application creation. Compiler/custodian accounts
    /// continue to use their own explicit profiles.
    pub(crate) fn enable_application_heap_service(&mut self, default: u64) -> Result<(),HeapError> {
        let total=selected("ANKA_APP_HEAP_OWNER_BYTES",default)?;
        let storage=StorageAllowance::new(total,
            selected("ANKA_APP_HEAP_RETAINED_BYTES",total)?,
            selected("ANKA_APP_HEAP_TRANSIENT_BYTES",total)?)?;
        let align=selected("ANKA_APP_HEAP_MAX_ALIGN",4096)?;
        if !align.is_power_of_two() || align>4096 || total>self.fabric.scoped_pointers.global_storage_limit()
            || self.heap_service.is_some() {return Err(HeapError::Configuration);}
        self.enable_heap_service(total)?;
        let service=self.heap_service.as_mut().unwrap();
        service.application_storage=Some(storage);
        service.alignment_limit=align;
        Ok(())
    }

    pub(super) fn application_heap_account(&mut self, owner: AllocationOwner) -> Result<OwnerAccount,HeapError> {
        let service=self.heap_service_ready()?;
        if let Some(a)=self.fabric.scoped_pointers.heap_account(owner) {return Ok(a);}
        match service.application_storage {
            Some(s)=>self.fabric.scoped_pointers.admit_owner_with_storage(owner,s),
            None=>self.fabric.scoped_pointers.admit_owner(owner,service.owner_limit),
        }
    }

    pub(in crate::anka64::os) fn handle_realloc(&mut self, idx: usize, words: [u64;16],
        kinds: [Option<ScopedPointer>;6]) {
        let old=kinds[1];
        let valid_image=self.processes[idx].core.protected_syscall_image()==Some((words,kinds))
            && matches!(words[0],SYS_REALLOC | SYS_ALLOC_LAYOUT)
            && kinds[0].is_none() && kinds[2].is_none()
            && old.map(|p|p.words()).unwrap_or([0,0])==[words[2],words[3]];
        let Some((owner,event))=self.process_heap_owner(idx).ok().and_then(|owner| {
            self.processes[idx].core.prepare_replacement_event(owner).ok().map(|e|(owner,e))
        }).filter(|_| valid_image) else {
            self.finish_process(idx,ProcessResult::ProtectionFault);
            return;
        };
        let (n,size,align)=(words[1],words[4],words[5]);
        let c=words[0]==SYS_REALLOC && size==0 && align==0;
        let result=(|| -> Result<(),HeapError> {
            if c && old.is_none() && n==0 {
                self.processes[idx].core.commit_replacement_event(event,None,0);
                return Ok(());
            }
            let service=self.heap_service_ready()?;
            let a=if words[0]==SYS_ALLOC_LAYOUT {
                if old.is_some() || size!=0 || !layout_fits(n,align) {return Err(HeapError::Size);}
                align
            } else if let Some(p)=old {
                let (object,original,actual)=self.fabric.replacement_source(
                    owner,self.processes[idx].core.agent,p)?;
                if c {
                    if n==0 || actual<16 {return Err(HeapError::Size);}
                } else if original!=size || actual!=align || !layout_fits(size,align) || !layout_fits(n,align) {
                    return Err(HeapError::Size);
                }
                CurrentHeapRetirement::from_processes(&self.processes,service.worker,object)?;
                actual
            } else if c {16} else {return Err(HeapError::Size);};
            if a>service.alignment_limit || !layout_fits(n,a) {
                // A representable C request can still exceed the transport
                // or configured alignment profile. No reservation was made.
                return Err(HeapError::Configuration);
            }
            let object=self.fabric.replacement_object()?;
            CurrentHeapRetirement::from_processes(&self.processes,service.worker,object)?;
            let account=self.application_heap_account(owner)?;
            let registry=&mut self.fabric.scoped_pointers;
            let reservation=registry.reserve_heap(account,n,registry.revision())?;
            let commit=self.fabric.publish_replacement(&mut self.processes[idx].core,owner,
                event,reservation,object,a,old);
            if commit.is_err() {
                // No row has been attached or written on any refusal.
                self.fabric.scoped_pointers.abort_heap(reservation)
                    .expect("exclusive TC162 rollback retains both placement claims");
            }
            commit
        })();
        if let Err(e)=result {
            if !self.processes[idx].core.valid_replacement_event(event,owner) {
                self.finish_process(idx,ProcessResult::ProtectionFault);
                return;
            }
            let status=match e {
                HeapError::Size | HeapError::InvalidFree | HeapError::Owner |
                HeapError::Pointer(_) | HeapError::StaleReservation => 2,
                _=>1,
            };
            self.processes[idx].core.commit_replacement_event(event,None,status);
        }
        self.resume_from_trap(idx);
    }
}
