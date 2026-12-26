//! TC134 real guest acceptance. Native diagnostics do not establish Fabric behavior.
use super::*;
use crate::anka64::{os::ProcessResult,source_bundle::SourceBundleMember};
use crate::anka64::dev_runner::{DevelopmentRunConfig,run_accounted_c_application};
pub(crate) const LIBRARY:&[u8]=include_bytes!(concat!(env!("CARGO_MANIFEST_DIR"),"/userspace/lib/string.c"));
pub(crate) const HEADER:&[u8]=include_bytes!(concat!(env!("CARGO_MANIFEST_DIR"),"/userspace/include/string.h"));
pub(crate) const CASE_HEADER:&[u8]=include_bytes!(concat!(env!("CARGO_MANIFEST_DIR"),"/userspace/include/strings.h"));
pub(crate) const PROBE:&[u8]=include_bytes!(concat!(env!("CARGO_MANIFEST_DIR"),"/userspace/bin/string_probe.c"));

pub(crate) const CASES:&[(&str,&[u8],ProcessResult)]=&[
    ("readonly literal",b"int main(){char *p=\"abc\";p[0]=88;return 99;}\n",ProcessResult::ProtectionFault),
    ("literal bounds",b"int main(){char *p=\"a\";return p[2];}\n",ProcessResult::ProtectionFault),
    ("forged literal request",b"int main(){return syscall(29,0,0,0);}\n",ProcessResult::ProtectionFault),
    ("null empty memcpy",b"int main(){char s[1];memcpy(s,0,0);return 99;}\n",ProcessResult::ProtectionFault),
    ("unterminated extent",b"int main(){char s[2]=\"ab\";return strlen(s);}\n",ProcessResult::ProtectionFault),
    ("overlapping memcpy",b"int main(){char s[8]=\"abc\";memcpy(s+1,s,3);return 99;}\n",ProcessResult::ProtectionFault),
    ("stale heap borrow",b"int main(){char *p=strdup(\"abc\");char *q=strchr(p,98);free(p);return strlen(q);}\n",ProcessResult::ProtectionFault),
    ("escaped local",b"char *f(){char p[]=\"abc\";return p;}int main(){return strlen(f());}\n",ProcessResult::ProtectionFault),
    ("pointer cell read",b"int main(){char s[16];char *p=\"abc\";memcpy(s,&p,16);return 99;}\n",ProcessResult::ProtectionFault),
    ("partial pointer cell write",b"int main(){char *p=\"abc\";memset(&p,0,1);return 99;}\n",ProcessResult::ProtectionFault),
    ("stale pointer cell",b"int main(){char s[16];char *p=malloc(8);free(p);memmove(s,&p,16);return 99;}\n",ProcessResult::ProtectionFault),
    ("token delimiter overlap",b"int main(){char s[]=\"a,b,\";char *p=0;strtok_r(s,s+1,&p);return 99;}\n",ProcessResult::ProtectionFault),
    ("expired implicit cursor",b"int f(){char s[]=\"a,b\";strtok(s,\",\");return 0;}int main(){f();strtok(0,\",\");return 99;}\n",ProcessResult::ProtectionFault),
    ("new token input replaces stale cursor",b"int f(){char s[]=\"a,b\";strtok(s,\",\");return 0;}int main(){char s[]=\"z\";f();return strtok(s,\",\")!=s;}\n",ProcessResult::Exited(0)),
    ("readonly token without mutation",b"int main(){char *p=\"abc\";return strtok(p,\",\")!=p;}\n",ProcessResult::Exited(0)),
    ("memccpy early horizon and one past",b"int main(){char s[1]=\"x\";char d[1];return memccpy(d,s,120,100)!=d+1;}\n",ProcessResult::Exited(0)),
    ("fresh context has no implicit cursor",b"int main(){char s[]=\"a,b\";if(strtok(0,0)!=0){return 1;}strtok(s,\",\");return 0;}\n",ProcessResult::Exited(0)),
];
pub(crate) fn bundle(source:&[u8],inline_library:bool)->SourceBundle {
    let mut root=Vec::new();if inline_library {root.extend_from_slice(b"#include \"string.c\"\n");}
    root.extend_from_slice(b"#include \"string.h\"\n#include \"strings.h\"\n");
    // Probe already contains the same declarations; omit those two includes.
    root.extend_from_slice(&source.split(|&b|b==b'\n').filter(|line|!line.starts_with(b"#include"))
        .flat_map(|line|line.iter().copied().chain(std::iter::once(b'\n'))).collect::<Vec<_>>());
    use crate::anka64::source_bundle::{HeaderBinding, PreprocessingPolicy};
    let mut bindings = Vec::new();
    for name in ["string.c", "string.h", "strings.h"] {
        bindings.push(HeaderBinding {
            requester: "main.c".into(), delimiter: 34, spelling: name.into(), target: name.into(),
        });
    }
    for name in ["string.h", "strings.h"] {
        bindings.push(HeaderBinding {
            requester: name.into(), delimiter: 60, spelling: "stddef.h".into(), target: "stddef.h".into(),
        });
    }
    SourceBundle::authorized("main.c",[
        SourceBundleMember::new("main.c",root).unwrap(),
        SourceBundleMember::new("string.c",LIBRARY.to_vec()).unwrap(),
        SourceBundleMember::new("string.h",HEADER.to_vec()).unwrap(),
        SourceBundleMember::new("strings.h",CASE_HEADER.to_vec()).unwrap(),
        SourceBundleMember::new("stddef.h",include_bytes!("../../../userspace/include/stddef.h").to_vec()).unwrap(),
    ], PreprocessingPolicy::from_environment().unwrap(), bindings, None).unwrap()
}

