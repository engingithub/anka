use super::*;
impl Profile {
    /// Immutable resource configuration; no credentials or authorization policy.
    pub(crate) fn parse(text:&str)->Result<Self,Error>{
        if text.len()>4096{return Err(Error::InvalidRequest)}
        let keys=["handles","operations","versions","max_payload","window","owner_bytes","total_bytes","other_bytes","work"];
        let mut values=[None;9];let mut schema=false;
        for line in text.lines(){let line=line.split('#').next().unwrap_or("").trim();if line.is_empty(){continue}
            let (key,value)=line.split_once('=').ok_or(Error::InvalidRequest)?;let key=key.trim();let value=value.trim();
            if key=="profile" {if schema || value!="anka-file-snapshots-v1"{return Err(Error::InvalidRequest)}schema=true;continue}
            let i=keys.iter().position(|k|*k==key).ok_or(Error::InvalidRequest)?;
            if values[i].is_some() || value.is_empty() || !value.bytes().all(|c|c.is_ascii_digit()){return Err(Error::InvalidRequest)}
            values[i]=Some(value.parse::<u64>().map_err(|_|Error::InvalidRequest)?);
        }
        if !schema || values.iter().any(Option::is_none){return Err(Error::InvalidRequest)}
        let n=|i:usize|values[i].ok_or(Error::InvalidRequest);
        let size=|i:usize|usize::try_from(n(i)?).map_err(|_|Error::InvalidRequest);
        let p=Self{handles:size(0)?,operations:size(1)?,versions:size(2)?,max_payload:n(3)?,window:size(4)?,owner_bytes:n(5)?,total_bytes:n(6)?,other_bytes:n(7)?,work:n(8)?};
        if p.valid(){Ok(p)}else{Err(Error::InvalidRequest)}
    }
}
