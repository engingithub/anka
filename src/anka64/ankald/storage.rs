//! Conservative retained-payload/capacity quota, not allocator RSS.
use super::*;
pub(crate) fn linker_storage_charge(tool:&[u8],modules:&[ValidatedPointerModule],
    profile:ApplicationLinkProfile,memory:LinkerMemory)->Result<u64,AnkaldError> {
    let total=modules.iter().try_fold(0u64,|n,m|
        n.checked_add(m.bytes().len() as u64).ok_or(AnkaldError::SizeOverflow))?;
    let charge=storage_charge(tool.len(),modules.len(),total,profile,memory)?;
    // The shared-service route uses entry "main" and retains no isolated Fabric.
    let control=(CTRL_PREFIX_SIZE as u64+modules.len() as u64*MODULE_DESCRIPTOR_SIZE as u64+4+7)&!7;
    memory.check_layout("application",tool.len() as u64,control,
        total.checked_mul(3).ok_or(AnkaldError::SizeOverflow)?,
        modules.iter().map(|m|m.bytes().len() as u64),None)?;
    Ok(charge)
}
fn storage_charge(tool:usize,modules:usize,total:u64,profile:ApplicationLinkProfile,memory:LinkerMemory)
    ->Result<u64,AnkaldError> {
    memory.validate().map_err(AnkaldError::InvalidRunConfig)?;
    if tool==0 || tool>CompilerRunConfig::from_environment().map_err(AnkaldError::InvalidRunConfig)?.bootstrap_output_bytes || modules==0 || modules>4096
        || total==0 || total>memory.placement_bytes {return Err(AnkaldError::InvalidProtectedLayout);}
    // RAM contains code, inputs, scratch, stack and trap. Fixed allowance covers
    // bounded scalar registry/CPU/trace state. Per-module allowance covers maps,
    // capabilities, placement and descriptors. Staging's separate 32*input
    // allowance covers simultaneous module and linked-program validation.
    // Two max images cover temporary byte captures; retained image is separate.
    let control=CTRL_PREFIX_SIZE as u64+modules as u64*MODULE_DESCRIPTOR_SIZE as u64+64;
    memory.ram_bytes.checked_add(4*1024*1024)
        .and_then(|n|n.checked_add((modules as u64+16)*65536))
        .and_then(|n|n.checked_add(2*control))
        .and_then(|n|n.checked_add(2*profile.internal().image_limit()))
        .ok_or(AnkaldError::SizeOverflow)
}
#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn c2_linker_storage_geometry_and_profile_are_checked_before_machine() {
        let s=ApplicationLinkProfile::Standard;
        let memory=LinkerMemory::defaults(false);
        for (tool,n,total) in [(0,1,1),(CompilerRunConfig::default().bootstrap_output_bytes+1,1,1),(1,0,1),(1,4097,1),(1,1,0),(1,1,0x700001)] {
            assert!(storage_charge(tool,n,total,s,memory).is_err());
        }
        let standard=storage_charge(131072,1,0x700000,s,memory).unwrap();
        let base=memory.ram_bytes+4*1024*1024+17*65536+2*(144+16+64);
        assert_eq!(standard,base+2*s.module_limit());
        let large=ApplicationLinkProfile::Large;
        assert_eq!(storage_charge(131072,1,0x700000,large,memory).unwrap(),base+2*large.module_limit());
        assert!(storage_charge(1,4096,0x700000,s,memory).unwrap()>standard);
    }

    #[test]
    fn tc140_linker_memory_storage_charge_tracks_selected_ram() {
        let memory=LinkerMemory::defaults(false);
        let larger=LinkerMemory { ram_bytes:memory.ram_bytes*2, ..memory };
        let s=ApplicationLinkProfile::Standard;
        assert_eq!(storage_charge(131072,1,1048576,s,larger).unwrap()
            -storage_charge(131072,1,1048576,s,memory).unwrap(), memory.ram_bytes);
    }
}
