//! PAT1, the sequentially consistent protected atomic instruction.
//! Only the trusted loader can opt in or reserve cells. No guest grant API.
use super::desc;

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum Op {
    Load, Store, Exchange, Cas, WeakCas, Add, Sub, And, Or, Xor, Nand,
    SignedMin, SignedMax, UnsignedMin, UnsignedMax,
    Forward, Backward, AddressAnd, AddressOr, AddressXor,
}
use Op::*;

const SCALARS: [Op; 15] = [Load, Store, Exchange, Cas, WeakCas, Add, Sub, And,
    Or, Xor, Nand, SignedMin, SignedMax, UnsignedMin, UnsignedMax];
const POINTERS: [Op; 10] = [Load, Store, Exchange, Cas, WeakCas, Forward, Backward,
    AddressAnd, AddressOr, AddressXor];

impl Op {
    pub fn cas(self) -> bool { matches!(self, Cas | WeakCas) }
    pub fn scaled(self) -> bool { matches!(self, Forward | Backward) }
    pub fn address(self) -> bool { self.scaled() || matches!(self, AddressAnd | AddressOr | AddressXor) }
    pub(crate) fn permissions(self) -> u8 {
        match self { Load => 9, Store => 10, _ => 11 }
    }
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct Instruction {
    pub op: Op,
    pub bytes: u8,
    pub address: u8,
    pub result: Option<u8>,
    pub input: Option<u8>,
    /// Expected operand on CAS, positive element scale on forward/backward.
    pub extra: Option<u8>,
    pub flag: Option<u8>,
}

impl Instruction {
    fn valid(&self) -> bool {
        let pair = |r:u8| r <= 10 && r%2 == 0;
        let a = self.address;
        if !pair(a) { return false; }
        let lane = |r:u8, typed:bool| r!=a && r!=a+1 && if typed {pair(r)} else {r<=12};
        let typed = self.bytes == 16;
        let op = self.op;
        if self.result.is_some() != (op!=Store) || self.input.is_some() != (op!=Load)
            || self.extra.is_some() != (op.cas() || op.scaled()) || self.flag.is_some()!=op.cas()
            || self.result.is_some_and(|r| !lane(r,typed))
            || self.input.is_some_and(|r| !lane(r,typed && !op.address()))
            || self.extra.is_some_and(|r| !lane(r,typed && op.cas())) {return false;}
        if let Some(f) = self.flag {
            if !lane(f,false) || self.result==Some(f) {return false;}
            if typed && [self.result,self.input,self.extra].into_iter().flatten()
                .any(|r| f==r || f==r+1) {return false;}
        }
        true
    }

    pub fn encode(self) -> Option<u32> {
        if !self.valid() {return None;}
        let (class,sub) = match self.bytes {
            16 => (1, POINTERS.iter().position(|&k|k==self.op)? as u32),
            1|2|4|8 => (0, (SCALARS.iter().position(|&k|k==self.op)? as u32)*4
                           + self.bytes.trailing_zeros()),
            _ => return None,
        };
        let reg = |r:Option<u8>| u32::from(r.unwrap_or(15));
        Some((u32::from(desc::PAT_OPCODE)<<26) | (reg(self.result)<<22)
            | ((u32::from(self.address)|class)<<18) | (reg(self.input)<<14)
            | (reg(self.extra)<<10) | (reg(self.flag)<<6) | sub)
    }

    pub fn decode(word:u32) -> Option<Self> {
        if word>>26 != u32::from(desc::PAT_OPCODE) {return None;}
        let sub = (word & 63) as usize;
        let address = ((word>>18)&15) as u8;
        let (op,bytes) = if address&1 != 0 {
            (*POINTERS.get(sub)?,16)
        } else { (*SCALARS.get(sub/4)?,1u8 << (sub%4)) };
        let reg = |shift:u32| {
            let r=((word>>shift)&15) as u8;
            (r!=15).then_some(r)
        };
        let insn=Self{op,bytes,address:address&14,result:reg(22),input:reg(14),
                      extra:reg(10),flag:reg(6)};
        insn.valid().then_some(insn)
    }
    pub(crate) fn listing(self) -> String {
        let r=|x:Option<u8>| x.map_or_else(||"-".to_owned(),|i|format!("r{i}"));
        format!("pat.{:?}.{} {}, [r{}], {}, {}, {}",self.op,self.bytes,r(self.result),
            self.address,r(self.input),r(self.extra),r(self.flag)).to_ascii_lowercase()
    }
}

#[derive(Clone, Copy, Debug)]
pub struct Limits {
    pub cells: usize,
    pub storage_bytes: usize,
    pub ranks: u64,
}

#[derive(Debug, Clone, Copy, Eq, PartialEq)]
pub enum Error {
    Disabled, Capacity, Busy, Invalid, Authority, Alignment, Kind, Uninitialized, Bounds, Rank,
}

#[derive(Debug, Clone, Copy, Eq, PartialEq)]
pub struct Progress {
    pub rank:u64,
    pub writes:u64,
    pub cells:usize,
    pub charged_bytes:usize,
}

#[derive(Debug, Clone, Copy, Eq, PartialEq)]
pub struct Event {
    pub rank:u64,
    pub writer:u64,
    pub write:bool,
    pub epoch:u64,
    pub op: Op,
    pub bytes:u8,
}

// Clip at the operand width before arithmetic, comparisons and publication.
pub(crate) fn scalar(op:Op, bytes:u8, old:u64, input:u64, expected:u64)
    -> Result<Option<u64>,Error> {
    let mask=u64::MAX >> (64-u32::from(bytes)*8);
    let sign=(mask>>1)+1;
    let a=old&mask;
    let b=input&mask;
    let next=match op {
        Load => return Ok(None),
        Cas|WeakCas if a != expected&mask => return Ok(None),
        Store|Exchange|Cas|WeakCas => b,
        Add => a.wrapping_add(b),
        Sub => a.wrapping_sub(b),
        And => a&b, Or => a|b, Xor => a^b, Nand => !(a&b),
        SignedMin => (a^sign).min(b^sign)^sign,
        SignedMax => (a^sign).max(b^sign)^sign,
        UnsignedMin => a.min(b), UnsignedMax => a.max(b),
        _ => return Err(Error::Invalid),
    };
    Ok(Some(next & mask))
}
