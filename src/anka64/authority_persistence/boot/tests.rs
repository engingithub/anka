use super::*;
fn id(n:u8)->Id { let mut d=[0x91;32];d[0]=n;d }
struct Memory { state:State, reads:usize, writes:usize }
impl DurableRecord<Id> for Memory {
    fn load(&mut self,a:Id,i:Id)->Result<State,Error> {
        self.reads+=1;if (a,i)!=(id(1),id(2)){return Err(Error::Authority)}Ok(self.state.clone())
    }
    fn commit(&mut self,a:Id,i:Id,b:&State,n:&State)->Result<(),Error> {
        if (a,i)!=(id(1),id(2)) || b!=&self.state{return Err(Error::Conflict)}
        self.writes+=1;self.state=n.clone();Ok(())
    }
}
fn fixture()->(Memory,Context,Request,Access) {
    let m=Memory{state:State{revision:7,value:id(8),boot:0,last:None},reads:0,writes:0};
    let c=Context{anchor:id(1),installation:id(2),policy:id(3),challenge:id(4),now:100,selected:true};
    let r=Request{anchor:c.anchor,installation:c.installation,policy:c.policy,caller:id(5),incarnation:id(6),
        sequence:1,expected:7,operation:Operation::ReserveBoot,argument:id(8),attempt:c.challenge};
    let a=Access{anchor:c.anchor,installation:c.installation,policy:c.policy,caller:r.caller,incarnation:r.incarnation,
        operation:r.operation,first:90,until:110,authentic:Verdict::Valid,status:Verdict::Valid};(m,c,r,a)
}
#[test] fn hb110_full_identity_reservation_and_admission() {
    let(mut m,c,r,a)=fixture();let out=reserve_restart_boot(&mut m,c,r,a).unwrap();
    assert_eq!(out.value,id(8));assert_eq!(m.state.last,Some(r));assert_eq!(m.writes,1);
    assert_eq!(reserve_restart_boot(&mut m,c,r,a),Ok(out));assert_eq!(m.writes,1);
    let e=Enrollment{anchor:c.anchor,installation:c.installation,person:id(9),revision:1,enrolled:true};
    let f=BootEvidence{head:8,boot:1,freshness:Verdict::Valid,artifact:Verdict::Valid};
    let mut latch=BootLatch::default();assert_eq!(latch.admit(c,&m.state,r,a,e,f),Ok(1));
    assert!(latch.admit(c,&m.state,r,a,e,f).is_err());
}
#[test] fn hb110_every_upper_identity_bit_is_part_of_authorization() {
    for byte in 8..32 {for bit in 0..8 {for field in 0..6 {
        let(mut m,c,mut r,a)=fixture();let d=match field {0=>&mut r.anchor,1=>&mut r.installation,
            2=>&mut r.policy,3=>&mut r.caller,4=>&mut r.incarnation,_=>&mut r.attempt};d[byte]^=1<<bit;
        assert!(reserve_restart_boot(&mut m,c,r,a).is_err(),"field {field}, byte {byte}, bit {bit}");
        assert_eq!((m.reads,m.writes),(0,0));
    }}}
}
#[test] fn hb110_full_image_identity_is_not_a_low_word_match() {
    for byte in 8..32 {let(mut m,c,mut r,a)=fixture();r.argument[byte]^=0x80;
        let before=m.state.clone();assert!(reserve_restart_boot(&mut m,c,r,a).is_err());
        assert_eq!(m.state,before);assert_eq!(m.writes,0);
    }
}
#[test] fn hb110_full_enrollment_binding_at_latch() {
    for field in 0..2 {let(mut m,c,r,a)=fixture();reserve_restart_boot(&mut m,c,r,a).unwrap();
        let mut e=Enrollment{anchor:c.anchor,installation:c.installation,person:id(9),revision:1,enrolled:true};
        if field==0{e.anchor[31]^=1}else{e.installation[31]^=1}
        let f=BootEvidence{head:8,boot:1,freshness:Verdict::Valid,artifact:Verdict::Valid};
        assert!(BootLatch::default().admit(c,&m.state,r,a,e,f).is_err());
    }
}
#[test] fn hb110_no_word_sized_nonzero_assumption() {
    let(mut m,mut c,mut r,a)=fixture();c.challenge=[0;32];c.challenge[31]=1;r.attempt=c.challenge;
    assert!(reserve_restart_boot(&mut m,c,r,a).is_ok());
    let(mut m,mut c,mut r,a)=fixture();c.challenge=ZERO;r.attempt=ZERO;
    assert!(reserve_restart_boot(&mut m,c,r,a).is_err());assert_eq!(m.writes,0);
}
#[test] fn hb110_counter_exhaustion_stays_separate_from_identity_width() {
    for field in 0..3 {let(mut m,c,mut r,a)=fixture();
        match field {0=>{m.state.revision=u64::MAX;r.expected=u64::MAX},1=>m.state.boot=u64::MAX,
            _=>{let mut previous=r;previous.sequence=u64::MAX;m.state.last=Some(previous);r.sequence=0}}
        let before=m.state.clone();assert!(reserve_restart_boot(&mut m,c,r,a).is_err());
        assert_eq!(m.state,before);assert_eq!(m.writes,0);
    }
}
#[test] fn hb110_generic_core_also_accepts_1024_bit_identities() {
    type Wide=[u8;128];let a:Wide=[0x91;128];let mut b=a;b[127]=0x92;
    let c=TypedContext{anchor:a,installation:b,policy:a,challenge:b,now:100,selected:true};
    let r=TypedRequest{anchor:a,installation:b,policy:a,caller:a,incarnation:b,sequence:1,expected:1,
        operation:Operation::ReserveBoot,argument:a,attempt:b};
    let access=TypedAccess{anchor:a,installation:b,policy:a,caller:a,incarnation:b,operation:r.operation,
        first:90,until:110,authentic:Verdict::Valid,status:Verdict::Valid};
    assert!(authorized(c,r,access));let mut wrong=r;wrong.installation[127]^=1;
    assert!(!authorized(c,wrong,access));
}
