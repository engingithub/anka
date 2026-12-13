//! TC123 real Stage-3 witnesses reuse the p107 fixed point.
//! The concurrent service gate separately executes the ABI-2 compiler.
use super::*;
use crate::anka64::{aom::AomModule, os::ProcessResult, pointer_frames::ValidatedPointerModule};
use crate::anka64::source_bundle::SourceBundleMember;

fn bundle(source:&[u8])->SourceBundle {
    SourceBundle::new("/entry.c",[SourceBundleMember::new("/entry.c",source.to_vec()).unwrap()]).unwrap()
}

pub(super) fn check_main_entry(producer:&Cc2FixedPointWitness,
    execution:&DeveloperExecutionAuthority,publication:&RebuildPublicationAuthority) {
    // Direct process-entry API still requires explicit exit. Helpers retain RET.
    let direct=b"int helper(){return 40;}int main(){return syscall(0,helper()+2,0,0);}int tail(){return 7;}\n";
    for protected in [false,true] {
        let source=bundle(direct);let frozen=source.clone();
        let mut app=if protected {rebuild_protected_application(producer,&source,Some(execution),Some(publication))}
            else {rebuild_application(producer,&source,Some(execution))}.unwrap();
        assert_eq!(source,frozen);
        assert!(app.registry.get("rebuilt-application").unwrap().entry>0);
        assert!(matches!(app.run(None),Err(DevelopmentRunError::DeveloperExecutionAuthorityRequired)));
        for _ in 0..2 {
            assert_eq!(app.run(Some(execution)).unwrap().child_result,ProcessResult::Exited(42));
        }
    }
    let (compiler,_,linker)=producer.application_tools().unwrap();
    // Protected Stage-3 AOM through direct and receipt-bound production, with
    // main between helpers. Both use ordinary CALL/return-to-exit execution.
    let callable=b"int helper(){return 40;}int main(){return helper()+2;}int tail(){return 7;}\n";
    for receipt_bound in [false,true] {
        let mut store=RebuildArtifactStore::new();
        let aom=if receipt_bound {
            let epoch=store.compile_module(0,producer,&bundle(callable),Some(execution),Some(publication)).unwrap();
            store.artifact_bytes(epoch).unwrap().to_vec()
        } else {
            crate::anka64::dev_compiler::compile_protected_application_aom_with_linked_compiler(
                compiler,callable,execution).unwrap().bytes
        };
        let module=ValidatedPointerModule::from_aom(&aom).unwrap();
        let image=crate::anka64::ankald::run_protected_ankald(&linker.bytes,&[module]).unwrap();
        assert_eq!(image.entry,AomModule::parse(&aom).unwrap().symbol("main").unwrap().value);
        assert!(image.entry>0);
        execute_callable(&image,execution);
    }
    // Compile receipt-bound Stage-3 modules, then freeze both orders independently.
    // Ordered receipt bytes differ; main selection and resulting behavior agree.
    let mut store=RebuildArtifactStore::new();
    let mut epochs=Vec::new();
    for source in [b"int library(){return 40;}\n".as_slice(),
        b"int library();int decoy(){return 99;}int main(){return library()+2;}\n"] {
        epochs.push(store.compile_module(store.epoch(),producer,&bundle(source),Some(execution),Some(publication)).unwrap());
    }
    for order in [[epochs[0],epochs[1]],[epochs[1],epochs[0]]] {
        let frozen=store.freeze_modules(&order).unwrap();
        let linked=store.link_modules(&frozen,Some(execution),Some(publication)).unwrap();
        let receipt=store.linked_receipt(linked).unwrap();
        let image=store.linked_image(linked).unwrap();
        assert!(image.entry>0);
        assert_eq!(receipt.dependencies.iter().map(|d|d.compiler_receipt.epoch).collect::<Vec<_>>(),order);
        let inputs:Vec<_>=receipt.dependencies.iter().map(|d|ValidatedPointerModule::from_aom(&d.aom_bytes).unwrap()).collect();
        for entry in [0,4,image.entry+8,image.code_size,u64::MAX] {
            let mut forged=image.clone();forged.entry=entry;
            assert!(crate::anka64::ankald::validate_protected_link_result(&inputs,&forged).is_err());
        }
        execute_callable(image,execution);
    }
    eprintln!("TC123: Stage-3 source/module order, exact entry validation and repeated callable/direct execution passed");
}

fn execute_callable(image:&crate::anka64::ankald::AnkaldLinkedImage,execution:&DeveloperExecutionAuthority) {
    let mut fabric=Fabric::with_application_heap(0x1000000).unwrap();
    let mut placement=PhysicalPlacementManager::new(0x10000,0x700000).unwrap();
    let artifact=publish_linked_image(&mut fabric,&mut placement,"tc123",image).unwrap();
    let mut registry=DevelopmentArtifactRegistry::new();
    registry.register_linked_application(&fabric,&artifact).unwrap();
    for _ in 0..2 {
        let run=crate::anka64::dev_runner::run_registered_c_application_with_config(&registry,Some(execution),
            &mut fabric,&mut placement,"rebuilt-application",Default::default()).unwrap();
        assert_eq!(run.child_result,ProcessResult::Exited(42));
    }
}
