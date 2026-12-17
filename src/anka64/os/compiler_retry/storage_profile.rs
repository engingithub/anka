//! TC126 operator-selected service ceilings. Configuration grants no authority.
use super::registry_config::CompilerRegistryConfig;
use crate::anka64::scoped_pointers::heap::StorageAllowance;
use std::io::Read;
use std::path::Path;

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
    /// Selection happens before realm construction; an explicit bad path never
    /// falls back to the default and a live account is never reconfigured.
    pub(crate) fn from_environment()->Result<Self,String> {
        let path=std::env::var_os("ANKA_COMPILER_STORAGE_CONFIG");
        Self::from_path(path.as_deref().map(Path::new))
    }
    fn from_path(path:Option<&Path>)->Result<Self,String> {
        match path {Some(path)=>Self::load(path),None=>Ok(Self::default())}
    }
    pub(crate) fn load(path:impl AsRef<Path>)->Result<Self,String> {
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
    #[test]
    fn th141_storage_selection_preserves_defaults_and_explicit_files() {
        assert_eq!(CompilerStorageProfile::from_path(None).unwrap(),CompilerStorageProfile::default());
        let path=Path::new(concat!(env!("CARGO_MANIFEST_DIR"),"/config/compiler-storage-large.conf"));
        assert_eq!(CompilerStorageProfile::from_path(Some(path)).unwrap(),CompilerStorageProfile::parse(PROFILE).unwrap());
        assert!(CompilerStorageProfile::from_path(Some(Path::new(""))).is_err());
        assert!(CompilerStorageProfile::from_path(Some(Path::new("/anka-no-such-profile/config"))).is_err());
        let bad=Path::new(concat!(env!("CARGO_MANIFEST_DIR"),"/config/compiler-service-memory.conf"));
        assert!(CompilerStorageProfile::from_path(Some(bad)).is_err());
    }
    #[test]
    fn th141_storage_observed_combined_peak_and_exact_page_boundary() {
        use crate::anka64::scoped_pointers::{ScopedPointers,heap::{AllocationOwner,RegistryLimits,HeapError,Resource,StorageClass}};
        use crate::anka64::state::{ProcessKey,DomainId};
        // Exact laptop failure, not a new production capacity or estimate of RSS.
        let retained=127_348_736u64;
        let requested=145_546_551u64;
        let rounded=145_547_264u64;
        let exact=retained+rounded;
        let large=CompilerStorageProfile::parse(PROFILE).unwrap();
        for (profile,admitted) in [(CompilerStorageProfile::default(),false),
            (CompilerStorageProfile::new(256<<20,exact,exact,exact,512<<20).unwrap(),true),
            (CompilerStorageProfile::new(256<<20,exact-4096,exact-4096,exact-4096,512<<20).unwrap(),false),
            (large,true)] {
            let mut r=ScopedPointers::with_limits(RegistryLimits{slots:32,scopes:32,owners:4,cleanup:16,
                global_bytes:profile.global_bytes()}).unwrap();
            let owner=AllocationOwner{process:ProcessKey{slot:1,generation:0},context:1,domain:DomainId(1)};
            let a=r.admit_owner_with_storage(owner,profile.custodian()).unwrap();
            let initial=r.total_reserved_bytes();
            let held=r.reserve_host_storage(a,retained,r.revision()).unwrap();
            let before=r.storage_usage(a).unwrap();let revision=r.revision();
            let result=r.reserve_transient_host_storage(a,requested,revision);
            assert_eq!(result.is_ok(),admitted);
            match result {
                Ok(transient)=>{
                    let u=r.storage_usage(a).unwrap();
                    assert_eq!(u.owner_used,exact);assert_eq!(u.transient_used,rounded);
                    r.release_host_storage(transient).unwrap();
                    assert!(r.release_host_storage(transient).is_err(),"duplicate release must not refund twice");
                },
                Err(HeapError::StorageDenied(d))=>{
                    assert_eq!(d.resource,Resource::OwnerBytes);assert_eq!(d.class,StorageClass::Transient);
                    assert_eq!(d.requested_bytes,requested);assert_eq!(d.rounded_bytes,rounded);
                    assert_eq!(d.usage,before);assert_eq!(r.revision(),revision);
                },
                other=>panic!("unexpected accounting result: {other:?}"),
            }
            assert_eq!(r.storage_usage(a).unwrap(),before);
            r.release_host_storage(held).unwrap();assert_eq!(r.total_reserved_bytes(),initial);
        }
    }
}
