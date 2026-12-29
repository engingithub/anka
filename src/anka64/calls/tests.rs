use super::*;
use crate::anka64::pointer_frames::ValidatedPointerModule;
use crate::anka64::userspace_rebuild::calls_fixtures::CASES;

fn scalar()->TypeRef {let mut r=[0;REF_BYTES];r[..8].copy_from_slice(&1u64.to_le_bytes());r}
fn pointer()->TypeRef {let mut r=scalar();r[8..16].copy_from_slice(&1u64.to_le_bytes());r}

#[test]
fn tc144_layout_register_boundary_sticky_spill_and_selected_capacity(){
    let mut policy=CompilerRunConfig::default();
    let args=[scalar(),pointer(),scalar(),pointer(),scalar(),pointer(),scalar()];
    let layout=ArgumentLayout::new(&args,7,policy).unwrap();
    assert_eq!(layout.locations,vec![Location::Register(0),Location::Register(2),Location::Register(4),Location::Register(6),Location::Packet(0),Location::Packet(16),Location::Packet(32)]);
    assert_eq!(layout.packet_bytes,48);
    policy.call_packet_bytes=32;assert!(ArgumentLayout::new(&args,7,policy).is_err());
    policy.call_packet_bytes=48;assert!(ArgumentLayout::new(&args,7,policy).is_ok());
    policy.call_arguments=6;assert!(ArgumentLayout::new(&args,7,policy).is_err());
    policy.call_arguments=64;policy.call_packet_bytes=512;
    assert_eq!(ArgumentLayout::new(&vec![scalar();64],64,policy).unwrap().packet_bytes,448);
    assert_eq!(ArgumentLayout::new(&[scalar(),pointer()],1,policy).unwrap().locations,
        vec![Location::Register(0),Location::Packet(0)]);
}

#[test]
fn tc144_all_native_modules_pass_actual_rust_admission(){
    let mut failures=Vec::new();
    for case in CASES {for (i,b) in case.modules.iter().enumerate(){
        if let Err(error)=ValidatedPointerModule::from_aom(b){
            failures.push(format!("{} module {i}: {error:?}",case.name));
        }
    }}
    assert!(failures.is_empty(),"TC144 module admission failures: {failures:?}");
}

#[test]
fn tc144_call_contract_mutations_and_limits_fail_closed(){
    let b=CASES.iter().find(|c|c.name=="stage3/indirect_spill").unwrap().modules[0];
    let m=ValidatedPointerModule::from_aom(b).unwrap();
    let policy=CompilerRunConfig::default();let imports=std::collections::BTreeSet::new();
    let check=|c:&CallMetadata,p|c.validate(&m.module().code,m.frames(),p,&imports);
    assert!(check(m.calls(),policy).is_ok());
    let mut small=policy;small.call_arguments=8;assert!(check(m.calls(),small).is_err());
    small=policy;small.call_packet_bytes=1;assert!(check(m.calls(),small).is_err());
    small=policy;small.call_validation_steps=1;assert!(check(m.calls(),small).is_err());
    small=policy;small.call_signature_bytes=1;assert!(check(m.calls(),small).is_err());
    for mode in 0..5 {
        let mut bad=m.calls().clone();let module=&mut bad.modules[0];
        match mode {
            0=>module.entries[0].0+=4,
            1=>module.sites[0].pc+=2,
            2=>module.sites[0].arguments.pop().map(|_|()).unwrap(),
            3=>module.sites[0].packet_local=None,
            _=>module.types[8]^=1,
        }
        assert!(check(&bad,policy).is_err(),"mutation {mode}");
    }
    let mut truncated=m.calls().wire_bytes.clone();truncated.pop();let mut at=0;
    assert!(CallMetadata::parse(&truncated,&mut at).is_err());assert_eq!(at,0);
}

#[test]
fn tc144_cursor_lease_retirement_preserves_other_calls_and_revokes_aliases(){
    use crate::anka64::state::{ProcessKey,DomainId};
    let owner=AllocationOwner{process:ProcessKey{slot:1,generation:2},context:3,domain:DomainId(4)};
    let mut registry=super::super::scoped_pointers::ScopedPointers::new(8);
    let a=registry.issue_opaque(owner).unwrap();let b=registry.issue_opaque(owner).unwrap();
    let mut state=CallState::new(CompilerRunConfig::default());
    state.cursors=vec![Cursor{token:a,lease:1,index:1},Cursor{token:b,lease:2,index:1}];
    for lease in 1..=2 {state.invocations.push(Invocation{depth:lease as usize,lease,module:0,site:Some(0),fixed:1,variadic:true,values:Vec::new(),charge:8});}
    state.live_bytes=16+2*std::mem::size_of::<Cursor>();state.retire_depth(1,&mut registry,Some(owner));
    assert!(registry.opaque_owner(a).is_none());assert_eq!(registry.opaque_owner(b),Some(owner));
    assert_eq!(state.live_bytes,8+std::mem::size_of::<Cursor>());state.retire(&mut registry,Some(owner));
    assert!(registry.opaque_owner(b).is_none());assert_eq!(state.live_bytes,0);
}

#[test]
fn tc144_retained_call_budget_is_checked_without_mutation(){
    let mut state=CallState::new(CompilerRunConfig::default());
    state.live_bytes=31;
    assert!(state.can_retain(1,1,1,32));
    assert!(!state.can_retain(1,2,1,32));
    assert!(!state.can_retain(1,1,0,32));
    assert!(!state.can_retain(1,usize::MAX,1,usize::MAX));
    assert_eq!(state.live_bytes,31);assert!(state.invocations.is_empty());
}

#[test]
fn tc170_record_pair_layout_and_packet_budget() {
    let mut policy = CompilerRunConfig::default();
    let mut record = scalar();
    record[..8].copy_from_slice(&4u64.to_le_bytes());
    assert!(aggregate_argument(&record));
    assert!(!pointer_type(&record));
    let args = [scalar(), record, pointer(), scalar(), record, scalar()];
    policy.call_packet_bytes = 32;
    let layout = ArgumentLayout::new(&args, args.len(), policy).unwrap();
    assert_eq!(layout.locations, vec![Location::Register(0), Location::Register(2),
        Location::Register(4), Location::Register(6), Location::Packet(0), Location::Packet(16)]);
    assert_eq!(layout.packet_bytes, 32);
    policy.call_packet_bytes = 16;
    assert!(ArgumentLayout::new(&args, args.len(), policy).is_err());
    assert!(ArgumentLayout::new(&[scalar(), record], 1, policy).is_err());
    assert_eq!(ArgumentLayout::new(&[record; 4], 4, policy).unwrap().packet_bytes, 0);
}
