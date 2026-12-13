use super::*;
use std::sync::atomic::{AtomicU64,Ordering};
struct Temp(std::path::PathBuf);
impl Temp {fn new()->Self {static N:AtomicU64=AtomicU64::new(1);Self(std::env::temp_dir().join(format!("anka-gf130-guest-{}-{}",std::process::id(),N.fetch_add(1,Ordering::Relaxed))))}}
impl Drop for Temp {fn drop(&mut self){let _=std::fs::remove_dir_all(&self.0);}}
fn profile()->Profile {Profile::parse(include_str!("../../../config/ordinary-file-snapshots.conf")).unwrap()}
fn bind(path:&Path,read:bool)->Binding {
    let s=if read {Store::open_existing(path,namespace(),profile())}else{Store::provision(path,namespace(),profile())}.unwrap();
    Binding::new(s,"guest-note.txt",if read {READ|LOOKUP}else{READ|WRITE|LOOKUP|CREATE},Box::new(Lab)).unwrap()
}
#[test]
fn gf130_real_guest_lifecycle_reopen_and_negative_boundaries() {
    let exec=DeveloperExecutionAuthority::provision();let p=producer(&exec).unwrap();
    let tmp=Temp::new();
    let mut app=application(&p,&exec,include_bytes!("../../../userspace/bin/file_lifecycle.c")).unwrap();
    let report=app.run_with_files(Some(&exec),bind(&tmp.0,false)).unwrap();
    assert_eq!(report.child_result,ProcessResult::Exited(0),"create/write/close/reopen/read: {report:?}");assert_eq!(report.byte_output,b"Anka64\n");
    let mut read=application(&p,&exec,include_bytes!("../../../userspace/bin/file_readback.c")).unwrap();
    let report=read.run_with_files(Some(&exec),bind(&tmp.0,true)).unwrap();
    assert_eq!(report.child_result,ProcessResult::Exited(0),"fresh runner readback: {report:?}");assert_eq!(report.byte_output,b"Anka64\n");
    // Real protected guest code: registry backing never becomes ordinary memory;
    // close invalidates aliases and byte buffers cannot copy protected cells.
    for (body,expected) in [
        ("void *s=anka_file_scope();char *p=s;return p[0];",ProcessResult::ProtectionFault),
        ("void *s=anka_file_scope();void *h=anka_file_open(s);void *alias=h;anka_file_close(h);return anka_file_io(4,alias,0,0);",ProcessResult::ProtectionFault),
        ("void *s=anka_file_scope();void *h=anka_file_open(s);char a[2];return anka_file_io(4,h,a,3)==-1;",ProcessResult::Exited(1)),
        ("void *s=anka_file_scope();void *h=anka_file_open(s);void *cell=s;void *v=&cell;char *b=v;return anka_file_io(4,h,b,7)==-1;",ProcessResult::Exited(1)),
        ("void *s=anka_file_scope();void *h=anka_file_open(s);void *copy=h;char b[7];return anka_file_io(4,copy,b,7)==7;",ProcessResult::Exited(1)),
    ] {
        let src=format!("#include \"/include/anka/file.h\"\nint main(){{{body}}}\n");
        let mut app=application(&p,&exec,src.as_bytes()).unwrap();let report=app.run_with_files(Some(&exec),bind(&tmp.0,true)).unwrap();
        assert_eq!(report.child_result,expected,"{body}");
    }
}
