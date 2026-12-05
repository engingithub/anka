use super::*;
fn packet(sequence:u64)->Vec<u8> {
    let mut raw=b"SH113P1\0".to_vec();raw.extend([42;32]);
    for n in [sequence,1,0,12,1_000_000,11_000_000,2_000_000,100,99,104,1024,5,65536,1,1] {
        raw.extend(n.to_le_bytes());
    }
    for i in 0..15 {raw.extend([if i==9 {5} else {i as u8+1};32]);}
    assert_eq!(raw.len(),PACKET);raw
}
fn word(raw:&mut[u8],i:usize,n:u64){raw[40+i*8..48+i*8].copy_from_slice(&n.to_le_bytes());}
fn second()->Vec<u8>{let mut raw=packet(2);word(&mut raw,3,10);word(&mut raw,6,3_000_000);word(&mut raw,7,101);raw}
#[test]
fn su113_bridge_imports_original_full_scope_and_closes_without_approval() {
    let mut x=Exchange::new([42;32]).unwrap();let first=packet(1);
    assert_eq!(x.packet(&first).unwrap(),[ACK.as_slice(),first.as_slice(),11u64.to_le_bytes().as_slice()].concat());
    let o=x.owner.as_ref().unwrap();assert_eq!(o.view().work,11);
    assert_eq!(o.view().start,1_000_000);assert_eq!(o.view().deadline,11_000_000);
    assert_eq!(o.binding.owner,[13;32]);assert_eq!(o.binding.incarnation,[14;32]);
    assert_eq!(o.binding.query,[15;32]);assert_eq!(o.binding.session,[12;32]);
    assert!(o.binding.legacy_words().is_none());
    let next=second();let reply=x.packet(&next).unwrap();
    assert_eq!(&reply[..8],CLOSED);assert_eq!(&reply[8..8+PACKET],&next);
    assert_eq!(u64::from_le_bytes(reply[8+PACKET..].try_into().unwrap()),9);
    assert!(x.complete());assert_eq!(x.owner.as_ref().unwrap().view().phase,Phase::Closed);
}
#[test]
fn su113_bridge_every_truncation_tail_and_failure_are_terminal() {
    let raw=packet(1);
    for n in 0..raw.len() {
        let mut x=Exchange::new([42;32]).unwrap();assert!(x.packet(&raw[..n]).is_err());assert!(x.packet(&raw).is_err());
    }
    let mut tail=raw.clone();tail.push(0);assert!(Exchange::new([42;32]).unwrap().packet(&tail).is_err());
}
#[test]
fn su113_bridge_correlation_sequence_and_reserved_fields_deny() {
    for (index,value) in [(0,2),(1,2),(2,1),(3,0),(3,4097),(4,3_000_000),(5,2_000_000),
        (8,101),(9,100),(10,0),(10,65537),(11,6),(12,65537),(13,2),(14,2)] {
        let mut raw=packet(1);word(&mut raw,index,value);
        assert!(Exchange::new([42;32]).unwrap().packet(&raw).is_err(),"word {index}");
    }
    let mut raw=packet(1);raw[8]^=1;assert!(Exchange::new([42;32]).unwrap().packet(&raw).is_err());
    assert!(Exchange::new(ZERO).is_err());
}
#[test]
fn su113_bridge_every_digest_and_high_binding_byte_is_exact() {
    for i in 0..15 {
        let mut x=Exchange::new([42;32]).unwrap();x.packet(&packet(1)).unwrap();
        let mut raw=second();raw[160+i*32+31]^=1;
        assert!(x.packet(&raw).is_err(),"digest {i}");
        assert_eq!(x.owner.as_ref().unwrap().view().phase,Phase::Closed);
    }
}
#[test]
fn su113_bridge_refill_deadline_extension_and_clock_rollback_deny() {
    for (index,value) in [(3,12),(3,0),(4,0),(5,12_000_000),(5,3_000_000),(6,1_000_000),
        (7,99),(7,104),(8,98),(9,105),(9,101),(10,1023)] {
        let mut x=Exchange::new([42;32]).unwrap();x.packet(&packet(1)).unwrap();
        let mut raw=second();word(&mut raw,index,value);assert!(x.packet(&raw).is_err(),"word {index}");
        assert!(!x.complete());assert!(x.packet(&second()).is_err());
        assert_eq!(x.owner.as_ref().unwrap().view().phase,Phase::Closed);
    }
}
#[test]
fn su113_bridge_narrowed_lifetime_is_retained_without_refund() {
    let mut x=Exchange::new([42;32]).unwrap();x.packet(&packet(1)).unwrap();
    let mut raw=second();word(&mut raw,3,7);word(&mut raw,5,9_000_000);word(&mut raw,9,103);
    x.packet(&raw).unwrap();let v=x.owner.as_ref().unwrap().view();assert_eq!(v.work,6);assert_eq!(v.deadline,9_000_000);
}
#[test]
fn su113_bridge_replay_and_cancel_never_reopen_owner() {
    let mut x=Exchange::new([42;32]).unwrap();x.packet(&packet(1)).unwrap();x.fence();
    assert!(x.packet(&second()).is_err());assert_eq!(x.owner.as_ref().unwrap().view().phase,Phase::Closed);
    let mut x=Exchange::new([42;32]).unwrap();x.packet(&packet(1)).unwrap();x.packet(&second()).unwrap();
    let work=x.owner.as_ref().unwrap().view().work;assert!(x.packet(&packet(1)).is_err());
    assert_eq!(x.owner.as_ref().unwrap().view().work,work);
}
#[test]
fn su113_bridge_legacy_handle_conversion_is_checked_not_truncated() {
    let b=Binding {session:[1;32],owner:local_handle(1),incarnation:local_handle(2),query:local_handle(3),installation:[2;32],platform:1};
    assert_eq!(b.legacy_words(),Some([1,1,2,3]));
    let mut b=b;b.query[31]=1;assert_eq!(b.legacy_words(),None);
}

