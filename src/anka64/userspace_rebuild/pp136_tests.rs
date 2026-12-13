//! PP136 closure through self-hosting, Stage-3 and ordinary ABI-2 publication.
use super::*;
use crate::anka64::source_bundle::{HeaderBinding,PreprocessingPolicy,SourceBundleMember};
use crate::anka64::dev_runner::{DevelopmentRunConfig,run_accounted_c_application};
use crate::anka64::os::{ProcessResult,compiler_retry::service::RebuildService};

#[test]
#[ignore="PP136: real self-hosting lineage, protected Stage-3 and ABI-2 execution"]
fn pp136_rebuild_integration() {
    let execution=DeveloperExecutionAuthority::provision();
    let publication=RebuildPublicationAuthority::provision();
    let policy=PreprocessingPolicy::from_environment().unwrap();
    eprintln!("PP136 integration: fixed-point bootstrap; policy={policy:?}");
    let producer=crate::anka64::cc2_fixed_point::witness_cc2_fixed_point(Some(&execution),
        include_bytes!(concat!(env!("CARGO_MANIFEST_DIR"),"/userspace/system/compiler/ankacc2_stage3.c")),
        include_bytes!(concat!(env!("CARGO_MANIFEST_DIR"),"/userspace/system/compiler/ankapp.c")),
        include_bytes!(concat!(env!("CARGO_MANIFEST_DIR"),"/userspace/system/compiler/ankald.c"))).unwrap();
    let source=b"#define CAT(a,b) a##b\n#define ADD(a,b) ((a)+\\\n(b))\n#if defined(ANKA_BUILD) && (1 || 1/0)\n#include <answer.h>\n#else\n#error incorrect build profile\n#endif\nint CAT(ma,in)(){return ADD(BASE,2);}\n";
    let bundle=SourceBundle::authorized("/main.c",[
        SourceBundleMember::new("/main.c",source.to_vec()).unwrap(),
        SourceBundleMember::new("answer",b"#ifndef ANSWER_H\n#define ANSWER_H\n#define BASE 40\n#endif\n".to_vec()).unwrap(),
        SourceBundleMember::new("build",b"#define ANKA_BUILD 1\n".to_vec()).unwrap()],policy,
        vec![HeaderBinding{requester:"/main.c".into(),delimiter:60,spelling:"answer.h".into(),target:"answer".into()}],
        Some("build".into())).unwrap();
    eprintln!("PP136 integration: Stage-3 protected rebuild and execution");
    let mut app=rebuild_protected_application(&producer,&bundle,Some(&execution),Some(&publication)).unwrap();
    let config=DevelopmentRunConfig::from_environment().unwrap();
    let result=run_accounted_c_application(&app.registry,&execution,&mut app.fabric,&mut app.placement,config).unwrap();
    assert_eq!(result.child_result,ProcessResult::Exited(42));assert!(result.byte_output.is_empty());
    drop(app);
    eprintln!("PP136 integration: ordinary ABI-2 service submission, publication and execution");
    let mut service=RebuildService::new(&producer,&execution).unwrap();
    let job=service.submit(&bundle,0x40000,1_000_000_000,&execution,&publication).unwrap();
    // Polling spends the service's finite coordinator ledger. Reuse the common
    // configurable phase watchdog so a stall shows the real process/PC state.
    let mut diagnostics=crate::anka64::execution_debug::ExecutionDebug::new("pp136-abi2").unwrap();
    let mut polls=0usize;
    let epoch=loop {
        let result=service.poll(job,&execution,&publication).unwrap();polls+=1;
        diagnostics.check(&service.kernel,polls,||"current-request ABI-2 publication".into()).unwrap();
        if let Some(epoch)=result {break epoch;}
    };
    let linked=service.link(&[epoch],&execution,&publication).unwrap();
    assert_eq!(service.run(linked,&execution,|bytes|{assert!(bytes.is_empty());Ok(())}).unwrap(),ProcessResult::Exited(42));
    let denied=bundle.clone().with_bindings(vec![]).unwrap();
    assert!(service.submit(&denied,0x40000,1_000_000_000,&execution,&publication).is_err(),
        "unauthorized header must fail before compiler execution or publication");
    eprintln!("PP136 integration passed: unchanged fixed point, Stage-3=42, ABI-2=42, denied header refused");
}