// The probe and boundary programs use ordinary `return` from main. Select the
// existing TC123 CALL/return-to-exit launcher within the same bounded application
// realm used by ABI-2 publication. The generic development runner retains every
// transaction; heap validation would rescan that growing history per byte.
// Direct process entry still requires an explicit exit syscall.
fn run_stage3(app:&mut RebuiltApplication,authority:Option<&DeveloperExecutionAuthority>,
    config:DevelopmentRunConfig)->Result<DevelopmentRunReport,DevelopmentRunError> {
    let authority=authority.ok_or(DevelopmentRunError::DeveloperExecutionAuthorityRequired)?;
    run_accounted_c_application(&app.registry,authority,&mut app.fabric,&mut app.placement,config)
}

fn assembled_application(a:crate::anka64::isa::Asm64)->RebuiltApplication {
    use crate::anka64::ankald::AnkaldLinkedImage;
    let mut bytes=a.to_bytes();let code_size=bytes.len() as u64;
    bytes.extend([1345400887u64,7,code_size,1,0,code_size,16,0,0,0,0]
        .into_iter().flat_map(u64::to_le_bytes));
    let image=AnkaldLinkedImage {bytes,code_size,lit_start:code_size,entry:0,process_slots_observed:0};
    let mut fabric=Fabric::with_application_heap(0x1000000).unwrap();
    let mut placement=PhysicalPlacementManager::new(0x10000,0x700000).unwrap();
    let artifact=publish_linked_image(&mut fabric,&mut placement,"tc134-main-return",&image).unwrap();
    let mut registry=DevelopmentArtifactRegistry::new();
    registry.register_linked_application(&fabric,&artifact).unwrap();
    RebuiltApplication {fabric,placement,registry,key:artifact.key,
        effective_source:vec![],compiler_artifacts:None}
}

#[test]
fn tc134_strings_stage3_main_return_uses_callable_entry() {
    use crate::anka64::isa::{Asm64,R0};
    let mut a=Asm64::new();a.pframe(0);a.nop();a.movi(R0,42);a.nop();
    a.punframe();a.nop();a.ret();a.nop();
    let mut app=assembled_application(a);
    let execution=DeveloperExecutionAuthority::provision();
    let config=DevelopmentRunConfig {quantum:100,max_rounds:100,..DevelopmentRunConfig::default()};
    assert!(matches!(run_stage3(&mut app,None,config),Err(DevelopmentRunError::DeveloperExecutionAuthorityRequired)));
    // Keep the protection check: RET without a CALL must continue to fault.
    let direct=crate::anka64::dev_runner::run_registered_artifact_with_config(
        &app.registry,Some(&execution),&mut app.fabric,&mut app.placement,"rebuilt-application",config).unwrap();
    assert_eq!(direct.child_result,ProcessResult::ProtectionFault);
    for _ in 0..2 {
        assert_eq!(run_stage3(&mut app,Some(&execution),config).unwrap().child_result,ProcessResult::Exited(42));
    }
}

