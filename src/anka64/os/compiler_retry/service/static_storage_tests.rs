use super::*;
use crate::anka64::userspace_rebuild::static_storage_tests as statics;
use crate::anka64::compiler_adapter::producer::PreparedProducer;
use std::time::Instant;

struct ReuseRun {
    started: Instant,
    realms: std::collections::BTreeSet<u64>,
    reserved: Option<u64>,
    completed: usize,
}
impl ReuseRun {
    fn service(&mut self,lineage:&cc2_fixed_point::Cc2FixedPointWitness,
        exec:&DeveloperExecutionAuthority,producer:&PreparedProducer<'_>)->RebuildService {
        let start=Instant::now();
        let mut s=RebuildService::new_with_prepared_producer(lineage,exec,producer).unwrap();
        assert!(self.realms.insert(s.identity),"a completed realm was reused");
        assert!(s.jobs.iter().all(Option::is_none));
        assert_eq!(s.next_serial,1);
        assert!(s.kernel.linked_compiler_receipt(1).is_err(),"publication leaked into fresh realm");
        s.kernel.check_compiler_admission().unwrap();
        let reserved=s.kernel.fabric.scoped_pointers.total_reserved_bytes();
        if let Some(before)=self.reserved { assert_eq!(reserved,before,"fresh admission charges changed"); }
        self.reserved=Some(reserved);
        eprintln!("[TC140 reuse] admission index={} seconds={:.6} reserved_bytes={reserved}",
            self.realms.len(),start.elapsed().as_secs_f64());
        s
    }
    fn finish(&mut self,s:RebuildService,label:&str,started:Instant) {
        super::tests::finish_service_test_realm(s,label);
        self.completed+=1;
        eprintln!("[TC140 reuse] case index={} seconds={:.6}",self.completed,started.elapsed().as_secs_f64());
    }
}

