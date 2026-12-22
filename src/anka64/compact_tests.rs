//! TC143 checks that need no compiler bootstrap. Real guest production is p106/p107.
use super::aom::AomModule;
use super::ankald::{AnkaldLinkedImage, ApplicationLinkProfile, validate_application_link_result};
use super::ankald_tests::protected_test_aom;
use super::isa::{Asm64, R0};
use super::pointer_frames::{ValidatedPointerModule, ValidatedPointerProgram};

fn metadata(code: u64, ranges: &[(u64,u64)]) -> Vec<u8> {
    let mut words=vec![1345400887,7,code,ranges.len() as u64];
    for &(start,end) in ranges { words.extend([start,end,16,0]); }
    words.extend([0,0,0]);
    words.into_iter().flat_map(u64::to_le_bytes).collect()
}
fn modules() -> Vec<ValidatedPointerModule> {
    let mut a=Asm64::new();
    a.pframe(0);a.call(0);a.movi(R0,42);a.punframe();a.ret();
    let mut b=Asm64::new();b.pframe(0);b.movi(R0,7);b.punframe();b.ret();
    let a=protected_test_aom(&a.to_bytes(),&metadata(20,&[(0,20)]),
        &[("main",1,0,&[]),("helper",2,0,&[])],&[(4,1)]);
    let b=protected_test_aom(&b.to_bytes(),&metadata(16,&[(0,16)]),
        &[("helper",1,0,&[])],&[]);
    vec![ValidatedPointerModule::from_aom(&a).unwrap(),ValidatedPointerModule::from_aom(&b).unwrap()]
}
fn linked(reverse: bool) -> (Vec<ValidatedPointerModule>,AnkaldLinkedImage) {
    let mut inputs=modules();if reverse {inputs.reverse();}
    let split=inputs[0].module().code.len();
    let (entry,target,site)=if reverse {(16u64,0u64,20usize)} else {(0,20,4)};
    let mut bytes=inputs.iter().flat_map(|m|m.module().code.iter().copied()).collect::<Vec<_>>();
    // Expected guest result: only the relocated CALL and rebased PFRAME change.
    let call=(50u32<<26)|((((target as i64-site as i64)/4) as u32)&0x3f_ffff);
    bytes[site..site+4].copy_from_slice(&call.to_le_bytes());
    bytes[split..split+4].copy_from_slice(&((44u32<<26)|1).to_le_bytes());
    bytes.resize(40,0);
    bytes.extend(metadata(36,&[(0,split as u64),(split as u64,36)]));
    // The guest linker emits one current call-table header even with no records.
    bytes.extend([144u64,1,32,0].into_iter().flat_map(u64::to_le_bytes));
    (inputs,AnkaldLinkedImage{bytes,code_size:36,lit_start:40,entry,process_slots_observed:1})
}
fn put64(bytes: &mut [u8],at:usize,value:u64) {bytes[at..at+8].copy_from_slice(&value.to_le_bytes());}

#[test]
fn tc143_four_byte_modules_and_rebased_metadata_validate_in_both_orders() {
    for reverse in [false,true] {
        let (inputs,image)=linked(reverse);
        validate_application_link_result(&inputs,&image,ApplicationLinkProfile::Standard).unwrap();
        let program=ValidatedPointerProgram::from_image(&image.bytes[..36],&image.bytes[40..]).unwrap().unwrap();
        assert_eq!(program.frames.len(),2);
        assert_eq!(image.bytes[36..40],[0;4]);
        assert_eq!(inputs[usize::from(reverse)].module().header.rodata_offset,136);
    }
}

#[test]
fn tc143_wire_version_width_and_alignment_are_not_backward_compatible() {
    let inputs=modules();let original=inputs[0].bytes();let module=inputs[0].module();
    for (at,value) in [(8,1),(8,2),(8,3),(48,8),(module.header.relocation_offset as usize+16,8),
        (module.header.rodata_offset as usize+8,5)] {
        let mut bytes=original.to_vec();put64(&mut bytes,at,value);
        assert!(ValidatedPointerModule::from_aom(&bytes).is_err(),"at={at} value={value}");
    }
    let mut bytes=original.to_vec();bytes[132]=1; // Code ends at 132; metadata begins at 136.
    assert!(AomModule::parse(&bytes).is_err());
}

#[test]
fn tc143_linked_call_neighbor_gap_and_frame_corruption_are_refused() {
    let (inputs,image)=linked(false);
    for at in [4,8,20,36,40+32+32] {
        let mut changed=image.clone();changed.bytes[at]^=1;
        assert!(validate_application_link_result(&inputs,&changed,ApplicationLinkProfile::Standard).is_err(),"byte={at}");
    }
    for (code,lit,entry) in [(40,40,0),(36,36,0),(36,40,2),(36,40,4)] {
        let mut changed=image.clone();changed.code_size=code;changed.lit_start=lit;changed.entry=entry;
        assert!(validate_application_link_result(&inputs,&changed,ApplicationLinkProfile::Standard).is_err());
    }
}

#[test]
fn tc143_compact_format_and_large_budget_are_bound_to_producer_identity() {
    use super::compiler_run_config::CompilerRunConfig;
    let run=CompilerRunConfig::default();
    let profile=|r:CompilerRunConfig|super::compiler_adapter::profile_bytes_for_policy(
        super::structures::StructureLimits::default(),r.source_policy(),r,
        super::os::locales::LocaleLimits::parse(include_str!("../../config/locale.conf")).unwrap(),super::os::stdio::StdioLimits::parse(include_str!("../../config/stdio.conf")).unwrap());
    let original=profile(run);
    let suffix:Vec<u8>=[144u64,super::aom::AOM_VERSION,7,run.large_application_output_bytes as u64]
        .into_iter().flat_map(u64::to_le_bytes).collect();
    assert!(original.ends_with(&suffix));
    let changed=CompilerRunConfig{large_application_output_bytes:run.large_application_output_bytes+4096,..run};
    assert_ne!(original,profile(changed));
}
