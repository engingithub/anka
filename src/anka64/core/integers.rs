//! TC137: validate both ordinary-word operands before the caller commits rd.
use super::*;
use crate::anka64::desc::CheckedIntegerOp;
impl Anka64Core {
    pub(super) fn checked_integer(op:CheckedIntegerOp,a:u64,b:u64)->Result<u64,FaultReason> {
        use CheckedIntegerOp::*;
        match op {
            UnsignedDiv | UnsignedRem => {
                if b==0 {Err(FaultReason::DivideByZero)}
                else {Ok(if op==UnsignedDiv {a/b} else {a%b})}
            }
            Add => (a as i64).checked_add(b as i64).map(|n|n as u64).ok_or(FaultReason::ArithmeticOverflow),
            Sub => (a as i64).checked_sub(b as i64).map(|n|n as u64).ok_or(FaultReason::ArithmeticOverflow),
            Mul => (a as i64).checked_mul(b as i64).map(|n|n as u64).ok_or(FaultReason::ArithmeticOverflow),
            SignedShl | UnsignedShl | SignedShr | UnsignedShr => {
                if b>=64 {return Err(FaultReason::ArithmeticShift);}
                match op {
                    SignedShl => {
                        if a>i64::MAX as u64 || a>(i64::MAX as u64 >> b) {
                            Err(FaultReason::ArithmeticOverflow)
                        } else {Ok(a<<b)}
                    }
                    UnsignedShl=>Ok(a<<b), SignedShr=>Ok(((a as i64)>>b) as u64),
                    UnsignedShr=>Ok(a>>b), _=>unreachable!(),
                }
            }
        }
    }
}
