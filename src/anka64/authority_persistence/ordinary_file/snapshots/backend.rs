//! Trusted local filesystem persistence. Exclusive custodian and durable catalog
//! precede deletion. A missing payload is acceptable only with retained deletion
//! intent (or an interrupted private reservation), never for a published version.
use super::*;
fn private(path:&Path,directory:bool)->Result<fs::Metadata,Error>{
    let m=fs::symlink_metadata(path).map_err(io_error)?;
    // SAFETY: geteuid has no pointer arguments or preconditions.
    if m.uid()!=unsafe {libc::geteuid()} || m.permissions().mode()&0o077!=0
        || if directory {!m.file_type().is_dir()} else {!m.file_type().is_file() || m.nlink()!=1} {return Err(Error::CorruptRecord)}Ok(m)
}
fn filename(id:u64)->String{format!("snapshot-{id:016x}.bytes")}
fn read_record(dir:&Path,n:Namespace,p:Profile)->Result<State,Error>{
    let path=dir.join(HEAD);let size=p.record_bytes().ok_or(Error::Capacity)?;
    if private(&path,false)?.len()!=size as u64 {return Err(Error::CorruptRecord)}
    let mut b=Vec::new();b.try_reserve_exact(size).map_err(|_|Error::Capacity)?;b.resize(size,0);
    OpenOptions::new().read(true).custom_flags(libc::O_NOFOLLOW).open(path).map_err(io_error)?.read_exact(&mut b).map_err(io_error)?;
    codec::decode(&b,n,p)
}
fn slots<T>(n:usize)->Result<Vec<Option<T>>,Error>{let mut v=Vec::new();v.try_reserve_exact(n).map_err(|_|Error::Capacity)?;v.resize_with(n,||None);Ok(v)}
impl Store {
    pub(crate) fn provision(path:&Path,namespace:Namespace,profile:Profile)->Result<Self,Error>{
        if !namespace.valid() || !profile.valid(){return Err(Error::InvalidRequest)}
        let handles=slots(profile.handles)?;let flights=slots(profile.operations)?;
        let parent=fs::canonicalize(path.parent().filter(|p|!p.as_os_str().is_empty()).unwrap_or(Path::new("."))).map_err(io_error)?;
        let dir=parent.join(path.file_name().ok_or(Error::InvalidRequest)?);
        let state=State{namespace,profile,sequence:1,session:1,high:0,read_high:0,remaining:profile.work,
            used:profile.service().ok_or(Error::Capacity)?,name:String::new(),head:0,versions:Vec::new(),last:None,pending:None};
        let bytes=codec::encode(&state)?;
        DirBuilder::new().mode(0o700).create(&dir).map_err(io_error)?;
        let lock=lock_file(&dir.join(LOCK),true)?;file_barrier(&lock)?;
        let mut file=OpenOptions::new().write(true).create_new(true).mode(0o600).open(dir.join(HEAD)).map_err(io_error)?;
        file.write_all(&bytes).map_err(io_error)?;file_barrier(&file)?;dir_barrier(&dir)?;dir_barrier(&parent)?;
        Ok(Self{dir,_lock:lock,binding:Arc::new(()),state,handles,flights,handle_high:0,poisoned:false,#[cfg(test)]cut:None})
    }
    pub(crate) fn open_existing(path:&Path,n:Namespace,p:Profile)->Result<Self,Error>{Self::open_inner(path,n,p,#[cfg(test)]None)}
    pub(super) fn open_inner(path:&Path,n:Namespace,p:Profile,#[cfg(test)]cut:Option<Cut>)->Result<Self,Error>{
        if !n.valid() || !p.valid(){return Err(Error::InvalidRequest)}
        let handles=slots(p.handles)?;let flights=slots(p.operations)?;
        private(path,true)?;let dir=fs::canonicalize(path).map_err(io_error)?;
        private(&dir.join(LOCK),false)?;let lock=lock_file(&dir.join(LOCK),false)?;let state=read_record(&dir,n,p)?;
        let mut s=Self{dir,_lock:lock,binding:Arc::new(()),state,handles,flights,handle_high:0,poisoned:false,#[cfg(test)]cut};
        let head=OpenOptions::new().read(true).write(true).custom_flags(libc::O_NOFOLLOW).open(s.dir.join(HEAD)).map_err(io_error)?;
        file_barrier(&head)?;dir_barrier(&s.dir)?;s.layout()?;
        if s.state.head!=0 {s.verify(s.version(s.state.head)?)?;}
        s.remove_temp()?;
        // Opening owns the backend lock and no worker survives this Store. New
        // instance binding fences even a ticket held across dropping the old Store.
        let mut next=s.state.clone();next.session=next.session.checked_add(1).ok_or(Error::Exhausted)?;
        if let Some(m)=next.pending.take(){
            next.versions.iter_mut().find(|v|v.id==m.request).ok_or(Error::CorruptRecord)?.phase=3;
            next.last=Some(Mutation{committed:false,..m});
        }
        s.commit(next,Commit::Ordinary)?;
        while let Some(v)=s.state.versions.iter().find(|v|v.phase==3).copied(){s.poisoned=true;s.finish_delete(v.id)?;}
        Ok(s)
    }
    fn layout(&self)->Result<(),Error>{
        let mut entries=0usize;
        for entry in fs::read_dir(&self.dir).map_err(io_error)?{
            let entry=entry.map_err(io_error)?;entries=entries.checked_add(1).ok_or(Error::CorruptRecord)?;
            if entries>self.state.profile.versions.checked_add(3).ok_or(Error::CorruptRecord)? {return Err(Error::CorruptRecord)}
            let name=entry.file_name();let name=name.to_str().ok_or(Error::CorruptRecord)?;let m=private(&entry.path(),false)?;
            if matches!(name,HEAD|LOCK){continue}
            if name==TEMP {if m.len()>self.state.profile.record_bytes().ok_or(Error::CorruptRecord)? as u64 {return Err(Error::CorruptRecord)}continue}
            let id=name.strip_prefix("snapshot-").and_then(|n|n.strip_suffix(".bytes")).and_then(|n|u64::from_str_radix(n,16).ok()).ok_or(Error::CorruptRecord)?;
            if name!=filename(id){return Err(Error::CorruptRecord)}let v=self.version(id)?;
            if (v.phase==1 && m.len()!=v.length) || (v.phase!=1 && m.len()>v.length){return Err(Error::CorruptRecord)}
        }
        for v in &self.state.versions {
            match fs::symlink_metadata(self.dir.join(filename(v.id))) {
                Ok(_)=>{private(&self.dir.join(filename(v.id)),false)?;},
                Err(e) if e.kind()==std::io::ErrorKind::NotFound && v.phase!=1=>{},
                Err(e)=>return Err(io_error(e)),
            }
        }Ok(())
    }
    fn remove_temp(&self)->Result<(),Error>{let p=self.dir.join(TEMP);match fs::symlink_metadata(&p){
        Ok(_)=>{private(&p,false)?;fs::remove_file(p).map_err(io_error)?;dir_barrier(&self.dir)},
        Err(e) if e.kind()==std::io::ErrorKind::NotFound=>Ok(()),Err(e)=>Err(io_error(e)),
    }}
    pub(super) fn commit(&mut self,mut next:State,kind:Commit)->Result<(),Error>{
        if read_record(&self.dir,self.state.namespace,self.state.profile)?!=self.state {self.poisoned=true;return Err(Error::Conflict)}
        next.sequence=self.state.sequence.checked_add(1).ok_or(Error::Exhausted)?;let bytes=codec::encode(&next)?;self.poisoned=true;
        let result=(||->Result<(),Error>{
            self.remove_temp()?;let mut f=OpenOptions::new().write(true).create_new(true).mode(0o600).open(self.dir.join(TEMP)).map_err(io_error)?;
            f.write_all(&bytes).map_err(io_error)?;file_barrier(&f)?;fs::rename(self.dir.join(TEMP),self.dir.join(HEAD)).map_err(io_error)?;
            #[cfg(test)] match kind {Commit::Publish=>self.checkpoint(Cut::PublishRenamed)?,Commit::Refund=>self.checkpoint(Cut::RefundRenamed)?,_=>{}}
            dir_barrier(&self.dir)?;file_barrier(&f)?;Ok(())
        })();
        result.map_err(|_|Error::CommitUncertain)?;self.state=next;
        #[cfg(test)] match kind {Commit::Publish=>self.checkpoint(Cut::PublishDurable)?,Commit::Refund=>self.checkpoint(Cut::RefundDurable)?,_=>{}}
        #[cfg(not(test))] let _=kind;
        self.poisoned=false;Ok(())
    }
    pub(super) fn buffer(&self,n:usize)->Result<Vec<u8>,Error>{
        if n>self.state.profile.window{return Err(Error::Capacity)}let mut b=Vec::new();b.try_reserve_exact(n).map_err(|_|Error::Capacity)?;b.resize(n,0);Ok(b)
    }
    pub(super) fn payload(&self,id:u64)->Result<File,Error>{let p=self.dir.join(filename(id));private(&p,false)?;OpenOptions::new().read(true).custom_flags(libc::O_NOFOLLOW).open(p).map_err(io_error)}
    pub(super) fn new_payload(&self,id:u64)->Result<File,Error>{OpenOptions::new().read(true).write(true).create_new(true).mode(0o600).open(self.dir.join(filename(id))).map_err(io_error)}
    pub(super) fn payload_checksum(&self,id:u64,length:u64)->Result<u64,Error>{
        let mut f=self.payload(id)?;if f.metadata().map_err(io_error)?.len()!=length{return Err(Error::CorruptRecord)}
        let mut b=self.buffer(self.state.profile.window)?;let mut left=length;let mut crc=0;
        while left>0{let n=left.min(b.len() as u64) as usize;f.read_exact(&mut b[..n]).map_err(io_error)?;crc=checksum_extend(crc,&b[..n]);left-=n as u64;}Ok(crc)
    }
    pub(super) fn verify(&self,v:Version)->Result<(),Error>{if v.phase!=1 || self.payload_checksum(v.id,v.length)?!=v.crc{Err(Error::CorruptRecord)}else{Ok(())}}
    pub(super) fn finish_delete(&mut self,id:u64)->Result<(),Error>{
        let v=self.version(id)?;if v.phase!=3 || id==self.state.head || self.pins(id)!=0{return Err(Error::Conflict)}
        self.poisoned=true;let path=self.dir.join(filename(id));
        match fs::symlink_metadata(&path){
            Ok(_)=>{private(&path,false)?;fs::remove_file(&path).map_err(io_error)?;},
            Err(e) if e.kind()==std::io::ErrorKind::NotFound=>{},Err(e)=>return Err(io_error(e)),
        }
        dir_barrier(&self.dir)?;
        #[cfg(test)] self.checkpoint(Cut::Deleted)?;
        // The durable deletion intent still carries the charge if this commit fails.
        let mut n=self.state.clone();n.versions.retain(|v|v.id!=id);
        n.used=n.used.checked_sub(n.profile.charge(v.length).ok_or(Error::CorruptRecord)?).ok_or(Error::CorruptRecord)?;
        self.commit(n,Commit::Refund)
    }
}
