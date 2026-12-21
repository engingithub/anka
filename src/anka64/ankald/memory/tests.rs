use super::*;

#[test]
fn tc140_linker_memory_config_is_complete_strict_and_representable() {
    assert!(LinkerMemory::parse(DEFAULT_POLICY).is_ok());
    for (key, value) in [
        ("version", Some("2")),
        ("producer_stack_bytes", Some("0")),
        ("producer_stack_bytes", Some("16385")),
        ("producer_stack_bytes", Some("-1")),
        ("producer_stack_bytes", Some("18446744073709551616")),
        ("producer_virtual_bytes", Some("131072")),
        ("producer_ram_bytes", Some("8388608")),
        ("producer_placement_base", Some("9223372036854771712")),
        ("producer_stack_bytes", None),
    ] {
        let prefix = format!("{key}=");
        assert_eq!(DEFAULT_POLICY.lines().filter(|line| line.starts_with(&prefix)).count(), 1);
        let changed = DEFAULT_POLICY.lines().filter_map(|line| if line.starts_with(&prefix) {
            value.map(|v| format!("{key}={v}"))
        } else { Some(line.to_owned()) }).collect::<Vec<_>>().join("\n");
        assert!(LinkerMemory::parse(&changed).is_err(), "{key}={value:?}");
    }
    for tail in ["version=1\n", "extra=1\n", "producer_stack_bytes= 16384\n"] {
        assert!(LinkerMemory::parse(&format!("{DEFAULT_POLICY}{tail}")).is_err());
    }
}

#[test]
fn tc140_linker_memory_exact_producer_peak_and_selected_boundaries() {
    let producer = LinkerMemory::defaults(true);
    let check = |memory: LinkerMemory, publication| memory.check_layout(
        "producer", 157480, 168, 3 * 1922536, [1922536].into_iter(), publication);
    let measured = check(producer, None).unwrap();
    assert_eq!(measured.placed_bytes, 7860224);
    assert_eq!(measured.virtual_end, 8011776);
    assert_eq!(measured.publication_bytes, 0);
    let old = LinkerMemory::defaults(false);
    assert!(matches!(check(old, None), Err(AnkaldError::MemoryBudgetExceeded(detail))
        if detail.contains("required=7860224 available=7340032")));
    assert!(check(LinkerMemory { placement_bytes: measured.placed_bytes, ..producer }, None).is_ok());
    assert!(check(LinkerMemory { placement_bytes: measured.placed_bytes - PLACEMENT_PAGE_SIZE, ..producer }, None).is_err());
    assert!(check(LinkerMemory { virtual_bytes: measured.virtual_end, ..producer }, None).is_ok());
    assert!(check(LinkerMemory { virtual_bytes: measured.virtual_end - PLACEMENT_PAGE_SIZE, ..producer }, None).is_err());
    assert_eq!(check(producer, Some(1048576)).unwrap().publication_bytes, 1048576 + 8192);
    let exact = LinkerMemory { placement_bytes: measured.placed_bytes, ..producer };
    assert!(check(exact, Some(1048576)).is_err(), "retained publication is additional live placement");
    assert!(producer.check_layout("producer", u64::MAX, 168, 32, [8].into_iter(), None).is_err());
}

#[test]
fn tc140_linker_memory_rounds_every_input_and_covers_selected_output_ceiling() {
    let p = LinkerMemory::defaults(true);
    let small = p.check_layout("producer", 8, 184, 24, [1, 7].into_iter(), None).unwrap();
    assert_eq!(small.placed_bytes, 5 * PLACEMENT_PAGE_SIZE);
    let run = CompilerRunConfig::default();
    let n = run.producer_output_bytes as u64;
    assert!(p.check_layout("producer", run.bootstrap_output_bytes as u64, 168, 3 * n, [n].into_iter(), None).is_ok());
}
