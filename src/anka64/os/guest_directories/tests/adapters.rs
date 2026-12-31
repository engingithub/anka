use super::*;

fn resolve(k:&mut Kernel,key:ProcessKey,scope:ScopedPointer,path:&[u8])->Option<ScopedPointer>{
    let b=allocate(k,key,path.len().max(1) as u64);seed(k,key,b,path);
    if call(k,key,27,20,Some(scope),Some(b),path.len() as u64)!=0{return None}
    reference(k,key,20,Some(scope))
}
fn entry(k:&mut Kernel,key:ProcessKey,stream:ScopedPointer,b:ScopedPointer)->Option<Vec<u8>>{
    let n=call(k,key,27,18,Some(stream),Some(b),168);
    if n!=168{return None}
    let c=&k.processes[key.slot].core;let mut out=vec![0;168];
    k.fabric.read_heap_bytes(c.heap_owner().unwrap(),c.agent,b,&mut out).unwrap();Some(out)
}
fn two_dirs(k:&mut Kernel,key:ProcessKey,root:ScopedPointer){
    let b=allocate(k,key,256);seed(k,key,b,b"a");mkdir(k,key,root,b);
    seed(k,key,b,b"b");mkdir(k,key,root,b);
}
#[test] fn tc139_adapter_policy_rejects_bad_geometry_and_accepts_larger_selection(){
    let text=include_str!("../../../../../config/nano-adapters.conf");
    let p=AdapterProfile::parse(text).unwrap();
    for bad in [text.replace("path_bytes=4096","path_bytes=0"),format!("{text}\nwork=2"),
        text.replace("path_depth=64","path_depth=18446744073709551615"),format!("{text}\nextra=1"),
        text.replace("version=1","version=2")] {assert!(AdapterProfile::parse(&bad).is_err());}
    let bigger=AdapterProfile::parse(&text.replace("path_bytes=4096","path_bytes=8192")
        .replace("directory_streams=16","directory_streams=32")).unwrap();
    assert!(bigger.storage_bytes().unwrap()>p.storage_bytes().unwrap());assert_eq!(bigger.directory_streams,32);
}
#[test] fn tc139_paths_preserve_bytes_and_bounded_breadcrumb_authority(){
    let(mut k,key,_t,_)=machine();let root=reference(&mut k,key,0,None).unwrap();two_dirs(&mut k,key,root);
    let p=resolve(&mut k,key,root,b"///a/../b/./\0").unwrap();
    let q=resolve(&mut k,key,p,b"../../a\0").unwrap();
    let s=k.guest_directories.as_ref().unwrap();let i=s.slot(q).unwrap();
    assert_eq!(s.slots[i].path.as_ref().unwrap().chain.len(),2);
    assert_eq!(s.cap(i).unwrap().id(),2);
    for bad in [b"\0".as_slice(),b"a\0b\0",b"a",b"missing\0"]{assert!(resolve(&mut k,key,root,bad).is_none());}
    let b=allocate(&mut k,key,256);let utf="İzmir".as_bytes();seed(&mut k,key,b,utf);
    call(&mut k,key,27,19,Some(root),None,0);
    assert_eq!(call(&mut k,key,27,11,Some(root),Some(b),utf.len() as u64),0);
    assert!(resolve(&mut k,key,root,"İzmir\0".as_bytes()).is_some());
    assert!(resolve(&mut k,key,root,b"Izmir\0").is_none());
}
#[test] fn tc139_independent_cursors_short_buffer_eof_and_rewind(){
    let(mut k,key,_t,_)=machine();let root=reference(&mut k,key,0,None).unwrap();two_dirs(&mut k,key,root);
    let a=reference(&mut k,key,12,Some(root)).unwrap();let b=reference(&mut k,key,12,Some(root)).unwrap();
    let buf=allocate(&mut k,key,256);let small=allocate(&mut k,key,8);
    assert_eq!(call(&mut k,key,27,18,Some(a),Some(small),168),u64::MAX);
    let first=entry(&mut k,key,a,buf).unwrap();assert_eq!(&first[40..42],b"a\0");
    assert_eq!(entry(&mut k,key,b,buf).unwrap(),first);
    let second=entry(&mut k,key,b,buf).unwrap();assert_eq!(&second[40..42],b"b\0");
    assert_eq!(entry(&mut k,key,a,buf).unwrap(),second);
    assert!(entry(&mut k,key,a,buf).is_none());let r=k.guest_directories.as_ref().unwrap().reply;
    assert_eq!((r.status,r.eof),(0,1));
    assert_eq!(call(&mut k,key,27,17,Some(a),None,0),0);
    assert_eq!(entry(&mut k,key,a,buf).unwrap(),first);
    assert_eq!(call(&mut k,key,27,3,Some(a),None,0),0);
    assert!(reference(&mut k,key,12,Some(a)).is_none());
}
#[test] fn tc139_stale_paths_and_cursors_fail_until_explicit_rewind(){
    let(mut k,key,_t,_)=machine();let root=reference(&mut k,key,0,None).unwrap();two_dirs(&mut k,key,root);
    let path=resolve(&mut k,key,root,b"a\0").unwrap();let stream=reference(&mut k,key,12,Some(root)).unwrap();
    let b=allocate(&mut k,key,256);seed(&mut k,key,b,b"c");mkdir(&mut k,key,root,b);
    assert!(reference(&mut k,key,12,Some(path)).is_none());assert!(reference(&mut k,key,2,Some(path)).is_none());
    seed(&mut k,key,b,&[63;256]);assert!(entry(&mut k,key,stream,b).is_none());
    let r=k.guest_directories.as_ref().unwrap().reply;assert_eq!((r.status,r.eof),(4,0));
    assert_eq!(call(&mut k,key,27,17,Some(stream),None,0),0);assert!(entry(&mut k,key,stream,b).is_some());
}
#[test] fn tc139_staged_path_revocation_is_rechecked_and_close_still_works(){
    let(mut k,key,_t,allowed)=machine();let root=reference(&mut k,key,0,None).unwrap();two_dirs(&mut k,key,root);
    let stream=reference(&mut k,key,12,Some(root)).unwrap();let b=allocate(&mut k,key,256);seed(&mut k,key,b,b"a\0");
    assert_eq!(call(&mut k,key,27,20,Some(root),Some(b),2),0);
    allowed.store(false,Ordering::SeqCst);assert!(reference(&mut k,key,20,Some(root)).is_none());
    assert!(entry(&mut k,key,stream,b).is_none());assert_eq!(k.guest_directories.as_ref().unwrap().reply.eof,0);
    assert_eq!(call(&mut k,key,27,3,Some(stream),None,0),0);
    assert!(k.fabric.scoped_pointers.opaque_owner(stream).is_none());
}
#[test] fn tc139_selected_stream_path_and_work_limits_preserve_cleanup(){
    let(mut k,key,_t,_)=machine();let root=reference(&mut k,key,0,None).unwrap();
    k.guest_directories.as_mut().unwrap().binding.adapters.directory_streams=1;
    let a=reference(&mut k,key,12,Some(root)).unwrap();let count=k.guest_directories.as_ref().unwrap().slots.len();
    assert!(reference(&mut k,key,12,Some(root)).is_none());assert_eq!(k.guest_directories.as_ref().unwrap().slots.len(),count);
    k.guest_directories.as_mut().unwrap().binding.adapters.directory_streams=2;
    assert!(reference(&mut k,key,12,Some(root)).is_some());
    k.guest_directories.as_mut().unwrap().binding.adapters.paths=1;
    let path=resolve(&mut k,key,root,b".\0").unwrap();assert!(resolve(&mut k,key,root,b".\0").is_none());
    k.guest_directories.as_mut().unwrap().adapter_work=0;
    assert!(reference(&mut k,key,12,Some(root)).is_none());
    assert_eq!(call(&mut k,key,27,3,Some(a),None,0),0);assert_eq!(call(&mut k,key,27,3,Some(path),None,0),0);
    assert_eq!(k.guest_directories.as_ref().unwrap().adapter_work,0);
}
#[test] fn tc139_file_path_uses_existing_snapshot_write_and_independent_open(){
    let(mut k,key,_t,_)=machine();let root=reference(&mut k,key,0,None).unwrap();let b=allocate(&mut k,key,256);
    seed(&mut k,key,b,b"f");call(&mut k,key,27,19,Some(root),None,0);
    assert_eq!(call(&mut k,key,27,12,Some(root),Some(b),1),0);
    assert!(resolve(&mut k,key,root,b"f/\0").is_none());
    let scope=resolve(&mut k,key,root,b"./f\0").unwrap();let writer=reference(&mut k,key,2,Some(scope)).unwrap();
    seed(&mut k,key,b,b"abc");assert_eq!(call(&mut k,key,27,5,Some(writer),Some(b),3),3);
    let reader=reference(&mut k,key,2,Some(scope)).unwrap();assert_eq!(call(&mut k,key,27,3,Some(scope),None,0),0);
    assert_eq!(call(&mut k,key,27,4,Some(reader),Some(b),3),3);
    let c=&k.processes[key.slot].core;let mut out=[0;3];k.fabric.read_heap_bytes(c.heap_owner().unwrap(),c.agent,b,&mut out).unwrap();assert_eq!(&out,b"abc");
}

