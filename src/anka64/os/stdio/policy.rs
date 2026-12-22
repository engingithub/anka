use std::io::Read;
/// Indices are the TC145 library-policy query ABI, not pointer representations.
#[derive(Clone,Copy,Debug,PartialEq,Eq)]
pub(crate) struct StdioLimits { pub values:[u64;13] }
impl StdioLimits {
    pub(crate) fn parse(text:&str)->Result<Self,()> {
        let names=["version","streams","buffer","format","output","args","fields","work","retained","locks","pushback","leases","transfer","instances"];
        let mut v=[None;14];
        for line in text.lines().map(|s|s.split('#').next().unwrap_or("").trim()).filter(|s|!s.is_empty()) {
            let (k,n)=line.split_once('=').ok_or(())?;
            let i=names.iter().position(|s|*s==k).ok_or(())?;
            if v[i].is_some() || n.is_empty() || !n.bytes().all(|b|b.is_ascii_digit()){return Err(());}
            v[i]=Some(n.parse::<u64>().map_err(|_|())?);
        }
        if v.iter().any(Option::is_none){return Err(());}
        let v=v.map(Option::unwrap);
        if v[0]!=1 || v[1..].iter().any(|n|*n>isize::MAX as u64){return Err(());}
        // Zero output/buffer budgets are meaningful refusal profiles.
        if [1,3,5,6,7,8,9,10,11,12,13].iter().any(|i|v[*i]==0){return Err(());}
        let p=Self{values:v[1..].try_into().map_err(|_|())?};
        if p.registry_bytes().ok_or(())?>p.values[7]{return Err(());}
        Ok(p)
    }
    pub(crate) fn selected()->Result<Self,()> {
        match std::env::var_os("ANKA_STDIO_CONFIG") {
            Some(path)=>{let mut text=String::new();std::fs::File::open(path).map_err(|_|())?.take(4097).read_to_string(&mut text).map_err(|_|())?;
                if text.len()>4096{return Err(());}Self::parse(&text)},
            None=>Self::parse(include_str!("../../../../config/stdio.conf")),
        }
    }
    pub(super) fn registry_bytes(self)->Option<u64>{
        self.values[0].checked_add(self.values[10])?.checked_mul(std::mem::size_of::<super::Entry>() as u64)?
            .checked_add(std::mem::size_of::<super::Instance>() as u64)
    }
    pub(crate) fn binding_words(self)->Vec<u64>{[145,1].into_iter().chain(self.values).collect()}
}
