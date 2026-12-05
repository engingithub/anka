use super::*;
fn config()->Config {Config {installation:[1;32],bootstrap:[2;32],issuer:[3;32],platform:1,provider:[4;32],snapshot:[5;32],age:5,bytes:65536}}
fn record()->Record {Record {installation:[1;32],revision:1,root:[2;32],issuer:[3;32],trust:[6;32],credential:[7;32],policy:[8;32],bundle:[9;32],person:[10;32],platform:1}}
fn intent(op:Operation)->Intent {
    let b=record();let mut n=b.clone();
    if op!=Operation::Enroll {n.revision=2;n.bundle=[11;32];}
    if matches!(op,Operation::RotateCredential|Operation::RecoverCredential) {n.credential=[12;32];}
    if op==Operation::RotateTrust {n.root=[13;32];n.issuer=[14;32];n.trust=[15;32];n.policy=[16;32];}
    Intent {operation:op,transaction:[17;32],provider:[4;32],baseline:if op==Operation::Enroll {None}else{Some(b)},candidate:n}
}
fn now()->Now {Now {tick:10,wall:100}}
fn owner(op:Operation)->Owner {Owner::new(config(),intent(op),[18;32],8,20,Now {tick:9,wall:99},1024).unwrap()}
fn approval(o:&Owner)->Approval {
    let initial=if o.intent.operation==Operation::Enroll {Some(InitialPermit {root:o.config.bootstrap,
        installation:o.config.installation,person:o.intent.candidate.person,policy:o.intent.candidate.policy,
        query:o.binding.query,observed_wall:100,first:90,until:110,person_kind:1,selected:Verdict::Valid,
        identity:Verdict::Valid,possession:Verdict::Valid,identity_current:Verdict::Valid,enroll:true,
        authentic:Verdict::Valid,current:Verdict::Valid})}else{None};
    Approval {config:o.config.clone(),intent:o.intent.clone(),binding:o.binding.clone(),root:o.intent.root(&o.config),
        person:o.intent.candidate.person,first:90,until:110,observed:99,identity:Verdict::Valid,
        entitlement:Verdict::Valid,authentic:Verdict::Valid,current:Verdict::Valid,possession:Verdict::Valid,custody:Verdict::Valid,initial}
}
fn checkpoint(o:&Owner)->Checkpoint {Checkpoint {record:o.intent.baseline.clone(),provider:o.config.provider,observed:99,until:110,authentic:Verdict::Valid,current:Verdict::Valid,independent:Verdict::Valid}}
fn journal(o:&Owner)->Journal {Journal {intent:o.intent.clone(),binding:o.binding.clone(),durable:Verdict::Valid}}
fn store(o:&Owner)->Store {Store {record:o.intent.baseline.clone(),last:None,boot:9,consumed:5,grants:12}}
fn pending(o:&mut Owner)->(Approval,Checkpoint,Journal) {
    let a=approval(o);let k=checkpoint(o);let j=journal(o);let c=o.config.clone();
    assert!(o.prepare(&c,Some((&a,&k)),now()));assert!(o.submit(&c,&a,&k,&j,now()));(a,k,j)
}
#[test]
fn ie110_four_operations_publish_exactly_once_and_preserve_authority() {
    for op in [Operation::Enroll,Operation::RotateCredential,Operation::RotateTrust,Operation::RecoverCredential] {
        let mut o=owner(op);let mut s=store(&o);let (a,k,j)=pending(&mut o);
        assert_eq!(o.publish(&config(),&mut s,&a,&k,&j,now()),Outcome::Committed);
        assert_eq!(s.record,Some(o.intent.candidate.clone()));assert_eq!((s.boot,s.consumed,s.grants),(9,5,12));
        let saved=s.clone();assert_eq!(o.publish(&config(),&mut s,&a,&k,&j,now()),Outcome::Unknown);assert_eq!(s,saved);
    }
}
#[test]
fn ie110_identity_alone_or_missing_providers_never_prepare() {
    let mut o=owner(Operation::Enroll);let mut a=approval(&o);a.entitlement=Verdict::Unknown;let k=checkpoint(&o);
    assert!(!o.prepare(&config(),Some((&a,&k)),now()));assert_eq!(o.view().phase,Phase::Closed);
    let mut o=owner(Operation::Enroll);assert!(!o.prepare(&config(),None,now()));
}
#[test]
fn ie110_initial_t1_context_and_permit_are_required() {
    for field in 0..9 {
        let mut o=owner(Operation::Enroll);let mut a=approval(&o);let k=checkpoint(&o);let p=a.initial.as_mut().unwrap();
        match field {0=>p.root=[44;32],1=>p.person=[44;32],2=>p.installation=[44;32],3=>p.query[0]^=1,
            4=>p.observed_wall-=1,5=>p.person_kind=2,6=>p.enroll=false,7=>p.policy=[44;32],_=>p.current=Verdict::Unknown}
        assert!(!o.prepare(&config(),Some((&a,&k)),now()));
    }
}
#[test]
fn ie110_approval_full_intent_binding_and_configuration_cannot_change() {
    for field in 0..9 {
        let mut o=owner(Operation::Enroll);let mut a=approval(&o);let k=checkpoint(&o);
        match field {0=>a.binding.session=[44;32],1=>a.binding.query[0]^=1,2=>a.intent.transaction=[44;32],
            3=>a.intent.candidate.bundle=[44;32],4=>a.config.snapshot=[44;32],5=>a.root=[44;32],
            6=>a.person=[44;32],7=>a.binding.owner[0]^=1,_=>a.binding.incarnation[0]^=1}
        assert!(!o.prepare(&config(),Some((&a,&k)),now()));
    }
}
#[test]
fn ie110_all_unknown_or_denied_evidence_fails_closed() {
    for v in [Verdict::Unknown,Verdict::Invalid] {for field in 0..6 {
        let mut o=owner(Operation::RotateCredential);let mut a=approval(&o);let k=checkpoint(&o);
        match field {0=>a.identity=v,1=>a.entitlement=v,2=>a.authentic=v,3=>a.current=v,4=>a.possession=v,_=>a.custody=v}
        assert!(!o.prepare(&config(),Some((&a,&k)),now()));
    }}
}
#[test]
fn ie110_recovery_requires_independent_current_baseline() {
    for field in 0..4 {
        let mut o=owner(Operation::RecoverCredential);let a=approval(&o);let mut k=checkpoint(&o);
        match field {0=>k.independent=Verdict::Unknown,1=>k.current=Verdict::Unknown,2=>k.record=None,_=>k.provider=[44;32]}
        assert!(!o.prepare(&config(),Some((&a,&k)),now()));
    }
}
#[test]
fn ie110_operation_shapes_and_revision_exhaustion() {
    for op in [Operation::RotateCredential,Operation::RecoverCredential] {
        let mut t=intent(op);t.candidate.root=[44;32];assert!(!t.valid(&config()));
        let mut t=intent(op);t.baseline.as_mut().unwrap().revision=u64::MAX;t.candidate.revision=0;assert!(!t.valid(&config()));
        let mut t=intent(op);t.candidate.credential=t.baseline.as_ref().unwrap().credential;assert!(!t.valid(&config()));
    }
    let mut t=intent(Operation::RotateTrust);t.candidate.credential=[44;32];assert!(!t.valid(&config()));
    let mut t=intent(Operation::Enroll);t.baseline=Some(record());assert!(!t.valid(&config()));
}
#[test]
fn ie110_deadline_and_both_clock_rollbacks_are_terminal() {
    for n in [Now{tick:20,wall:100},Now{tick:8,wall:100},Now{tick:10,wall:98}] {
        let mut o=owner(Operation::Enroll);let a=approval(&o);let k=checkpoint(&o);
        assert!(!o.prepare(&config(),Some((&a,&k)),n));assert!(!o.prepare(&config(),Some((&a,&k)),now()));
        assert_eq!(o.view().deadline,20);assert!(o.view().last.tick>=9 && o.view().last.wall>=99);
    }
}
#[test]
fn ie110_observation_age_and_exclusive_expiry() {
    for field in 0..4 {
        let mut o=owner(Operation::RotateCredential);let mut a=approval(&o);let mut k=checkpoint(&o);
        match field {0=>a.observed=94,1=>a.until=100,2=>k.observed=101,_=>k.until=100}
        assert!(!o.prepare(&config(),Some((&a,&k)),now()));
    }
}
#[test]
fn ie110_work_never_refunds_or_wraps() {
    let mut o=Owner::new(config(),intent(Operation::Enroll),[18;32],1,20,now(),1024).unwrap();
    assert!(o.reserve_probe(&config(),now()).is_ok());assert_eq!(o.view().work,0);
    assert!(o.reserve_probe(&config(),now()).is_err());o.close(now());assert_eq!(o.view().work,0);
}
#[test]
fn ie110_owner_construction_bounds_and_nonreuse() {
    for work in [0,4097] {assert!(Owner::new(config(),intent(Operation::Enroll),[18;32],work,20,now(),1024).is_err());}
    for size in [0,65537] {assert!(Owner::new(config(),intent(Operation::Enroll),[18;32],8,20,now(),size).is_err());}
    assert!(Owner::new(config(),intent(Operation::Enroll),ZERO,8,20,now(),1024).is_err());
    assert_ne!(owner(Operation::Enroll).binding,owner(Operation::Enroll).binding);
}
#[test]
fn ie110_journal_must_match_exact_intent_owner_and_durability() {
    for field in 0..3 {
        let mut o=owner(Operation::Enroll);let a=approval(&o);let k=checkpoint(&o);let mut j=journal(&o);
        assert!(o.prepare(&config(),Some((&a,&k)),now()));
        match field {0=>j.durable=Verdict::Unknown,1=>j.intent.transaction=[44;32],_=>j.binding.query[0]^=1}
        assert!(!o.submit(&config(),&a,&k,&j,now()));assert_eq!(o.view().phase,Phase::Closed);
    }
}
#[test]
fn ie110_revocation_after_staging_and_at_publication() {
    let mut o=owner(Operation::Enroll);let mut a=approval(&o);let k=checkpoint(&o);let j=journal(&o);
    assert!(o.prepare(&config(),Some((&a,&k)),now()));a.current=Verdict::Invalid;
    assert!(!o.submit(&config(),&a,&k,&j,now()));
    let mut o=owner(Operation::Enroll);let mut s=store(&o);let saved=s.clone();let(mut a,k,j)=pending(&mut o);a.current=Verdict::Invalid;
    assert_eq!(o.publish(&config(),&mut s,&a,&k,&j,now()),Outcome::Unknown);assert_eq!(s,saved);
}
#[test]
fn ie110_two_writers_only_one_cas_winner() {
    let mut a=owner(Operation::Enroll);let mut b=owner(Operation::Enroll);b.intent.transaction=[55;32];
    let mut s=store(&a);let(ap,ak,aj)=pending(&mut a);let(bp,bk,bj)=pending(&mut b);
    assert_eq!(a.publish(&config(),&mut s,&ap,&ak,&aj,now()),Outcome::Committed);let saved=s.clone();
    assert_eq!(b.publish(&config(),&mut s,&bp,&bk,&bj,now()),Outcome::Unknown);assert_eq!(s,saved);
}
#[test]
fn ie110_crash_before_journal_or_publication_preserves_store() {
    let mut o=owner(Operation::Enroll);let s=store(&o);let a=approval(&o);let k=checkpoint(&o);
    assert!(o.prepare(&config(),Some((&a,&k)),now()));o.close(now());assert_eq!(s.record,None);
    let mut o=owner(Operation::Enroll);let saved=o.intent.clone();pending(&mut o);o.close(now());assert_eq!(o.intent,saved);assert_eq!(s.record,None);
}
fn receipt(reader:&Owner,s:Store)->Receipt {Receipt {intent:reader.intent.clone(),binding:reader.binding.clone(),store:s,provider:reader.config.provider,
    observed:99,until:110,authentic:Verdict::Valid,current:Verdict::Valid,independent:Verdict::Valid,absent:Verdict::Unknown}}