#[test]
fn tc207_realpath_crosses_a_heap_window_without_splitting_resolution() {
    let (mut k,key,_temp,allowed)=machine();
    let root=reference(&mut k,key,0,None).unwrap();
    let window=Fabric::HEAP_APPLICATION_WINDOW;
    let size=window+2;
    let s=k.guest_directories.as_mut().unwrap();
    s.binding.adapters.path_bytes=size;
    s.buffer.resize(size,0);
    let p=allocate(&mut k,key,size as u64);
    let owner=k.processes[key.slot].core.heap_owner().unwrap();
    let tail=k.fabric.scoped_pointers.add_heap_pointer(p,owner,window as i64).unwrap();
    seed(&mut k,key,p,&vec![b'/';window]);
    seed(&mut k,key,tail,b".\0");
    assert_eq!(call(&mut k,key,27,32,Some(root),Some(p),size as u64),0);
    assert_eq!(k.guest_directories.as_ref().unwrap().reply.eof,0);
    seed(&mut k,key,tail,b"x\0");
    assert_eq!(call(&mut k,key,27,32,Some(root),Some(p),size as u64),0);
    assert_eq!(k.guest_directories.as_ref().unwrap().reply.eof,1);
    assert_eq!(call(&mut k,key,27,32,Some(root),Some(p),size as u64+1),u64::MAX);
    allowed.store(false,Ordering::SeqCst);
    assert_eq!(call(&mut k,key,27,32,Some(root),Some(p),size as u64),u64::MAX);
}
