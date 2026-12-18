//! Exercise the admitted compiler dispatcher before constructing the real compiler.
//! These short machine probes do not claim C bootstrap or service acceptance.
use super::*;

fn local_image(body: impl FnOnce(&mut Asm64)) -> AnkaldLinkedImage {
    let mut a = Asm64::new();
    a.pframe(0);
    a.plocal(R8, 0);
    a.movi(R4, 41);
    a.pwrite(R4, R8, 8);
    body(&mut a);
    a.movi(R0, SYS_EXIT as i32);
    a.movi(R1, 0);
    a.trap(0);
    a.punframe();
    a.ret();
    let mut bytes = a.to_bytes();
    let size = bytes.len() as u64;
    let lit_start = (size + 7) & !7;
    bytes.resize(lit_start as usize, 0);
    // One eight-byte scalar local in a sixteen-byte frame.
    for word in [1345400887u64,6, size, 1, 0, size, 16, 1, 0, 8, 8, 1,0,0,0] {
        bytes.extend_from_slice(&word.to_le_bytes());
    }
    AnkaldLinkedImage { bytes, code_size: size, lit_start,
        entry: 0, process_slots_observed: 1 }
}

fn lifetime_call(a: &mut Asm64, mode: i32, local: i32, high: i32) -> u64 {
    a.movi(R0, SYS_AGGREGATE as i32);
    a.movi(R1, mode);
    a.movi(R2, local);
    a.movi(R3, high);
    a.trap(0);
    a.here() as u64 * 4
}

fn loaded(image: &AnkaldLinkedImage) -> (Kernel, ProcessKey) {
    let mut k = kernel(0x3000000);
    let authority = DeveloperExecutionAuthority::provision();
    k.configure_compiler_admission(image, 0x10000, 1, Some(&authority)).unwrap();
    let key = k.admit_compiler_process(Some(&authority)).unwrap();
    let budget = crate::anka64::os::compiler_retry::tests::budget(1, 4096);
    k.load_compiler_request(key, budget, &[32; 73]).unwrap();
    assert!(!k.run_process_with_exit_stop(key.slot, 4, true));
    assert_eq!(k.processes[key.slot].state, ProcessState::Running);
    (k, key)
}

#[test]
fn tc138_compiler_lifetime_dispatch_renews_retires_and_resumes_the_saved_frame() {
    let mut returns = Vec::new();
    let image = local_image(|a| {
        returns.push(lifetime_call(a, 4, 0, 0));
        a.plocal(R8, 0);
        a.movi(R4, 42);
        a.pwrite(R4, R8, 8);
        returns.push(lifetime_call(a, 5, 0, 0));
        returns.push(lifetime_call(a, 4, 0, 0));
        a.plocal(R8, 0);
        a.movi(R4, 42);
        a.pwrite(R4, R8, 8);
    });
    let (mut k, key) = loaded(&image);
    let domain = k.processes[key.slot].core.domain;
    let original = k.processes[key.slot].core.authenticated_pointer(&k.fabric, R8).unwrap().unwrap();
    let (object, offset) = k.fabric.scoped_pointer_backing(original, domain).unwrap();
    let physical = k.fabric.translate(object, offset).unwrap();
    assert_eq!(k.fabric.read_physical(physical, 8), &41u64.to_le_bytes());

    assert!(!k.run_process_with_exit_stop(key.slot, 256, true));
    assert_eq!(k.processes[key.slot].state, ProcessState::Running);
    assert_eq!(k.processes[key.slot].core.pc, returns[0]);
    assert_eq!(k.processes[key.slot].core.r[R0 as usize], 0);
    assert_eq!(k.fabric.read_physical(physical, 8), &[0; 8]);
    assert!(k.fabric.scoped_pointer_backing(original, domain).is_err());
    assert!(!k.run_process_with_exit_stop(key.slot, 1, true));
    let first = k.processes[key.slot].core.authenticated_pointer(&k.fabric, R8).unwrap().unwrap();
    assert_ne!(first, original);

    assert!(!k.run_process_with_exit_stop(key.slot, 256, true));
    assert_eq!(k.processes[key.slot].state, ProcessState::Running);
    assert_eq!(k.processes[key.slot].core.pc, returns[1]);
    assert!(k.fabric.scoped_pointer_backing(first, domain).is_err());
    assert!(!k.run_process_with_exit_stop(key.slot, 256, true));
    assert_eq!(k.processes[key.slot].state, ProcessState::Running);
    assert_eq!(k.processes[key.slot].core.pc, returns[2]);
    assert_eq!(k.fabric.read_physical(physical, 8), &[0; 8]);
    assert!(!k.run_process_with_exit_stop(key.slot, 1, true));
    let second = k.processes[key.slot].core.authenticated_pointer(&k.fabric, R8).unwrap().unwrap();
    assert_ne!(second, first);
    assert!(k.fabric.scoped_pointer_backing(first, domain).is_err());
    assert!(k.run_process_with_exit_stop(key.slot, 256, true));
    assert_eq!(k.fabric.read_physical(physical, 8), &42u64.to_le_bytes());
    let (words, _) = k.processes[key.slot].core.protected_syscall_image().unwrap();
    assert_eq!((words[0], words[1]), (SYS_EXIT, 0));
    k.finish_process(key.slot, ProcessResult::Exited(0));
}

#[test]
fn tc138_compiler_lifetime_dispatch_keeps_uninitialized_and_stale_reads_denied() {
    for stale in [false, true] {
        let image = local_image(|a| {
            lifetime_call(a, 4, 0, 0);
            // R8 retains the old identity unless PLOCAL obtains the new one.
            // Neither stale access nor a read of the fresh uninitialized local
            // may pass merely because the local's bytes were zeroed.
            if !stale { a.plocal(R8, 0); }
            a.pread(R4, R8, 8);
        });
        let (mut k, key) = loaded(&image);
        assert!(!k.run_process_with_exit_stop(key.slot, 256, true));
        assert_eq!(k.processes[key.slot].state, ProcessState::Running);
        assert!(!k.run_process_with_exit_stop(key.slot, 256, true));
        assert_eq!(k.processes[key.slot].result, Some(ProcessResult::ProtectionFault), "stale={stale}");
    }
}

#[test]
fn tc138_compiler_lifetime_dispatch_rejects_invalid_selectors_and_other_aggregate_modes() {
    for (mode, index, high, tagged) in [
        (4, 1, 0, false), (5, 1, 0, false), (4, 0, 1, false),
        (4, 0, 0, true), (5, 0, 0, true), (0, 0, 0, true),
    ] {
        let image = local_image(|a| {
            a.movi(R0, SYS_AGGREGATE as i32);
            a.movi(R1, mode);
            a.movi(R2, index);
            a.movi(R3, high);
            if tagged { a.plocal(R2, 0); }
            // For mode 0 this is a valid aggregate-registration request in an
            // application. Compiler admission must still exclude that mode.
            a.movi(R4, 8);
            a.trap(0);
        });
        let (mut k, key) = loaded(&image);
        assert!(!k.run_process_with_exit_stop(key.slot, 256, true));
        assert_eq!(k.processes[key.slot].result, Some(ProcessResult::ProtectionFault),
            "mode={mode} index={index} high={high} tagged={tagged}");
    }
}
