use super::*;
fn fixture(records:usize)->(Fabric,MemoryRequest) {
    let mut f=Fabric::new(8192);
    let storage=f.prepare_compiler_trace(CompilerTraceConfig::new(records).unwrap()).unwrap();
    f.install_compiler_trace(storage);
    let object=f.alloc_object("provenance",4096,ObjectKind::Memory);
    assert!(f.place_object(object,0));assert!(f.initialize_object(object,0,&[17;4096]));
    assert!(f.seal_object(object));
    let domain=f.create_domain();let agent=AgentId(1);
    f.register_agent(agent,AgentKind::Cpu(CoreId(1)),domain);
    f.grant(domain,object,0,4096,Permissions::RX).unwrap();
    let request=MemoryRequest{context:AccessContext{agent,domain,privilege:Privilege::User},
        object,offset:0,width:Width::Byte,length:8,kind:AccessKind::Read};
    (f,request)
}
#[test]
fn tc124_compiler_trace_configuration_is_explicit_bounded_and_immutable() {
    for n in [4096,5000,8192,262144] {assert_eq!(CompilerTraceConfig::new(n).unwrap().records(),n);}
    for n in [0,4095,262145,usize::MAX] {assert!(CompilerTraceConfig::new(n).is_err());}
    for value in ["","-1","+8192"," 8192","8192 ","1.5","4095","262145","18446744073709551616"] {
        assert!(CompilerTraceConfig::parse(value).is_err(),"{value}");
    }
    assert_eq!(CompilerTraceConfig::parse("8192").unwrap().records(),8192);
    assert!(CompilerTraceConfig::new(8192).unwrap().storage_charge().unwrap()
        > CompilerTraceConfig::default().storage_charge().unwrap());
    let (f,_)=fixture(5000);
    assert_eq!(f.transactions.capacity(),5000);
    assert_eq!(f.fault_log.capacity(),CompilerTraceConfig::FAULTS);
    assert!(f.prepare_compiler_trace(CompilerTraceConfig::new(8192).unwrap()).is_err());
    assert_eq!(f.compiler_trace_records(),5000);
}
#[test]
fn tc124_compiler_trace_repeated_reads_preserve_prefix_fault_fetch_and_ids() {
    let (mut f,r)=fixture(4096);
    let mut fetch=r;fetch.kind=AccessKind::Fetch;
    f.execute_read(fetch).unwrap();
    let fetch_id=f.transactions[0].id;
    let mut denied=r;denied.context.domain=f.create_domain();
    assert!(f.execute_read(denied).is_err());
    let denied_id=f.transactions[1].id;let fault=format!("{:?}",f.fault_log);
    let start=f.next_tx_id;
    // More reads than both the observed 6688 records and the default capacity.
    for _ in 0..10000 {
        assert_eq!(f.read_compiler_provenance_chunk(r).unwrap(),vec![17;8]);
        assert_eq!(f.transactions.len(),2);assert_eq!(f.transactions.capacity(),4096);
    }
    assert_eq!(f.next_tx_id,start+10000);
    assert_eq!(f.transactions[0].id,fetch_id);assert_eq!(f.transactions[1].id,denied_id);
    assert_eq!(format!("{:?}",f.fault_log),fault);
    assert!(!f.compiler_trace_safe(r.object)); // no-FETCH evidence was not erased
    assert_eq!(f.read_physical(0,4096),&[17;4096]);
}
#[test]
fn tc124_compiler_trace_live_work_and_wrong_operations_are_not_retired() {
    let (mut f,r)=fixture(4096);let index=f.submit(r,None);let id=f.next_tx_id;
    assert!(f.read_compiler_provenance_chunk(r).is_err());
    assert_eq!(f.transactions.len(),1);assert_eq!(f.next_tx_id,id);
    assert_eq!(f.transaction(index).state,TxState::Requested);
    f.advance(index);f.advance(index);f.advance(index);
    for kind in [AccessKind::Fetch,AccessKind::Write,AccessKind::Atomic] {
        let mut bad=r;bad.kind=kind;assert!(f.read_compiler_provenance_chunk(bad).is_err());
    }
    for length in [0,4097,u64::MAX] {
        let mut bad=r;bad.length=length;assert!(f.read_compiler_provenance_chunk(bad).is_err());
    }
    let mut bad=r;bad.context.agent=AgentId(99);
    f.register_agent(AgentId(99),AgentKind::Dma,r.context.domain);
    assert!(f.read_compiler_provenance_chunk(bad).is_err());
    assert_eq!(f.transactions.len(),1);assert_eq!(f.next_tx_id,id);
    assert_eq!(f.read_compiler_provenance_chunk(r).unwrap(),vec![17;8]);
}
#[test]
fn tc124_compiler_trace_full_capacity_refuses_without_growth_or_erasure() {
    let (mut f,r)=fixture(4096);
    for _ in 0..4096 {f.execute_read(r).unwrap();}
    let id=f.next_tx_id;
    assert!(f.read_compiler_provenance_chunk(r).is_err());
    assert_eq!(f.transactions.len(),4096);assert_eq!(f.transactions.capacity(),4096);
    assert_eq!(f.next_tx_id,id);
    assert!(f.collect_admitted_compiler_trace());
    assert!(f.read_compiler_provenance_chunk(r).is_ok());
    f.next_tx_id=u64::MAX;
    assert!(f.read_compiler_provenance_chunk(r).is_err());
    assert_eq!(f.next_tx_id,u64::MAX);assert!(f.transactions.is_empty());
}
#[test]
fn tc124_compiler_trace_selected_capacity_is_used_by_collection() {
    let (mut f,r)=fixture(8192);
    for _ in 0..5000 {f.execute_read(r).unwrap();}
    assert_eq!(f.transactions.capacity(),8192);
    assert!(f.collect_admitted_compiler_trace());
    assert!(f.transactions.is_empty());assert_eq!(f.transactions.capacity(),8192);
}
#[test]
fn tc124_compiler_trace_denied_read_keeps_fault_without_retaining_transaction() {
    let (mut f,mut r)=fixture(4096);r.context.domain=f.create_domain();
    let id=f.next_tx_id;
    assert!(f.read_compiler_provenance_chunk(r).is_err());
    assert!(f.transactions.is_empty());assert_eq!(f.fault_log.len(),1);
    assert_eq!(f.fault_log[0].transaction,TransactionId(id));assert_eq!(f.next_tx_id,id+1);
    assert_eq!(f.read_physical(0,4096),&[17;4096]);
}
#[test]
fn tc124_compiler_trace_prepare_preserves_existing_evidence() {
    let mut f=Fabric::new(8192);
    let (_,r)=fixture(4096);
    // Unknown object/agent is still retained fault evidence, not discardable by configure.
    assert!(f.execute_read(r).is_err());
    let before=format!("{:?}",f.fault_log);let id=f.next_tx_id;
    assert!(f.prepare_compiler_trace(CompilerTraceConfig::default()).is_err());
    assert_eq!(f.transactions.len(),1);assert_eq!(format!("{:?}",f.fault_log),before);
    assert_eq!(f.next_tx_id,id);assert!(f.compiler_trace_config.is_none());
}