fn permitted(sequence:u64)->Vec<u8> {
    let mut raw=if sequence==1 {packet(1)} else {second()};
    raw.extend(b"SH114L1\0");raw.extend([2;32]);raw.extend([77;32]);
    for n in [90u64,104,if sequence==1 {100} else {101},0] {raw.extend(n.to_le_bytes());}
    assert_eq!(raw.len(),744);raw
}
#[test]
fn su114_permit_checked_but_missing_checkpoint_closes_without_staging() {
    let mut x=Exchange::new([42;32]).unwrap();x.packet(&permitted(1)).unwrap();
    let out=x.packet(&permitted(2)).unwrap();
    assert!(x.complete());assert!(x.permit_checked());
    assert_eq!(x.owner.as_ref().unwrap().view().phase,Phase::Closed);
    assert_eq!(u64::from_le_bytes(out[out.len()-8..].try_into().unwrap()),8);
}
#[test]
fn su114_permit_every_extension_truncation_tail_and_magic_deny() {
    let raw=permitted(1);
    for n in 641..744 {assert!(Exchange::new([42;32]).unwrap().packet(&raw[..n]).is_err());}
    let mut b=raw.clone();b.push(0);assert!(Exchange::new([42;32]).unwrap().packet(&b).is_err());
    let mut b=raw;b[640]^=1;assert!(Exchange::new([42;32]).unwrap().packet(&b).is_err());
}
#[test]
fn su114_permit_root_digest_time_and_version_rejected() {
    for (offset,value) in [(712,0u64),(712,101),(720,100),(720,4000),(728,99),(736,u64::MAX)] {
        let mut raw=permitted(1);raw[offset..offset+8].copy_from_slice(&value.to_le_bytes());
        assert!(Exchange::new([42;32]).unwrap().packet(&raw).is_err(),"field {offset}");
    }
    for offset in [648,680] {
        let mut raw=permitted(1);raw[offset..offset+32].fill(0);
        assert!(Exchange::new([42;32]).unwrap().packet(&raw).is_err());
    }
}
#[test]
fn su114_permit_scope_cannot_change_after_import() {
    for offset in [648,680,712,720,736] {
        let mut x=Exchange::new([42;32]).unwrap();x.packet(&permitted(1)).unwrap();
        let mut raw=permitted(2);raw[offset]^=1;
        assert!(x.packet(&raw).is_err());assert!(!x.permit_checked());
        assert_eq!(x.owner.as_ref().unwrap().view().phase,Phase::Closed);
    }
}
#[test]
fn su114_permit_cannot_appear_or_disappear_mid_exchange() {
    let mut x=Exchange::new([42;32]).unwrap();x.packet(&packet(1)).unwrap();
    assert!(x.packet(&permitted(2)).is_err());
    let mut x=Exchange::new([42;32]).unwrap();x.packet(&permitted(1)).unwrap();
    assert!(x.packet(&second()).is_err());assert!(!x.complete());
}
#[test]
fn su114_permit_expiry_cannot_be_extended_by_source() {
    let mut raw=permitted(1);word(&mut raw,9,105);
    assert!(Exchange::new([42;32]).unwrap().packet(&raw).is_err());
    let mut x=Exchange::new([42;32]).unwrap();x.packet(&permitted(1)).unwrap();
    let mut raw=permitted(2);word(&mut raw,7,104);raw[728..736].copy_from_slice(&104u64.to_le_bytes());
    assert!(x.packet(&raw).is_err());
}
#[test]
fn su114_permit_replay_cannot_regenerate_authority() {
    let mut x=Exchange::new([42;32]).unwrap();x.packet(&permitted(1)).unwrap();x.packet(&permitted(2)).unwrap();
    assert!(x.packet(&permitted(1)).is_err());assert!(!x.permit_checked());
    assert_eq!(x.owner.as_ref().unwrap().view().phase,Phase::Closed);
}

