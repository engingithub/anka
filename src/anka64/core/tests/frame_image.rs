//! Exercise the optional VM admission entry in the ordinary regression suite.
use super::*;
use crate::anka64::pointer_frames::{FrameError, ValidatedPointerProgram};

fn words(values: &[u64]) -> Vec<u8> {
    values.iter().flat_map(|value| value.to_le_bytes()).collect()
}

fn image(call_table: bool) -> (Vec<u8>, Vec<u8>) {
    let mut asm = Asm64::new();
    asm.pframe(0);
    asm.plocal(R4, 0);
    asm.movi(R12, 42);
    asm.pwrite(R12, R4, 8);
    asm.pread(R0, R4, 8);
    asm.punframe();
    asm.ret();
    let code = asm.to_bytes();
    let mut metadata = words(&[1345400887, 7, code.len() as u64, 1,
        0, code.len() as u64, 16, 1, 0, 8, 8, 1, 0, 0, 0]);
    if call_table { metadata.extend(words(&[144, 1, 32, 0])); }
    (code, metadata)
}

fn realm(code: &[u8], metadata: &[u8], sealed: bool) -> (Fabric, Anka64Core) {
    let (mut fabric, text, _, domain, core) = setup();
    fabric.register_agent(core.agent, AgentKind::Cpu(CoreId(0)), domain);
    fabric.write_physical(0, code);
    fabric.write_physical((code.len() as u64 + 7) & !7, metadata);
    if sealed { seal_text(&mut fabric, text, domain); }
    (fabric, core)
}

#[test]
fn tc144_frame_image_accepts_current_metadata_and_retires_locals() {
    for call_table in [false, true] {
        let (code, metadata) = image(call_table);
        let (mut fabric, mut core) = realm(&code, &metadata, true);
        core.admit_frame_image(&mut fabric, &code, &metadata, 0x8000, 0x9000).unwrap();
        for _ in 0..5 { assert!(matches!(core.step(&mut fabric), StepResult::Continue)); }
        assert_eq!(core.r[R0 as usize], 42);
        let pointer = core.authenticated_pointer(&fabric, R4).unwrap().unwrap();
        assert_eq!(core.pointer_frames.as_ref().unwrap().active.len(), 1);
        assert!(matches!(core.step(&mut fabric), StepResult::Continue));
        assert!(core.pointer_frames.as_ref().unwrap().active.is_empty());
        assert!(fabric.scoped_pointers.read_span(pointer, core.domain.0, core.context_id, 8).is_err());
    }
}

#[test]
fn tc144_frame_image_rejects_old_malformed_and_trailing_metadata() {
    let (code, metadata) = image(false);
    let (mut fabric, mut core) = realm(&code, &metadata, true);
    let mut bad = Vec::new();
    for version in [0u64, 1, 6, 8, u64::MAX] {
        let mut changed = metadata.clone();
        changed[8..16].copy_from_slice(&version.to_le_bytes());
        bad.push(changed);
    }
    for length in 0..metadata.len() { bad.push(metadata[..length].to_vec()); }
    let mut trailing = metadata.clone(); trailing.push(0); bad.push(trailing);
    let mut magic = metadata.clone(); magic[0] ^= 1; bad.push(magic);
    let before = core.r;
    for candidate in bad {
        assert!(core.admit_frame_image(&mut fabric, &code, &candidate, 0x8000, 0x9000).is_err());
        assert!(core.pointer_frames.is_none());
        assert_eq!(core.r, before);
        assert_eq!(core.pc, 0);
    }
    // Failed admission must not claim the stack or poison a later valid load.
    core.admit_frame_image(&mut fabric, &code, &metadata, 0x8000, 0x9000).unwrap();
}

#[test]
fn tc144_frame_image_preserves_context_and_sealed_image_binding() {
    let (code, metadata) = image(true);
    for case in 0..7 {
        let (mut fabric, mut core) = realm(&code, &metadata, case != 2);
        let mut supplied_code = code.clone();
        let mut low = 0x8000;
        match case {
            0 => core.pc = 4,
            1 => core.halted = true,
            2 => {}, // Unsealed code cannot authorize execution.
            3 => {
                let mut replacement = Asm64::new(); replacement.movi(R12, 43);
                supplied_code[8..12].copy_from_slice(&replacement.to_bytes());
            },
            4 => low += 1,
            5 => fabric.domains.get_mut(&core.domain).unwrap().capabilities.clear(),
            6 => {
                // Change sealed call-table backing, while the supplied metadata stays valid.
                let offset = ((code.len() as u64 + 7) & !7) + metadata.len() as u64 - 32;
                fabric.write_physical(offset, &[0]);
            },
            _ => unreachable!(),
        }
        assert!(core.admit_frame_image(&mut fabric, &supplied_code, &metadata, low, 0x9000).is_err(), "case={case}");
        assert!(core.pointer_frames.is_none(), "case={case}");
    }
    let (mut fabric, mut core) = realm(&code, &metadata, true);
    core.admit_frame_image(&mut fabric, &code, &metadata, 0x8000, 0x9000).unwrap();
    let before = core.r;
    assert!(core.admit_frame_image(&mut fabric, &code, &metadata, 0x8000, 0x9000).is_err());
    assert_eq!(core.r, before);
    assert!(matches!(core.step(&mut fabric), StepResult::Continue));
}

#[test]
fn tc144_frame_image_keeps_literal_and_static_restrictions() {
    let mut asm = Asm64::new();
    asm.pframe(0); asm.movi(R0, 29); asm.trap(0); asm.punframe(); asm.ret();
    let literal_code = asm.to_bytes();
    let mut literal_metadata = words(&[1345400887, 7, 20, 1, 0, 20, 16, 0, 1, 8, 4]);
    literal_metadata.extend_from_slice(b"abc\0\0\0\0\0");
    literal_metadata.extend(words(&[0, 0]));
    let (static_code, mut static_metadata) = image(false);
    static_metadata.truncate(static_metadata.len() - 16);
    static_metadata.extend(words(&[1, 0, 0, 8, 8, 1, 0, 0, 0, 42]));
    for (code, metadata) in [(literal_code, literal_metadata), (static_code, static_metadata)] {
        // Both are valid full-program manifests; this entry deliberately admits less.
        assert!(ValidatedPointerProgram::from_image(&code, &metadata).unwrap().is_some());
        let (mut fabric, mut core) = realm(&code, &metadata, true);
        assert_eq!(core.admit_frame_image(&mut fabric, &code, &metadata, 0x8000, 0x9000), Err(FrameError::Manifest));
        assert!(core.pointer_frames.is_none());
        assert!(core.literal_pointers.is_empty());
        assert!(core.static_pointers.is_empty());
    }
}
