use super::*;
use crate::anka64::authority_persistence::ordinary_file::{Caller,snapshots::{Actor,Action}};
use std::sync::atomic::{AtomicU64,Ordering};

struct Temp(std::path::PathBuf);
impl Temp {
    fn new()->Self {
        static N:AtomicU64=AtomicU64::new(1);
        Self(std::env::temp_dir().join(format!("anka-ft131-{}-{}",std::process::id(),N.fetch_add(1,Ordering::Relaxed))))
    }
}
impl Drop for Temp {fn drop(&mut self){let _=std::fs::remove_dir_all(&self.0);}}
fn profile()->Profile {
    let mut p=Profile::parse(include_str!("../../../config/ordinary-file-snapshots.conf")).unwrap();
    p.versions=32;p
}
// Seed fixtures through FS129 itself; never write its backing files directly.
fn seed(path:&Path,bytes:Option<&[u8]>) {
    let mut store=Store::provision(path,namespace(),profile()).unwrap();
    if let Some(bytes)=bytes {
        let actor=Actor{caller:Caller{owner:1,incarnation:1},executor:1,execution:1};
        store.create_file("guest-note.txt",1,actor,&mut Lab).unwrap();
        let handle=store.open_file("guest-note.txt",WRITE,actor,&mut Lab).unwrap();
        for chunk in bytes.chunks(profile().window) {
            let request=store.next_request().unwrap();let revision=store.head_revision().unwrap();
            store.write(&handle,actor,request,revision,chunk,&mut Lab).unwrap();
        }
        store.close(&handle,actor).unwrap();
    }
}
struct RevokeAfterFirstChunk;
impl Evidence for RevokeAfterFirstChunk {
    fn authorize(&mut self,s:Scope<'_>)->Verdict {
        if s.action==Action::Read && s.offset>=256 {Verdict::Invalid}else{Lab.authorize(s)}
    }
}
fn binding(path:&Path,rights:u64,revoke:bool)->Binding {
    let store=Store::open_existing(path,namespace(),profile()).unwrap();
    let evidence:Box<dyn Evidence>=if revoke {Box::new(RevokeAfterFirstChunk)}else{Box::new(Lab)};
    Binding::new(store,"guest-note.txt",rights,evidence).unwrap()
}
#[test]
fn ft131_real_guest_tools_binary_eof_authority_output_and_cleanup() {
    let exec=DeveloperExecutionAuthority::provision();let p=producer(&exec).unwrap();
    let mut cat=application(&p,&exec,include_bytes!("../../../userspace/bin/cat.c")).unwrap();
    let mut wc=application(&p,&exec,include_bytes!("../../../userspace/bin/wc.c")).unwrap();
    let cases=vec![Vec::new(),b"no final LF".to_vec(),b"\r\n\r\0\xff\n".to_vec(),
        vec![b'\n';256],(0..769).map(|i|(i%256) as u8).collect::<Vec<_>>()];
    for bytes in cases {
        let temp=Temp::new();seed(&temp.0,Some(&bytes));
        let before=Store::open_existing(&temp.0,namespace(),profile()).unwrap().head_revision().unwrap();
        let report=cat.run_with_files(Some(&exec),binding(&temp.0,READ|LOOKUP,false)).unwrap();
        assert_eq!(report.child_result,ProcessResult::Exited(0),"cat len={}: {report:?}",bytes.len());
        assert_eq!(report.byte_output,bytes);
        let report=wc.run_with_files(Some(&exec),binding(&temp.0,READ|LOOKUP,false)).unwrap();
        assert_eq!(report.child_result,ProcessResult::Exited(0),"wc len={}: {report:?}",bytes.len());
        assert_eq!(report.byte_output,format!("{} {}\n",bytes.iter().filter(|b|**b==10).count(),bytes.len()).as_bytes());
        let store=Store::open_existing(&temp.0,namespace(),profile()).unwrap();
        assert_eq!(store.head_revision().unwrap(),before);
        assert_eq!(store.usage().unwrap().handles,0);
    }
    let temp=Temp::new();seed(&temp.0,Some(&vec![b'x';513]));
    for app in [&mut cat,&mut wc] {
        let report=app.run_with_files(Some(&exec),binding(&temp.0,LOOKUP,false)).unwrap();
        assert_eq!(report.child_result,ProcessResult::Exited(1));assert!(report.byte_output.is_empty());
    }
    let report=cat.run_with_files(Some(&exec),binding(&temp.0,READ|LOOKUP,true)).unwrap();
    assert_eq!(report.child_result,ProcessResult::Exited(3));assert_eq!(report.byte_output,vec![b'x';256]);
    let report=wc.run_with_files(Some(&exec),binding(&temp.0,READ|LOOKUP,true)).unwrap();
    assert_eq!(report.child_result,ProcessResult::Exited(3));assert!(report.byte_output.is_empty());
    let missing=Temp::new();seed(&missing.0,None);
    let report=cat.run_with_files(Some(&exec),binding(&missing.0,READ|LOOKUP,false)).unwrap();
    assert_eq!(report.child_result,ProcessResult::Exited(1));assert!(report.byte_output.is_empty());
    let large=Temp::new();seed(&large.0,Some(&vec![b'x';65537]));
    let report=cat.run_with_files(Some(&exec),binding(&large.0,READ|LOOKUP,false)).unwrap();
    assert_eq!(report.child_result,ProcessResult::Exited(4));assert_eq!(report.byte_output,vec![b'x';65536]);
    let report=wc.run_with_files(Some(&exec),binding(&large.0,READ|LOOKUP,false)).unwrap();
    assert_eq!(report.child_result,ProcessResult::Exited(0));assert_eq!(report.byte_output,b"0 65537\n");
}