fn checkpointed(sequence:u64)->Vec<u8> {
    let mut raw=permitted(sequence);raw.extend(b"SH115K1\0");raw.extend([2;32]);raw.extend([4;32]);
    for n in [1u64,0,0,if sequence==1 {100} else {101},104] {raw.extend(n.to_le_bytes());}
    raw.extend([88;32]);assert_eq!(raw.len(),888);raw
}
#[test]
fn su115_checkpoint_checked_without_action_approval_still_closes() {
    let mut x=Exchange::new([42;32]).unwrap();x.packet(&checkpointed(1)).unwrap();
    let out=x.packet(&checkpointed(2)).unwrap();assert!(x.checkpoint_checked());assert!(x.permit_checked());
    assert_eq!(x.owner.as_ref().unwrap().view().phase,Phase::Closed);
    assert_eq!(u64::from_le_bytes(out[out.len()-8..].try_into().unwrap()),6);
}
#[test]
fn su115_checkpoint_every_extension_truncation_tail_and_magic_refuse() {
    let raw=checkpointed(1);
    for n in 745..888 {assert!(Exchange::new([42;32]).unwrap().packet(&raw[..n]).is_err());}
    let mut tail=raw.clone();tail.push(0);assert!(Exchange::new([42;32]).unwrap().packet(&tail).is_err());
    let mut bad=raw;bad[744]^=1;assert!(Exchange::new([42;32]).unwrap().packet(&bad).is_err());
}
#[test]
fn su115_checkpoint_root_provider_epoch_and_version_refuse() {
    for at in [752,784,816,824] {
        let mut raw=checkpointed(1);raw[at]^=1;
        assert!(Exchange::new([42;32]).unwrap().packet(&raw).is_err());
    }
}
#[test]
fn su115_checkpoint_observation_age_expiry_and_ceiling_refuse() {
    for (at,value) in [(840,0u64),(840,101),(840,98),(848,100),(848,106),(848,103)] {
        let mut raw=checkpointed(1);raw[at..at+8].copy_from_slice(&value.to_le_bytes());
        assert!(Exchange::new([42;32]).unwrap().packet(&raw).is_err(),"field {at} value {value}");
    }
}
#[test]
fn su115_checkpoint_scope_change_after_import_closes_owner() {
    for at in [752,784,816,824,832,848,856] {
        let mut x=Exchange::new([42;32]).unwrap();x.packet(&checkpointed(1)).unwrap();
        let mut raw=checkpointed(2);raw[at]^=1;assert!(x.packet(&raw).is_err());
        assert!(!x.checkpoint_checked());assert_eq!(x.owner.as_ref().unwrap().view().phase,Phase::Closed);
    }
}
#[test]
fn su115_checkpoint_presence_cannot_change_after_import() {
    let mut x=Exchange::new([42;32]).unwrap();x.packet(&permitted(1)).unwrap();assert!(x.packet(&checkpointed(2)).is_err());
    let mut x=Exchange::new([42;32]).unwrap();x.packet(&checkpointed(1)).unwrap();assert!(x.packet(&permitted(2)).is_err());
}
#[test]
fn su115_checkpoint_replay_and_budget_refill_refused() {
    let mut x=Exchange::new([42;32]).unwrap();x.packet(&checkpointed(1)).unwrap();
    let mut raw=checkpointed(2);word(&mut raw,3,12);assert!(x.packet(&raw).is_err());assert!(!x.checkpoint_checked());
    let mut x=Exchange::new([42;32]).unwrap();x.packet(&checkpointed(1)).unwrap();x.packet(&checkpointed(2)).unwrap();
    assert!(x.packet(&checkpointed(2)).is_err());assert!(!x.checkpoint_checked());
}