#[test]
fn tc134_strings_stage3_trace_retention_does_not_grow_with_work() {
    use crate::anka64::isa::{Asm64,Cond,R0,R4};
    let execution=DeveloperExecutionAuthority::provision();
    let config=DevelopmentRunConfig {quantum:500,max_rounds:100,..DevelopmentRunConfig::default()};
    let mut observations=Vec::new();
    for iterations in [128,4096] {
        let mut a=Asm64::new();a.pframe(0);a.nop();
        a.movi(R4,iterations);a.nop();
        let again=a.here();a.subi(R4,R4,1);a.nop();a.cmpi(R4,0);a.nop();
        a.bcc(Cond::Ne,again-a.here());a.nop();
        a.movi(R0,42);a.nop();a.punframe();a.nop();a.ret();a.nop();
        let mut app=assembled_application(a);
        let before=app.fabric.diagnostic_transaction_counts().1;
        assert_eq!(run_stage3(&mut app,Some(&execution),config).unwrap().child_result,
            ProcessResult::Exited(42));
        let (retained,next_id)=app.fabric.diagnostic_transaction_counts();
        observations.push((retained,next_id-before));
    }
    // Check actual retained state, not elapsed time or a larger dispatch cap.
    // The original generic runner retained the entire longer instruction trace.
    assert!(observations[1].1>observations[0].1);
    assert_eq!(observations[0].0,observations[1].0,
        "Stage-3 acceptance must use the bounded application realm: {observations:?}");
}

#[test]
#[ignore="TC134 actual Stage-3 protected compiler, guest strings and terminal faults"]
fn tc134_strings_stage3_guest() {
    let config=super::super::dev_runner::DevelopmentRunConfig::from_environment().unwrap();
    eprintln!("TC134 Stage-3 run configuration: {config:?}");
    let execution=DeveloperExecutionAuthority::provision();let publication=RebuildPublicationAuthority::provision();
    let producer=super::super::cc2_fixed_point::witness_cc2_fixed_point(Some(&execution),
        include_bytes!(concat!(env!("CARGO_MANIFEST_DIR"),"/userspace/system/compiler/ankacc2_stage3.c")),
        include_bytes!(concat!(env!("CARGO_MANIFEST_DIR"),"/userspace/system/compiler/ankapp.c")),
        include_bytes!(concat!(env!("CARGO_MANIFEST_DIR"),"/userspace/system/compiler/ankald.c"))).unwrap();
    for (index,(label,source,want)) in std::iter::once(("complete probe",PROBE,ProcessResult::Exited(0)))
        .chain(CASES.iter().map(|(label,source,want)|(*label,*source,want.clone()))).enumerate() {
        let input=bundle(source,true);let frozen=input.clone();
        let started=std::time::Instant::now();
        eprintln!("TC134 Stage-3 case {}/{}: {label}: rebuild BEGIN",index+1,CASES.len()+1);
        let mut app=rebuild_protected_application(&producer,&input,Some(&execution),Some(&publication)).unwrap();
        eprintln!("TC134 Stage-3: {label}: rebuild OK elapsed={:.3}s",started.elapsed().as_secs_f64());
        assert_eq!(input,frozen);
        for run in 1..=2 {
            let started=std::time::Instant::now();
            eprintln!("TC134 Stage-3: {label}: execution {run}/2 BEGIN expected={want:?}");
            let report=run_stage3(&mut app,Some(&execution),config).unwrap();
            eprintln!("TC134 Stage-3: {label}: execution {run}/2 returned {:?} elapsed={:.3}s",
                report.child_result,started.elapsed().as_secs_f64());
            assert_eq!(report.child_result,want,"TC134 Stage-3: {label}");
            assert!(report.byte_output.is_empty());
        }
    }
}
