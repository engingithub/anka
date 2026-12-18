use super::*;
use crate::anka64::isa::{Asm64, Cond, R0, R1, R2};

#[test]
fn tc143_linker_profile_uses_the_passed_selection() {
    let config=CompilerRunConfig{application_output_bytes:4096,producer_output_bytes:8192,
        large_application_output_bytes:12288,..CompilerRunConfig::default()};
    assert_eq!(LinkProfile::Application.limit_for(config),4096);
    assert_eq!(LinkProfile::CompilerAbi2.limit_for(config),8192);
    assert_eq!(LinkProfile::LargeApplication.limit_for(config),12288);
}

#[test]
fn tc140_linker_memory_large_transport_reaches_guest_in_both_modes() {
    // Real placement/boot/guest execution, without rebuilding the C compiler.
    let mut asm = Asm64::new();
    asm.movi(R2, (ANKALD_CONTROL_VADDR / 2) as i32); asm.add(R2, R2, R2);
    asm.movi(R1, 17); asm.st(R1, R2, CTRL_STATUS as i32);
    asm.movi(R0, super::super::os::SYS_EXIT as i32); asm.trap(0);
    let mut image=asm.to_bytes(); image.resize(157480, 0);
    let input=vec![0; 1922536];
    let config=CompilerRunConfig { quantum: 7, link_dispatches: 256, ..CompilerRunConfig::default() };
    for bounded in [false, true] {
        let run=|memory| run_ankald_process_with_memory(&image,&[&input],"main",false,
            LinkProfile::CompilerAbi2,bounded,config,memory);
        assert!(matches!(run(LinkerMemory::defaults(false)),
            Err(AnkaldError::MemoryBudgetExceeded(detail)) if detail.contains("required=7860224")));
        assert!(matches!(run(LinkerMemory::defaults(true)), Err(AnkaldError::LinkerRejected(17))));
        // A valid non-default larger selection must reach the same guest reply.
        let larger=LinkerMemory { ram_bytes:48*1024*1024, virtual_bytes:48*1024*1024,
            placement_bytes:32*1024*1024, stack_bytes:32768, ..LinkerMemory::defaults(true) };
        assert!(matches!(run(larger), Err(AnkaldError::LinkerRejected(17))));
    }
}

#[test]
fn tc140_linker_memory_refuses_private_heap_overlap() {
    let mut asm=Asm64::new(); asm.nop();
    let memory=LinkerMemory { placement_base:0x800000, placement_bytes:0x100000,
        ..LinkerMemory::defaults(false) };
    let error=run_ankald_process_with_memory(&asm.to_bytes(),&[&[0;8]],"main",true,
        LinkProfile::Application,false,CompilerRunConfig::default(),memory);
    assert!(matches!(error, Err(AnkaldError::InvalidRunConfig(detail)) if detail.contains("private heap")));
}

#[test]
fn tc135_linker_selected_work_is_spent_once_in_both_transports() {
    let mut asm = Asm64::new();
    asm.bcc(Cond::Al, 0);
    let image = asm.to_bytes();
    let config = CompilerRunConfig { quantum: 7, compile_dispatches: 1, link_dispatches: 11,
        ..CompilerRunConfig::default() };
    for bounded in [false, true] {
        let error = match run_ankald_process_with_config(&image, &[&[0; 8]], "main",
            false, LinkProfile::Application, bounded, config) {
            Ok(_) => panic!("nonterminating guest must not publish"),
            Err(e) => e,
        };
        match error {
            AnkaldError::ExecutionBudgetExhausted(detail) => {
                assert!(detail.contains("link_dispatches=11/11"), "{detail}");
                assert!(detail.contains("scheduler_rounds=2"), "{detail}");
                assert!(detail.contains("last_pc=0x21000"), "{detail}");
            }
            e => panic!("expected precise work exhaustion: {e:?}"),
        }
    }
}

#[test]
fn tc135_linker_larger_selected_allowance_reaches_guest_reply() {
    let mut asm = Asm64::new();
    for _ in 0..64 { asm.nop(); }
    asm.movi(R2, (ANKALD_CONTROL_VADDR / 2) as i32); asm.add(R2, R2, R2);
    asm.movi(R1, 17); asm.st(R1, R2, CTRL_STATUS as i32);
    asm.movi(R0, super::super::os::SYS_EXIT as i32); asm.trap(0);
    let image = asm.to_bytes();
    for bounded in [false, true] {
        for limit in [11, 256] {
            let config = CompilerRunConfig { quantum: 7, compile_dispatches: 1, link_dispatches: limit,
                ..CompilerRunConfig::default() };
            let result = run_ankald_process_with_config(&image, &[&[0; 8]], "main",
                false, LinkProfile::Application, bounded, config);
            if limit == 11 {
                assert!(matches!(result, Err(AnkaldError::ExecutionBudgetExhausted(_))));
            } else {
                // This stub deliberately rejects. Reaching its terminal reply
                // proves the selected allowance reaches the actual run loop.
                assert!(matches!(result, Err(AnkaldError::LinkerRejected(17))));
            }
        }
    }
}

