//! Selected physical geometry for the service's immutable provenance and heap.
use super::*;
const DEFAULT:&str=include_str!(concat!(env!("CARGO_MANIFEST_DIR"),"/config/compiler-service-memory.conf"));
#[derive(Clone,Copy,Debug,PartialEq,Eq)]
pub(super) struct ServiceMemory {pub pool_end:u64,pub heap_bytes:u64,pub ram:usize,pub charge:u64}
impl ServiceMemory {
    fn parse(text:&str)->Result<Self,String> {
        let names=["version","provenance_bytes","heap_bytes","reserved_bytes"];let mut v=[None;4];
        for line in text.lines(){let line=line.split('#').next().unwrap().trim();if line.is_empty(){continue;}
            let (key,value)=line.split_once('=').ok_or("service memory: expected key=decimal")?;
            let i=names.iter().position(|&n|n==key).ok_or("unknown service memory key")?;
            if v[i].is_some() || value.is_empty() || !value.bytes().all(|b|b.is_ascii_digit()){return Err("invalid service memory value".into());}
            v[i]=Some(value.parse::<u64>().map_err(|_|"service memory value overflow")?);
        }
        if v.iter().any(Option::is_none){return Err("all service memory keys required".into());}
        let [version,provenance,heap,reserved]=v.map(Option::unwrap);
        if version!=1 || [provenance,heap,reserved].iter().any(|n|*n==0 || *n%4096!=0){return Err("service memory: version=1 and positive page-aligned sizes required".into());}
        let pool_end=POOL_START.checked_add(provenance).ok_or("service provenance overflow")?;
        let ram=pool_end.checked_add(heap).and_then(|n|n.checked_add(reserved)).filter(|&n|n<=i64::MAX as u64).ok_or("service RAM overflow")?;
        let charge=ram.checked_add(6*1024*1024).ok_or("service metadata charge overflow")?;
        Ok(Self {pool_end,heap_bytes:heap,ram:usize::try_from(ram).map_err(|_|"service RAM cannot fit usize")?,charge})
    }
    pub(super) fn selected()->Result<Self,String>{
        match std::env::var_os("ANKA_COMPILER_SERVICE_MEMORY_CONFIG") {
            None=>Self::parse(DEFAULT),
            Some(p)=>Self::parse(&std::fs::read_to_string(p).map_err(|e|format!("service memory: {e}"))?),
        }
    }
}
#[cfg(test)]mod tests {
    use super::*;
    #[test]fn th141_service_memory_default_larger_selection_and_overflow(){
        let d=ServiceMemory::parse(DEFAULT).unwrap();assert_eq!(d.pool_end,0x1000000);assert_eq!(d.ram,0x4000000);assert_eq!(d.charge,70*1024*1024);
        let larger=ServiceMemory::parse(&DEFAULT.replace("12582912","25165824")).unwrap();
        assert_eq!(larger.pool_end-d.pool_end,12582912);assert_eq!(larger.ram-d.ram,12582912);
        for bad in [DEFAULT.replace("version=1","version=2"),DEFAULT.replace("12582912","0"),
            DEFAULT.replace("12582912","18446744073709547520"),DEFAULT.replace("33554432","7"),format!("{DEFAULT}\nheap_bytes=4096")]{assert!(ServiceMemory::parse(&bad).is_err());}
    }
}
