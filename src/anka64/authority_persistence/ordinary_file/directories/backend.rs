//! Local honest-filesystem durability, private directory, one nonblocking owner.
//! No automatic migration of OF128/FS129 stores or installed boot selections.
use super::*;
fn private(path:&Path,dir:bool)->Result<fs::Metadata,Error>{
    let m=fs::symlink_metadata(path).map_err(io_error)?;
    // SAFETY: geteuid has no pointer parameters.
    if m.uid()!=unsafe{libc::geteuid()} || m.permissions().mode()&0o077!=0
        || if dir{!m.is_dir()}else{!m.is_file() || m.nlink()!=1}{return Err(Error::CorruptRecord)}Ok(m)
}
fn read(dir:&Path,n:Namespace,p:Profile)->Result<State,Error>{
    let path=dir.join(HEAD);let size=usize::try_from(private(&path,false)?.len()).map_err(|_|Error::CorruptRecord)?;
    if size>p.record_bound().ok_or(Error::Capacity)?{return Err(Error::CorruptRecord)}
    let mut b=Vec::new();b.try_reserve_exact(size).map_err(|_|Error::Capacity)?;b.resize(size,0);
    OpenOptions::new().read(true).custom_flags(libc::O_NOFOLLOW).open(path).map_err(io_error)?.read_exact(&mut b).map_err(io_error)?;
    codec::decode(&b,n,p)
}
impl Store{
    fn construct(dir:PathBuf,lock:File,state:State)->Result<Self,Error>{
        let mut files=Vec::new();files.try_reserve_exact(state.profile.entries).map_err(|_|Error::Capacity)?;
        let mut pins=Vec::new();pins.try_reserve_exact(state.profile.entries).map_err(|_|Error::Capacity)?;
        for n in &state.nodes{pins.push((n.entry.id,Arc::new(())));}
        Ok(Self{dir,_lock:lock,state,binding:Arc::new(()),budget:Arc::new(()),root_pin:Arc::new(()),pins,files,poisoned:false,#[cfg(test)]cut:None})
    }
    pub(crate) fn provision(path:&Path,n:Namespace,p:Profile)->Result<Self,Error>{
        if !n.valid() || n.directory!=1 || n.object!=1 || !p.valid(){return Err(Error::InvalidRequest)}
        let parent=fs::canonicalize(path.parent().filter(|x|!x.as_os_str().is_empty()).unwrap_or(Path::new("."))).map_err(io_error)?;
        let dir=parent.join(path.file_name().ok_or(Error::InvalidRequest)?);let mut nodes=Vec::new();nodes.try_reserve_exact(p.entries).map_err(|_|Error::Capacity)?;
        let s=State{namespace:n,profile:p,sequence:1,session:1,revision:1,serial:0,high:1,work:p.work,nodes,pending:None,last:None};let b=codec::encode(&s)?;
        DirBuilder::new().mode(0o700).create(&dir).map_err(io_error)?;
        let lock=lock_file(&dir.join(LOCK),true)?;file_barrier(&lock)?;
        let mut f=OpenOptions::new().write(true).create_new(true).mode(0o600).open(dir.join(HEAD)).map_err(io_error)?;
        f.write_all(&b).map_err(io_error)?;file_barrier(&f)?;dir_barrier(&dir)?;dir_barrier(&parent)?;
        Self::construct(dir,lock,s)
    }
    pub(crate) fn open_existing(path:&Path,n:Namespace,p:Profile)->Result<Self,Error>{
        if !n.valid() || !p.valid(){return Err(Error::InvalidRequest)}
        private(path,true)?;let dir=fs::canonicalize(path).map_err(io_error)?;private(&dir.join(LOCK),false)?;
        let lock=lock_file(&dir.join(LOCK),false)?;let state=read(&dir,n,p)?;let mut s=Self::construct(dir,lock,state)?;
        let head=OpenOptions::new().read(true).write(true).custom_flags(libc::O_NOFOLLOW).open(s.dir.join(HEAD)).map_err(io_error)?;
        file_barrier(&head)?;dir_barrier(&s.dir)?;s.layout()?;s.remove_temp()?;
        // A reserved proposal was never published: consume its revision/serial,
        // preserve the no-effect receipt, and durably retire any prepared object.
        let mut next=s.state.clone();next.session=next.session.checked_add(1).ok_or(Error::Exhausted)?;
        if let Some(p)=next.pending.take(){
            next.revision=next.revision.checked_add(1).ok_or(Error::Exhausted)?;next.last=Some(p);
            if matches!(p.op,Mutation::Create(_)){next.nodes.iter_mut().find(|n|n.entry.id==p.node.id).ok_or(Error::CorruptRecord)?.phase=4;}
        }
        s.commit(next,0)?;
        while let Some(id)=s.state.nodes.iter().find(|n|n.phase==4).map(|n|n.entry.id){s.finish_delete(id)?;}
        for node in &s.state.nodes{if node.entry.kind==Kind::File{
            let f=fs129::Store::open_existing(&s.object_path(node.entry.id),s.file_namespace(node.entry.id),p.file)?;
            if f.identity().generation!=1 || f.identity().object!=node.entry.id{return Err(Error::CorruptRecord)}s.files.push((node.entry.id,f));
        }}Ok(s)
    }
    pub(super) fn object_path(&self,id:u64)->PathBuf{self.dir.join(format!("object-{id:016x}"))}
    fn layout(&self)->Result<(),Error>{
        let mut count=0;
        for x in fs::read_dir(&self.dir).map_err(io_error)?{let x=x.map_err(io_error)?;count+=1;
            if count>self.state.profile.entries+3{return Err(Error::CorruptRecord)}
            let name=x.file_name();let name=name.to_str().ok_or(Error::CorruptRecord)?;
            if matches!(name,HEAD|TEMP|LOCK){let m=private(&x.path(),false)?;if name==TEMP && m.len()>self.state.profile.record_bound().ok_or(Error::Capacity)? as u64{return Err(Error::CorruptRecord)}continue}
            let id=name.strip_prefix("object-").and_then(|n|u64::from_str_radix(n,16).ok()).ok_or(Error::CorruptRecord)?;
            if self.object_path(id)!=x.path() || self.state.node(id)?.entry.kind!=Kind::File{return Err(Error::CorruptRecord)}private(&x.path(),true)?;
        }
        for n in &self.state.nodes{if n.entry.kind==Kind::File && matches!(n.phase,1|2){private(&self.object_path(n.entry.id),true)?;}}
        Ok(())
    }
    fn remove_temp(&self)->Result<(),Error>{let p=self.dir.join(TEMP);match fs::symlink_metadata(&p){
        Ok(_)=>{private(&p,false)?;fs::remove_file(p).map_err(io_error)?;dir_barrier(&self.dir)},
        Err(e)if e.kind()==std::io::ErrorKind::NotFound=>Ok(()),Err(e)=>Err(io_error(e)),
    }}
    pub(super) fn commit(&mut self,mut next:State,kind:u8)->Result<(),Error>{
        if read(&self.dir,self.state.namespace,self.state.profile)?!=self.state{self.poisoned=true;return Err(Error::Conflict)}
        next.sequence=self.state.sequence.checked_add(1).ok_or(Error::Exhausted)?;let bytes=codec::encode(&next)?;self.poisoned=true;
        let r=(||->Result<(),Error>{self.remove_temp()?;
            let mut f=OpenOptions::new().write(true).create_new(true).mode(0o600).open(self.dir.join(TEMP)).map_err(io_error)?;
            f.write_all(&bytes).map_err(io_error)?;file_barrier(&f)?;fs::rename(self.dir.join(TEMP),self.dir.join(HEAD)).map_err(io_error)?;
            #[cfg(test)] if kind==1{self.checkpoint(Cut::PublishRenamed)?}else if kind==2{self.checkpoint(Cut::RefundRenamed)?}
            dir_barrier(&self.dir)?;file_barrier(&f)?;Ok(())})();
        if r.is_err(){return Err(Error::CommitUncertain)}self.state=next;
        #[cfg(test)] if kind==1{self.checkpoint(Cut::PublishDurable)?}
        #[cfg(not(test))] let _=kind;
        self.poisoned=false;Ok(())
    }
    // Only exact private FS129 filenames in a durably deletion-marked object.
    // Namespace lock is held throughout. A second FS custodian blocks deletion.
    fn delete_object(&mut self,id:u64)->Result<(),Error>{
        self.files.retain(|x|x.0!=id);let path=self.object_path(id);
        match fs::symlink_metadata(&path){Err(e)if e.kind()==std::io::ErrorKind::NotFound=>return dir_barrier(&self.dir),Err(e)=>return Err(io_error(e)),Ok(_)=>{}}
        private(&path,true)?;let lock_path=path.join("ordinary.lock");
        let lock=match fs::symlink_metadata(&lock_path){Ok(_)=>{private(&lock_path,false)?;Some(lock_file(&lock_path,false)?)},Err(e)if e.kind()==std::io::ErrorKind::NotFound=>None,Err(e)=>return Err(io_error(e))};
        let mut names=Vec::new();names.try_reserve_exact(self.state.profile.file.versions+3).map_err(|_|Error::Capacity)?;
        for x in fs::read_dir(&path).map_err(io_error)?{let x=x.map_err(io_error)?;
            if names.len()>=self.state.profile.file.versions+3{return Err(Error::CorruptRecord)}
            let n=x.file_name();let name=n.to_str().ok_or(Error::CorruptRecord)?;
            let payload=name.strip_prefix("snapshot-").and_then(|n|n.strip_suffix(".bytes")).and_then(|n|u64::from_str_radix(n,16).ok()).is_some_and(|id|name==format!("snapshot-{id:016x}.bytes"));
            if !matches!(name,"ordinary.lock"|"snapshots.record"|"snapshots.pending") && !payload{return Err(Error::CorruptRecord)}
            private(&x.path(),false)?;names.push(x.path());
        }
        for n in names{if n!=lock_path{fs::remove_file(n).map_err(io_error)?;}}
        dir_barrier(&path)?;if lock.is_some(){fs::remove_file(&lock_path).map_err(io_error)?;}dir_barrier(&path)?;
        fs::remove_dir(&path).map_err(io_error)?;dir_barrier(&self.dir)?;drop(lock);Ok(())
    }
    pub(super) fn finish_delete(&mut self,id:u64)->Result<(),Error>{
        let n=*self.state.node(id)?;if n.phase!=4{return Err(Error::Conflict)}self.poisoned=true;
        if n.entry.kind==Kind::File{self.delete_object(id)?;}
        #[cfg(test)] self.checkpoint(Cut::Deleted)?;
        let mut next=self.state.clone();next.nodes.retain(|n|n.entry.id!=id);
        next.revision=next.revision.checked_add(1).ok_or(Error::Exhausted)?;
        self.commit(next,2)?;self.pins.retain(|x|x.0!=id);Ok(())
    }
}
