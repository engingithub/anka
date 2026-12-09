use super::*;
use std::sync::atomic::{AtomicU64,Ordering};
static NEXT:AtomicU64=AtomicU64::new(1);
struct Temp(std::path::PathBuf);
impl Temp{fn new()->Self{Self(std::env::temp_dir().join(format!("anka-dr132-guest-{}-{}",std::process::id(),NEXT.fetch_add(1,Ordering::Relaxed))))}}
impl Drop for Temp{fn drop(&mut self){let _=std::fs::remove_dir_all(&self.0);}}
fn profile()->dr::Profile{dr::Profile::parse(include_str!("../../../config/directories.conf"),fs129::Profile::parse(include_str!("../../../config/ordinary-file-snapshots.conf")).unwrap()).unwrap()}
#[test] fn dr132_real_guest_tree_then_existing_cat_wc_on_resolved_file(){
    let t=Temp::new();let exec=DeveloperExecutionAuthority::provision();let producer=super::super::guest_files_demo::producer(&exec).unwrap();
    let mut app=application(&producer,&exec,include_bytes!("../../../userspace/bin/directory_lifecycle.c")).unwrap();
    let store=dr::Store::provision(&t.0,namespace(),profile()).unwrap();
    let binding=Binding::new(store,dr::ALL,ordinary_file::READ|ordinary_file::WRITE,Box::new(Lab),Vec::new()).unwrap();
    let report=app.run_with_directories(Some(&exec),binding).unwrap();assert_eq!(report.child_result,ProcessResult::Exited(0),"{report:?}");assert_eq!(report.byte_output,b"Anka64\n");
    for (src,expected) in [(include_bytes!("../../../userspace/bin/cat.c").as_slice(),b"Anka64\n".as_slice()),(include_bytes!("../../../userspace/bin/wc.c").as_slice(),b"1 7\n".as_slice())]{
        let mut app=application(&producer,&exec,src).unwrap();let store=dr::Store::open_existing(&t.0,namespace(),profile()).unwrap();
        let path=[b"left".as_slice(),b"right".as_slice(),b"note".as_slice()].into_iter().map(|n|dr::Name::new(n).unwrap()).collect();
        let binding=Binding::new(store,dr::LOOKUP,ordinary_file::READ,Box::new(Lab),path).unwrap();
        let report=app.run_with_directories(Some(&exec),binding).unwrap();assert_eq!(report.child_result,ProcessResult::Exited(0),"{report:?}");assert_eq!(report.byte_output,expected);
    }
}
