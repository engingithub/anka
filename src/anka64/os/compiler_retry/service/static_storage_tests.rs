use super::*;
use crate::anka64::userspace_rebuild::static_storage_tests as statics;
fn module(s:&mut RebuildService,source:&[u8],exec:&DeveloperExecutionAuthority,auth:&RebuildPublicationAuthority)
    ->Result<u64,String>{
    let handle=s.submit(&statics::bundle(source),0x40000,s.kernel.fabric.compiler_run_config.compile_dispatches as u64,exec,auth)?;
    loop{if let Some(epoch)=s.poll(handle,exec,auth)?{return Ok(epoch);}}
}
#[test]
#[ignore="TC140 actual ABI-2 compilation, capture, publication and static execution"]
fn tc140_static_storage_real_service(){
    let exec=DeveloperExecutionAuthority::provision();let auth=RebuildPublicationAuthority::provision();
    let lineage=cc2_fixed_point::witness_cc2_fixed_point(Some(&exec),
        include_bytes!(concat!(env!("CARGO_MANIFEST_DIR"),"/userspace/system/compiler/ankacc2_stage3.c")),
        include_bytes!(concat!(env!("CARGO_MANIFEST_DIR"),"/userspace/system/compiler/ankapp.c")),
        include_bytes!(concat!(env!("CARGO_MANIFEST_DIR"),"/userspace/system/compiler/ankald.c"))).unwrap();
    for case in statics::cases::CASES {
        eprintln!("TC140 ABI-2: {}: compile/link/run",case.label);
        let mut s=RebuildService::new(&lineage,&exec).unwrap();let mut epochs=Vec::new();let mut rejected=false;
        for source in case.modules {
            let result=module(&mut s,source,&exec,&auth);
            if case.outcome==1 && result.is_err(){rejected=true;break;}
            epochs.push(result.unwrap_or_else(|e|panic!("{} compile: {e:?}",case.label)));
        }
        if case.outcome==1 {assert!(rejected);super::tests::finish_service_test_realm(s,case.label);continue;}
        let linked=s.link(&epochs,&exec,&auth);
        if case.outcome==2 {assert!(linked.is_err());super::tests::finish_service_test_realm(s,case.label);continue;}
        let linked=linked.unwrap_or_else(|e|panic!("{} link: {e:?}",case.label));
        let retained=s.kernel.fabric.scoped_pointers.total_reserved_bytes();
        for _ in 0..2 {
            assert_eq!(s.run(linked,&exec,|bytes|{assert!(bytes.is_empty());Ok(())}).unwrap(),ProcessResult::Exited(42),"{}",case.label);
            assert_eq!(s.kernel.fabric.scoped_pointers.total_reserved_bytes(),retained);
        }
        assert!(s.kernel.linked_compiler_receipt(linked).is_ok());
        super::tests::finish_service_test_realm(s,case.label);
    }
    for (label,source,want) in statics::ACCESS_CONTROLS.iter().map(|(label,source)|(*label,*source,ProcessResult::Exited(42)))
        .chain(statics::FAULT_CASES.iter().map(|(label,source)|(*label,*source,ProcessResult::ProtectionFault))) {
        eprintln!("TC140 ABI-2: {label}");let mut s=RebuildService::new(&lineage,&exec).unwrap();
        let epoch=module(&mut s,source,&exec,&auth).unwrap();let linked=s.link(&[epoch],&exec,&auth).unwrap();
        assert_eq!(s.run(linked,&exec,|_|Ok(())).unwrap(),want,"{label}");
        super::tests::finish_service_test_realm(s,label);
    }
}
