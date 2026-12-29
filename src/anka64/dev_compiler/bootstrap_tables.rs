//! BT121: explicit bootstrap table geometry. No legacy/zero-descriptor mode.
//! This is transient compiler storage, not a new artifact or execution ABI.
use super::DevelopmentCompileError;

pub const TABLE_MAGIC: u64 = 0x31325442; // BT21, profile version below
pub const TABLE_VERSION: u64 = 1;
pub const TABLE_HEADER: u64 = 128;
pub const TABLE_LIMIT: u64 = 1024 * 1024;
pub const COUNT_LIMIT: u64 = 4096;
pub const DEFAULT_FIXUPS: u64 = 4096;
pub const TABLE_CONTROL: u64 = 73216;

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct BootstrapTables {
    functions: u64,
    fixups: u64,
    byte_limit: u64,
    capacity: u64,
    structures: Option<(crate::anka64::structures::StructureLimits,[u64;3])>,
}
impl BootstrapTables {
    pub fn new(functions: u64, fixups: u64, byte_limit: u64)
        -> Result<Self, DevelopmentCompileError>
    {
        let error = || DevelopmentCompileError::InvalidBootstrapTables;
        if functions == 0 || functions > COUNT_LIMIT || fixups == 0
            || fixups > COUNT_LIMIT || byte_limit > isize::MAX as u64 { return Err(error()); }
        let used = functions.checked_mul(144)
            .and_then(|v| fixups.checked_mul(32).and_then(|r| v.checked_add(r)))
            .and_then(|v| v.checked_add(TABLE_HEADER)).ok_or_else(error)?;
        let capacity = used.checked_add(4095).ok_or_else(error)? & !4095;
        if capacity > byte_limit { return Err(error()); }
        Ok(Self { functions, fixups, byte_limit, capacity, structures: None })
    }
    pub fn compiler() -> Self {
        let run = crate::anka64::compiler_run_config::CompilerRunConfig::from_environment().expect("compiler policy");
        Self::new(run.bootstrap_functions as u64, run.bootstrap_fixups as u64, run.bootstrap_table_bytes as u64)
            .and_then(|t|t.with_structures(crate::anka64::structures::StructureLimits::from_environment()
                .map_err(|_|DevelopmentCompileError::InvalidBootstrapTables)?, [run.bootstrap_aliases as u64,run.bootstrap_locals as u64,run.bootstrap_enums as u64]))
            .expect("invalid compiler structures/table policy")
    }
    /// Exact v2 reservation including aliases, locals and enum entries.
    /// Every count is bounded by COUNT_LIMIT before arithmetic.
    pub(crate) fn structured_capacity(self, counts: [u64; 3]) -> Result<u64, DevelopmentCompileError> {
        if counts.iter().any(|&n| n == 0 || n > COUNT_LIMIT) {
            return Err(DevelopmentCompileError::InvalidBootstrapTables);
        }
        let used = TABLE_HEADER + self.functions * 144 + self.fixups * 32
            + counts[0] * 48 + counts[1] * 40 + counts[2] * 40;
        let capacity = (used + 4095) & !4095;
        if capacity > self.byte_limit { return Err(DevelopmentCompileError::InvalidBootstrapTables); }
        Ok(capacity)
    }
    pub fn with_structures(mut self, policy:crate::anka64::structures::StructureLimits, counts:[u64;3])
        ->Result<Self,DevelopmentCompileError> {
        let capacity = self.structured_capacity(counts)?;
        self.capacity=capacity;self.structures=Some((policy,counts));Ok(self)
    }
    pub fn stack_bytes(self)->u64 { self.structures.map_or(0x4000,|s|s.0.compiler_stack_bytes as u64) }
    pub fn functions(self) -> u64 { self.functions }
    pub fn fixups(self) -> u64 { self.fixups }
    pub fn capacity(self) -> u64 { self.capacity }
    pub fn header(self, base: u64) -> Result<[u8;128], DevelopmentCompileError> {
        self.header_with_virtual_limit(base, super::memory::CompilerMemory::selected(false)?.virtual_bytes)
    }
    pub fn header_with_virtual_limit(self, base: u64, virtual_limit: u64)
        -> Result<[u8;128], DevelopmentCompileError> {
        if base == 0 || base % 4096 != 0 || virtual_limit > isize::MAX as u64
            || base >= virtual_limit || self.capacity > virtual_limit - base {
            return Err(DevelopmentCompileError::InvalidBootstrapTables);
        }
        let functions = base + TABLE_HEADER;
        let fixups = functions + self.functions * 80;
        let frames = fixups + self.fixups * 32;
        let mut words = [TABLE_MAGIC, TABLE_VERSION, self.capacity, self.functions,
            self.fixups, functions, fixups, frames, 0,0,0,0,0,0,0,0];
        if let Some((policy,counts))=self.structures {
            words[1]=2;words[8..13].copy_from_slice(&policy.compiler_words());words[13..16].copy_from_slice(&counts);
        }
        let mut bytes = [0;128];
        for (word, out) in words.into_iter().zip(bytes.chunks_exact_mut(8)) {
            out.copy_from_slice(&word.to_le_bytes());
        }
        Ok(bytes)
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn bt121_checked_geometry_and_matching_frame_count() {
        for functions in [1,63,64,65,127,128,129,4096] {
            let p = BootstrapTables::new(functions,1024,TABLE_LIMIT).unwrap();
            let h = p.header(0x100000).unwrap();
            let w: Vec<u64> = h.chunks_exact(8)
                .map(|b| u64::from_le_bytes(b.try_into().unwrap())).collect();
            assert_eq!(w[6],w[5]+80*functions);
            assert_eq!(w[7],w[6]+32*1024);
            assert!(w[7]+64*functions<=0x100000+p.capacity());
            assert_eq!(p.capacity()%4096,0);
            assert_eq!(&w[8..],&[0;8]);
        }
    }
    #[test]
    fn bt121_bad_counts_quota_overflow_and_addresses_are_rejected() {
        for bad in [0,4097,u64::MAX] {
            assert!(BootstrapTables::new(bad,128,TABLE_LIMIT).is_err());
            assert!(BootstrapTables::new(128,bad,TABLE_LIMIT).is_err());
        }
        assert!(BootstrapTables::new(128,1024,4096).is_err());
        assert!(BootstrapTables::new(128,1024,u64::MAX).is_err());
        let p=BootstrapTables::compiler();
        let limit=super::super::memory::CompilerMemory::selected(false).unwrap().virtual_bytes;
        for base in [0,1,0x100001,limit-4096,limit,u64::MAX] {
            assert!(p.header(base).is_err());
        }
        assert!(p.capacity()<=TABLE_LIMIT);
    }
    #[test]
    fn tc135_bootstrap_extension_preserves_the_callers_byte_budget() {
        let policy=crate::anka64::structures::StructureLimits::default();
        let small=BootstrapTables::new(1,1,4096).unwrap();
        assert!(small.with_structures(policy,[1,1,1]).is_ok());
        assert!(small.with_structures(policy,[128,1,1]).is_err());
        let exact=BootstrapTables::new(1,1,8192).unwrap()
            .with_structures(policy,[128,1,1]).unwrap();
        assert_eq!(exact.capacity(),8192);
        // A second extension must not reset the caller's selection either.
        assert!(exact.with_structures(policy,[256,1,1]).is_err());
        assert!(BootstrapTables::new(1,1,8191).unwrap()
            .with_structures(policy,[128,1,1]).is_err());
    }
}
