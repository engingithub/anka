//! Scalar native-event ABI. No raw addresses, pointer words, guessed process
//! identities for control, signal numbers or asynchronous dispositions.
use super::*;
#[derive(Debug,Clone,Copy)]
pub(super) struct Reply([u64;6]);
impl Reply {
    pub(super) fn ok(value:u64)->Self {Self([0,value,0,0,0,0])}
    pub(super) fn error(e:Error)->Self {Self([e as u64,0,0,0,0,0])}
    fn occurrence(cursor:u64,occ:Option<Occurrence>)->Self {
        match occ {
            Some(o)=>Self([0,cursor,o.sequence,o.value,o.source.slot as u64,o.source.generation as u64]),
            None=>Self([0,cursor,0,0,0,0]),
        }
    }
    fn operation(s:OperationStatus)->Self {
        let phase=match s.phase {
            OperationPhase::Pending|OperationPhase::Committed=>0,
            OperationPhase::Done=>1,OperationPhase::Cancelled=>2,OperationPhase::Failed=>3,
        };
        Self([0,phase,s.value,u64::from(s.cancellation_requested),0,0])
    }
}
impl Kernel {
    pub(super) fn native_reply(&mut self,idx:usize,reply:Reply) {
        for (i,value) in reply.0.into_iter().enumerate() {
            self.processes[idx].core.write_syscall_result(i,value);
        }
        self.resume_from_trap(idx);
    }

    // Called only through the actual kernel syscall gate, after restricted
    // compiler/application envelope admission. Protected arguments come
    // from the saved syscall image, not handler scratch registers.
    pub(in crate::anka64::os) fn handle_native_event(&mut self,idx:usize,words:[u64;16],
        kinds:Option<[Option<super::super::super::scoped_pointers::ScopedPointer>;6]>) {
        let key=ProcessKey{slot:idx,generation:self.processes[idx].generation};
        if self.processes[idx].core.native_syscall_identity().is_none() {
            self.finish_process(idx,ProcessResult::ProtectionFault);return;
        }
        if words[0]!=SYS_NATIVE_EVENT || kinds.is_some_and(|k|k[..3].iter().any(Option::is_some)) {
            self.native_reply(idx,Reply::error(Error::Denied));return;
        }
        // R0..R5 only. Unused lanes are ignored, as in existing syscall ABI.
        let result:Result<Option<Reply>,Error>=(||{
            let reply=match words[1] {
                0=>Reply::ok(self.native_create(key,match words[2] {
                    0=>ChannelKind::Ordered,1=>ChannelKind::Latest,_=>return Err(Error::Denied)})?),
                1=>Reply::ok(self.native_post(key,words[2],words[3])?),
                2=>{
                    let (cursor,o)=self.native_peek(key,words[2])?;
                    Reply::occurrence(cursor,o)
                },
                3=>{
                    let o=self.native_take(key,words[2],words[3])?;
                    Reply::occurrence(o.sequence,Some(o))
                },
                4=>{
                    let block=match words[4]{0=>false,1=>true,_=>return Err(Error::Denied)};
                    match self.native_wait_install(key,words[2],words[3],block)? {
                        Some(cursor)=>Reply::ok(cursor),
                        None=>return Ok(None),
                    }
                },
                5=>{
                    let to=ProcessKey{slot:usize::try_from(words[3]).map_err(|_|Error::Denied)?,
                        generation:u32::try_from(words[4]).map_err(|_|Error::Denied)?};
                    Reply::ok(self.native_delegate(key,words[2],to,words[5])?)
                },
                6=>{self.native_drop_grant(key,words[2])?;Reply::ok(0)},
                7=>{self.native_close(key,words[2])?;Reply::ok(0)},
                8=>{
                    let op=match words[3] {
                        REQUEST_SHUTDOWN=>Control::RequestShutdown,FORCE_END=>Control::ForceEnd,
                        PAUSE=>Control::Pause,RESUME=>Control::Resume,_=>return Err(Error::Denied),
                    };
                    self.native_control(key,words[2],op)?;
                    if self.processes[idx].state!=ProcessState::Running{return Ok(None);}
                    Reply::ok(0)
                },
                9=>Reply::ok(u64::from(self.native_shutdown_requested(key)?)),
                10=>{self.native_cancel_operation(key,words[2])?;Reply::ok(0)},
                11=>Reply::operation(self.native_operation_result(key,words[2])?),
                12=>Reply::operation(self.native_collect_operation(key,words[2])?),
                // Service settlement, grant provisioning, session binding and
                // all terminal transport control are trusted adapter calls;
                // no numeric syscall can mint those authorities.
                _=>return Err(Error::Denied),
            };
            Ok(Some(reply))
        })();
        match result {
            Ok(Some(reply))=>self.native_reply(idx,reply),
            Ok(None)=>{},
            Err(err)=>self.native_reply(idx,Reply::error(err)),
        }
    }
}
