use std::io::Read;
#[derive(Debug,Clone,Copy,PartialEq,Eq)]
pub(crate) struct LocaleLimits {
    pub instances:usize,pub handles:usize,pub name_bytes:usize,pub query_bytes:usize,
    pub table_bytes:usize,pub retained_bytes:usize,pub staging_bytes:usize,
    pub work_steps:u64,pub cleanup_steps:usize,pub default_utf8:bool,
}
impl LocaleLimits {
    pub(crate) fn parse(text:&str)->Result<Self,()> {
        let names=["version","instances","handles","name_bytes","query_bytes","table_bytes","retained_bytes","staging_bytes","work_steps","cleanup_steps"];
        let mut fields=[None;10];let mut default=None;
        for line in text.lines().map(|l|l.split('#').next().unwrap_or("").trim()).filter(|l|!l.is_empty()) {
            let (key,value)=line.split_once('=').ok_or(())?;
            if key=="default_locale" {if default.is_some(){return Err(());}default=Some(match value{"C"|"POSIX"=>false,"C.UTF-8"=>true,_=>return Err(())});continue;}
            let i=names.iter().position(|n|*n==key).ok_or(())?;
            if fields[i].is_some() || value.is_empty() || !value.bytes().all(|b|b.is_ascii_digit()){return Err(());}
            fields[i]=Some(value.parse::<usize>().map_err(|_|())?);
        }
        if fields.iter().any(Option::is_none){return Err(());}
        let [version,instances,handles,name_bytes,query_bytes,table_bytes,retained_bytes,staging_bytes,work_steps,cleanup_steps]=fields.map(Option::unwrap);
        if version!=1 || [instances,handles,name_bytes,query_bytes,table_bytes,retained_bytes,staging_bytes,work_steps,cleanup_steps].contains(&0)
            || handles.checked_mul(128).and_then(|n|n.checked_add(name_bytes.checked_mul(2)?)).and_then(|n|n.checked_add(4096)).is_none_or(|n|n>retained_bytes)
            || query_bytes.checked_mul(2).and_then(|n|n.checked_add(name_bytes)).is_none_or(|n|n>staging_bytes)
            || work_steps>i64::MAX as usize || query_bytes>i64::MAX as usize{return Err(());}
        Ok(Self{instances,handles,name_bytes,query_bytes,table_bytes,retained_bytes,staging_bytes,work_steps:work_steps as u64,cleanup_steps,default_utf8:default.ok_or(())?})
    }
    pub(crate) fn selected()->Result<Self,()> {
        if let Some(path)=std::env::var_os("ANKA_LOCALE_CONFIG") {
            if path.is_empty(){return Err(());}let mut text=String::new();std::fs::File::open(path).map_err(|_|())?.take(4097).read_to_string(&mut text).map_err(|_|())?;
            if text.len()>4096{return Err(());}Self::parse(&text)
        }else{Self::parse(include_str!("../../../../config/locale.conf"))}
    }
}

impl LocaleLimits {
    pub(crate) fn binding_words(self)->Vec<u64> {
        let mut words=vec![142,1,self.instances as u64,self.handles as u64,self.name_bytes as u64,
            self.query_bytes as u64,self.table_bytes as u64,self.retained_bytes as u64,self.staging_bytes as u64,
            self.work_steps,self.cleanup_steps as u64,self.default_utf8 as u64,super::identity::UNICODE_TABLE_BYTES as u64];
        for p in super::identity::PROFILES{words.extend(p);}words
    }
}
