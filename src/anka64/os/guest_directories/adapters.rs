//! TC139 paths and independent streams over the existing DR132 store.
//! No host path lookup, replacement rename, truncate, or append emulation.
use super::*;
use std::{io::Read,sync::Arc};

#[derive(Clone,Copy,Debug,PartialEq,Eq)]
pub(crate) struct AdapterProfile {
    pub path_bytes:usize,pub path_depth:usize,pub paths:usize,
    pub directory_streams:usize,pub work:u64,
}
impl AdapterProfile {
    pub(crate) fn parse(text:&str)->Result<Self,Error> {
        let names=["version","path_bytes","path_depth","paths","directory_streams","work"];
        let mut values=[None;6];
        for line in text.lines().map(|l|l.split('#').next().unwrap_or("").trim()).filter(|l|!l.is_empty()) {
            let(k,v)=line.split_once('=').ok_or(Error::InvalidRequest)?;
            let i=names.iter().position(|n|*n==k).ok_or(Error::InvalidRequest)?;
            if values[i].is_some() || v.is_empty() || !v.bytes().all(|c|c.is_ascii_digit()){return Err(Error::InvalidRequest)}
            values[i]=Some(v.parse::<u64>().map_err(|_|Error::Capacity)?);
        }
        if values.iter().any(Option::is_none){return Err(Error::InvalidRequest)}
        let [version,bytes,depth,paths,streams,work]=values.map(Option::unwrap);
        if version!=1 || [bytes,depth,paths,streams,work].contains(&0){return Err(Error::InvalidRequest)}
        let p=Self{path_bytes:usize::try_from(bytes).map_err(|_|Error::Capacity)?,
            path_depth:usize::try_from(depth).map_err(|_|Error::Capacity)?,
            paths:usize::try_from(paths).map_err(|_|Error::Capacity)?,
            directory_streams:usize::try_from(streams).map_err(|_|Error::Capacity)?,work};
        p.storage_bytes()?;Ok(p)
    }
    pub(super) fn storage_bytes(self)->Result<u64,Error> {
        // Staging and a simultaneous candidate plus all admitted path slots. Arc clones retain
        // the same backend capability and pin; they do not grant new rights.
        let chain=self.path_depth.checked_add(1).and_then(|n|n.checked_mul(std::mem::size_of::<Arc<dr::Capability>>())).ok_or(Error::Capacity)?;
        let bytes=self.paths.checked_add(2).and_then(|n|n.checked_mul(chain.checked_add(std::mem::size_of::<ResolvedPath>())?))
            .and_then(|n|n.checked_add(self.path_bytes.checked_mul(2)?)).ok_or(Error::Capacity)?;
        u64::try_from(bytes).map_err(|_|Error::Capacity)
    }
    pub(crate) fn selected()->Result<Self,Error> {
        if let Some(path)=std::env::var_os("ANKA_NANO_ADAPTERS_CONFIG") {
            let mut text=String::new();std::fs::File::open(path).map_err(|_|Error::InvalidRequest)?
                .take(4097).read_to_string(&mut text).map_err(|_|Error::InvalidRequest)?;
            if text.len()>4096{return Err(Error::InvalidRequest)}Self::parse(&text)
        }else{Self::parse(include_str!("../../../../config/nano-adapters.conf"))}
    }
}
pub(super) struct ResolvedPath {pub(super) chain:Vec<Arc<dr::Capability>>,pub(super) revision:u64}
impl Service {
    pub(super) fn adapter_spend(&mut self)->Result<(),Error> {
        self.adapter_work=self.adapter_work.checked_sub(1).ok_or(Error::Capacity)?;Ok(())
    }
    pub(super) fn resolve_path(&mut self,i:usize,path:&[u8])->Result<ResolvedPath,Error> {
        self.resolve_path_inner(i,path,false)?.ok_or(Error::Conflict)
    }
    pub(super) fn resolve_metadata_path(&mut self,i:usize,path:&[u8])->Result<Option<ResolvedPath>,Error>{
        self.resolve_path_inner(i,path,true)
    }
    fn resolve_path_inner(&mut self,i:usize,path:&[u8],metadata:bool)->Result<Option<ResolvedPath>,Error>{
        self.adapter_spend()?;
        if path.len()<2 || path.len()>self.binding.adapters.path_bytes || path.last()!=Some(&0)
            || path[..path.len()-1].contains(&0){return Err(Error::InvalidRequest)}
        let bytes=&path[..path.len()-1];let revision=self.binding.store.revision()?;
        let limit=self.binding.adapters.path_depth.min(self.binding.store.profile().depth);
        let mut chain=Vec::new();chain.try_reserve_exact(limit.checked_add(1).ok_or(Error::Capacity)?).map_err(|_|Error::Capacity)?;
        if bytes[0]==b'/' || self.slots[i].pointer==self.root {
            let root=self.slot(self.root)?;let Resource::Scope(c)=&self.slots[root].resource else{return Err(Error::Authority)};
            chain.push(c.clone());
        }else{
            let saved=self.slots[i].path.as_ref().ok_or(Error::Authority)?;
            if saved.revision!=revision || saved.chain.len()>limit+1{return Err(Error::Conflict)}
            chain.extend(saved.chain.iter().cloned());
        }
        let mut components=bytes.split(|&c|c==b'/').filter(|s|!s.is_empty()).peekable();
        while let Some(component)=components.next() {
            self.adapter_spend()?;
            let parent=chain.last().ok_or(Error::Authority)?;
            self.binding.store.check_directory(parent,self.actor,dr::LOOKUP,&mut self.binding.evidence)?;
            if self.binding.store.revision()?!=revision{return Err(Error::Conflict)}
            if component==b"." {continue}
            if component==b".." {if chain.len()>1{chain.pop();}continue}
            if chain.len()>limit{return Err(Error::Capacity)}
            if metadata && (components.peek().is_none() ||
                self.binding.store.lookup(parent,component,self.actor,&mut self.binding.evidence)?.is_none()){
                // Only a currently authorized STAT lookup can report missing,
                // including an absent intermediate component.
                if self.binding.store.stat(parent,component,self.actor,&mut self.binding.evidence)?.is_none(){
                    if self.binding.store.revision()?!=revision{return Err(Error::Conflict)}
                    return Ok(None)
                }
            }
            let child=self.binding.store.descend(parent,component,self.binding.rights,self.actor,&mut self.binding.evidence)?;
            if self.binding.store.revision()?!=revision{return Err(Error::Conflict)}
            chain.push(Arc::new(child));
        }
        let last=chain.last().ok_or(Error::Authority)?;
        if bytes.last()==Some(&b'/') {
            self.binding.store.check_directory(last,self.actor,dr::LOOKUP,&mut self.binding.evidence)?;
        }
        if self.binding.store.revision()?!=revision{return Err(Error::Conflict)}
        Ok(Some(ResolvedPath{chain,revision}))
    }
}