#[test]
fn ie110_lost_commit_reply_reconciles_without_second_effect() {
    let mut old=owner(Operation::Enroll);let mut s=store(&old);let(a,k,j)=pending(&mut old);
    assert_eq!(old.publish(&config(),&mut s,&a,&k,&j,now()),Outcome::Committed);
    let saved=s.clone();let old_view=old.view();let mut r=owner(Operation::Enroll);let q=receipt(&r,s.clone());
    assert_eq!(r.reconcile(&old,&config(),&q,now()),Outcome::Committed);assert_eq!(s,saved);assert_eq!(old.view(),old_view);
    assert_eq!(r.reconcile(&old,&config(),&q,now()),Outcome::Unknown);
}
#[test]
fn ie110_only_authenticated_absence_proves_uncommitted() {
    let mut old=owner(Operation::Enroll);pending(&mut old);old.close(now());
    for absence in [Verdict::Unknown,Verdict::Invalid,Verdict::Valid] {
        let mut r=owner(Operation::Enroll);let mut q=receipt(&r,store(&old));q.absent=absence;
        assert_eq!(r.reconcile(&old,&config(),&q,now()),if absence==Verdict::Valid {Outcome::Uncommitted}else{Outcome::Unknown});
    }
}
#[test]
fn ie110_reconciliation_rejects_stale_backup_later_state_and_wrong_transaction() {
    let mut old=owner(Operation::Enroll);let mut s=store(&old);let(a,k,j)=pending(&mut old);old.publish(&config(),&mut s,&a,&k,&j,now());
    for field in 0..6 {
        let mut r=owner(Operation::Enroll);let mut q=receipt(&r,s.clone());
        match field {0=>q.current=Verdict::Unknown,1=>q.independent=Verdict::Invalid,2=>q.intent.transaction=[44;32],
            3=>q.store.record.as_mut().unwrap().revision+=1,4=>q.binding=old.binding.clone(),_=>q.until=100}
        assert_eq!(r.reconcile(&old,&config(),&q,now()),Outcome::Unknown);
    }
}
#[test]
fn ie110_wrong_phase_never_publishes_and_closed_owner_never_reopens() {
    let mut o=owner(Operation::Enroll);let mut s=store(&o);let a=approval(&o);let k=checkpoint(&o);let j=journal(&o);
    assert_eq!(o.publish(&config(),&mut s,&a,&k,&j,now()),Outcome::Unknown);
    assert!(!o.prepare(&config(),Some((&a,&k)),now()));assert_eq!(s.record,None);
}
#[test]
fn ie110_new_trust_root_cannot_authorize_its_own_installation() {
    let mut o=owner(Operation::RotateTrust);let mut a=approval(&o);let k=checkpoint(&o);a.root=o.intent.candidate.root;
    assert!(!o.prepare(&config(),Some((&a,&k)),now()));
}
#[test]
fn ie110_reconcile_requires_original_fence_and_current_reader_budget() {
    let old=owner(Operation::Enroll);let mut r=owner(Operation::Enroll);let mut q=receipt(&r,store(&old));q.absent=Verdict::Valid;
    assert_eq!(r.reconcile(&old,&config(),&q,now()),Outcome::Unknown);
    let mut old=old;old.close(now());let mut r=owner(Operation::Enroll);let q=receipt(&r,store(&old));
    assert_eq!(r.reconcile(&old,&config(),&q,Now{tick:20,wall:100}),Outcome::Unknown);
    assert_eq!(r.view().phase,Phase::Closed);
}
#[test]
fn ie110_last_nonwrapping_revision_and_explicit_native_shape() {
    let mut t=intent(Operation::RotateCredential);t.baseline.as_mut().unwrap().revision=u64::MAX-1;t.candidate.revision=u64::MAX;
    assert!(t.valid(&config()));
    let mut c=config();c.platform=2;let mut t=intent(Operation::Enroll);t.candidate.platform=2;
    assert!(t.valid(&c));assert!(!t.valid(&config()));
}
