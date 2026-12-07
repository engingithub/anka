//! Private local filesystem adapter. No NFS/SMB, hostile host or rollback claim.
use super::*;
fn private(path:&Path,directory:bool)->Result<fs::Metadata,Error> {
    let m=fs::symlink_metadata(path).map_err(io_error)?;
    // SAFETY: geteuid has no pointer arguments or preconditions.
    if m.uid()!=unsafe {libc::geteuid()} || m.permissions().mode()&0o077!=0
        || if directory {!m.file_type().is_dir()} else {!m.file_type().is_file() || m.nlink()!=1} {return Err(Error::CorruptRecord)}
    Ok(m)
}
fn read_record(dir:&Path,n:Namespace,l:Limits)->Result<Snapshot,Error> {
    let path=dir.join(HEAD);
    if private(&path,false)?.len()!=RECORD_BYTES as u64 {return Err(Error::CorruptRecord)}
    let mut b=[0u8;RECORD_BYTES];
    OpenOptions::new().read(true).custom_flags(libc::O_NOFOLLOW).open(path).map_err(io_error)?.read_exact(&mut b).map_err(io_error)?;
    codec::decode(&b,n,l)
}
fn version(serial:u64)->String {format!("version-{serial:016x}.bytes")}
impl OrdinaryFileStore {
    /// Trusted namespace provisioning, never an ordinary guest operation.
    /// Parent must exist; any existing destination (including partial) is refused.
    pub(crate) fn provision(path:&Path,namespace:Namespace,limits:Limits)->Result<Self,Error> {
        if !namespace.valid() || !limits.valid() {return Err(Error::InvalidRequest)}
        let parent=path.parent().filter(|p|!p.as_os_str().is_empty()).unwrap_or(Path::new("."));
        let parent=fs::canonicalize(parent).map_err(io_error)?;
        let name=path.file_name().ok_or(Error::InvalidRequest)?;let dir=parent.join(name);
        DirBuilder::new().mode(0o700).create(&dir).map_err(io_error)?;
        let lock=lock_file(&dir.join(LOCK),true)?;file_barrier(&lock)?;
        let state=Snapshot{namespace,limits,sequence:1,session:1,high:0,remaining:limits.work,
            used:limits.service().ok_or(Error::Capacity)?,file:None,last:None,pending:None};
        let bytes=codec::encode(&state)?;
        let mut f=OpenOptions::new().write(true).create_new(true).mode(0o600).open(dir.join(HEAD)).map_err(io_error)?;
        f.write_all(&bytes).map_err(io_error)?;file_barrier(&f)?;dir_barrier(&dir)?;dir_barrier(&parent)?;
        Ok(Self{dir,_lock:lock,binding:std::sync::Arc::new(()),state,opened:None,handle_high:0,poisoned:false,#[cfg(test)]cut:None})
    }
    pub(crate) fn open_existing(path:&Path,namespace:Namespace,limits:Limits)->Result<Self,Error> {
        Self::open_inner(path,namespace,limits,#[cfg(test)] None)
    }
    pub(super) fn open_inner(path:&Path,namespace:Namespace,limits:Limits,#[cfg(test)] cut:Option<Cut>)->Result<Self,Error> {
        if !namespace.valid() || !limits.valid() {return Err(Error::InvalidRequest)}
        private(path,true)?;let dir=fs::canonicalize(path).map_err(io_error)?;
        private(&dir.join(LOCK),false)?;let lock=lock_file(&dir.join(LOCK),false)?;
        let state=read_record(&dir,namespace,limits)?;
        let mut s=Self{dir,_lock:lock,binding:std::sync::Arc::new(()),state,opened:None,handle_high:0,poisoned:false,#[cfg(test)]cut};
        // Settle and validate the selected head before deleting any private stage.
        let head=OpenOptions::new().read(true).write(true).custom_flags(libc::O_NOFOLLOW).open(s.dir.join(HEAD)).map_err(io_error)?;
        file_barrier(&head)?;dir_barrier(&s.dir)?;s.layout()?;s.verify_selected()?;
        s.remove_temp()?;
        if let Some(p)=s.state.pending.clone() {
            s.poisoned=true;
            let candidate=s.dir.join(version(p.request));
            match fs::symlink_metadata(&candidate) {
                Ok(_)=>{private(&candidate,false)?;fs::remove_file(&candidate).map_err(io_error)?;},
                Err(e) if e.kind()==std::io::ErrorKind::NotFound=>{},
                Err(e)=>return Err(io_error(e)),
            }
            dir_barrier(&s.dir)?;
            #[cfg(test)] s.checkpoint(Cut::RecoveryDeleted)?;
            let mut next=s.state.clone();next.pending=None;
            next.used=next.used.checked_sub(limits.charge(p.length).ok_or(Error::CorruptRecord)?).ok_or(Error::CorruptRecord)?;
            next.last=Some(Last{kind:p.kind,committed:false,request:p.request,caller:p.caller,
                expected:p.expected,offset:p.offset,count:p.count,revision:p.expected,name:p.name});
            s.commit(next,false)?;
        }
        let mut next=s.state.clone();next.session=next.session.checked_add(1).ok_or(Error::Exhausted)?;
        s.commit(next,false)?;Ok(s)
    }
    fn layout(&self)->Result<(),Error> {
        let l=self.state.limits;let mut used=l.service().ok_or(Error::CorruptRecord)?;
        if let Some(p)=&self.state.pending {used=used.checked_add(l.charge(p.length).ok_or(Error::CorruptRecord)?).ok_or(Error::CorruptRecord)?;}
        let mut entries=0u64;
        for entry in fs::read_dir(&self.dir).map_err(io_error)? {
            let entry=entry.map_err(io_error)?;entries=entries.checked_add(1).ok_or(Error::CorruptRecord)?;
            if entries>l.max_versions.saturating_add(3) {return Err(Error::CorruptRecord)}
            let name=entry.file_name();let name=name.to_str().ok_or(Error::CorruptRecord)?;
            let m=private(&entry.path(),false)?;
            if matches!(name,HEAD|LOCK) {continue}
            if name==TEMP {if m.len()>RECORD_BYTES as u64 {return Err(Error::CorruptRecord)}continue}
            let serial=name.strip_prefix("version-").and_then(|n|n.strip_suffix(".bytes"))
                .and_then(|n|u64::from_str_radix(n,16).ok()).ok_or(Error::CorruptRecord)?;
            if serial==0 || serial>self.state.high || name!=version(serial) {return Err(Error::CorruptRecord)}
            if let Some(p)=self.state.pending.as_ref().filter(|p|p.request==serial) {
                if m.len()>p.length {return Err(Error::CorruptRecord)}
            } else {used=used.checked_add(l.charge(m.len()).ok_or(Error::CorruptRecord)?).ok_or(Error::CorruptRecord)?;}
        }
        if used!=self.state.used {return Err(Error::CorruptRecord)}Ok(())
    }
    fn remove_temp(&self)->Result<(),Error> {
        let p=self.dir.join(TEMP);
        match fs::symlink_metadata(&p) {
            Ok(_)=>{private(&p,false)?;fs::remove_file(p).map_err(io_error)?;dir_barrier(&self.dir)},
            Err(e) if e.kind()==std::io::ErrorKind::NotFound=>Ok(()),Err(e)=>Err(io_error(e)),
        }
    }
    pub(super) fn commit(&mut self,mut next:Snapshot,publishing:bool)->Result<(),Error> {
        if read_record(&self.dir,self.state.namespace,self.state.limits)?!=self.state {self.poisoned=true;return Err(Error::Conflict)}
        next.sequence=self.state.sequence.checked_add(1).ok_or(Error::Exhausted)?;
        let bytes=codec::encode(&next)?;self.poisoned=true;
        // Once a write begins, any I/O failure is uncertain; reopening resolves it.
        let result=(||->Result<(),Error>{
            self.remove_temp()?;
            let mut f=OpenOptions::new().write(true).create_new(true).mode(0o600).open(self.dir.join(TEMP)).map_err(io_error)?;
            f.write_all(&bytes).map_err(io_error)?;file_barrier(&f)?;
            fs::rename(self.dir.join(TEMP),self.dir.join(HEAD)).map_err(io_error)?;
            #[cfg(test)] if publishing {self.checkpoint(Cut::PublishRenamed)?;}
            dir_barrier(&self.dir)?;file_barrier(&f)?;Ok(())
        })();
        result.map_err(|_|Error::CommitUncertain)?;self.state=next;
        #[cfg(test)] if publishing {self.checkpoint(Cut::PublishDurable)?;}
        #[cfg(not(test))] let _=publishing;
        self.poisoned=false;Ok(())
    }
    pub(super) fn buffer(&self,n:usize)->Result<Vec<u8>,Error> {
        if n as u64>self.state.limits.window {return Err(Error::Capacity)}
        let mut b=Vec::new();b.try_reserve_exact(n).map_err(|_|Error::Capacity)?;b.resize(n,0);Ok(b)
    }
    pub(super) fn new_payload(&self,serial:u64)->Result<File,Error> {
        OpenOptions::new().read(true).write(true).create_new(true).mode(0o600).open(self.dir.join(version(serial))).map_err(io_error)
    }
    pub(super) fn payload(&self,serial:u64)->Result<File,Error> {
        let p=self.dir.join(version(serial));private(&p,false)?;
        OpenOptions::new().read(true).custom_flags(libc::O_NOFOLLOW).open(p).map_err(io_error)
    }
    pub(super) fn payload_checksum(&self,serial:u64,length:u64)->Result<u64,Error> {
        let mut f=self.payload(serial)?;
        if f.metadata().map_err(io_error)?.len()!=length {return Err(Error::CorruptRecord)}
        let mut buffer=self.buffer(self.state.limits.window as usize)?;let mut left=length;let mut crc=0;
        while left>0 {let n=left.min(buffer.len() as u64) as usize;
            f.read_exact(&mut buffer[..n]).map_err(io_error)?;crc=checksum_extend(crc,&buffer[..n]);left-=n as u64;}
        Ok(crc)
    }
    pub(super) fn verify_selected(&self)->Result<(),Error> {
        if let Some(m)=&self.state.file {
            if self.payload_checksum(m.serial,m.length)?!=m.crc {return Err(Error::CorruptRecord)}
        }Ok(())
    }
}
