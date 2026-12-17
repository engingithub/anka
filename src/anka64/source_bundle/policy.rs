//! PP136: one immutable, explicit preprocessing policy per source bundle.
use super::*;

const DEFAULT: &str = include_str!(concat!(env!("CARGO_MANIFEST_DIR"), "/config/preprocessing.conf"));
const KEYS: [&str;21] = ["source_bytes", "output_bytes", "workspace_bytes", "token_bytes",
    "macro_count", "parameter_count", "include_depth", "conditional_depth", "expansion_depth",
    "work_steps", "member_count", "name_bytes", "stack_bytes", "virtual_bytes", "quantum",
    "dispatch_steps", "binding_count", "call_depth", "trace_slice", "logical_name_bytes", "location_records"];

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct PreprocessingPolicy {
    pub source_bytes:u64, pub output_bytes:u64, pub workspace_bytes:u64, pub token_bytes:u64,
    pub macro_count:u64, pub parameter_count:u64, pub include_depth:u64, pub conditional_depth:u64,
    pub expansion_depth:u64, pub work_steps:u64, pub member_count:u64, pub name_bytes:u64,
    pub stack_bytes:u64, pub virtual_bytes:u64, pub quantum:u64, pub dispatch_steps:u64,
    pub binding_count:u64, pub call_depth:u64, pub trace_slice:u64,
    pub logical_name_bytes:u64, pub location_records:u64,
}
impl Default for PreprocessingPolicy {
    fn default()->Self {Self::parse(DEFAULT).expect("valid checked-in preprocessing policy")}
}
impl PreprocessingPolicy {
    pub fn words(self)->[u64;21] {
        [self.source_bytes,self.output_bytes,self.workspace_bytes,self.token_bytes,self.macro_count,
         self.parameter_count,self.include_depth,self.conditional_depth,self.expansion_depth,self.work_steps,
         self.member_count,self.name_bytes,self.stack_bytes,self.virtual_bytes,self.quantum,self.dispatch_steps,
         self.binding_count,self.call_depth,self.trace_slice,self.logical_name_bytes,self.location_records]
    }
    fn from_words(w:[u64;21])->Result<Self,String> {
        let p=Self {source_bytes:w[0],output_bytes:w[1],workspace_bytes:w[2],token_bytes:w[3],
            macro_count:w[4],parameter_count:w[5],include_depth:w[6],conditional_depth:w[7],
            expansion_depth:w[8],work_steps:w[9],member_count:w[10],name_bytes:w[11],stack_bytes:w[12],
            virtual_bytes:w[13],quantum:w[14],dispatch_steps:w[15],binding_count:w[16],
            call_depth:w[17],trace_slice:w[18],logical_name_bytes:w[19],location_records:w[20]};
        p.validate()?;Ok(p)
    }
    pub fn validate(self)->Result<(),String> {
        for (key,n) in KEYS.into_iter().zip(self.words()) {
            if n==0 || n>i64::MAX as u64 || usize::try_from(n).is_err() {
                return Err(format!("preprocessing {key}: positive representable value required"));
            }
        }
        // These are representability/reservation constraints, not default caps.
        if self.workspace_bytes<512 || self.workspace_bytes%8!=0 || self.stack_bytes%4096!=0
            || self.virtual_bytes%4096!=0 || self.workspace_bytes>self.virtual_bytes
            || self.output_bytes>self.virtual_bytes || self.stack_bytes>self.virtual_bytes
            || self.logical_name_bytes>self.virtual_bytes
            || self.location_records>(i64::MAX as u64)/64
            || self.location_records.checked_mul(64).is_none_or(|n|n>self.virtual_bytes)
            || self.source_bytes>(i64::MAX as u64-8)/8
            || self.macro_count>(self.workspace_bytes-512)/16
            || self.conditional_depth>self.workspace_bytes/32
            || self.parameter_count>(self.workspace_bytes/16).saturating_sub(1)
            || self.member_count>self.workspace_bytes/32
            || self.trace_slice>usize::MAX as u64/4096
            || self.call_depth>usize::MAX as u64/4096 {
            return Err("preprocessing policy cannot represent or reserve selected geometry".into());
        }
        Ok(())
    }
    pub fn parse(text:&str)->Result<Self,String> {
        let mut words=[None;21];
        for line in text.lines() {
            let line=line.split('#').next().unwrap().trim();if line.is_empty(){continue;}
            let (key,value)=line.split_once('=').ok_or("preprocessing policy: expected key=decimal")?;
            let i=KEYS.iter().position(|k|*k==key).ok_or_else(||format!("unknown preprocessing key {key}"))?;
            if words[i].is_some() || value.is_empty() || !value.bytes().all(|b|b.is_ascii_digit()) {
                return Err(format!("duplicate or invalid preprocessing value: {key}"));
            }
            words[i]=Some(value.parse::<u64>().map_err(|_|format!("preprocessing {key} overflow"))?);
        }
        if words.iter().any(Option::is_none){return Err("all preprocessing policy keys are required".into());}
        Self::from_words(words.map(Option::unwrap))
    }
    pub fn from_environment()->Result<Self,String> {
        let p=match std::env::var_os("ANKA_PREPROCESSING_CONFIG") {
            None=>Self::default(),
            Some(path)=>Self::parse(&fs::read_to_string(path).map_err(|e|format!("preprocessing policy: {e}"))?)?,
        };
        let mut words=p.words();
        for (i,key) in KEYS.iter().enumerate() {
            let env=format!("ANKA_PP_{}",key.to_ascii_uppercase());
            if let Some(value)=std::env::var_os(&env) {
                let value=value.to_str().ok_or_else(||format!("{env}: expected decimal"))?;
                if value.is_empty() || !value.bytes().all(|b|b.is_ascii_digit()) {return Err(format!("{env}: expected decimal"));}
                words[i]=value.parse().map_err(|_|format!("{env}: overflow"))?;
            }
        }
        Self::from_words(words)
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn pp136_policy_is_explicit_validated_and_has_no_old_source_ceiling() {
        let p=PreprocessingPolicy::default();assert!(p.source_bytes>65536);
        let mut q=p;q.include_depth=512;q.output_bytes=16*1024*1024;q.dispatch_steps=3_000_000_000;
        assert!(q.validate().is_ok());assert_ne!(p.words(),q.words());
        for bad in [DEFAULT.replace("include_depth=128","include_depth=0"),
            format!("{DEFAULT}\ninclude_depth=128"),format!("{DEFAULT}\nunknown=1"),
            DEFAULT.replace("include_depth=128","include_depth=-1")] {
            assert!(PreprocessingPolicy::parse(&bad).is_err());
        }
    }
}
