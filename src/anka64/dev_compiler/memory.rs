//! Host compiler-machine geometry, checked before Fabric or guest allocation.
//! These limits do not change guest request, manifest or instruction formats.
use super::{DevelopmentCompileError, CHILD_TRAP_SIZE, LAYOUT_OUT};
use crate::anka64::placement::{page_ceil, PLACEMENT_PAGE_SIZE};
use std::io::Read;

const DEFAULT_POLICY: &str = include_str!("../../../config/compiler-memory.conf");
const FIELDS: [&str; 5] = ["ram_bytes", "virtual_bytes", "placement_base",
    "placement_bytes", "supervisor_stack_bytes"];

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub(crate) struct CompilerMemory {
    pub(super) ram_bytes: u64,
    pub(crate) virtual_bytes: u64,
    pub(crate) placement_base: u64,
    pub(super) placement_bytes: u64,
    pub(super) supervisor_stack_bytes: u64,
}

#[derive(Debug, PartialEq, Eq)]
pub(super) struct MemoryRequirements {
    pub placed_bytes: u64,
    pub kernel_physical_end: u64,
}

impl CompilerMemory {
    pub(crate) fn selected(producer: bool) -> Result<Self, DevelopmentCompileError> {
        let text = match std::env::var_os("ANKA_COMPILER_MEMORY_CONFIG") {
            None => DEFAULT_POLICY.to_owned(),
            Some(path) => {
                let mut text = String::new();
                std::fs::File::open(&path).and_then(|file| file.take(8193).read_to_string(&mut text))
                    .map_err(|e| DevelopmentCompileError::InvalidRunConfig(
                        format!("ANKA_COMPILER_MEMORY_CONFIG {path:?}: {e}")))?;
                text
            }
        };
        Ok(Self::parse(&text).map_err(DevelopmentCompileError::InvalidRunConfig)?[usize::from(producer)])
    }

    pub(crate) fn parse(text: &str) -> Result<[Self; 2], String> {
        if text.len() > 8192 { return Err("compiler memory config exceeds 8192 bytes".into()); }
        let mut values = [None; 11];
        for line in text.lines() {
            if line.is_empty() || line.starts_with('#') { continue; }
            let (key, value) = line.split_once('=').ok_or("compiler memory config: expected key=unsigned_decimal")?;
            let index = if key == "version" { 0 } else {
                let (prefix, field) = key.split_once('_').ok_or_else(|| format!("compiler memory config: unknown key {key}"))?;
                let group = match prefix { "application" => 0, "producer" => 1,
                    _ => return Err(format!("compiler memory config: unknown key {key}")) };
                1 + group * 5 + FIELDS.iter().position(|name| *name == field)
                    .ok_or_else(|| format!("compiler memory config: unknown key {key}"))?
            };
            if values[index].is_some() { return Err(format!("compiler memory config: duplicate {key}")); }
            if value.is_empty() || !value.bytes().all(|b| b.is_ascii_digit()) {
                return Err(format!("compiler memory config: {key} must be unsigned decimal without whitespace"));
            }
            values[index] = Some(value.parse::<u64>().map_err(|_| format!("compiler memory config: {key} overflows u64"))?);
        }
        if values.iter().any(Option::is_none) { return Err("compiler memory config: all eleven keys are required".into()); }
        let values = values.map(Option::unwrap);
        if values[0] != 1 { return Err("compiler memory config: expected version=1".into()); }
        let profiles: [Self; 2] = std::array::from_fn(|i| {
            let at = 1 + i * 5;
            Self { ram_bytes: values[at], virtual_bytes: values[at+1], placement_base: values[at+2],
                placement_bytes: values[at+3], supervisor_stack_bytes: values[at+4] }
        });
        for (name, p) in ["application", "producer"].iter().zip(profiles.iter()) {
            p.validate().map_err(|e| format!("compiler memory config: {name}: {e}"))?;
        }
        Ok(profiles)
    }

    fn validate(self) -> Result<(), String> {
        for (key, n) in FIELDS.iter().zip([self.ram_bytes, self.virtual_bytes, self.placement_base,
            self.placement_bytes, self.supervisor_stack_bytes]) {
            if n == 0 || n % PLACEMENT_PAGE_SIZE != 0 || n > isize::MAX as u64 {
                return Err(format!("{key} must be positive page-aligned representable bytes"));
            }
        }
        if self.virtual_bytes <= LAYOUT_OUT as u64 { return Err("virtual_bytes must extend beyond the compiler ABI prefix".into()); }
        let end = self.placement_base.checked_add(self.placement_bytes)
            .and_then(|n| n.checked_add(self.supervisor_stack_bytes))
            .and_then(|n| n.checked_add(CHILD_TRAP_SIZE)).ok_or("placement/stack/trap end overflows")?;
        if end > self.ram_bytes { return Err(format!("ram_bytes={} cannot contain placement pool, supervisor and trap ending at {end}", self.ram_bytes)); }
        Ok(())
    }

    pub(super) fn check_physical(self, label: &str, objects: &[u64], child_stack: u64,
        linked: bool) -> Result<MemoryRequirements, DevelopmentCompileError> {
        self.validate().map_err(DevelopmentCompileError::InvalidRunConfig)?;
        let overflow = || DevelopmentCompileError::MemoryBudgetExceeded("compiler geometry overflows representable bytes".into());
        if child_stack == 0 || child_stack % PLACEMENT_PAGE_SIZE != 0 { return Err(overflow()); }
        let mut placed = 0u64;
        for &n in objects {
            placed = placed.checked_add(page_ceil(n).map_err(|_| overflow())?).ok_or_else(overflow)?;
        }
        if placed > self.placement_bytes {
            return Err(DevelopmentCompileError::MemoryBudgetExceeded(format!(
                "ANKA_COMPILER_MEMORY_CONFIG {label}_placement_bytes: required={placed} available={}", self.placement_bytes)));
        }
        // A linked compiler runs directly under its launcher. The supervised
        // bootstrap keeps both parent and child stacks/traps live concurrently.
        let kernel_bytes = child_stack.checked_add(CHILD_TRAP_SIZE)
            .and_then(|n| if linked { Some(n) } else {
                n.checked_add(self.supervisor_stack_bytes)?.checked_add(CHILD_TRAP_SIZE)
            }).ok_or_else(overflow)?;
        let end = self.placement_base.checked_add(self.placement_bytes)
            .and_then(|n| n.checked_add(kernel_bytes)).ok_or_else(overflow)?;
        if end > self.ram_bytes {
            return Err(DevelopmentCompileError::MemoryBudgetExceeded(format!(
                "ANKA_COMPILER_MEMORY_CONFIG {label}_ram_bytes: required_end={end} available={} kernel_bytes={kernel_bytes}", self.ram_bytes)));
        }
        Ok(MemoryRequirements { placed_bytes: placed, kernel_physical_end: end })
    }

    pub(super) fn check_virtual(self, label: &str, end: u64) -> Result<(), DevelopmentCompileError> {
        if end > self.virtual_bytes {
            return Err(DevelopmentCompileError::MemoryBudgetExceeded(format!(
                "ANKA_COMPILER_MEMORY_CONFIG {label}_virtual_bytes: required_end={end} available={}", self.virtual_bytes)));
        }
        Ok(())
    }
}

#[cfg(test)]
mod tests;
