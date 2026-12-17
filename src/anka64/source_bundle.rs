//! PP136 immutable source bundles, explicit preprocessing policy and guest transport.
//!
//! Source-bundle names are exact, non-authoritative lookup keys.  Host paths
//! may be used to ingest development bytes, but they are discarded before a
//! bundle exists.  The host does not parse C or expand includes.
//!
//! Include expansion is performed by the ordinary Anka userspace program
//! `userspace/system/compiler/ankapp.c`:
//!
//!   exact immutable bundle -> ankapp inside Anka -> exact effective source
//!
//! Bundle members and the manifest are mapped read-only.  `ankapp` receives
//! only RW output/workspace/result transport objects and creates no authority.
//! A preprocessing failure returns before Stage 3 is invoked, so no AOM can be
//! emitted or published from a failed expansion.

use std::collections::BTreeMap;
use std::fs;
use std::io;
use std::path::Path;

use super::dev_compiler::{
    compile_c_to_aom_stage3, CompiledAomModule, DevelopmentCompileError,
};
use super::fabric::Fabric;
use super::os::{BootError, BootGrant, BootImage, BootInfo, BootMap, Kernel};
use super::placement::{
    PhysicalPlacementManager, PlacementError, VirtualLayoutBuilder,
    PLACEMENT_PAGE_SIZE,
};
use super::state::{ObjectId, ObjectKind, ObjectState, Permissions};

// Fixed transport ABI anchor; payload, workspace and execution budgets are
// selected separately. Code overlap is rejected before constructing a machine.
const ANKAPP_MANIFEST_VADDR: u64 = 0x100000;
const ANKAPP_PM_BASE: u64 = 0x10000;
const ANKAPP_TRAP_SIZE: u64 = PLACEMENT_PAGE_SIZE;

const MAN_MEMBER_COUNT: usize = 0;
const MAN_DESCRIPTOR_VADDR: usize = 8;
const MAN_ROOT_NAME_VADDR: usize = 16;
const MAN_ROOT_NAME_LEN: usize = 24;
const MAN_OUTPUT_VADDR: usize = 32;
const MAN_OUTPUT_CAPACITY: usize = 40;
const MAN_WORKSPACE_VADDR: usize = 48;
const MAN_WORKSPACE_CAPACITY: usize = 56;
const MAN_RESULT_VADDR: usize = 64;
const MAN_PREFIX_SIZE: usize = 256;
const MEMBER_DESCRIPTOR_SIZE: usize = 32;
const BINDING_DESCRIPTOR_SIZE: usize = 40;
const RESULT_SIZE: u64 = 96;
const RESULT_STATUS: u64 = 0;
const RESULT_OUTPUT_LEN: u64 = 8;
mod policy;
#[cfg(test)]
mod pp136_tests;
pub use policy::PreprocessingPolicy;
mod locations;
pub use locations::{SourceMap, SourceLocation};

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct SourceBundleMember {
    logical_name: String,
    bytes: Vec<u8>,
}

impl SourceBundleMember {
    pub fn new(logical_name: impl Into<String>, bytes: impl Into<Vec<u8>>) -> Result<Self, SourceBundleError> {
        let logical_name = logical_name.into();
        validate_logical_name(&logical_name)?;
        Ok(Self { logical_name, bytes: bytes.into() })
    }

    /// Development ingestion only.  The host pathname is consumed to obtain
    /// exact bytes and is not stored in the returned member.
    pub fn from_host_file<P: AsRef<Path>>(
        logical_name: impl Into<String>,
        host_path: P,
    ) -> Result<Self, SourceBundleError> {
        let logical_name = logical_name.into();
        validate_logical_name(&logical_name)?;
        let bytes = fs::read(host_path).map_err(|e| SourceBundleError::HostRead(e.kind()))?;
        Ok(Self { logical_name, bytes })
    }

    pub fn logical_name(&self) -> &str {
        &self.logical_name
    }

    pub fn bytes(&self) -> &[u8] {
        &self.bytes
    }
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct SourceBundle {
    root_name: String,
    members: BTreeMap<String, SourceBundleMember>,
    policy: PreprocessingPolicy,
    bindings: Vec<HeaderBinding>,
    predefines: Option<String>,
}

/// Exact authority mapping. A delimiter is ASCII quote (34) or less-than (60).
#[derive(Debug, Clone, PartialEq, Eq, PartialOrd, Ord)]
pub struct HeaderBinding {
    pub requester:String, pub delimiter:u8, pub spelling:String, pub target:String,
}

impl SourceBundle {
    pub fn new(
        root_name: impl Into<String>,
        members: impl IntoIterator<Item = SourceBundleMember>,
    ) -> Result<Self, SourceBundleError> {
        let root_name = root_name.into();
        validate_logical_name(&root_name)?;
        let mut by_name = BTreeMap::new();
        for member in members {
            let name = member.logical_name.clone();
            if by_name.insert(name.clone(), member).is_some() {
                return Err(SourceBundleError::DuplicateLogicalName(name));
            }
        }
        if by_name.is_empty() {
            return Err(SourceBundleError::EmptyBundle);
        }
        if !by_name.contains_key(&root_name) {
            return Err(SourceBundleError::RootNotFound(root_name));
        }
        let policy=PreprocessingPolicy::from_environment().map_err(SourceBundleError::Policy)?;
        if by_name.len() as u64>policy.member_count
            || (by_name.len() as u64).checked_mul(by_name.len() as u64)
                .filter(|n|*n<=policy.binding_count).is_none() {
            return Err(SourceBundleError::Policy("use explicit bindings within selected member/binding policy".into()));
        }
        // This constructor explicitly grants the established exact-name quoted
        // bundle interface. The manifest materializes every requester key; there
        // is no runtime wildcard, pathname search or implicit angle-header grant.
        let bindings=by_name.keys().flat_map(|requester|by_name.keys().map(move |name|HeaderBinding {
            requester:requester.clone(),delimiter:34,spelling:name.clone(),target:name.clone(),
        })).collect();
        let bundle=Self {root_name,members:by_name,policy,bindings,predefines:None};
        bundle.validate()?;Ok(bundle)
    }

