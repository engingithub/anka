//! Actual CC_B -> ankapp execution. Native fixtures alone do not close PP136.
use super::*;
use crate::anka64::dev_compiler::{bootstrap_extended_ccb,compile_c_with_extended_ccb};
mod cases;
struct Case {
    name: &'static str, source: &'static str, pad: usize,
    headers: &'static [(u8,&'static str,&'static str)],
    expected: Result<&'static str,u64>,
}
#[test]
#[ignore="TC137 exact guest preprocessing before the full compiler fixed point"]
fn tc137_preprocessing_integer_tokens_guest() {
    let ccb=bootstrap_extended_ccb().unwrap();
    let image=compile_c_with_extended_ccb(&ccb,include_bytes!(concat!(env!("CARGO_MANIFEST_DIR"),
        "/userspace/system/compiler/ankapp.c"))).unwrap();
    let policy=PreprocessingPolicy::from_environment().unwrap();
    for (label,source,_) in crate::anka64::userspace_rebuild::types_tests::CASES {
        eprintln!("TC137 preprocessing: {label}");
        assert!(source.ends_with(b"\n"),"{label}: complete source file required");
        let result=run_ankapp(&image.bytes,&bundle(source,policy)).unwrap();
        assert_eq!(result.bytes.as_slice(),*source,"{label}");
    }
    let source=b"#define N 1'024\n#if N==1024 && 0b10'10==10\nint main(){return 0x2'A;}\n#else\n#error wrong integer\n#endif\n";
    assert_eq!(run_ankapp(&image.bytes,&bundle(source,policy)).unwrap().bytes,
        b"\n\nint main(){return 0x2'A;}\n\n\n\n");
    for source in [b"#if 0b2\n#endif\n".as_slice(),b"#if 42'u\n#endif\n".as_slice()] {
        assert_eq!(run_ankapp(&image.bytes,&bundle(source,policy)),
            Err(AnkaPreprocessError::PreprocessorRejected(11)));
    }
}
fn bundle(source:&[u8],policy:PreprocessingPolicy)->SourceBundle {
    SourceBundle::authorized("/main.c",[SourceBundleMember::new("/main.c",source.to_vec()).unwrap()],
        policy,vec![],None).unwrap()
}
#[test]
fn pp136_bundle_identity_binds_policy_predefines_and_exact_header_authority() {
    let members=||vec![SourceBundleMember::new("/main.c",b"#include <x>\n".to_vec()).unwrap(),
        SourceBundleMember::new("h",b"int x;\n".to_vec()).unwrap()];
    let binding=HeaderBinding{requester:"/main.c".into(),delimiter:60,spelling:"x".into(),target:"h".into()};
    let a=SourceBundle::authorized("/main.c",members(),PreprocessingPolicy::default(),vec![binding.clone()],None).unwrap();
    let original=a.canonical_bytes().unwrap();
    assert_eq!(original.len(),a.canonical_size().unwrap());
    let mut b=binding.clone();b.delimiter=34;
    assert_ne!(original,a.clone().with_bindings(vec![b]).unwrap().canonical_bytes().unwrap());
    let mut b=binding.clone();b.spelling="./x".into();
    assert_ne!(original,a.clone().with_bindings(vec![b]).unwrap().canonical_bytes().unwrap());
    let mut b=binding.clone();b.requester="h".into();
    assert_ne!(original,a.clone().with_bindings(vec![b]).unwrap().canonical_bytes().unwrap());
    assert_ne!(original,a.clone().with_predefines("h").unwrap().canonical_bytes().unwrap());
    let mut p=a.policy();p.work_steps+=1;
    assert_ne!(original,a.clone().with_policy(p).unwrap().canonical_bytes().unwrap());
    assert_eq!(a.with_bindings(vec![binding.clone(),binding]),Err(SourceBundleError::HeaderBinding));
}
#[test]
fn pp136_reservation_tracks_policy_and_refuses_impossible_geometry_before_execution() {
    let p=PreprocessingPolicy::default();let a=bundle(b"int x;\n",p);
    let (_,ram)=machine_geometry(180000,&a,4096).unwrap();
    let mut q=p;q.workspace_bytes+=4096;
    assert_eq!(machine_geometry(180000,&bundle(b"int x;\n",q),4096).unwrap().1,ram+4096);
    let mut q=p;q.virtual_bytes=q.workspace_bytes;
    assert_eq!(machine_geometry(180000,&bundle(b"int x;\n",q),4096),Err(AnkaPreprocessError::StoragePolicy));
    assert_eq!(run_ankapp_with_capacity(&[0;4],&a,p.output_bytes+1),Err(AnkaPreprocessError::StoragePolicy));
}
#[test]
#[ignore="PP136: bootstrap real CC_B, execute guest ankapp on all accepted cases"]
fn pp136_guest_conformance() {
    eprintln!("PP136: bootstrapping extended CC_B and compiling exact ankapp.c");
    let ccb=bootstrap_extended_ccb().unwrap();
    let image=compile_c_with_extended_ccb(&ccb,include_bytes!(concat!(env!("CARGO_MANIFEST_DIR"),
        "/userspace/system/compiler/ankapp.c"))).unwrap();
    let policy=PreprocessingPolicy::from_environment().unwrap();
    eprintln!("PP136: code={} policy={policy:?}",image.bytes.len());
    for (i,c) in cases::CASES.iter().enumerate() {
        eprintln!("PP136 guest {}/{}: {}",i+1,cases::CASES.len(),c.name);
        let mut source=vec![b' ';c.pad];source.extend_from_slice(c.source.as_bytes());
        let mut members=vec![SourceBundleMember::new("/main.c",source).unwrap()];
        for (_,name,bytes) in c.headers {members.push(SourceBundleMember::new(*name,bytes.as_bytes().to_vec()).unwrap());}
        let mut bindings=vec![];
        for requester in &members {
            for (delimiter,name,_) in c.headers {
                bindings.push(HeaderBinding{requester:requester.logical_name().into(),delimiter:*delimiter,
                    spelling:(*name).into(),target:(*name).into()});
            }
        }
        let b=SourceBundle::authorized("/main.c",members,policy,bindings,None).unwrap();
        let got=run_ankapp(&image.bytes,&b);
        match c.expected {
            Ok(suffix)=>{let mut want=vec![b' ';c.pad];want.extend_from_slice(suffix.as_bytes());
                let result=got.unwrap_or_else(|e|panic!("{}: {e:?}",c.name));
                assert_eq!(result.bytes,want,"{}",c.name);assert_eq!(result.process_slots_observed,1);}
            Err(status)=>assert_eq!(got,Err(AnkaPreprocessError::PreprocessorRejected(status)),"{}",c.name),
        }
    }
    // An exact byte capacity need not be word-aligned; only backing is padded.
    assert_eq!(run_ankapp_with_capacity(&image.bytes,&bundle(b"int x;\n",policy),6),
        Err(AnkaPreprocessError::PreprocessorRejected(7)));
    assert_eq!(run_ankapp_with_capacity(&image.bytes,&bundle(b"int x;\n",policy),7).unwrap().bytes,b"int x;\n");
    let mut small=policy;small.work_steps=1;
    assert_eq!(run_ankapp(&image.bytes,&bundle(b"int x;\n",small)),Err(AnkaPreprocessError::PreprocessorRejected(15)));
    let mut small=policy;small.token_bytes=3;
    assert_eq!(run_ankapp(&image.bytes,&bundle(b"abcd\n",small)),Err(AnkaPreprocessError::PreprocessorRejected(16)));
    eprintln!("PP136 guest conformance passed: exact bytes, ordinary failures and selected limits");
}
