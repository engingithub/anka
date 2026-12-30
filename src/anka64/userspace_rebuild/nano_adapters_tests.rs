//! TC139 actual guest acceptance. Run on the developer laptop, not host C.
use super::*;
use crate::anka64::{os::ProcessResult,source_bundle::{SourceBundleMember,HeaderBinding,PreprocessingPolicy},
    authority_persistence::ordinary_file::{self,directories as dr,snapshots as fs129},directories_demo::{Lab,namespace}};
use std::sync::atomic::{AtomicU64,Ordering};
pub(crate) const PROBE:&[u8]=include_bytes!(concat!(env!("CARGO_MANIFEST_DIR"),"/userspace/bin/nano_adapter_probe.c"));
pub(crate) const CASES:&[(&str,&[u8],ProcessResult)]=&[
    ("arrays and independent streams",PROBE,ProcessResult::Exited(42)),
    ("nested row bounds",b"int main(){int a[2][3]={{1,2,3},{4,5,6}};return a[0][3];}\n",ProcessResult::ProtectionFault),
    ("inferred pointer leaves",b"int main(){int x=42;int *a[][2]={{0,0},{&x,0}};return *a[1][0];}\n",ProcessResult::Exited(42)),
    ("qualified array typedef stride",b"typedef int Row[3];int main(){Row a[2]={{1,2,3},{4,5,42}};const Row *p=a;return p[1][2];}\n",ProcessResult::Exited(42)),
    ("address and size suppress decay",b"int main(){int a[2][3]={{1,2,3},{4,5,42}};int (*p)[2][3]=&a;if(sizeof(a)!=48)return 1;return (*p)[1][2];}\n",ProcessResult::Exited(42)),
];
pub(crate) const BORROW_CASES:&[(&str,&[u8])]=&[
    ("next read expires borrow",b"readdir(d);return p->d_type;"),
    ("rewind expires borrow",b"rewinddir(d);return p->d_type;"),
    ("close expires borrow",b"closedir(d);return p->d_type;"),
    ("member bounds",b"return p->d_name[129];"),
];
pub(crate) fn borrow_source(tail:&[u8])->Vec<u8>{
    let mut s=b"#include <anka/file.h>\n#include <anka/directory.h>\n#include <dirent.h>\n#include \"../lib/dirent.c\"\nint main(){void *r=anka_file_scope();if(anka_directory_refresh(r)!=0)return 90;if(anka_directory_mkdir(r,\"a\")!=0)return 91;DIR *d=opendir(\"/\");if(d==0)return 92;struct dirent *p=readdir(d);if(p==0)return 93;".to_vec();
    s.extend_from_slice(tail);s.extend_from_slice(b"}\n");s
}
pub(crate) const PROVIDER:&[u8]=b"typedef struct {int a[2][3];char *p;} R;int value(R *r){return r->a[1][2]+r->p[0];}\n";
pub(crate) const CALLER:&[u8]=b"struct Noise{int x;};typedef int Extra[7];typedef struct {int a[2][3];char *p;} R;int value(R *r);int main(){R r={{{1,2,3},{4,5,40}},\"\\2\"};return value(&r);}\n";
pub(crate) fn bundle(source:&[u8])->SourceBundle{
    let root="/bin/nano_adapter_probe.c";
    let headers=[("anka/file.h",include_bytes!("../../../userspace/include/anka/file.h").as_slice()),
        ("anka/directory.h",include_bytes!("../../../userspace/include/anka/directory.h").as_slice()),
        ("anka/path.h",include_bytes!("../../../userspace/include/anka/path.h").as_slice()),
        ("dirent.h",include_bytes!("../../../userspace/include/dirent.h").as_slice()),
        ("stdlib.h",include_bytes!("../../../userspace/include/stdlib.h").as_slice())];
    let mut members=vec![SourceBundleMember::new(root,source.to_vec()).unwrap(),
        SourceBundleMember::new("/lib/dirent.c",include_bytes!("../../../userspace/lib/dirent.c").to_vec()).unwrap()];
    let mut bindings=Vec::new();
    for (name,bytes) in headers{
        let target=format!("/include/{name}");members.push(SourceBundleMember::new(&target,bytes.to_vec()).unwrap());
        for requester in [root,"/lib/dirent.c"]{bindings.push(HeaderBinding{requester:requester.into(),delimiter:60,spelling:name.into(),target:target.clone()});}
    }
    bindings.push(HeaderBinding{requester:root.into(),delimiter:34,spelling:"../lib/dirent.c".into(),target:"/lib/dirent.c".into()});
    SourceBundle::authorized(root,members,PreprocessingPolicy::from_environment().unwrap(),bindings,None).unwrap()
}
pub(crate) struct Namespace(std::path::PathBuf);
impl Namespace{
    pub(crate) fn new()->Self{static NEXT:AtomicU64=AtomicU64::new(1);Self(std::env::temp_dir().join(format!("anka-tc139-{}-{}",std::process::id(),NEXT.fetch_add(1,Ordering::Relaxed))))}
    pub(crate) fn binding(&self)->crate::anka64::os::guest_directories::Binding{
        self.open_binding(true)
    }
    pub(crate) fn open_binding(&self,fresh:bool)->crate::anka64::os::guest_directories::Binding{
        let profile=dr::Profile::parse(include_str!("../../../config/directories.conf"),fs129::Profile::parse(include_str!("../../../config/ordinary-file-snapshots.conf")).unwrap()).unwrap();
        let store=if fresh {dr::Store::provision(&self.0,namespace(),profile)}
            else {dr::Store::open_existing(&self.0,namespace(),profile)}.unwrap();
        crate::anka64::os::guest_directories::Binding::new(store,dr::ALL,ordinary_file::READ|ordinary_file::WRITE,Box::new(Lab),Vec::new()).unwrap()
    }
}
impl Drop for Namespace{fn drop(&mut self){let _=std::fs::remove_dir_all(&self.0);}}
#[test]
#[ignore="TC139 exact fixed point, array lowering and protected path/stream execution"]
fn tc139_nano_adapters_stage3_guest(){
    let exec=DeveloperExecutionAuthority::provision();let publication=RebuildPublicationAuthority::provision();
    eprintln!("TC139 selected compiler={:?} application={:?}",crate::anka64::compiler_run_config::CompilerRunConfig::from_environment().unwrap(),crate::anka64::dev_runner::DevelopmentRunConfig::from_environment().unwrap());
    let producer=crate::anka64::cc2_fixed_point::witness_cc2_fixed_point(Some(&exec),
        include_bytes!("../../../userspace/system/compiler/ankacc2_stage3.c"),
        include_bytes!("../../../userspace/system/compiler/ankapp.c"),
        include_bytes!("../../../userspace/system/compiler/ankald.c")).unwrap();
    for (label,source,want) in CASES{
        eprintln!("TC139 Stage-3: {label}: compile/link/run");
        let mut app=rebuild_protected_application(&producer,&bundle(source),Some(&exec),Some(&publication)).unwrap();
        let ns=Namespace::new();let report=app.run_with_directories(Some(&exec),ns.binding()).unwrap();
        assert_eq!(&report.child_result,want,"{label}");assert!(report.byte_output.is_empty());
    }
    for (label,tail) in BORROW_CASES{
        eprintln!("TC139 Stage-3: {label}: compile/link/run");
        let mut app=rebuild_protected_application(&producer,&bundle(&borrow_source(tail)),Some(&exec),Some(&publication)).unwrap();
        let ns=Namespace::new();let report=app.run_with_directories(Some(&exec),ns.binding()).unwrap();
        assert_eq!(report.child_result,ProcessResult::ProtectionFault,"{label}");
    }
}
