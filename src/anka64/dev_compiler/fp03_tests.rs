//! Run the protected Stage-3 compiler and execute an actual nested wide call.
use super::*;

#[test]
fn fp03_register_boundary() {
    use crate::anka64::aom::soft_float_registers as layout;
    assert_eq!(layout(19, &[17, 19, 1007, 16]).unwrap(), [0, 1, 4, 6]);
    assert_eq!(layout(19, &[19, 19, 19, 19]).unwrap(), [0, 2, 4, 6]);
    assert!(layout(19, &[19, 19, 19, 17, 19]).is_none());
    assert!(layout(19, &[19, 19, 19, 17, 1007]).is_none());
    assert!(layout(19, &[1, 1]).is_none());
    assert!(layout(1, &[19]).is_none());
}

#[test]
fn fp03_stage3() {
    use crate::anka64::{
        core::{Anka64Core, StepResult},
        fabric::Fabric,
        isa::SP,
        pointer_frames::{ValidatedPointerModule, ValidatedPointerProgram},
        state::*,
    };
    let cc = bootstrap_extended_ccb().unwrap();
    let stage = compile_c_with_extended_ccb(
        &cc,
        include_bytes!("../../../userspace/system/compiler/ankacc2_stage3.c"),
    )
    .unwrap();
    // Exercise the high half even when the register pair starts at R1.
    let source=b"_Float128 relay(_Float128 a){return a;} _Float128 pick(float a, _Float128 b, unsigned long c, _Float128 d){ return relay(b); }";
    let bytes = compile_c_with_geometry(
        &stage.bytes,
        false,
        source,
        development_compiler_output_size(),
        None,
        2,
    )
    .unwrap()
    .bytes;
    let admitted = ValidatedPointerModule::from_aom(&bytes).unwrap();
    let m = admitted.module();
    let pick = m.symbol("pick").unwrap();
    assert_eq!(pick.return_type, 19);
    assert_eq!(pick.parameter_types, [17, 19, 12, 19]);
    assert_eq!(
        crate::anka64::aom::soft_float_registers(pick.return_type, &pick.parameter_types).unwrap(),
        [0, 1, 3, 4]
    );
    let program = ValidatedPointerProgram::from_image(&m.code, &m.rodata)
        .unwrap()
        .unwrap();
    let mut nested = false;
    let mut f = Fabric::new(65536);
    let domain = f.create_domain();
    let agent = AgentId(1);
    f.register_agent(agent, AgentKind::Cpu(CoreId(1)), domain);
    let mut c = Anka64Core::new(agent, domain);
    let mut image = m.code.clone();
    image.resize(image.len().next_multiple_of(8), 0);
    image.extend_from_slice(&m.rodata);
    for (base, pa, data, rx) in [
        (0, 0x1000, image.as_slice(), true),
        (0x8000, 0x9000, &[0u8; 4096][..], false),
    ] {
        let size = data.len() as u64;
        let obj = f.alloc_object("fp03", size, ObjectKind::Memory);
        assert!(f.place_object(obj, pa) && f.initialize_object(obj, 0, data));
        if rx {
            assert!(f.seal_object(obj));
        }
        f.grant(
            domain,
            obj,
            0,
            size,
            if rx { Permissions::RX } else { Permissions::RW },
        )
        .unwrap();
        c.address_map.add(base, size, obj);
    }
    c.r[SP as usize] = 0x9000;
    c.r[..6].copy_from_slice(&[
        0x80000000,
        0xabcde12345678901,
        0xffff800000000001,
        77,
        33,
        55,
    ]);
    c.admit_pointer_program(&mut f, program, 0, 0x8000, 0x9000)
        .unwrap();
    c.select_pointer_process_entry(&f, pick.value).unwrap();
    for _ in 0..256 {
        nested |= !c.return_stack.is_empty();
        let pc = c.pc;
        if c.return_stack.is_empty()
            && pc > pick.value
            && crate::anka64::isa::decode(u32::from_le_bytes(
                m.code[pc as usize..pc as usize + 4].try_into().unwrap(),
            ))
            .desc
            .name
                == "ret"
        {
            assert!(nested);
            assert_eq!(&c.r[..2], &[0xabcde12345678901, 0xffff800000000001]);
            return;
        }
        let step = c.step(&mut f);
        assert!(matches!(step, StepResult::Continue), "at {pc} {step:?}");
    }
    panic!("nested C call did not return");
}

#[test]
#[ignore = "bootstraps Stage-3 and compiles the full protected ABI-2 producer"]
fn fp03_producer_build() {
    let cc = bootstrap_extended_ccb().unwrap();
    let stage = compile_c_with_extended_ccb(
        &cc,
        include_bytes!("../../../userspace/system/compiler/ankacc2_stage3.c"),
    )
    .unwrap();
    let src = include_bytes!("../../../userspace/system/compiler/ankacc2_abi2.c");
    let limit = CompilerRunConfig::from_environment()
        .unwrap()
        .producer_output_bytes as u64;
    let bytes = compile_c_with_geometry(&stage.bytes, false, src, limit, None, 3)
        .unwrap()
        .bytes;
    crate::anka64::pointer_frames::ValidatedPointerModule::from_compiler_producer_aom(&bytes)
        .unwrap();
}
