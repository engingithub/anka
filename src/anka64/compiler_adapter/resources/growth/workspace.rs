//! Workspace-directory schema for the current protected ABI-2 CC2 request.
//! The fixed 24-KiB prefix retains scalar/parser scratch. All seven name tables
//! and the companion function-frame table live in described, disjoint tails.
use super::*;
pub const WORKSPACE_SCHEMA_VERSION: u64 = 2;
pub const WORKSPACE_DIRECTORY_END: usize = 1024;
/// Request profile 4 binds structure, source and TC138 control policy.
/// This is wire-format geometry, not an adjustable allocation quota.
pub const COMPILER_REQUEST_PROFILE: u64 = 5;
pub const STRUCTURES_REQUEST_BYTES: usize = WORKSPACE_DIRECTORY_END + 192;
pub const WORKSPACE_PREFIX: u64 = 24576;
#[cfg(test)]
const TEST_WORKSPACE_LIMIT: u64 = 1024*1024;
#[cfg(test)]
const STRIDES: [u64;8] = [80,16,40,24,48,40,24,64];

#[derive(Clone,Copy,Debug,PartialEq,Eq)]
pub struct WorkspaceDirectory { words: [u64;32], capacity: u64 }
impl WorkspaceDirectory {
    /// Initial compiler workspace; callers may select explicit counts and retries
    /// carry their exact directory. This is geometry, not an alternate wire format.
    pub fn compiler() -> Self {
        let run=crate::anka64::compiler_run_config::CompilerRunConfig::from_environment().expect("compiler policy");
        Self::compiler_with_limit(run.workspace_bytes as u64).expect("valid initial compiler workspace")
    }
    pub(crate) fn compiler_with_limit(limit:u64)->Result<Self,GrowthError> {
        Self::new([128,256,64,64,32,128,128],limit)
    }
    pub fn new(counts: [u64;7],capacity_limit: u64) -> Result<Self,GrowthError> {
        if counts.iter().any(|&n| n==0 || n>4096) { return Err(GrowthError::Policy); }
        let plan=WorkspacePlan::with_prefix(counts,capacity_limit,WORKSPACE_PREFIX)?;
        let mut words=[0u64;32];
        for kind in KINDS {
            let i=kind.index();let span=plan.table(kind);
            words[4*i]=span.offset;words[4*i+1]=span.count;words[4*i+2]=span.stride;
        }
        let at=round(plan.used(),8)?;
        let used=add(at,counts[0].checked_mul(64).ok_or(GrowthError::Overflow)?)?;
        let capacity=round(used,PAGE)?;limit(capacity,capacity_limit)?;
        words[28]=at;words[29]=counts[0];words[30]=64;words[31]=capacity_limit;
        Ok(Self {words,capacity})
    }
    /// Geometric count growth preserves all other tables and recomputes the
    /// companion frame directory. Page capacity need not change for a count to grow.
    pub(crate) fn grow_table(self, table:usize, minimum:u64) -> Result<Self,GrowthError> {
        if table>=7 {return Err(GrowthError::Index);}
        let mut counts=std::array::from_fn(|i|self.words[4*i+1]);
        if minimum<=counts[table] || minimum>4096 {return Err(GrowthError::Capacity);}
        counts[table]=minimum.max((counts[table]*2).min(4096));
        Self::new(counts,self.words[31])
    }
    pub(crate) fn capacity_limit(self)->u64 {self.words[31]}
    pub fn capacity(self) -> u64 {self.capacity}
    pub fn words(self) -> [u64;32] {self.words}
    pub fn bytes(self) -> [u8;256] {
        let mut bytes=[0;256];
        for (w,b) in self.words.into_iter().zip(bytes.chunks_exact_mut(8)) {b.copy_from_slice(&w.to_le_bytes());}
        bytes
    }
    /// The complete directory is bound into the existing sealed plan, after
    /// the 22 base budget words. It is not inferred from output success.
    pub fn binding_words(self) -> [u64;35] {
        let mut words=[0;35];words[..3].copy_from_slice(&[0x57445331,WORKSPACE_SCHEMA_VERSION,self.capacity]);
        words[3..].copy_from_slice(&self.words);words
    }
    pub fn decode(bytes: &[u8],capacity: u64) -> Result<Self,GrowthError> {
        if bytes.len()!=256 {return Err(GrowthError::Geometry);}
        let mut words=[0u64;32];
        for (w,b) in words.iter_mut().zip(bytes.chunks_exact(8)) {*w=u64::from_le_bytes(b.try_into().unwrap());}
        let counts=std::array::from_fn(|i| words[4*i+1]);
        let canonical=Self::new(counts,words[31])?;
        if canonical.words!=words || canonical.capacity!=capacity {return Err(GrowthError::Geometry);}
        Ok(canonical)
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn c31_directory_grows_functions_and_frame_table_together() {
        let d=WorkspaceDirectory::new([128,256,64,64,16,128,128],TEST_WORKSPACE_LIMIT).unwrap();
        assert_eq!(WorkspaceDirectory::decode(&d.bytes(),d.capacity()),Ok(d));
        let mut stop=WORKSPACE_PREFIX;
        for i in 0..8 {
            assert_eq!(d.words[4*i],stop);assert_eq!(d.words[4*i+2],STRIDES[i]);
            stop+=d.words[4*i+1]*STRIDES[i];
        }
        assert_eq!(d.words[29],128);assert_eq!(d.capacity(),round(stop,PAGE).unwrap());
        assert!(d.capacity()>24576);assert_eq!(d.binding_words()[3..],d.words);
    }
    #[test]
    fn c31_directory_rejects_overlap_reserved_words_stride_and_frame_mismatch() {
        let d=WorkspaceDirectory::new([64,128,32,32,16,64,64],TEST_WORKSPACE_LIMIT).unwrap();
        for (i,value) in [(0,0),(4,d.words[0]),(2,16),(3,1),(29,63),(30,8),(31,1)] {
            let mut b=d.bytes();b[i*8..i*8+8].copy_from_slice(&(value as u64).to_le_bytes());
            assert!(WorkspaceDirectory::decode(&b,d.capacity()).is_err());
        }
        assert!(WorkspaceDirectory::decode(&d.bytes(),d.capacity()+4096).is_err());
    }
    #[test]
    fn c34_directory_bounds_all_counts_with_wide_struct_encoding() {
        for counts in [[64,128,32,32,4097,64,64],[0,128,32,32,16,64,64],
                       [64,4097,32,32,16,64,64],[u64::MAX,128,32,32,16,64,64]] {
            assert!(WorkspaceDirectory::new(counts,TEST_WORKSPACE_LIMIT).is_err());
        }
        assert!(WorkspaceDirectory::new([64,128,32,32,16,64,64],24576).is_err());
        for count in [17,901,4096] {
            let d=WorkspaceDirectory::new([64,128,32,32,count,64,64],TEST_WORKSPACE_LIMIT).unwrap();
            assert_eq!(WorkspaceDirectory::decode(&d.bytes(),d.capacity()),Ok(d));
        }
    }
}

#[cfg(test)]
mod tc138_tests {
    use super::*;
    #[test]
    fn tc138_workspace_above_one_mib_uses_and_preserves_selected_ceiling() {
        assert!(WorkspaceDirectory::new([4096;7],1<<20).is_err());
        let d=WorkspaceDirectory::new([4096;7],2<<20).unwrap();
        assert!(d.capacity()>1<<20);
        assert_eq!(WorkspaceDirectory::decode(&d.bytes(),d.capacity()),Ok(d));
        assert_eq!(d.capacity_limit(),2<<20);
        let small=WorkspaceDirectory::new([1;7],28672).unwrap();
        assert!(small.grow_table(0,128).is_err());
        let larger=WorkspaceDirectory::new([1;7],2<<20).unwrap();
        assert_eq!(larger.grow_table(0,128).unwrap().capacity_limit(),2<<20);
    }
}