// Both realms admit through the ordinary checked/accounted constructor. Destroy
// one admission; the peer and retained immutable producer must remain valid.
fn check_reuse_isolation(lineage:&cc2_fixed_point::Cc2FixedPointWitness,
    exec:&DeveloperExecutionAuthority,producer:&PreparedProducer<'_>) {
    let mut a=RebuildService::new_with_prepared_producer(lineage,exec,producer).unwrap();
    let b=RebuildService::new_with_prepared_producer(lineage,exec,producer).unwrap();
    assert_ne!(a.identity,b.identity);
    assert_eq!(a.kernel.fabric.scoped_pointers.total_reserved_bytes(),
        b.kernel.fabric.scoped_pointers.total_reserved_bytes());
    let peer_reserved=b.kernel.fabric.scoped_pointers.total_reserved_bytes();
    a.kernel.check_compiler_admission().unwrap();
    b.kernel.check_compiler_admission().unwrap();
    a.kernel.fabric.destroy_object(a.compiler.object);
    assert!(a.kernel.check_compiler_admission().is_err());
    b.kernel.check_compiler_admission().unwrap();
    assert_eq!(b.kernel.fabric.scoped_pointers.total_reserved_bytes(),peer_reserved);
    producer.image_for(lineage).unwrap();
    let mut changed=b.kernel.fabric.compiler_run_config;
    changed.compile_dispatches+=1;
    assert!(producer.check_realm_policy(changed,b.kernel.fabric.structure_limits,b.kernel.fabric.stdio_limits).is_err());
    super::tests::finish_service_test_realm(a,"TC140 revoked admission");
    super::tests::finish_service_test_realm(b,"TC140 isolated peer");
    eprintln!("[TC140 reuse] isolation passed realms=2");
}
fn module(s:&mut RebuildService,source:&[u8],exec:&DeveloperExecutionAuthority,auth:&RebuildPublicationAuthority)
    ->Result<u64,String>{
    let handle=s.submit(&statics::bundle(source),0x40000,s.kernel.fabric.compiler_run_config.compile_dispatches as u64,exec,auth)?;
    let before=s.kernel.fabric.scoped_pointers.total_reserved_bytes();
    assert_eq!(s.poll(ServiceJobHandle{realm:0,..handle},exec,auth).unwrap_err(),"stale or foreign service job");
    assert_eq!(s.kernel.fabric.scoped_pointers.total_reserved_bytes(),before);
    loop{if let Some(epoch)=s.poll(handle,exec,auth)?{return Ok(epoch);}}
}
#[test]
#[ignore="TC140 actual ABI-2 compilation, capture, publication and static execution"]
fn tc140_static_storage_real_service(){
    let mut measured=ReuseRun{started:Instant::now(),realms:Default::default(),reserved:None,completed:0};
    let phase=Instant::now();
    let exec=DeveloperExecutionAuthority::provision();let auth=RebuildPublicationAuthority::provision();
    let lineage=cc2_fixed_point::witness_cc2_fixed_point(Some(&exec),
        include_bytes!(concat!(env!("CARGO_MANIFEST_DIR"),"/userspace/system/compiler/ankacc2_stage3.c")),
        include_bytes!(concat!(env!("CARGO_MANIFEST_DIR"),"/userspace/system/compiler/ankapp.c")),
        include_bytes!(concat!(env!("CARGO_MANIFEST_DIR"),"/userspace/system/compiler/ankald.c"))).unwrap();
    eprintln!("[TC140 reuse] lineage seconds={:.6}",phase.elapsed().as_secs_f64());
    let producer=PreparedProducer::build(&lineage,&exec).unwrap();
    eprintln!("[TC140 reuse] workload cases={}",statics::cases::CASES.len()+statics::ACCESS_CONTROLS.len()+statics::FAULT_CASES.len());
    check_reuse_isolation(&lineage,&exec,&producer);
    for case in statics::cases::CASES {
        let started=Instant::now();
        eprintln!("TC140 ABI-2: {}: compile/link/run",case.label);
        let mut s=measured.service(&lineage,&exec,&producer);let mut epochs=Vec::new();let mut rejected=false;
        for source in case.modules {
            let result=module(&mut s,source,&exec,&auth);
            if case.outcome==1 && result.is_err(){rejected=true;break;}
            epochs.push(result.unwrap_or_else(|e|panic!("{} compile: {e:?}",case.label)));
        }
        if case.outcome==1 {assert!(rejected);measured.finish(s,case.label,started);continue;}
        let linked=s.link(&epochs,&exec,&auth);
        if case.outcome==2 {assert!(linked.is_err());measured.finish(s,case.label,started);continue;}
        let linked=linked.unwrap_or_else(|e|panic!("{} link: {e:?}",case.label));
        let retained=s.kernel.fabric.scoped_pointers.total_reserved_bytes();
        for _ in 0..2 {
            assert_eq!(s.run(linked,&exec,|bytes|{assert!(bytes.is_empty());Ok(())}).unwrap(),ProcessResult::Exited(42),"{}",case.label);
            assert_eq!(s.kernel.fabric.scoped_pointers.total_reserved_bytes(),retained);
        }
        assert!(s.kernel.linked_compiler_receipt(linked).is_ok());
        measured.finish(s,case.label,started);
    }
    for (label,source,want) in statics::ACCESS_CONTROLS.iter().map(|(label,source)|(*label,*source,ProcessResult::Exited(42)))
        .chain(statics::FAULT_CASES.iter().map(|(label,source)|(*label,*source,ProcessResult::ProtectionFault))) {
        let started=Instant::now();
        eprintln!("TC140 ABI-2: {label}");let mut s=measured.service(&lineage,&exec,&producer);
        let epoch=module(&mut s,source,&exec,&auth).unwrap();let linked=s.link(&[epoch],&exec,&auth).unwrap();
        assert_eq!(s.run(linked,&exec,|_|Ok(())).unwrap(),want,"{label}");
        measured.finish(s,label,started);
    }
    assert_eq!(measured.completed,statics::cases::CASES.len()+statics::ACCESS_CONTROLS.len()+statics::FAULT_CASES.len());
    assert_eq!(measured.realms.len(),measured.completed);
    eprintln!("[TC140 reuse] complete cases={} realms={} seconds={:.6}",
        measured.completed,measured.realms.len(),measured.started.elapsed().as_secs_f64());
}
