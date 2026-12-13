use super::*;
use crate::anka64::isa::{Asm64, Cond, R0, R1, R2};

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
                assert!(detail.contains("last_pc=0x0"), "{detail}");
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
