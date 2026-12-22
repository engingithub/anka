use super::*;

fn fixture() -> (Fabric,MemoryRequest) {
    let mut f=Fabric::new(4096);
    let object=f.alloc_object("application-trace",8,ObjectKind::Memory);
    assert!(f.place_object(object,0));assert!(f.initialize_object(object,0,&[17;8]));
    let domain=f.create_domain();let agent=AgentId(1);
    f.register_agent(agent,AgentKind::Cpu(CoreId(1)),domain);
    f.grant(domain,object,0,8,Permissions::RW).unwrap();
    let request=MemoryRequest{context:AccessContext{agent,domain,privilege:Privilege::User},
        object,offset:0,width:Width::Byte,length:8,kind:AccessKind::Read};
    (f,request)
}

#[test]
fn tc145_application_trace_retires_completed_history_and_preserves_ids() {
    for selected in [8,37,crate::anka64::dev_runner::DevelopmentRunConfig::default().trace_records] {
        let (mut f,r)=fixture();
        f.transactions.try_reserve_exact(selected*2).unwrap();
        for _ in 0..3 {assert_eq!(f.execute_read(r).unwrap(),vec![17;8]);}
        let next=f.next_tx_id;
        assert!(f.transactions.capacity()>selected);
        f.prepare_application_trace(selected).unwrap();
        assert!(f.transactions.is_empty());assert_eq!(f.transactions.capacity(),selected);
        assert_eq!(f.fault_log.capacity(),1);assert_eq!(f.next_tx_id,next);
        assert_eq!(f.read_physical(0,8),&[17;8]);
        assert_eq!(f.execute_read(r).unwrap(),vec![17;8]);
        assert_eq!(f.transactions[0].id,TransactionId(next));
        assert!(f.collect_application_run_trace(selected));
        assert!(f.transactions.is_empty());assert_eq!(f.transactions.capacity(),selected);
    }
}

#[test]
fn tc145_application_trace_refusal_preserves_live_work_faults_and_profile() {
    let (mut f,r)=fixture();let i=f.submit(r,None);let next=f.next_tx_id;let capacity=f.transactions.capacity();
    assert!(f.prepare_application_trace(37).is_err());
    assert_eq!(f.transactions.len(),1);assert_eq!(f.transaction(i).state,TxState::Requested);
    assert_eq!(f.transactions.capacity(),capacity);assert_eq!(f.next_tx_id,next);
    f.advance(i);f.advance(i);f.advance(i);
    let mut denied=r;denied.context.domain=f.create_domain();
    assert!(f.execute_read(denied).is_err());
    let faults=format!("{:?}",f.fault_log);let next=f.next_tx_id;
    assert!(f.prepare_application_trace(37).is_err());
    assert_eq!(format!("{:?}",f.fault_log),faults);
    assert_eq!(f.transactions.len(),2);assert_eq!(f.next_tx_id,next);

    let (mut f,r)=fixture();f.register_agent(AgentId(2),AgentKind::Dma,r.context.domain);
    assert!(f.prepare_application_trace(37).is_err());
    let (mut f,_)=fixture();
    let storage=f.prepare_compiler_trace(CompilerTraceConfig::default()).unwrap();
    f.install_compiler_trace(storage);
    assert!(f.prepare_application_trace(37).is_err());
    assert_eq!(f.compiler_trace_records(),CompilerTraceConfig::default().records());
    assert_eq!(f.transactions.capacity(),CompilerTraceConfig::default().records());
}

#[test]
fn tc145_application_trace_selected_capacity_and_invalid_policy_fail_closed() {
    let (mut f,r)=fixture();f.execute_read(r).unwrap();
    let next=f.next_tx_id;let capacity=f.transactions.capacity();
    for selected in [0,usize::MAX] {
        assert!(Fabric::application_trace_storage_bytes(selected).is_err());
        assert!(f.prepare_application_trace(selected).is_err());
        assert_eq!(f.transactions.len(),1);assert_eq!(f.transactions.capacity(),capacity);
        assert_eq!(f.next_tx_id,next);
    }
    f.prepare_application_trace(1).unwrap();
    f.execute_read(r).unwrap();assert!(f.preprocessor_trace_within_bounds(1));
    f.execute_read(r).unwrap();assert!(!f.preprocessor_trace_within_bounds(1));
    assert!(!f.collect_application_run_trace(1));
}