fn publication_packet(sequence:u64)->Vec<u8>{
    let mut raw=checkpointed(if sequence==1{1}else{2});word(&mut raw,0,sequence);
    if sequence>1{
        raw[840..848].copy_from_slice(&100u64.to_le_bytes()); // original checkpoint observation
        raw.extend(b"SH116A1\0");
        for n in [1u64,1,101,104,u64::from(sequence==3)]{raw.extend(n.to_le_bytes());}
    }
    if sequence==3{word(&mut raw,3,7);word(&mut raw,6,4_000_000);}
    raw
}
#[test]fn su116_live_publication_import_stage_commit_and_fence(){
 let mut x=Exchange::new([42;32]).unwrap();x.packet(&publication_packet(1)).unwrap();
 let r=x.packet(&publication_packet(2)).unwrap();assert_eq!(&r[..8],b"SH116S1\0");assert!(!x.complete());
 let r=x.packet(&publication_packet(3)).unwrap();assert_eq!(&r[..8],b"SH116C1\0");assert!(x.published());
 assert!(x.packet(&publication_packet(3)).is_err());assert!(!x.published());
}
#[test]fn su116_commit_cannot_appear_before_staging(){
 let mut x=Exchange::new([42;32]).unwrap();x.packet(&publication_packet(1)).unwrap();assert!(x.packet(&publication_packet(3)).is_err());
}
#[test]fn su116_every_action_truncation_and_tail_closes(){
 let raw=publication_packet(2);
 for n in 889..raw.len(){let mut x=Exchange::new([42;32]).unwrap();x.packet(&publication_packet(1)).unwrap();assert!(x.packet(&raw[..n]).is_err());assert!(!x.published());}
 let mut tail=raw;tail.push(0);let mut x=Exchange::new([42;32]).unwrap();x.packet(&publication_packet(1)).unwrap();assert!(x.packet(&tail).is_err());
}
#[test]fn su116_changed_action_generation_or_commit_binding_denied(){
 for at in [160usize,608,896,904,912,920,928]{let mut x=Exchange::new([42;32]).unwrap();x.packet(&publication_packet(1)).unwrap();x.packet(&publication_packet(2)).unwrap();let mut raw=publication_packet(3);raw[at]^=1;assert!(x.packet(&raw).is_err());assert!(!x.published());}
}
