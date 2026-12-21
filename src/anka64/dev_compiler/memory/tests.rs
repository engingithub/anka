use super::*;
use super::super::{compiler_virtual_layout_with_memory, linked_compiler_launcher,
    ANKAD_OBJECT_SIZE, SOURCE_SIZE, WS_SIZE, bootstrap_tables::BootstrapTables};

fn replace(text: &str, key: &str, value: Option<&str>) -> String {
    let prefix = format!("{key}=");
    assert_eq!(text.lines().filter(|line| line.starts_with(&prefix)).count(), 1);
    text.lines().filter_map(|line| if line.starts_with(&prefix) {
        value.map(|v| format!("{key}={v}"))
    } else { Some(line.to_owned()) }).collect::<Vec<_>>().join("\n") + "\n"
}

#[test]
fn tc144_compiler_memory_policy_is_complete_strict_and_representable() {
    assert!(CompilerMemory::parse(DEFAULT_POLICY).is_ok());
    for (key, value) in [("version", Some("2")), ("producer_supervisor_stack_bytes", None),
        ("producer_supervisor_stack_bytes", Some("0")), ("producer_supervisor_stack_bytes", Some("4097")),
        ("producer_ram_bytes", Some("-1")), ("producer_ram_bytes", Some("18446744073709551616")),
        ("producer_placement_base", Some("9223372036854771712")),
        ("producer_virtual_bytes", Some("4096")), ("producer_ram_bytes", Some("8388608"))] {
        assert!(CompilerMemory::parse(&replace(DEFAULT_POLICY, key, value)).is_err(), "{key}={value:?}");
    }
    for tail in ["version=1\n", "extra=1\n", "producer_ram_bytes= 67108864\n"] {
        assert!(CompilerMemory::parse(&format!("{DEFAULT_POLICY}{tail}")).is_err());
    }
    assert!(CompilerMemory::parse(&"#".repeat(8193)).is_err());
}

#[test]
fn tc144_compiler_memory_accounts_every_object_and_both_process_stacks() {
    let p = CompilerMemory::parse(DEFAULT_POLICY).unwrap()[1];
    let objects = [ANKAD_OBJECT_SIZE, 470200, 184320, 8388608, WS_SIZE as u64, 307200, 1];
    let child = 1048576;
    let measured = p.check_physical("producer", &objects, child, true).unwrap();
    let expected: u64 = objects.iter().map(|&n| page_ceil(n).unwrap()).sum();
    assert_eq!(measured.placed_bytes, expected);
    let exact = CompilerMemory { placement_bytes: expected, ..p };
    assert!(exact.check_physical("producer", &objects, child, true).is_ok());
    let small = CompilerMemory { placement_bytes: expected - PLACEMENT_PAGE_SIZE, ..p };
    assert!(matches!(small.check_physical("producer", &objects, child, true),
        Err(DevelopmentCompileError::MemoryBudgetExceeded(s)) if s.contains("producer_placement_bytes")));
    let old = CompilerMemory::parse(DEFAULT_POLICY).unwrap()[0];
    assert!(old.check_physical("application", &objects, child, true).is_err());
    let supervised = p.check_physical("producer", &objects, child, false).unwrap();
    assert_eq!(supervised.kernel_physical_end - measured.kernel_physical_end,
        p.supervisor_stack_bytes + CHILD_TRAP_SIZE);
    let exact_ram = CompilerMemory { ram_bytes: measured.kernel_physical_end, ..p };
    assert!(exact_ram.check_physical("producer", &objects, child, true).is_ok());
    assert!(exact_ram.check_physical("producer", &objects, child, false).is_err());
    assert!(p.check_physical("producer", &[u64::MAX], child, true).is_err());
    assert!(p.check_physical("producer", &objects, u64::MAX - 4095, true).is_err());
}

#[test]
fn tc144_compiler_virtual_growth_reaches_tables_and_preserves_call_range() {
    let p = CompilerMemory::parse(DEFAULT_POLICY).unwrap()[1];
    let tables = BootstrapTables::new(256, 4096, 1048576).unwrap();
    for output in [8 << 20, 16 << 20, 24 << 20] {
        let layout = compiler_virtual_layout_with_memory(470200, false, output,
            184320, tables, p, "producer").unwrap();
        assert!(layout.child_code > output);
        assert!(layout.child_launcher >= layout.child_code + 470200);
        assert!(tables.header_with_virtual_limit(layout.tables_base, p.virtual_bytes).is_ok());
        let bytes = linked_compiler_launcher(layout.child_launcher, layout.child_code, 261232).unwrap();
        let call = crate::anka64::isa::decode(u32::from_le_bytes(bytes[..4].try_into().unwrap()));
        assert_eq!(i128::from(layout.child_launcher) + i128::from(call.imm) * 4,
            i128::from(layout.child_code + 261232));
        let end = (layout.child_trap + CHILD_TRAP_SIZE).max(layout.parent_trap + CHILD_TRAP_SIZE);
        let exact = CompilerMemory { virtual_bytes: end, ..p };
        assert!(compiler_virtual_layout_with_memory(470200, false, output, 184320, tables, exact, "producer").is_ok());
        let small = CompilerMemory { virtual_bytes: end - PLACEMENT_PAGE_SIZE, ..p };
        assert!(matches!(compiler_virtual_layout_with_memory(470200, false, output, 184320, tables, small, "producer"),
            Err(DevelopmentCompileError::MemoryBudgetExceeded(s)) if s.contains("producer_virtual_bytes")));
    }
    assert!(compiler_virtual_layout_with_memory(4, false, u64::MAX,
        SOURCE_SIZE as u64, tables, p, "producer").is_err());
}