#[test]
fn tc140_linker_control_rejects_every_changed_request_byte() {
    let mut expected = vec![0; CTRL_PREFIX_SIZE + MODULE_DESCRIPTOR_SIZE + 8];
    put_u64(&mut expected, CTRL_WORK_LIMIT, 37);
    put_u64(&mut expected, CTRL_DESCRIPTOR_VADDR, ANKALD_CONTROL_VADDR + CTRL_PREFIX_SIZE as u64);
    let mut reply = expected.clone();
    for offset in (CTRL_STATUS as usize..CTRL_LINK_PROFILE).step_by(8) {
        put_u64(&mut reply, offset, 17);
    }
    for remaining in [0, 1, 36, 37] {
        put_u64(&mut reply, CTRL_WORK_REMAINING, remaining);
        assert!(terminal_control_matches(&expected, &reply));
    }
    for remaining in [38, u64::MAX] {
        put_u64(&mut reply, CTRL_WORK_REMAINING, remaining);
        assert!(!terminal_control_matches(&expected, &reply));
    }
    put_u64(&mut reply, CTRL_WORK_REMAINING, 36);
    for offset in (0..CTRL_STATUS as usize)
        .chain(CTRL_LINK_PROFILE..CTRL_WORK_REMAINING)
        .chain(CTRL_WORK_REMAINING + 8..expected.len()) {
        let mut changed = reply.clone();
        changed[offset] ^= 1;
        assert!(!terminal_control_matches(&expected, &changed), "request byte {offset}");
    }
    assert!(!terminal_control_matches(&expected, &reply[..reply.len()-1]));
    reply.push(0);
    assert!(!terminal_control_matches(&expected, &reply));
    assert!(!terminal_control_matches(&[], &[]));
}

#[test]
fn tc140_linker_work_counter_reaches_terminal_reply_in_both_transports() {
    for bounded in [false, true] {
        for selected in [1, 37] {
            for remaining in [0, selected - 1, selected, selected + 1] {
                let mut asm = Asm64::new();
                asm.movi(R2, (ANKALD_CONTROL_VADDR / 2) as i32); asm.add(R2, R2, R2);
                asm.movi(R1, remaining); asm.st(R1, R2, CTRL_WORK_REMAINING as i32);
                asm.movi(R1, 17); asm.st(R1, R2, CTRL_STATUS as i32);
                asm.movi(R0, super::super::os::SYS_EXIT as i32); asm.trap(0);
                let config = CompilerRunConfig { control_work: selected as usize,
                    quantum: 7, link_dispatches: 256, ..CompilerRunConfig::default() };
                let result = run_ankald_process_with_config(&asm.to_bytes(), &[&[0; 8]], "main",
                    false, LinkProfile::Application, bounded, config);
                let error = match result { Ok(_) => panic!("stub must reject"), Err(e) => e };
                let expected = if remaining > selected { AnkaldError::LinkerStateChanged }
                    else { AnkaldError::LinkerRejected(17) };
                assert_eq!(error, expected, "bounded={bounded} selected={selected} remaining={remaining}");
            }
        }
    }
}

#[test]
fn tc140_linker_counter_does_not_hide_policy_or_descriptor_changes() {
    for bounded in [false, true] {
        for offset in [CTRL_MODULE_COUNT, CTRL_LINK_PROFILE, CTRL_WORK_LIMIT,
            CTRL_WORK_REMAINING + 8, CTRL_PREFIX_SIZE, CTRL_PREFIX_SIZE + MODULE_DESCRIPTOR_SIZE] {
            let mut asm = Asm64::new();
            asm.movi(R2, (ANKALD_CONTROL_VADDR / 2) as i32); asm.add(R2, R2, R2);
            asm.movi(R1, 36); asm.st(R1, R2, CTRL_WORK_REMAINING as i32);
            asm.movi(R1, 99); asm.st(R1, R2, offset as i32);
            asm.movi(R1, 17); asm.st(R1, R2, CTRL_STATUS as i32);
            asm.movi(R0, super::super::os::SYS_EXIT as i32); asm.trap(0);
            let config = CompilerRunConfig { control_work: 37, quantum: 7, link_dispatches: 256,
                ..CompilerRunConfig::default() };
            let result = run_ankald_process_with_config(&asm.to_bytes(), &[&[0; 8]], "main",
                false, LinkProfile::Application, bounded, config);
            assert!(matches!(result, Err(AnkaldError::LinkerStateChanged)), "bounded={bounded} offset={offset}");
        }
    }
}
