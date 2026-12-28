//! PAT1 operand capture and non-fallible TC107 writeback.
use super::*;
use crate::anka64::{
    atomic::{Error,Instruction},
    fabric::{AtomicContext,AtomicData,AtomicOperands},
};

impl Anka64Core {
    fn pat_context(&self,fabric:&Fabric) -> Result<AtomicContext<'_>,Error> {
        if !self.protected_context_enabled || !fabric.protected_atomics_enabled() {
            return Err(Error::Disabled);
        }
        let state=self.frame_current(fabric).map_err(|_|Error::Authority)?;
        let active=state.active.last().ok_or(Error::Authority)?;
        let frame=&state.program.frames[active.manifest];
        let pc=self.pc-state.code_base;
        if state.pending_entry.is_some() || active.call_depth!=self.return_stack.len()
            || pc<=frame.entry || pc>=frame.end {return Err(Error::Authority);}
        Ok(AtomicContext{agent:self.agent,domain:self.domain,context:self.context_id,
            owner:self.heap_owner,map:&self.address_map})
    }

    /// Trusted loader hook after allocation and before use. Never reachable
    /// from an instruction, guest metadata or an implicit RW grant.
    pub fn reserve_protected_atomic(&self,fabric:&mut Fabric,address:u8,bytes:u8,
        permissions:Permissions,initialized:bool) -> Result<u64,Error> {
        let c=self.pat_context(fabric)?;
        let p=self.captured_pointer(address).map_err(|_|Error::Kind)?.ok_or(Error::Kind)?;
        let state=self.pointer_frames.as_ref().unwrap();
        for frame in &state.active {
            for (local,decl) in frame.locals.iter().zip(&state.program.frames[frame.manifest].locals) {
                if local.words()[0]==p.words()[0] && decl.pointer_slot!=(bytes==16) {
                    return Err(Error::Kind);
                }
            }
        }
        fabric.reserve_pat(c,p,bytes,permissions.0,initialized)
    }

    fn capture_atomic(&self,r:Option<u8>,pair:bool) -> Result<AtomicData,Error> {
        let Some(r)=r else {return Ok(AtomicData::None);};
        if pair {
            return self.captured_pointer(r).map(AtomicData::Pointer).map_err(|_|Error::Kind);
        }
        if r<12 && self.pointer_pairs[r as usize/2].is_some() {return Err(Error::Kind);}
        Ok(AtomicData::Word(self.r[r as usize]))
    }

    pub(super) fn execute_pat(&mut self,fabric:&mut Fabric,ins:Instruction) -> Result<(),Error> {
        let c=self.pat_context(fabric)?;
        let typed=ins.bytes==16;
        let operands=AtomicOperands {
            address:self.captured_pointer(ins.address).map_err(|_|Error::Kind)?.ok_or(Error::Kind)?,
            input:self.capture_atomic(ins.input,typed && !ins.op.address())?,
            extra:self.capture_atomic(ins.extra,typed && ins.op.cas())?,
        };
        let (data,write)=fabric.execute_atomic(c,ins,operands)?;
        match data {
            AtomicData::None=>{},
            AtomicData::Word(x)=>self.write_register(ins.result.unwrap() as usize,x),
            AtomicData::Pointer(p)=>{
                let r=ins.result.unwrap() as usize;
                let [a,b]=p.map_or([0,0],|v|v.words());
                self.r[r]=a;
                self.r[r+1]=b;
                self.pointer_pairs[r/2]=p;
            }
        }
        if let Some(r)=ins.flag {self.write_register(r as usize,u64::from(write));}
        Ok(())
    }

    pub(super) fn pat_fault(&self,ins:Instruction,error:Error) -> StepResult {
        let reason=match error {
            Error::Alignment=>FaultReason::AlignmentFault,
            Error::Kind=>FaultReason::ArithmeticOperandKind,
            Error::Bounds=>FaultReason::InvalidSpan,
            Error::Rank=>FaultReason::AtomicRankExhausted,
            Error::Disabled|Error::Invalid=>FaultReason::IllegalInstruction,
            _=>FaultReason::NoCapability,
        };
        let width=match ins.bytes {2=>Width::Half,4=>Width::Word,8=>Width::Double,_=>Width::Byte};
        StepResult::Fault(FaultRecord{agent:self.agent,domain:self.domain,privilege:self.privilege,
            transaction:TransactionId(0),object:ObjectId(0),generation:None,offset:0,
            width,length:ins.bytes as u64,kind:AccessKind::Atomic,pc:Some(self.pc),reason})
    }
}
