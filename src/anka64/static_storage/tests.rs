use super::*;
use crate::anka64::pointer_frames::{ValidatedPointerModule,ValidatedPointerProgram};
#[path="fixtures.rs"]
mod fixtures;
fn put(b:&mut [u8],at:usize,n:u64){b[at..at+8].copy_from_slice(&n.to_le_bytes());}
#[test]
fn tc140_actual_emitter_shape_and_linked_plan_validate(){
    let m=ValidatedPointerModule::from_aom(fixtures::MODULE).unwrap();
    let p=ValidatedPointerProgram::from_image(&fixtures::IMAGE[..fixtures::CODE_SIZE],&fixtures::IMAGE[fixtures::LIT_START..]).unwrap().unwrap();
    assert_eq!(m.statics().objects.len(),5);assert_eq!(p.statics.objects.len(),5);
    assert_eq!(m.statics().objects[0].pointer_cells,vec![16]);
    assert!(!m.statics().objects[1].writable);
    assert!(m.statics().objects[2..4].iter().all(|o|!o.writable));
    assert_eq!(p.statics.objects[0].relocations[0].target,0);
    assert_eq!(p.statics.objects[4].pointer_cells,vec![0]);
    assert!(p.statics.objects[4].relocations.is_empty());
}
#[test]
fn tc140_type_graph_prevents_template_rights_and_pointer_cell_substitution(){
    let m=ValidatedPointerModule::from_aom(fixtures::MODULE).unwrap();
    let base=m.module().header.rodata_offset as usize;
    let trailer=base+m.statics().wire_offset;let first=trailer+16;
    // First object: 56-byte descriptor + 32-byte template + one cell + one relocation.
    let second=first+56+32+8+48;
    for (at,value) in [(first+16,8),(second+24,1),(first+56+32,0),(first+56+16,7)] {
        let mut b=fixtures::MODULE.to_vec();put(&mut b,at,value);
        assert!(ValidatedPointerModule::from_aom(&b).is_err(),"offset={at} value={value}");
    }
}
#[test]
fn tc140_link_result_rejects_changed_templates_and_wrong_target_choice(){
    use crate::anka64::ankald::{AnkaldLinkedImage,ApplicationLinkProfile,validate_application_link_result};
    let m=ValidatedPointerModule::from_aom(fixtures::MODULE).unwrap();
    let image=AnkaldLinkedImage{bytes:fixtures::IMAGE.to_vec(),code_size:fixtures::CODE_SIZE as u64,
        lit_start:fixtures::LIT_START as u64,entry:0,process_slots_observed:1};
    // The only function is main, emitted first and selected at code offset zero.
    validate_application_link_result(&[m.clone()],&image,ApplicationLinkProfile::Standard).unwrap();
    let p=ValidatedPointerProgram::from_image(&image.bytes[..fixtures::CODE_SIZE],&image.bytes[fixtures::LIT_START..]).unwrap().unwrap();
    let template=fixtures::LIT_START+p.statics.wire_offset+16+56;
    for at in [template,template+32+8+8] {
        let mut changed=image.clone();changed.bytes[at]^=1;
        assert!(validate_application_link_result(&[m.clone()],&changed,ApplicationLinkProfile::Standard).is_err());
    }
}
