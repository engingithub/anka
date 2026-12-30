//! Trusted operator policy. Read once before a run/service; never guest input.
use super::DevelopmentRunConfig;
use std::io::Read;

impl DevelopmentRunConfig {
    pub(crate) fn trace_storage_bytes(self) -> Result<u64,String> {
        super::super::fabric::Fabric::application_trace_storage_bytes(self.trace_records)
    }
    pub fn dispatch_budget(self) -> Result<usize,String> {
        if self.quantum == 0 || self.max_rounds == 0 || self.dispatch_limit == 0 || self.socket_dispatch_limit == 0 {
            return Err("application run config: all dispatch limits must be nonzero".into());
        }
        self.quantum.checked_mul(self.max_rounds)
            .filter(|n| *n <= self.dispatch_limit)
            .ok_or_else(|| "application run config: quantum * max_rounds overflows or exceeds dispatch_limit".into())
    }

    pub fn parse(text:&str) -> Result<Self,String> {
        if text.len()>4096 {return Err("application run config exceeds 4096 bytes".into());}
        let names=["version","quantum","max_rounds","dispatch_limit","socket_dispatch_limit","virtual_limit","supervisor_stack_size","child_stack_size","trace_records"];
        let mut values=[None;9];
        for line in text.lines() {
            if line.is_empty() || line.starts_with('#') {continue;}
            let (key,value)=line.split_once('=').ok_or("application run config: expected key=unsigned_decimal")?;
            let index=names.iter().position(|name| *name==key).ok_or("application run config: unknown key")?;
            if values[index].is_some() {return Err(format!("application run config: duplicate {key}"));}
            if value.is_empty() || !value.bytes().all(|b| b.is_ascii_digit()) {
                return Err(format!("application run config: {key} must be unsigned decimal without whitespace"));
            }
            values[index]=Some(value.parse::<usize>().map_err(|_|format!("application run config: {key} overflows usize"))?);
        }
        if values[..5].iter().any(Option::is_none) {return Err("application run config: all five keys are required".into());}
        let [version,quantum,max_rounds,dispatch_limit,socket_dispatch_limit]=std::array::from_fn(|i|values[i].unwrap());
        if version!=1 {return Err("application run config: unsupported version".into());}
        let mut config=Self {quantum,max_rounds,dispatch_limit,socket_dispatch_limit,..Self::default()};
        if let Some(n)=values[5] {config.virtual_limit=n as u64;}
        if let Some(n)=values[6] {config.supervisor_stack_size=n as u64;}
        if let Some(n)=values[7] {config.child_stack_size=n as u64;}
        if let Some(n)=values[8] {config.trace_records=n;}
        if config.virtual_limit<4096 || config.virtual_limit>i64::MAX as u64 || config.virtual_limit%4096!=0
            || [config.supervisor_stack_size,config.child_stack_size].into_iter()
                .any(|n|n<4096 || n%4096!=0 || n>=config.virtual_limit) {
            return Err("application run config: invalid stack or virtual geometry".into());
        }
        config.dispatch_budget()?;
        config.trace_storage_bytes()?;
        Ok(config)
    }

    pub fn load(path:impl AsRef<std::path::Path>) -> Result<Self,String> {
        let mut bytes=Vec::new();
        std::fs::File::open(path).map_err(|e|format!("application run config: {e}"))?
            .take(4097).read_to_end(&mut bytes).map_err(|e|format!("application run config: {e}"))?;
        Self::parse(std::str::from_utf8(&bytes).map_err(|_|"application run config: expected UTF-8")?)
    }

    /// No environment selection uses the documented default policy. A bad
    /// explicit selection fails; it never falls back or retries with more work.
    pub fn from_environment() -> Result<Self,String> {
        match std::env::var_os("ANKA_APPLICATION_RUN_CONFIG") {
            None=>Ok(Self::default()),
            Some(path) if path.is_empty()=>Err("ANKA_APPLICATION_RUN_CONFIG must name a policy file".into()),
            Some(path)=>Self::load(path),
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    const PROFILE:&str=include_str!(concat!(env!("CARGO_MANIFEST_DIR"),"/config/application-run.conf"));
    #[test]
    fn tc145_application_trace_policy_is_configurable_and_checked() {
        let selected=DevelopmentRunConfig::parse(PROFILE).unwrap();
        for records in [1,37,32768] {
            let p=DevelopmentRunConfig::parse(&PROFILE.replace("trace_records=16384",&format!("trace_records={records}"))).unwrap();
            assert_eq!(p.trace_records,records);
            assert_eq!(p.trace_storage_bytes().unwrap(),
                (records*(std::mem::size_of::<crate::anka64::state::Transaction>()+32)
                    +std::mem::size_of::<crate::anka64::state::FaultRecord>()) as u64);
        }
        for value in ["0".to_string(),usize::MAX.to_string(),"-1".into(),"1.5".into()] {
            assert!(DevelopmentRunConfig::parse(&PROFILE.replace("trace_records=16384",&format!("trace_records={value}"))).is_err());
        }
        assert!(DevelopmentRunConfig::parse(&format!("{PROFILE}\ntrace_records=37\n")).is_err());
        assert_eq!(DevelopmentRunConfig::parse(&PROFILE.replace("trace_records=16384\n","")).unwrap().trace_records,selected.trace_records);
    }
    #[test]
    fn tc135_application_stack_geometry_is_configurable() {
        let text=format!("{PROFILE}\nvirtual_limit=4194304\nchild_stack_size=262144\nsupervisor_stack_size=32768\n");
        let p=DevelopmentRunConfig::parse(&text).unwrap();
        assert_eq!(p.child_stack_size,262144);assert_eq!(p.virtual_limit,4194304);
        for bad in ["child_stack_size=0","child_stack_size=4097","child_stack_size=16777216","virtual_limit=0","supervisor_stack_size=1"] {
            assert!(DevelopmentRunConfig::parse(&format!("{PROFILE}\n{bad}\n")).is_err());
        }
    }
    #[test]
    fn tc134_run_config_is_complete_strict_and_checked() {
        let p=DevelopmentRunConfig::parse(PROFILE).unwrap();
        assert_eq!(p.dispatch_budget().unwrap(),DevelopmentRunConfig::default().dispatch_budget().unwrap());
        assert_eq!(p,DevelopmentRunConfig::default());
        for text in [PROFILE.replace("version=1","version=2"),PROFILE.replace("version=1",""),
            PROFILE.replace("quantum=50000","quantum=0"),PROFILE.replace("max_rounds=40000","max_rounds=0"),
            PROFILE.replace("dispatch_limit=2000000000","dispatch_limit=0"),
            PROFILE.replace("socket_dispatch_limit=2000000","socket_dispatch_limit=0"),
            PROFILE.replace("dispatch_limit=2000000000","dispatch_limit=1999999999"),
            PROFILE.replace("version=1","unknown=1"),PROFILE.replace("version=1","version=+1"),
            PROFILE.replace("version=1","version= 1"),format!("{PROFILE}\nversion=1\n"),
            PROFILE.replace("quantum=50000",&format!("quantum={}",usize::MAX)),"#".repeat(4097)] {
            assert!(DevelopmentRunConfig::parse(&text).is_err(),"{text}");
        }
        assert!(DevelopmentRunConfig::load("/anka-no-such-profile/application-run.conf").is_err());
        let larger=PROFILE.replace("max_rounds=40000","max_rounds=80000")
            .replace("dispatch_limit=2000000000","dispatch_limit=4000000000");
        assert_eq!(DevelopmentRunConfig::parse(&larger).unwrap().dispatch_budget().unwrap(),4_000_000_000);
    }
}
