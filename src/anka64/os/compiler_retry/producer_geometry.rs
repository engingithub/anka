//! Test-fixture placement derived from the selected realm and complete image.
#[derive(Debug, PartialEq, Eq)]
pub(super) struct Layout {
    pub code_bytes: u64,
    pub code_physical: u64,
    pub stack_bytes: u64,
    pub stack_physical: u64,
    pub stack_virtual: u64,
    pub stack_top: u64,
}

pub(super) fn layout(image_bytes: u64, stack_bytes: u64, code_physical: u64,
    virtual_limit: u64, ram_bytes: u64, heap_base: u64) -> Result<Layout, String> {
    if image_bytes == 0 || stack_bytes == 0 || stack_bytes % 4096 != 0 || code_physical % 4096 != 0 {
        return Err("producer fixture requires nonempty image and page-aligned stack/placement".into());
    }
    let overflow = || "producer fixture geometry overflow".to_owned();
    let code_bytes = image_bytes.checked_add(16 + 4095).ok_or_else(overflow)? & !4095;
    let stack_physical = code_physical.checked_add(code_bytes).ok_or_else(overflow)?;
    let physical_end = stack_physical.checked_add(stack_bytes).ok_or_else(overflow)?;
    let stack_top = code_bytes.checked_add(stack_bytes).ok_or_else(overflow)?;
    if physical_end > heap_base || physical_end > ram_bytes {
        return Err(format!("producer fixture image+trap+stack ends at {physical_end}; heap starts at {heap_base}, RAM={ram_bytes}; select adequate ANKA_COMPILER_SERVICE_MEMORY_CONFIG provenance/RAM and ANKA_STRUCTURES_CONFIG stack"));
    }
    if stack_top > virtual_limit {
        return Err(format!("producer fixture virtual end={stack_top}; ANKA_COMPILER_MEMORY_CONFIG producer_virtual_bytes={virtual_limit}"));
    }
    Ok(Layout { code_bytes, code_physical, stack_bytes, stack_physical,
        stack_virtual: code_bytes, stack_top })
}

#[test]
fn tc144_producer_fixture_geometry_checks_current_image_stack_and_selected_bounds() {
    // Measured TC144 image; its metadata alone crossed the former fixed stack.
    let image = 3_325_432;
    let g = layout(image, 1 << 20, 65536, 64 << 20, 64 << 20, 16 << 20).unwrap();
    assert!(g.stack_physical > 0x200000);
    assert!(g.code_bytes >= image + 16);
    assert_eq!(g.stack_virtual, g.code_bytes);
    let end = g.stack_physical + g.stack_bytes;
    assert!(layout(image, 1 << 20, 65536, g.stack_top, end, end).is_ok());
    assert!(layout(image, 1 << 20, 65536, g.stack_top - 1, end, end).is_err());
    assert!(layout(image, 1 << 20, 65536, g.stack_top, end - 1, end).is_err());
    assert!(layout(image, 1 << 20, 65536, g.stack_top, end, end - 1).is_err());
    assert!(layout(image, 2 << 20, 65536, g.stack_top, 64 << 20, 16 << 20).is_err());
    let larger = layout(image, 2 << 20, 65536, 128 << 20, 128 << 20, 32 << 20).unwrap();
    assert_eq!(larger.stack_bytes, 2 << 20);
    assert!(layout(u64::MAX, 4096, 65536, u64::MAX, u64::MAX, u64::MAX).is_err());
}
