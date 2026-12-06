//! BT121: explicit bootstrap table geometry. No legacy/zero-descriptor mode.
//! This is transient compiler storage, not a new artifact or execution ABI.
use super::DevelopmentCompileError;

pub const TABLE_MAGIC: u64 = 0x31325442; // BT21, profile version below
pub const TABLE_VERSION: u64 = 1;
pub const TABLE_HEADER: u64 = 128;
pub const TABLE_LIMIT: u64 = 1024 * 1024;
pub const COUNT_LIMIT: u64 = 4096;
pub const DEFAULT_FUNCTIONS: u64 = 128;
pub const DEFAULT_FIXUPS: u64 = 1024;
pub const TABLE_CONTROL: u64 = 73216;
pub const VIRTUAL_LIMIT: u64 = 0x1000000;

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct BootstrapTables {
    functions: u64,
    fixups: u64,
    capacity: u64,
}
impl BootstrapTables {
    pub fn new(functions: u64, fixups: u64, byte_limit: u64)
        -> Result<Self, DevelopmentCompileError>
    {
        let error = || DevelopmentCompileError::InvalidBootstrapTables;
        if functions == 0 || functions > COUNT_LIMIT || fixups == 0
            || fixups > COUNT_LIMIT || byte_limit > TABLE_LIMIT { return Err(error()); }
        let used = functions.checked_mul(144)
            .and_then(|v| fixups.checked_mul(32).and_then(|r| v.checked_add(r)))
            .and_then(|v| v.checked_add(TABLE_HEADER)).ok_or_else(error)?;
        let capacity = used.checked_add(4095).ok_or_else(error)? & !4095;
        if capacity > byte_limit { return Err(error()); }
        Ok(Self { functions, fixups, capacity })
    }
    pub fn compiler() -> Self {
        Self::new(DEFAULT_FUNCTIONS, DEFAULT_FIXUPS, TABLE_LIMIT)
            .expect("BT121 compiler reservation is bounded")
    }
    pub fn functions(self) -> u64 { self.functions }
    pub fn fixups(self) -> u64 { self.fixups }
    pub fn capacity(self) -> u64 { self.capacity }
    pub fn header(self, base: u64) -> Result<[u8;128], DevelopmentCompileError> {
        if base == 0 || base % 4096 != 0 || base >= VIRTUAL_LIMIT
            || self.capacity > VIRTUAL_LIMIT - base {
            return Err(DevelopmentCompileError::InvalidBootstrapTables);
        }
        let functions = base + TABLE_HEADER;
        let fixups = functions + self.functions * 80;
        let frames = fixups + self.fixups * 32;
        let words = [TABLE_MAGIC, TABLE_VERSION, self.capacity, self.functions,
            self.fixups, functions, fixups, frames, 0,0,0,0,0,0,0,0];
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
        for base in [0,1,0x100001,VIRTUAL_LIMIT-4096,VIRTUAL_LIMIT,u64::MAX] {
            assert!(p.header(base).is_err());
        }
        assert_eq!(p.capacity(),53248);
    }
}