    pub fn with_policy(mut self, policy:PreprocessingPolicy)->Result<Self,SourceBundleError> {
        self.policy=policy;self.validate()?;Ok(self)
    }
    pub fn with_bindings(mut self, mut bindings:Vec<HeaderBinding>)->Result<Self,SourceBundleError> {
        bindings.sort();self.bindings=bindings;self.validate()?;Ok(self)
    }
    pub fn with_predefines(mut self, member:impl Into<String>)->Result<Self,SourceBundleError> {
        self.predefines=Some(member.into());self.validate()?;Ok(self)
    }
    /// Construct a large or restricted bundle without first granting all pairs.
    pub fn authorized(root:impl Into<String>, members:impl IntoIterator<Item=SourceBundleMember>,
        policy:PreprocessingPolicy, mut bindings:Vec<HeaderBinding>, predefines:Option<String>)
        ->Result<Self,SourceBundleError> {
        let mut by_name=BTreeMap::new();
        for m in members {let name=m.logical_name.clone();if by_name.insert(name.clone(),m).is_some(){return Err(SourceBundleError::DuplicateLogicalName(name));}}
        bindings.sort();let bundle=Self {root_name:root.into(),members:by_name,policy,bindings,predefines};
        bundle.validate()?;Ok(bundle)
    }
    pub fn policy(&self)->PreprocessingPolicy {self.policy}
    pub fn bindings(&self)->&[HeaderBinding] {&self.bindings}
    pub fn predefines(&self)->Option<&str> {self.predefines.as_deref()}
    /// Exact publication identity, including policy, predefines and bindings.
    /// This is transport serialization only; no source syntax is interpreted.
    pub fn canonical_size(&self)->Result<usize,SourceBundleError> {
        // Construction and consuming builders validate all private fields.
        // This immutable size query must not allocate before quota admission.
        let overflow=||SourceBundleError::Policy("canonical bundle size overflow".into());
        let mut size=8usize+21*8+24;
        for s in [self.root_name.as_bytes(),self.predefines().unwrap_or("").as_bytes()] {
            size=size.checked_add(8).and_then(|n|n.checked_add(s.len())).ok_or_else(overflow)?;
        }
        for m in self.members() {
            size=size.checked_add(16).and_then(|n|n.checked_add(m.logical_name.len()))
                .and_then(|n|n.checked_add(m.bytes.len())).ok_or_else(overflow)?;
        }
        for b in &self.bindings {
            size=size.checked_add(32).and_then(|n|n.checked_add(b.requester.len()))
                .and_then(|n|n.checked_add(b.spelling.len())).and_then(|n|n.checked_add(b.target.len())).ok_or_else(overflow)?;
        }
        Ok(size)
    }
    pub fn canonical_bytes(&self)->Result<Vec<u8>,SourceBundleError> {
        let size=self.canonical_size()?;
        let mut out=Vec::new();out.try_reserve_exact(size).map_err(|e|SourceBundleError::Policy(e.to_string()))?;
        if out.capacity()>size {return Err(SourceBundleError::Policy("canonical capacity exceeds reservation".into()));}
        fn word(out:&mut Vec<u8>,n:u64){out.extend_from_slice(&n.to_le_bytes());}
        fn field(out:&mut Vec<u8>,b:&[u8]){word(out,b.len() as u64);out.extend_from_slice(b);}
        out.extend_from_slice(b"TH141B1\0");
        for n in self.policy.words(){word(&mut out,n);}
        field(&mut out,self.root_name.as_bytes());field(&mut out,self.predefines().unwrap_or("").as_bytes());
        word(&mut out,self.len() as u64);word(&mut out,self.bindings.len() as u64);word(&mut out,141);
        for m in self.members(){field(&mut out,m.logical_name.as_bytes());field(&mut out,&m.bytes);}
        for b in &self.bindings {field(&mut out,b.requester.as_bytes());word(&mut out,b.delimiter as u64);
            field(&mut out,b.spelling.as_bytes());field(&mut out,b.target.as_bytes());}
        debug_assert_eq!(out.len(),size);Ok(out)
    }
    fn validate(&self)->Result<(),SourceBundleError> {
        self.policy.validate().map_err(SourceBundleError::Policy)?;
        if self.members.is_empty(){return Err(SourceBundleError::EmptyBundle);}
        if !self.members.contains_key(&self.root_name){return Err(SourceBundleError::RootNotFound(self.root_name.clone()));}
        if self.len() as u64>self.policy.member_count || self.bindings.len() as u64>self.policy.binding_count {
            return Err(SourceBundleError::Policy("member/binding count exceeds selected policy".into()));
        }
        let mut bytes=0u64;
        for m in self.members() {
            validate_logical_name(m.logical_name())?;
            if m.logical_name.len() as u64>self.policy.name_bytes {return Err(SourceBundleError::LogicalNameTooLong);}
            bytes=bytes.checked_add(m.bytes.len() as u64).ok_or_else(||SourceBundleError::Policy("source size overflow".into()))?;
        }
        if bytes>self.policy.source_bytes{return Err(SourceBundleError::Policy("aggregate source exceeds selected policy".into()));}
        let mut keys=std::collections::BTreeSet::new();
        for b in &self.bindings {
            if !self.members.contains_key(&b.requester) || !self.members.contains_key(&b.target)
                || ![34,60].contains(&b.delimiter) || b.spelling.is_empty()
                || b.spelling.len() as u64>self.policy.name_bytes
                || b.spelling.bytes().any(|c|c==0 || c==10 || c==13 || c==b.delimiter || (b.delimiter==60 && c==62))
                || !keys.insert((&b.requester,b.delimiter,&b.spelling)) {
                return Err(SourceBundleError::HeaderBinding);
            }
        }
        if self.predefines.as_ref().is_some_and(|name|!self.members.contains_key(name)) {return Err(SourceBundleError::HeaderBinding);}
        Ok(())
    }

