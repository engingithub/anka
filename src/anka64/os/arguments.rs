//! TC213. A one-shot argument image for one admitted application.
//! No environment, host pointer, file handle or input stream is transferred.
use super::{Kernel, ProcessKey, ProcessState};

pub struct ArgumentAuthority {
    count: usize,
    data: Vec<u8>,
}

// PreparedRun diagnostics must not print the launch text.
impl std::fmt::Debug for ArgumentAuthority {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        f.debug_struct("ArgumentAuthority").field("count", &self.count)
            .field("bytes", &self.data.len()).finish()
    }
}

impl ArgumentAuthority {
    /// max_args includes argv[0]. max_bytes includes every terminating NUL.
    /// The protected ABI uses 16 bytes per pointer, including the sentinel.
    pub fn provision(args: &[&[u8]], max_args: usize, max_bytes: usize) -> Option<Self> {
        let count = args.len();
        if count > max_args || args.first()?.is_empty() { return None; }
        let vector = count.checked_add(1)?.checked_mul(16)?;
        i64::try_from(vector).ok()?;
        let mut length = 0usize;
        for arg in args {
            length = length.checked_add(arg.len())?.checked_add(1)?;
            if length > max_bytes || arg.contains(&0) { return None; }
        }
        i64::try_from(length).ok()?;
        let mut data = Vec::new();
        data.try_reserve_exact(length).ok()?;
        if data.capacity() > max_bytes { return None; }
        for arg in args {
            data.extend_from_slice(arg);
            data.push(0);
        }
        Some(Self { count, data })
    }
}

enum Phase { Count, Length, Byte(usize), Spent }

pub(super) struct Binding {
    owner: ProcessKey,
    grant: Option<ArgumentAuthority>,
    phase: Phase,
}

impl Binding {
    fn read(&mut self, op: u64, index: u64, reserved: u64) -> u64 {
        // Any error burns this grant. Keep the owner until retirement to
        // reject re-binding even after the final byte has been delivered.
        let Some(grant) = self.grant.take() else { return u64::MAX; };
        let phase = std::mem::replace(&mut self.phase, Phase::Spent);
        if reserved != 0 { return u64::MAX; }
        let (value, next) = match (phase, op) {
            (Phase::Count, 1) if index == 0 => (grant.count as u64, Phase::Length),
            (Phase::Length, 2) if index == 0 => (grant.data.len() as u64, Phase::Byte(0)),
            (Phase::Byte(i), 3) if index == i as u64 => {
                let byte = grant.data[i] as u64;
                if i + 1 == grant.data.len() { return byte; }
                (byte, Phase::Byte(i + 1))
            }
            _ => return u64::MAX,
        };
        self.grant = Some(grant);
        self.phase = next;
        value
    }
}

impl Kernel {
    pub(crate) fn bind_arguments(&mut self, key: ProcessKey, grant: ArgumentAuthority) -> Result<(), ()> {
        let p = self.processes.get(key.slot).ok_or(())?;
        if self.arguments.is_some() || p.state != ProcessState::Running ||
            p.generation != key.generation || !p.core.protected_application() { return Err(()); }
        self.arguments = Some(Binding { owner: key, grant: Some(grant), phase: Phase::Count });
        Ok(())
    }

    pub(super) fn retire_arguments(&mut self, slot: usize) {
        if self.arguments.as_ref().is_some_and(|b| b.owner.slot == slot) { self.arguments = None; }
    }

    pub(super) fn argument_request(&mut self, slot: usize, op: u64, index: u64, reserved: u64) -> u64 {
        let key = ProcessKey { slot, generation: self.processes[slot].generation };
        match self.arguments.as_mut() {
            Some(b) if b.owner == key => b.read(op, index, reserved),
            _ => u64::MAX,
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn tc213_arguments_limits() {
        let args: &[&[u8]] = &[b"nano", b"", b"\xff"];
        let grant = ArgumentAuthority::provision(args, 3, 8).unwrap();
        assert_eq!(grant.data, b"nano\0\0\xff\0");
        assert!(ArgumentAuthority::provision(args, 2, 8).is_none());
        assert!(ArgumentAuthority::provision(args, 3, 7).is_none());
        assert!(ArgumentAuthority::provision(&[], 3, 8).is_none());
        assert!(ArgumentAuthority::provision(&[b""], 3, 8).is_none());
        assert!(ArgumentAuthority::provision(&[b"x",b"a\0b"], 3, 8).is_none());
    }

    fn fixture() -> Binding {
        Binding { owner: ProcessKey { slot: 0, generation: 1 },
            grant: ArgumentAuthority::provision(&[b"x",b""], 2, 3), phase: Phase::Count }
    }

    #[test]
    fn tc213_arguments_consumed() {
        let mut b = fixture();
        assert_eq!(b.read(1,0,0),2);
        assert_eq!(b.read(2,0,0),3);
        assert_eq!(b.read(3,0,0),120);
        assert_eq!(b.read(3,1,0),0);
        assert_eq!(b.read(3,2,0),0);
        assert!(b.grant.is_none());
        assert_eq!(b.read(1,0,0),u64::MAX);
    }

    #[test]
    fn tc213_arguments_bad_order() {
        for (op,index,z) in [(1,0,0),(2,0,0),(3,0,0),(3,2,0),(3,1,1),(99,1,0)] {
            let mut b = fixture();
            assert_eq!(b.read(1,0,0),2);
            assert_eq!(b.read(2,0,0),3);
            assert_eq!(b.read(3,0,0),120);
            assert_eq!(b.read(op,index,z),u64::MAX);
            assert_eq!(b.read(3,1,0),u64::MAX);
            assert!(b.grant.is_none());
        }
    }
}
