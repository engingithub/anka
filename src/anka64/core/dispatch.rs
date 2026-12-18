//! Optional developer execution boundary. No guest or hosted-boot entry point.
use super::*;
use crate::anka64::dev_shell::ArtifactKey;

/// A snapshot after the kernel's pre-fetch checks and the sole Fabric fetch.
/// The caller never receives mutable access to the machine.
#[derive(Debug, Clone, Copy)]
pub struct Instruction {
    pub process: ProcessKey,
    pub pc: u64,
    pub code_size: u64,
    pub word: u32,
    pub object: ObjectId,
    pub generation: Generation,
    pub offset: u64,
    pub trap_vector: u64,
    pub supervisor: bool,
}

#[derive(Debug, Clone, Copy)]
pub enum Completion {
    Rust,
    Movi { rd: u8, value: u64 },
    Cancel,
}

pub(crate) struct Driver {
    artifact: ArtifactKey,
    code_size: u64,
    callable: Option<u64>,
    target: Option<ProcessKey>,
    resume: Box<dyn FnMut(Instruction) -> Completion + Send>,
}

impl std::fmt::Debug for Driver {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        f.debug_struct("Driver")
            .field("target", &self.target)
            .finish_non_exhaustive()
    }
}

impl Driver {
    pub(crate) fn new(
        artifact: ArtifactKey,
        code_size: u64,
        resume: impl FnMut(Instruction) -> Completion + Send + 'static,
    ) -> Self {
        Self {
            artifact,
            code_size,
            callable: None,
            target: None,
            resume: Box::new(resume),
        }
    }

    pub(crate) fn callable(mut self, entry: u64) -> Self {
        self.callable = Some(entry);
        self
    }

    // Only the original init child can yield. The scheduler and Fabric are
    // exclusively borrowed across resume, so the mapping cannot be replaced.
    pub(crate) fn step(
        &mut self,
        key: ProcessKey,
        core: &mut Anka64Core,
        fabric: &mut Fabric,
    ) -> Option<StepResult> {
        if *self.target.get_or_insert(key) != key || core.halted {
            return None;
        }
        let pc = core.pc;
        let word = match core.fetch_word(fabric) {
            Ok(w) => w,
            Err(r) => return Some(r),
        };
        let (object, offset) = core.address_map.resolve_range_single_entry(pc, 4)?;
        let obj = fabric.objects.get(&object)?;
        if obj.state != ObjectState::Sealed {
            return None;
        }
        let supervisor = core.privilege == Privilege::Supervisor;
        if supervisor {
            if pc != core.trap_vector || decode(word).desc.semantics != Sem::Halt {
                return None;
            }
        } else if object != self.artifact.object && self.callable.is_some() {
            // Only the kernel-generated CALL and return-to-exit stub may
            // execute outside this exact application's code object.
            let start = core.trap_vector.checked_add(16)?;
            let index = usize::try_from(pc.checked_sub(start)?).ok()?;
            let stub = crate::anka64::os::launcher(start, self.callable?).ok()?;
            if index > 12
                || index % 4 != 0
                || stub[index..index + 4] != word.to_le_bytes()
                || offset != pc.checked_sub(core.trap_vector)?
                || core
                    .address_map
                    .resolve_range_single_entry(core.trap_vector, 32)?
                    != (object, 0)
            {
                return None;
            }
        } else if object != self.artifact.object
            || obj.generation != self.artifact.generation
            || offset != pc
            || pc >= self.code_size
        {
            return None;
        }
        let instruction = Instruction {
            code_size: self.code_size,
            process: key,
            pc,
            word,
            object,
            generation: obj.generation,
            offset,
            trap_vector: core.trap_vector,
            supervisor,
        };
        let action =
            std::panic::catch_unwind(std::panic::AssertUnwindSafe(|| (self.resume)(instruction)))
                .ok()?;
        match action {
            Completion::Rust => Some(core.execute_fetched(fabric, word)),
            Completion::Movi { rd, value } => {
                let d = decode(word);
                if supervisor
                    || d.is_illegal()
                    || d.desc.semantics != Sem::Movi
                    || rd != d.rd
                    || value != d.imm as u64
                {
                    return None;
                }
                core.write_register(rd as usize, value);
                core.pc = pc + 4;
                Some(StepResult::Continue)
            }
            Completion::Cancel => None,
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::anka64::isa::Asm64;

    #[test]
    fn single_fetch_for_native_and_rust_and_no_dispatch_of_stale_identity() {
        let mut fabric = Fabric::new(4096);
        let mut asm = Asm64::new();
        asm.movi(1, -3);
        asm.addi(1, 1, 5);
        let object = fabric.alloc_object("instruction", 8, ObjectKind::Memory);
        assert!(fabric.place_object(object, 0));
        assert!(fabric.initialize_object(object, 0, &asm.to_bytes()));
        assert!(fabric.seal_object(object));
        let domain = fabric.create_domain();
        fabric.grant(domain, object, 0, 8, Permissions::RX).unwrap();
        let mut c = Anka64Core::new(AgentId(1), domain);
        fabric.register_agent(c.agent, AgentKind::Cpu(CoreId(1)), domain);
        c.address_map.add(0, 8, object);
        let artifact = ArtifactKey {
            object,
            generation: fabric.objects[&object].generation,
        };
        let process = ProcessKey {
            slot: 1,
            generation: 1,
        };
        let mut driver = Driver::new(artifact, 8, |i| {
            if i.pc == 0 {
                Completion::Movi {
                    rd: 1,
                    value: (-3i64) as u64,
                }
            } else {
                Completion::Rust
            }
        });
        let tx = fabric.diagnostic_transaction_counts().1;
        assert!(matches!(
            driver.step(process, &mut c, &mut fabric),
            Some(StepResult::Continue)
        ));
        assert_eq!(fabric.diagnostic_transaction_counts().1, tx + 1);
        assert!(
            driver
                .step(
                    ProcessKey {
                        slot: 1,
                        generation: 2
                    },
                    &mut c,
                    &mut fabric
                )
                .is_none()
        );
        assert_eq!(fabric.diagnostic_transaction_counts().1, tx + 1);
        assert!(matches!(
            driver.step(process, &mut c, &mut fabric),
            Some(StepResult::Continue)
        ));
        assert_eq!(fabric.diagnostic_transaction_counts().1, tx + 2);
        assert_eq!((c.pc, c.r[1]), (8, 2));
        c.pc = 0;
        let stale = ArtifactKey {
            object,
            generation: artifact.generation.next(),
        };
        let mut bad = Driver::new(stale, 8, |_| Completion::Rust);
        assert!(bad.step(process, &mut c, &mut fabric).is_none());
        assert_eq!((c.pc, c.r[1]), (0, 2));
    }
}