    pub fn root_name(&self) -> &str {
        &self.root_name
    }

    pub fn root(&self) -> &SourceBundleMember {
        self.members.get(&self.root_name).expect("validated bundle root remains present")
    }

    /// Exact-name lookup only.  There is no host path, cwd, `-I`, system
    /// include directory, or normalization fallback behind this operation.
    pub fn get(&self, logical_name: &str) -> Option<&SourceBundleMember> {
        self.members.get(logical_name)
    }

    pub fn len(&self) -> usize {
        self.members.len()
    }

    pub fn is_empty(&self) -> bool {
        self.members.is_empty()
    }

    /// Deterministic canonical enumeration independent of construction order.
    pub fn members(&self) -> impl Iterator<Item = &SourceBundleMember> {
        self.members.values()
    }
}

#[derive(Debug, PartialEq, Eq)]
pub enum SourceBundleError {
    Policy(String),
    HeaderBinding,
    EmptyBundle,
    EmptyLogicalName,
    LogicalNameTooLong,
    LogicalNameNotRepresentable,
    DuplicateLogicalName(String),
    RootNotFound(String),
    HostRead(io::ErrorKind),
}

fn validate_logical_name(name: &str) -> Result<(), SourceBundleError> {
    if name.is_empty() {
        return Err(SourceBundleError::EmptyLogicalName);
    }
    // Logical names are opaque exact bundle keys.  Restrict only the bytes the
    // first quoted-include syntax cannot represent unambiguously; do not apply
    // filesystem/path normalization semantics.
    if !name.bytes().all(|b| (33..=126).contains(&b) && b != b'"') {
        return Err(SourceBundleError::LogicalNameNotRepresentable);
    }
    Ok(())
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct PreprocessedSource {
    pub bytes: Vec<u8>,
    pub source_map: SourceMap,
    /// Ordinary userspace closure witness: only ankapp runs; it cannot spawn
    /// or execute the source it produces.
    pub process_slots_observed: usize,
}

#[derive(Debug, PartialEq, Eq)]
pub enum AnkaPreprocessError {
    #[cfg(test)]
    ExecutionDiagnostic(String),
    EmptyPreprocessorImage,
    PreprocessorImageOverlapsManifest,
    SizeOverflow,
    VirtualLayout(PlacementError),
    Placement(PlacementError),
    PhysicalExtentOutsideFabric,
    InitializationRejected,
    Boot(BootError),
    PreprocessorDidNotExit,
    GrowthPolicy,
    GrowthExhausted,
    WorkExhausted,
    StoragePolicy,
    RestrictedTransport,
    PreprocessorRejected(u64),
    InvalidResultGeometry,
    TransportObjectStateChanged,
    SourceMemberMutated,
}

#[derive(Debug, PartialEq, Eq)]
pub enum SourceBundleCompileError {
    Preprocess(AnkaPreprocessError),
    Compile(DevelopmentCompileError),
}

fn put_u64(bytes: &mut [u8], offset: usize, value: u64) {
    bytes[offset..offset + 8].copy_from_slice(&value.to_le_bytes());
}

fn read_u64_physical(fabric: &Fabric, base: u64, offset: u64) -> u64 {
    let bytes = fabric.read_physical(base + offset, 8);
    u64::from_le_bytes(bytes.try_into().expect("eight-byte ankapp result read"))
}

fn word_backing_len(len: usize) -> Result<u64, AnkaPreprocessError> {
    let n = len.max(1).checked_add(7).ok_or(AnkaPreprocessError::SizeOverflow)? & !7usize;
    u64::try_from(n).map_err(|_| AnkaPreprocessError::SizeOverflow)
}

fn allocate_placed(
    fabric: &mut Fabric,
    placement: &mut PhysicalPlacementManager,
    label: &str,
    size: u64,
) -> Result<ObjectId, AnkaPreprocessError> {
    let object = fabric.alloc_object(label, size, ObjectKind::Memory);
    match placement.allocate_and_place_object(fabric, object) {
        Ok(_) => Ok(object),
        Err(err) => {
            assert!(fabric.rollback_unpublished_object(object),
                "fresh failed ankapp transport object must rollback exactly");
            Err(AnkaPreprocessError::Placement(err))
        }
    }
}

fn initialize_exact(
    fabric: &mut Fabric,
    object: ObjectId,
    bytes: &[u8],
) -> Result<(), AnkaPreprocessError> {
    if !fabric.zero_object_extent(object) {
        return Err(AnkaPreprocessError::InitializationRejected);
    }
    if !bytes.is_empty() && !fabric.initialize_object(object, 0, bytes) {
        return Err(AnkaPreprocessError::InitializationRejected);
    }
    Ok(())
}

fn manifest_semantic_len(bundle: &SourceBundle) -> Result<usize, AnkaPreprocessError> {
    let descriptors = bundle.len().checked_mul(MEMBER_DESCRIPTOR_SIZE)
        .ok_or(AnkaPreprocessError::SizeOverflow)?;
    let names = bundle.members().try_fold(0usize, |acc, member| {
        acc.checked_add(member.logical_name().len()).ok_or(AnkaPreprocessError::SizeOverflow)
    })?;
    MAN_PREFIX_SIZE
        .checked_add(descriptors)
        .and_then(|n|n.checked_add(bundle.bindings.len().checked_mul(BINDING_DESCRIPTOR_SIZE)?))
        .and_then(|x| x.checked_add(names))
        .and_then(|x| x.checked_add(bundle.root_name().len()))
        .and_then(|x|bundle.bindings.iter().try_fold(x,|n,b|n.checked_add(b.spelling.len())))
        .ok_or(AnkaPreprocessError::SizeOverflow)
}

fn machine_geometry(image_len:u64,bundle:&SourceBundle,capacity:u64)->Result<(u64,usize),AnkaPreprocessError> {
    let p=bundle.policy;
    // The immutable bundle is already validated; this pre-admission size query
    // must not allocate a second binding-key index before shared reservation.
    p.validate().map_err(|_|AnkaPreprocessError::StoragePolicy)?;
    if capacity==0 || capacity>p.output_bytes {return Err(AnkaPreprocessError::StoragePolicy);}
    let page=|n:u64|n.checked_add(4095).map(|n|n&!4095).ok_or(AnkaPreprocessError::SizeOverflow);
    let mut pool=0u64;
    for n in [image_len,word_backing_len(manifest_semantic_len(bundle)?)?,capacity,p.workspace_bytes,p.location_records*64,p.logical_name_bytes,RESULT_SIZE]
        .into_iter().chain(bundle.members().map(|m|m.bytes.len().max(1) as u64)) {
        pool=pool.checked_add(page(n)?).ok_or(AnkaPreprocessError::SizeOverflow)?;
    }
    let ram=ANKAPP_PM_BASE.checked_add(pool).and_then(|n|n.checked_add(p.stack_bytes))
        .and_then(|n|n.checked_add(ANKAPP_TRAP_SIZE)).ok_or(AnkaPreprocessError::SizeOverflow)?;
    if ram>p.virtual_bytes {return Err(AnkaPreprocessError::StoragePolicy);}
    Ok((pool,usize::try_from(ram).map_err(|_|AnkaPreprocessError::SizeOverflow)?))
}

/// Run the real PP136 preprocessor inside Anka.
///
/// The host constructs transport objects and exact logical-name metadata only.
/// It never examines C syntax or resolves an include operand.  The returned
/// bytes are the exact effective translation-unit source emitted by `ankapp`.
pub fn run_ankapp(
    preprocessor_image: &[u8],
    bundle: &SourceBundle,
) -> Result<PreprocessedSource, AnkaPreprocessError> {
    run_ankapp_with_capacity(preprocessor_image,bundle,bundle.policy.output_bytes)
}
pub(crate) fn run_ankapp_with_capacity(preprocessor_image:&[u8],bundle:&SourceBundle,
    capacity:u64) -> Result<PreprocessedSource,AnkaPreprocessError> {
    let mut remaining=bundle.policy.dispatch_steps;
    run_ankapp_attempt(preprocessor_image,bundle,capacity,&mut remaining,&mut false)
}

// Each attempt owns an isolated software machine. Returning destroys its
// Kernel/Fabric (including partial output) before the growth driver retries.
fn run_ankapp_attempt(preprocessor_image:&[u8],bundle:&SourceBundle,capacity:u64,
    remaining:&mut u64,retryable:&mut bool) -> Result<PreprocessedSource,AnkaPreprocessError> {
    let mut semantic_remaining=bundle.policy.work_steps;
    run_ankapp_attempt_profile(preprocessor_image,bundle,capacity,remaining,retryable,false,&mut semantic_remaining)
}
fn run_ankapp_attempt_profile(preprocessor_image:&[u8],bundle:&SourceBundle,capacity:u64,
    remaining:&mut u64,retryable:&mut bool,bounded:bool,semantic_remaining:&mut u64) -> Result<PreprocessedSource,AnkaPreprocessError> {
    #[cfg(test)]
    let dispatch_before=*remaining;
    #[cfg(test)]
    let mut debug = super::execution_debug::ExecutionDebug::new("preprocess")
        .map_err(AnkaPreprocessError::ExecutionDiagnostic)?;
    *retryable=false;
    if *semantic_remaining==0 {return Err(AnkaPreprocessError::WorkExhausted);}
    let policy=bundle.policy;
    let (pool_size,ram_size)=machine_geometry(preprocessor_image.len() as u64,bundle,capacity)?;
    if preprocessor_image.is_empty() {
        return Err(AnkaPreprocessError::EmptyPreprocessorImage);
    }
    if preprocessor_image.len() as u64 > ANKAPP_MANIFEST_VADDR {
        return Err(AnkaPreprocessError::PreprocessorImageOverlapsManifest);
    }

    let manifest_len = manifest_semantic_len(bundle)?;
    let manifest_size = word_backing_len(manifest_len)?;
    let mut vlb = VirtualLayoutBuilder::after_image(
        ANKAPP_MANIFEST_VADDR,
        manifest_size,
        policy.virtual_bytes,
    ).map_err(AnkaPreprocessError::VirtualLayout)?;

    let mut member_maps = Vec::with_capacity(bundle.len());
    let mut member_backing = Vec::with_capacity(bundle.len());
    for member in bundle.members() {
        let backing = word_backing_len(member.bytes().len())?;
        member_backing.push(backing);
        member_maps.push(vlb.reserve(backing).map_err(AnkaPreprocessError::VirtualLayout)?);
    }
    // The byte engine performs aligned word read/modify/write. Pad backing and
    // grants, while keeping the exact selected byte capacity in the manifest.
    let output_backing=word_backing_len(usize::try_from(capacity).map_err(|_|AnkaPreprocessError::SizeOverflow)?)?;
    let output_map = vlb.reserve(output_backing)
        .map_err(AnkaPreprocessError::VirtualLayout)?;
    let workspace_map = vlb.reserve(policy.workspace_bytes)
        .map_err(AnkaPreprocessError::VirtualLayout)?;
    let locations_map=vlb.reserve(policy.location_records*64).map_err(AnkaPreprocessError::VirtualLayout)?;
    let names_map=vlb.reserve(word_backing_len(policy.logical_name_bytes as usize)?).map_err(AnkaPreprocessError::VirtualLayout)?;
    let result_map = vlb.reserve(RESULT_SIZE)
        .map_err(AnkaPreprocessError::VirtualLayout)?;
    let stack_map = vlb.reserve(policy.stack_bytes)
        .map_err(AnkaPreprocessError::VirtualLayout)?;
    let trap_map = vlb.reserve(ANKAPP_TRAP_SIZE)
        .map_err(AnkaPreprocessError::VirtualLayout)?;

    let mut manifest = vec![0u8; usize::try_from(manifest_size).map_err(|_| AnkaPreprocessError::SizeOverflow)?];
    let descriptor_vaddr = ANKAPP_MANIFEST_VADDR + MAN_PREFIX_SIZE as u64;
    let names_offset = MAN_PREFIX_SIZE
        .checked_add(bundle.len().checked_mul(MEMBER_DESCRIPTOR_SIZE)
            .ok_or(AnkaPreprocessError::SizeOverflow)?)
        .and_then(|n|n.checked_add(bundle.bindings.len().checked_mul(BINDING_DESCRIPTOR_SIZE)?))
        .ok_or(AnkaPreprocessError::SizeOverflow)?;
    let mut name_cursor = names_offset;

    put_u64(&mut manifest, MAN_MEMBER_COUNT, bundle.len() as u64);
    put_u64(&mut manifest, MAN_DESCRIPTOR_VADDR, descriptor_vaddr);
    put_u64(&mut manifest, MAN_OUTPUT_VADDR, output_map.base);
    put_u64(&mut manifest, MAN_OUTPUT_CAPACITY, capacity);
    put_u64(&mut manifest, MAN_WORKSPACE_VADDR, workspace_map.base);
    put_u64(&mut manifest, MAN_WORKSPACE_CAPACITY, policy.workspace_bytes);
    put_u64(&mut manifest, MAN_RESULT_VADDR, result_map.base);
    for (at,n) in [(72,141),(80,policy.source_bytes),(88,policy.token_bytes),(96,policy.macro_count),
        (104,policy.parameter_count),(112,policy.include_depth),(120,policy.conditional_depth),
        (128,policy.expansion_depth),(136,*semantic_remaining),(168,policy.name_bytes),(176,policy.member_count),
        (184,policy.logical_name_bytes),(192,policy.location_records),(200,locations_map.base),(208,names_map.base)] {
        put_u64(&mut manifest,at,n);
    }
    let member_index:BTreeMap<&str,u64>=bundle.members().enumerate()
        .map(|(i,m)|(m.logical_name(),i as u64)).collect();
    put_u64(&mut manifest,160,bundle.predefines().map(|name|member_index[name]+1).unwrap_or(0));
    let bindings_offset=MAN_PREFIX_SIZE+bundle.len()*MEMBER_DESCRIPTOR_SIZE;
    put_u64(&mut manifest,144,ANKAPP_MANIFEST_VADDR+bindings_offset as u64);
    put_u64(&mut manifest,152,bundle.bindings.len() as u64);

    for (index, (member, map)) in bundle.members().zip(member_maps.iter()).enumerate() {
        let desc = MAN_PREFIX_SIZE + index * MEMBER_DESCRIPTOR_SIZE;
        let name_vaddr = ANKAPP_MANIFEST_VADDR + name_cursor as u64;
        put_u64(&mut manifest, desc, map.base);
        put_u64(&mut manifest, desc + 8, member.bytes().len() as u64);
        put_u64(&mut manifest, desc + 16, name_vaddr);
        put_u64(&mut manifest, desc + 24, member.logical_name().len() as u64);
        let end = name_cursor + member.logical_name().len();
        manifest[name_cursor..end].copy_from_slice(member.logical_name().as_bytes());
        name_cursor = end;
    }
    let root_vaddr = ANKAPP_MANIFEST_VADDR + name_cursor as u64;
    let root_end = name_cursor + bundle.root_name().len();
    manifest[name_cursor..root_end].copy_from_slice(bundle.root_name().as_bytes());
    put_u64(&mut manifest, MAN_ROOT_NAME_VADDR, root_vaddr);
    put_u64(&mut manifest, MAN_ROOT_NAME_LEN, bundle.root_name().len() as u64);
    name_cursor=root_end;
    for (index,b) in bundle.bindings.iter().enumerate() {
        let at=bindings_offset+index*BINDING_DESCRIPTOR_SIZE;
        for (offset,value) in [(0,member_index[b.requester.as_str()]),(8,b.delimiter as u64),
            (16,ANKAPP_MANIFEST_VADDR+name_cursor as u64),(24,b.spelling.len() as u64),
            (32,member_index[b.target.as_str()])] {put_u64(&mut manifest,at+offset,value);}
        let end=name_cursor+b.spelling.len();manifest[name_cursor..end].copy_from_slice(b.spelling.as_bytes());name_cursor=end;
    }
    debug_assert_eq!(name_cursor,manifest_len);

    let mut fabric = if bounded {Fabric::with_preprocessor_storage(ram_size)
        .map_err(|_|AnkaPreprocessError::StoragePolicy)?} else {Fabric::new(ram_size)};
    let mut placement = PhysicalPlacementManager::new(ANKAPP_PM_BASE, pool_size)
        .map_err(AnkaPreprocessError::Placement)?;

    let code_obj = allocate_placed(&mut fabric, &mut placement, "ankapp-code", preprocessor_image.len() as u64)?;
    let manifest_obj = allocate_placed(&mut fabric, &mut placement, "ankapp-manifest", manifest_size)?;
    let output_obj = allocate_placed(&mut fabric, &mut placement, "ankapp-output", output_backing)?;
    let workspace_obj = allocate_placed(&mut fabric, &mut placement, "ankapp-workspace", policy.workspace_bytes)?;
    let locations_obj=allocate_placed(&mut fabric,&mut placement,"ankapp-locations",policy.location_records*64)?;
    let names_obj=allocate_placed(&mut fabric,&mut placement,"ankapp-names",word_backing_len(policy.logical_name_bytes as usize)?)?;
    let result_obj = allocate_placed(&mut fabric, &mut placement, "ankapp-result", RESULT_SIZE)?;
    let mut member_objects = Vec::with_capacity(bundle.len());
    for (index, backing) in member_backing.iter().copied().enumerate() {
        member_objects.push(allocate_placed(
            &mut fabric,
            &mut placement,
            &format!("ankapp-source-{index}"),
            backing,
        )?);
    }

    let pool_end = placement.pool().end().ok_or(AnkaPreprocessError::PhysicalExtentOutsideFabric)?;
    let mem_size = u64::try_from(fabric.mem_size()).map_err(|_| AnkaPreprocessError::SizeOverflow)?;
    if pool_end > mem_size {
        return Err(AnkaPreprocessError::PhysicalExtentOutsideFabric);
    }
    for object in std::iter::once(code_obj)
        .chain(std::iter::once(manifest_obj))
        .chain(std::iter::once(output_obj))
        .chain(std::iter::once(workspace_obj))
        .chain([locations_obj,names_obj])
        .chain(std::iter::once(result_obj))
        .chain(member_objects.iter().copied())
    {
        let extent = placement.allocated_extent(object)
            .ok_or(AnkaPreprocessError::PhysicalExtentOutsideFabric)?;
        if extent.end().map(|end| end <= mem_size) != Some(true) {
            return Err(AnkaPreprocessError::PhysicalExtentOutsideFabric);
        }
    }

    initialize_exact(&mut fabric, code_obj, preprocessor_image)?;
    assert!(fabric.seal_object(code_obj), "ankapp executable must seal exactly once");
    initialize_exact(&mut fabric, manifest_obj, &manifest)?;
    assert!(fabric.seal_object(manifest_obj), "source-bundle manifest must be immutable");
    initialize_exact(&mut fabric, output_obj, &[])?;
    initialize_exact(&mut fabric, workspace_obj, &[])?;
    initialize_exact(&mut fabric, result_obj, &[])?;
    initialize_exact(&mut fabric, locations_obj, &[])?;
    initialize_exact(&mut fabric, names_obj, &[])?;
    for ((object, member), _backing) in member_objects.iter().copied()
        .zip(bundle.members())
        .zip(member_backing.iter())
    {
        initialize_exact(&mut fabric, object, member.bytes())?;
        assert!(fabric.seal_object(object), "source-bundle member must be immutable");
    }

    let manifest_phys = placement.allocated_extent(manifest_obj)
        .expect("placed manifest remains PM-owned").base;
    let output_phys = placement.allocated_extent(output_obj)
        .expect("placed output remains PM-owned").base;
    let result_phys = placement.allocated_extent(result_obj)
        .expect("placed result remains PM-owned").base;
    let locations_phys=placement.allocated_extent(locations_obj).unwrap().base;
    let names_phys=placement.allocated_extent(names_obj).unwrap().base;
    let member_phys: Vec<u64> = member_objects.iter().map(|object| {
        placement.allocated_extent(*object).expect("placed source remains PM-owned").base
    }).collect();

    let mut grants = vec![
        BootGrant { obj: manifest_obj, offset: 0, size: manifest_size, perms: Permissions::READ },
        BootGrant { obj: output_obj, offset: 0, size: output_backing, perms: Permissions::RW },
        BootGrant { obj: workspace_obj, offset: 0, size: policy.workspace_bytes, perms: Permissions::RW },
        BootGrant { obj: locations_obj, offset:0, size:policy.location_records*64, perms:Permissions::RW },
        BootGrant { obj: names_obj, offset:0, size:word_backing_len(policy.logical_name_bytes as usize)?, perms:Permissions::RW },
        BootGrant { obj: result_obj, offset: 0, size: RESULT_SIZE, perms: Permissions::RW },
    ];
    let mut maps = vec![
        BootMap { vaddr: ANKAPP_MANIFEST_VADDR, size: manifest_size, obj: manifest_obj, obj_offset: 0 },
        BootMap { vaddr: output_map.base, size: output_backing, obj: output_obj, obj_offset: 0 },
        BootMap { vaddr: workspace_map.base, size: policy.workspace_bytes, obj: workspace_obj, obj_offset: 0 },
        BootMap { vaddr: locations_map.base,size:policy.location_records*64,obj:locations_obj,obj_offset:0 },
        BootMap { vaddr: names_map.base,size:word_backing_len(policy.logical_name_bytes as usize)?,obj:names_obj,obj_offset:0 },
        BootMap { vaddr: result_map.base, size: RESULT_SIZE, obj: result_obj, obj_offset: 0 },
    ];
    for (((object, map), backing), _member) in member_objects.iter()
        .zip(member_maps.iter())
        .zip(member_backing.iter())
        .zip(bundle.members())
    {
        grants.push(BootGrant { obj: *object, offset: 0, size: *backing, perms: Permissions::READ });
        maps.push(BootMap { vaddr: map.base, size: *backing, obj: *object, obj_offset: 0 });
    }

    let info = BootInfo {
        image: BootImage {
            obj: code_obj,
            code_offset: 0,
            code_size: preprocessor_image.len() as u64,
            entry: 0,
            lit_start: 0,
        },
        grants,
        maps,
        code_vaddr: 0,
        stack_vaddr: stack_map.base,
        stack_size: stack_map.size,
        trap_vaddr: trap_map.base,
    };

    let hwm = fabric.physical_high_watermark()
        .ok_or(AnkaPreprocessError::PhysicalExtentOutsideFabric)?;
    let kernel_base = pool_end.max(hwm);
    let dynamic = stack_map.size.checked_add(trap_map.size)
        .ok_or(AnkaPreprocessError::SizeOverflow)?;
    if kernel_base.checked_add(dynamic).filter(|end| *end <= mem_size).is_none() {
        return Err(AnkaPreprocessError::PhysicalExtentOutsideFabric);
    }

    let mut kernel = Kernel::new(fabric);
    kernel.next_phys = kernel_base;
    kernel.boot(&info).map_err(AnkaPreprocessError::Boot)?;
    kernel.prepare_preprocessor_transport_with_limits(policy.call_depth as usize,policy.trace_slice as usize)
        .map_err(|_|AnkaPreprocessError::RestrictedTransport)?;
    #[cfg(test)]
    let mut debug_rounds = 0usize;
    loop {
        let quantum=growth::take_selected_quantum(remaining,policy.quantum)?;
        {
            let mut left=quantum;
            while left>0 && !kernel.processes[0].exited() {
                let n=left.min(policy.trace_slice as usize);
                kernel.run_preprocessor_slice_with_limits(n,policy.call_depth as usize,policy.trace_slice as usize)
                    .map_err(|_|if bounded {AnkaPreprocessError::RestrictedTransport} else {AnkaPreprocessError::PreprocessorDidNotExit})?;
                left-=n;
            }
        }
        #[cfg(test)]
        {
            debug_rounds += 1;
            debug.check(&kernel, debug_rounds, || format!("quantum={quantum} dispatch_remaining={remaining} capacity={capacity} policy={policy:?}"))
                .map_err(AnkaPreprocessError::ExecutionDiagnostic)?;
        }
        if kernel.processes.len()!=1 || !kernel.fabric.discard_completed_compiler_trace() {
            return Err(AnkaPreprocessError::TransportObjectStateChanged);
        }
        if kernel.processes.first().is_some_and(|p| p.exited()) {break;}
    }

    let init = kernel.processes.get(0).ok_or(AnkaPreprocessError::PreprocessorDidNotExit)?;
    if !init.exited() {
        return Err(AnkaPreprocessError::PreprocessorDidNotExit);
    }
    let status = read_u64_physical(&kernel.fabric, result_phys, RESULT_STATUS);
    let exit_code=init.exit_code;
    let ordinary=matches!(init.result,Some(super::os::ProcessResult::Exited(_)));
    if !ordinary {return Err(AnkaPreprocessError::PreprocessorDidNotExit);}

    for object in [output_obj, workspace_obj, result_obj, locations_obj, names_obj] {
        if kernel.fabric.objects.get(&object).map(|o| o.state) != Some(ObjectState::Active) {
            return Err(AnkaPreprocessError::TransportObjectStateChanged);
        }
    }
    if kernel.fabric.objects.get(&manifest_obj).map(|o| o.state) != Some(ObjectState::Sealed) {
        return Err(AnkaPreprocessError::TransportObjectStateChanged);
    }
    let manifest_now = kernel.fabric.read_physical(manifest_phys, manifest_size);
    if manifest_now != manifest.as_slice() {
        return Err(AnkaPreprocessError::TransportObjectStateChanged);
    }
    for (((phys, object), member), _backing) in member_phys.iter()
        .zip(member_objects.iter())
        .zip(bundle.members())
        .zip(member_backing.iter())
    {
        if kernel.fabric.objects.get(object).map(|o| o.state) != Some(ObjectState::Sealed) {
            return Err(AnkaPreprocessError::SourceMemberMutated);
        }
        let now = kernel.fabric.read_physical(*phys, member.bytes().len() as u64);
        if now != member.bytes() {
            return Err(AnkaPreprocessError::SourceMemberMutated);
        }
    }

    let output_len = read_u64_physical(&kernel.fabric, result_phys, RESULT_OUTPUT_LEN);
    if output_len > capacity {
        return Err(AnkaPreprocessError::InvalidResultGeometry);
    }
    let semantic_used=read_u64_physical(&kernel.fabric,result_phys,32);
    if semantic_used>*semantic_remaining || read_u64_physical(&kernel.fabric,result_phys,40)>policy.workspace_bytes {
        return Err(AnkaPreprocessError::InvalidResultGeometry);
    }
    *semantic_remaining-=semantic_used;
    #[cfg(test)]
    eprintln!("PP136 attempt: status={status} capacity={capacity} output={output_len} dispatched={} dispatch_remaining={} semantic_work={semantic_used} semantic_remaining={} workspace_peak={}",
        dispatch_before-*remaining,*remaining,*semantic_remaining,
        read_u64_physical(&kernel.fabric,result_phys,40));
    if exit_code != 0 || status != 0 {
        #[cfg(test)]
        eprintln!("PP136 rejected: status={status} exit={exit_code} member={} physical_offset={} work={} workspace_peak={} partial_bytes={output_len}",
            read_u64_physical(&kernel.fabric,result_phys,16) as i64,
            read_u64_physical(&kernel.fabric,result_phys,24),read_u64_physical(&kernel.fabric,result_phys,32),
            read_u64_physical(&kernel.fabric,result_phys,40));
        #[cfg(test)] {
            let line=read_u64_physical(&kernel.fabric,result_phys,72);
            let at=read_u64_physical(&kernel.fabric,result_phys,80);
            let len=read_u64_physical(&kernel.fabric,result_phys,88);
            if line>0 && at<=policy.logical_name_bytes && len<=policy.logical_name_bytes-at {
                eprintln!("TH141 diagnostic: presumed_name={:?} presumed_line={line}; physical member/offset above remain authoritative",
                    String::from_utf8_lossy(kernel.fabric.read_physical(names_phys+at,len)));
            }
        }
        // Only an ordinary matching capacity exit with full output and verified
        // immutable transport can authorize growth. No fault/syntax retry.
        *retryable=growth::capacity_reply(ordinary,exit_code,status,output_len,capacity);
        return Err(AnkaPreprocessError::PreprocessorRejected(
            if status!=0 {status} else {exit_code}));
    }
    let count=read_u64_physical(&kernel.fabric,result_phys,48);
    let names_len=read_u64_physical(&kernel.fabric,result_phys,56);
    if count>policy.location_records || names_len>policy.logical_name_bytes {
        return Err(AnkaPreprocessError::InvalidResultGeometry);
    }
    let bytes = kernel.fabric.read_physical(output_phys, output_len).to_vec();
    let source_map=SourceMap::from_parts(bundle,&bytes,
        kernel.fabric.read_physical(locations_phys,count*64),kernel.fabric.read_physical(names_phys,names_len))?;
    Ok(PreprocessedSource {
        bytes, source_map,
        process_slots_observed: kernel.processes.len(),
    })
}

/// Phase-10.5 convenience path: run include preprocessing inside Anka, then
/// feed only the resulting exact bytes to the existing Stage-3 compiler.
/// Preprocessing failure returns before Stage 3 can emit an AOM.
pub fn compile_source_bundle_to_aom_stage3(
    preprocessor_image: &[u8],
    stage3_compiler_image: &[u8],
    bundle: &SourceBundle,
) -> Result<CompiledAomModule, SourceBundleCompileError> {
    let effective = run_ankapp(preprocessor_image, bundle)
        .map_err(SourceBundleCompileError::Preprocess)?;
    compile_c_to_aom_stage3(stage3_compiler_image, &effective.bytes)
        .map_err(SourceBundleCompileError::Compile)
}

pub(crate) mod storage;
mod growth;
pub(crate) use growth::run_ankapp_growing_accounted;
pub use growth::{PreprocessGrowthPolicy,PreprocessGrowthResult,run_ankapp_growing};
