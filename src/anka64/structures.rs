//! TC135 operator policy, separate from literal/frame representation limits.
use std::io::Read;
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct StructureLimits {
    pub object_bytes: usize,
    pub compiler_stack_bytes: usize,
    pub frame_bytes: usize,
    pub array_elements: usize,
    pub shape_records: usize,
    pub nesting: usize,
    pub tracked_objects: usize,
    pub tracked_bytes: usize,
    pub scratch_bytes: usize,
    pub call_depth: usize,
    pub application_live_locals: usize,
    pub compiler_live_locals: usize,
}
impl Default for StructureLimits {
    fn default() -> Self { Self::parse(include_str!(concat!(env!("CARGO_MANIFEST_DIR"), "/config/structures.conf"))).expect("checked structures policy") }
}
impl StructureLimits {
    pub fn parse(text: &str) -> Result<Self, String> {
        let names=["version","object_bytes","frame_bytes","array_elements","shape_records","nesting","tracked_objects","tracked_bytes","scratch_bytes","compiler_stack_bytes","call_depth","application_live_locals","compiler_live_locals"];
        let mut v=[None;13];
        if text.len()>4096 { return Err("structures policy exceeds 4096 bytes".into()); }
        for line in text.lines().filter(|s|!s.is_empty() && !s.starts_with('#')) {
            let (key,value)=line.split_once('=').ok_or("structures policy: expected key=value")?;
            let i=names.iter().position(|k|*k==key).ok_or("structures policy: unknown key")?;
            if v[i].is_some() || value.is_empty() || !value.bytes().all(|b|b.is_ascii_digit()) { return Err(format!("structures policy: invalid or repeated {key}")); }
            v[i]=Some(value.parse::<usize>().map_err(|_|format!("structures policy: {key} overflow"))?);
        }
        v[10].get_or_insert(128);
        v[11].get_or_insert(4096);
        v[12].get_or_insert(16384);
        if v.iter().any(Option::is_none) { return Err("structures policy: missing key".into()); }
        let [version,object_bytes,frame_bytes,array_elements,shape_records,nesting,tracked_objects,tracked_bytes,scratch_bytes,compiler_stack_bytes,call_depth,application_live_locals,compiler_live_locals]=v.map(Option::unwrap);
        if version!=1 || [object_bytes,frame_bytes,array_elements,shape_records,nesting,tracked_objects,tracked_bytes,scratch_bytes].contains(&0)
            || array_elements.checked_add(1).and_then(|n|(i64::MAX as usize).checked_div(n)).and_then(|n|n.checked_sub(15)).is_none_or(|n|object_bytes>n) || frame_bytes>131056 || array_elements>1073741823
            || shape_records>(65535-25)/24 || nesting>4096 || frame_bytes%16!=0
            || compiler_stack_bytes<4096 || compiler_stack_bytes>0x1000000 || compiler_stack_bytes%4096!=0
            || call_depth==0 || call_depth>u32::MAX as usize
            || application_live_locals==0 || application_live_locals>u32::MAX as usize
            || compiler_live_locals==0 || compiler_live_locals>u32::MAX as usize
            || tracked_bytes.checked_add(scratch_bytes).is_none()
            || tracked_bytes<object_bytes || scratch_bytes<object_bytes
            || tracked_objects.checked_mul(std::mem::size_of::<usize>()*16).and_then(|n|n.checked_add(tracked_bytes)).is_none() {
            return Err("structures policy: invalid budget or unencodable frame/array/literal geometry".into());
        }
        Ok(Self {object_bytes,compiler_stack_bytes,frame_bytes,array_elements,shape_records,nesting,tracked_objects,tracked_bytes,scratch_bytes,call_depth,application_live_locals,compiler_live_locals})
    }
    pub fn from_environment() -> Result<Self,String> {
        let Some(path)=std::env::var_os("ANKA_STRUCTURES_CONFIG") else {return Ok(Self::default());};
        if path.is_empty(){return Err("ANKA_STRUCTURES_CONFIG must name a policy file".into());}
        let mut text=String::new();
        std::fs::File::open(path).map_err(|e|e.to_string())?.take(4097).read_to_string(&mut text).map_err(|e|e.to_string())?;
        Self::parse(&text)
    }
    /// Complete selected policy, in a stable, versioned receipt order. Request
    /// profile 2 transports the first five geometry words; runtime-only budgets
    /// are bound separately in the coordinator's sealed publication evidence.
    pub(crate) fn binding_words(self)->[u64;13] {
        [1,self.object_bytes as u64,self.frame_bytes as u64,self.array_elements as u64,
            self.shape_records as u64,self.nesting as u64,self.compiler_stack_bytes as u64,
            self.tracked_objects as u64,self.tracked_bytes as u64,self.scratch_bytes as u64,
            self.call_depth as u64,self.application_live_locals as u64,self.compiler_live_locals as u64]
    }
    pub fn compiler_words(self)->[u64;5] {
        [self.object_bytes as u64,self.frame_bytes as u64,self.array_elements as u64,self.shape_records as u64,self.nesting as u64]
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    const PROFILE:&str=include_str!(concat!(env!("CARGO_MANIFEST_DIR"),"/config/structures.conf"));
    #[test]
    fn tc135_policy_is_strict_and_shared_with_compiler_headers() {
        let p=StructureLimits::parse(PROFILE).unwrap();
        assert_eq!(p.compiler_words(),[1048576,131056,65536,2048,64]);
        for text in [PROFILE.replace("version=1","version=2"),PROFILE.replace("version=1",""),
            PROFILE.replace("object_bytes=1048576","object_bytes=0"),
            PROFILE.replace("frame_bytes=131056","frame_bytes=131072"),
            PROFILE.replace("array_elements=65536","array_elements=1073741824"),
            PROFILE.replace("shape_records=2048","shape_records=2730"),
            PROFILE.replace("compiler_stack_bytes=1048576","compiler_stack_bytes=4097"),
            PROFILE.replace("tracked_bytes=16777216","tracked_bytes=1"),
            PROFILE.replace("scratch_bytes=4194304","scratch_bytes=1"),
            format!("{PROFILE}\nobject_bytes=32\n"),format!("{PROFILE}\nunknown=1\n"),
            PROFILE.replace("object_bytes=1048576",&format!("object_bytes={}",usize::MAX)),"#".repeat(4097)] {
            assert!(StructureLimits::parse(&text).is_err(),"{text}");
        }
        let larger=PROFILE.replace("object_bytes=1048576","object_bytes=2097152")
            .replace("compiler_stack_bytes=1048576","compiler_stack_bytes=2097152");
        let p=StructureLimits::parse(&larger).unwrap();
        assert_eq!(p.object_bytes,2097152);assert_eq!(p.compiler_stack_bytes,2097152);
    }
}

#[cfg(test)]
mod integration_tests {
    use super::*;
    #[test]
    fn tc135_full_policy_binding_and_optional_execution_limits() {
        let text=include_str!(concat!(env!("CARGO_MANIFEST_DIR"),"/config/structures.conf"));
        let defaults=StructureLimits::parse(text).unwrap();
        let old=text.lines().filter(|line|!line.starts_with("call_depth=")
            && !line.starts_with("application_live_locals=") && !line.starts_with("compiler_live_locals="))
            .collect::<Vec<_>>().join("\n");
        assert_eq!(StructureLimits::parse(&old).unwrap(),defaults);
        let selected=StructureLimits::parse(&text.replace("call_depth=128","call_depth=256")
            .replace("application_live_locals=4096","application_live_locals=8192")
            .replace("compiler_live_locals=16384","compiler_live_locals=32768")).unwrap();
        assert_eq!((selected.call_depth,selected.application_live_locals,selected.compiler_live_locals),(256,8192,32768));
        assert_eq!(selected.compiler_words(),defaults.compiler_words());
        assert_ne!(selected.binding_words(),defaults.binding_words());
        for key in ["call_depth","application_live_locals","compiler_live_locals"] {
            for value in ["0","4294967296","-1",""] {
                assert!(StructureLimits::parse(&format!("{old}\n{key}={value}\n")).is_err());
            }
        }
    }
}
