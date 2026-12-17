//! Conservative shared quota for the explicitly bounded preprocessor profile.
//! This accounts retained Rust payload/capacity, not allocator RSS or OS pages.
use super::*;
pub(crate) const FIXED_METADATA:u64=4*1024*1024;
pub(crate) const MEMBER_METADATA:u64=65536;

pub(crate) fn charge(image:&[u8],bundle:&SourceBundle,policy:PreprocessGrowthPolicy)
    ->Result<u64,AnkaPreprocessError> {
    charge_for_image_len(image.len() as u64,bundle,policy)
}
/// The manifest anchor bounds every admitted preprocessor image. This permits
/// a conservative quota check before spending time constructing that image.
pub(crate) fn maximum_charge(bundle:&SourceBundle,policy:PreprocessGrowthPolicy)
    ->Result<u64,AnkaPreprocessError> {
    charge_for_image_len(ANKAPP_MANIFEST_VADDR,bundle,policy)
}
fn charge_for_image_len(image_len:u64,bundle:&SourceBundle,policy:PreprocessGrowthPolicy)
    ->Result<u64,AnkaPreprocessError> {
    if image_len==0 || image_len>ANKAPP_MANIFEST_VADDR
        || bundle.is_empty() {return Err(AnkaPreprocessError::StoragePolicy);}
    let manifest=word_backing_len(manifest_semantic_len(bundle)?)?;
    // Reject aggregate impossible geometry before constructing the machine or
    // allocating transport copies. PM still decides exact placement thereafter.
    let (_,ram)=machine_geometry(image_len,bundle,policy.maximum_capacity())?;
    // Covers RAM, bounded fixed pointer registry/CPU/trace storage, maps and
    // BTree descriptors per member (64 KiB conservative allowance), manifest
    // construction and its retained copy, plus output/copy staging at maximum.
    (ram as u64).checked_add(FIXED_METADATA)
        .and_then(|n|n.checked_add(bundle.policy.call_depth.checked_mul(4096)?))
        .and_then(|n|n.checked_add(bundle.policy.trace_slice.checked_mul(4096)?))
        .and_then(|n|n.checked_add((bundle.len() as u64+16)*MEMBER_METADATA))
        .and_then(|n|n.checked_add(manifest.checked_mul(2)?))
        .and_then(|n|n.checked_add(policy.maximum_capacity().checked_mul(3)?))
        // TH141 map envelope retains exact bundle + source + location/name bytes.
        // Include construction/ingress-copy peak, not just guest RAM.
        .and_then(|n|n.checked_add((bundle.canonical_size().ok()? as u64).checked_mul(3)?))
        .and_then(|n|n.checked_add(bundle.policy.location_records.checked_mul(64)?.checked_mul(3)?))
        .and_then(|n|n.checked_add(bundle.policy.logical_name_bytes.checked_mul(3)?))
        .ok_or(AnkaPreprocessError::SizeOverflow)
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn th141_prebootstrap_quote_covers_admitted_image_geometry() {
        let b=SourceBundle::new("main.c",[SourceBundleMember::new("main.c",b"int main(){return 42;}\n".to_vec()).unwrap()]).unwrap();
        let p=PreprocessGrowthPolicy::new(4096,4096,1,b.policy().dispatch_steps).unwrap();
        let worst=maximum_charge(&b,p).unwrap();
        let one_page=charge(&[0],&b,p).unwrap();
        assert_eq!(worst-one_page,ANKAPP_MANIFEST_VADDR-4096);
        for size in [1,4096,4097,214360,ANKAPP_MANIFEST_VADDR] {
            assert!(charge_for_image_len(size,&b,p).unwrap()<=worst);
        }
        for size in [0,ANKAPP_MANIFEST_VADDR+1,u64::MAX] {
            assert_eq!(charge_for_image_len(size,&b,p),Err(AnkaPreprocessError::StoragePolicy));
        }
        let mut policy=b.policy();policy.logical_name_bytes+=4096;
        let larger=b.with_policy(policy).unwrap();
        // One extra guest page plus the existing three retained-copy allowances.
        assert_eq!(maximum_charge(&larger,p).unwrap()-worst,4*4096);
    }
}
