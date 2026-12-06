//! TC126 operator-selected service ceilings. Configuration grants no authority.
use super::registry_config::CompilerRegistryConfig;
use crate::anka64::scoped_pointers::heap::StorageAllowance;
use std::io::Read;

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub(crate) struct CompilerStorageProfile {
    compiler_owner_bytes:u64,
    custodian:StorageAllowance,
    global_bytes:u64,
}
impl Default for CompilerStorageProfile {
    fn default()->Self {Self::new(256<<20,256<<20,256<<20,256<<20,512<<20).unwrap()}
}
impl CompilerStorageProfile {
    pub(crate) fn new(compiler:u64,owner:u64,retained:u64,transient:u64,global:u64)->Result<Self,String> {
        if [compiler,owner,retained,transient,global].iter().any(|n|*n==0 || *n%4096!=0 || *n>4294967296)
            || compiler>global || owner>global {
            return Err("storage profile: page-aligned nonzero byte ceilings must be <= 4294967296; owner ceilings must fit global_bytes".into());
        }
        let custodian=StorageAllowance::new(owner,retained,transient)
            .map_err(|_|"storage profile: retained_bytes and transient_bytes must each fit custodian_owner_bytes")?;
        Ok(Self{compiler_owner_bytes:compiler,custodian,global_bytes:global})
    }
    pub(crate) fn compiler_owner_bytes(self)->u64 {self.compiler_owner_bytes}
    pub(crate) fn custodian(self)->StorageAllowance {self.custodian}
    pub(crate) fn global_bytes(self)->u64 {self.global_bytes}
    pub(crate) fn with_global(self,global:u64)->Result<Self,String> {
        Self::new(self.compiler_owner_bytes,self.custodian.total(),self.custodian.retained(),self.custodian.transient(),global)
    }
    pub(crate) fn validate_registry(self,registry:CompilerRegistryConfig)->Result<(),String> {
        registry.validate_service()?;
        if registry.limits().global_bytes!=self.global_bytes {return Err("storage profile/global registry ceiling mismatch".into());}
        Ok(())
    }
    pub(crate) fn load(path:&str)->Result<Self,String> {
        let mut bytes=Vec::new();
        std::fs::File::open(path).map_err(|e|format!("storage profile: {e}"))?
            .take(4097).read_to_end(&mut bytes).map_err(|e|format!("storage profile: {e}"))?;
        let text=std::str::from_utf8(&bytes).map_err(|_|"storage profile: expected UTF-8")?;
        Self::parse(text)
    }
    pub(crate) fn parse(text:&str)->Result<Self,String> {
        if text.len()>4096 {return Err("storage profile exceeds 4096 bytes".into());}
        let names=["version","compiler_owner_bytes","custodian_owner_bytes","retained_bytes","transient_bytes","global_bytes"];
        let mut values=[None;6];
        for line in text.lines() {
            if line.is_empty() || line.starts_with('#') {continue;}
            let (key,value)=line.split_once('=').ok_or("storage profile: expected key=unsigned_decimal")?;
            let index=names.iter().position(|name|*name==key).ok_or("storage profile: unknown key")?;
            if values[index].is_some(){return Err(format!("storage profile: duplicate {key}"));}
            if value.is_empty() || !value.bytes().all(|b|b.is_ascii_digit()) {return Err(format!("storage profile: {key} must be unsigned decimal without whitespace"));}
            values[index]=Some(value.parse::<u64>().map_err(|_|format!("storage profile: {key} overflows u64"))?);
        }
        if values.iter().any(Option::is_none){return Err("storage profile: all six keys are required".into());}
        let [version,compiler,owner,retained,transient,global]=values.map(Option::unwrap);
        if version!=1 {return Err("storage profile: unsupported version".into());}
        Self::new(compiler,owner,retained,transient,global)
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    const PROFILE:&str=include_str!(concat!(env!("CARGO_MANIFEST_DIR"),"/config/compiler-storage-large.conf"));
    #[test]
    fn tc126_storage_profile_parser_is_strict_and_complete() {
        let p=CompilerStorageProfile::parse(PROFILE).unwrap();
        assert_eq!(p,CompilerStorageProfile::new(256<<20,512<<20,384<<20,256<<20,1024<<20).unwrap());
        for text in [PROFILE.replace("version=1","version=2"),PROFILE.replace("version=1","version=+1"),
            PROFILE.replace("version=1","version= 1"),PROFILE.replace("version=1","unknown=1"),
            PROFILE.replace("version=1","version=18446744073709551616"),PROFILE.replace("version=1",""),
            format!("{PROFILE}\nversion=1\n"),"#".repeat(4097)] {
            assert!(CompilerStorageProfile::parse(&text).is_err(),"{text}");
        }
        assert!(CompilerStorageProfile::load("/anka-no-such-profile/config").is_err());
    }
    #[test]
    fn tc126_storage_profile_validation_and_explicit_registry_binding() {
        for values in [(0,8192,4096,4096,16384),(4097,8192,4096,4096,16384),
            (4096,4096,8192,4096,16384),(4096,4096,4096,8192,16384),
            (16384,8192,8192,8192,8192),(4096,16384,4096,4096,8192),
            (4096,4096,4096,4096,4294971392)] {
            assert!(CompilerStorageProfile::new(values.0,values.1,values.2,values.3,values.4).is_err());
        }
        // Class maxima may overlap, but the common owner total still governs every reservation.
        assert!(CompilerStorageProfile::new(8192,8192,8192,8192,16384).is_ok());
        let d=CompilerStorageProfile::default();
        assert!(d.validate_registry(CompilerRegistryConfig::service()).is_ok());
        assert!(d.validate_registry(CompilerRegistryConfig::new(36864,4096,1024<<20).unwrap()).is_err());
    }
}
