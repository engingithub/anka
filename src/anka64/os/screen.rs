//! TC212. Single-writer output for one admitted protected application.
//! Only a complete frame crosses from the private draft to the viewer.
use super::{Kernel, ProcessKey, ProcessState};
use std::sync::{Arc, Mutex, Weak};

#[derive(Debug)]
pub struct Frame {
    pub rows: usize,
    pub cols: usize,
    pub cursor: (usize, usize),
    pub forced: bool,
    pub sequence: u64,
    stride: usize,
    words: Vec<u64>,
}

impl Frame {
    /// Scalar, resolved style and zero-padded combining scalars.
    pub fn cell(&self, y: usize, x: usize) -> Option<&[u64]> {
        if y >= self.rows || x >= self.cols { return None; }
        let offset = (y * self.cols + x) * self.stride;
        self.words.get(offset..offset + self.stride)
    }
}

#[derive(Debug)]
struct Display {
    front: Frame,
    revoked: bool,
}

/// A viewer can revoke the writer. Dropping the sole viewer disconnects it.
#[derive(Debug)]
pub struct ScreenReceiver(Arc<Mutex<Display>>);

impl ScreenReceiver {
    /// Returns false on contention. Drop the receiver to disconnect unconditionally.
    pub fn revoke(&self) -> bool {
        let Ok(mut display) = self.0.try_lock() else { return false; };
        display.revoked = true;
        true
    }

    /// No borrowed guest data. Contention refuses a writer instead of blocking it.
    pub fn inspect<T>(&self, read: impl FnOnce(&Frame) -> T) -> Option<T> {
        let display = self.0.try_lock().ok()?;
        if display.front.sequence == 0 { return None; }
        Some(read(&display.front))
    }
}

#[derive(Debug)]
pub struct ScreenAuthority {
    viewer: Weak<Mutex<Display>>,
    draft: Frame,
    open: bool,
    cells: usize,
    marks: usize,
}

fn scalar(n: u64) -> bool {
    u32::try_from(n).ok().and_then(char::from_u32).is_some_and(|c| !c.is_control())
}

impl ScreenAuthority {
    /// The issuer budgets both planes in 64-bit words. No guest resize or
    /// extra queue can increase that reservation.
    pub fn provision(rows: usize, cols: usize, marks: usize, budget: usize)
        -> Option<(Self, ScreenReceiver)>
    {
        let stride = marks.checked_add(2)?;
        let words = rows.checked_mul(cols)?.checked_mul(stride)?;
        if words == 0 || words.checked_mul(2)? > budget { return None; }
        let allocate = || {
            let mut data = Vec::new();
            data.try_reserve_exact(words).ok()?;
            if data.capacity() != words { return None; }
            data.resize(words, 0);
            Some(Frame { rows, cols, stride, words: data, cursor: (0,0), forced: false, sequence: 0 })
        };
        let viewer = Arc::new(Mutex::new(Display { front: allocate()?, revoked: false }));
        let grant = Self { viewer: Arc::downgrade(&viewer), draft: allocate()?,
            open: false, cells: 0, marks: 0 };
        Some((grant, ScreenReceiver(viewer)))
    }

    fn request(&mut self, op: u64, a: u64, b: u64) -> Option<()> {
        // Any refusal invalidates the partial draft. A fresh BEGIN restarts it.
        let was_open = std::mem::take(&mut self.open);
        let viewer = self.viewer.upgrade()?;
        let mut display = viewer.try_lock().ok()?;
        if display.revoked { return None; }
        let f = &mut self.draft;
        let count = f.rows * f.cols;
        match op {
            1 if a == f.rows as u64 && b == f.cols as u64 => {
                self.cells = 0;
                self.marks = 0;
            }
            2 if was_open && self.cells < count && b < (1 << 19) => {
                let at = self.cells * f.stride;
                // Zero is a continuation column, never a row start or a run.
                if a == 0 {
                    if self.cells % f.cols == 0 || f.words[at-f.stride] == 0
                        || f.words[at-f.stride+1] != b { return None; }
                } else if !scalar(a) { return None; }
                f.words[at] = a;
                f.words[at+1] = b;
                f.words[at+2..at+f.stride].fill(0);
                self.cells += 1;
                self.marks = 0;
            }
            3 if was_open && self.cells != 0 && self.marks < f.stride-2
                && scalar(a) && b == 0 => {
                let at = (self.cells-1) * f.stride;
                if f.words[at] == 0 { return None; }
                f.words[at+2+self.marks] = a;
                self.marks += 1;
            }
            4 | 5 if was_open && self.cells == count && a < f.rows as u64 && b < f.cols as u64 => {
                f.sequence = display.front.sequence.checked_add(1)?;
                f.cursor = (a as usize,b as usize);
                f.forced = op == 5;
                std::mem::swap(f, &mut display.front);
                return Some(());
            }
            _ => return None,
        }
        self.open = true;
        Some(())
    }
}

pub(super) struct Binding {
    owner: ProcessKey,
    grant: ScreenAuthority,
}

impl Kernel {
    pub(crate) fn bind_screen(&mut self, key: ProcessKey, grant: ScreenAuthority) -> Result<(), ()> {
        let p = self.processes.get(key.slot).ok_or(())?;
        if self.screen.is_some() || p.state != ProcessState::Running ||
            p.generation != key.generation || !p.core.protected_application() { return Err(()); }
        self.screen = Some(Binding { owner: key, grant });
        Ok(())
    }

    pub(super) fn retire_screen(&mut self, slot: usize) {
        if self.screen.as_ref().is_some_and(|s| s.owner.slot == slot) { self.screen = None; }
    }

    pub(super) fn screen_request(&mut self, slot: usize, op: u64, a: u64, b: u64) -> u64 {
        let caller = ProcessKey { slot, generation: self.processes[slot].generation };
        if let Some(s) = self.screen.as_mut() {
            if s.owner == caller && s.grant.request(op, a, b).is_some() { return 0; }
        }
        u64::MAX
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn tc212_screen_budget() {
        assert!(ScreenAuthority::provision(0, 3, 0, 12).is_none());
        assert!(ScreenAuthority::provision(1, 2, 1, 11).is_none());
        assert!(ScreenAuthority::provision(1, 2, 1, 12).is_some());
        assert!(ScreenAuthority::provision(1, 2, usize::MAX, usize::MAX).is_none());
        assert!(ScreenAuthority::provision(usize::MAX, 2, 1, usize::MAX).is_none());
    }

    #[test]
    fn tc212_screen_atomicity() {
        let (mut s, rx) = ScreenAuthority::provision(1, 2, 1, 12).unwrap();
        assert!(s.request(2, 65, 0).is_none());
        s.request(1, 1, 2).unwrap();
        s.request(2, 30028, 1).unwrap();
        s.request(3, 769, 0).unwrap();
        s.request(2, 0, 1).unwrap();
        s.request(5, 0, 1).unwrap();
        for (op,a,b) in [(4,0,0),(2,27,0),(2,0xd800,0),(2,0x110000,0),
                         (2,65,1<<19),(3,769,0),(2,0,0),(1,2,1),(99,0,0)] {
            s.request(1,1,2).unwrap();
            assert!(s.request(op,a,b).is_none());
            assert!(s.request(2,65,0).is_none());
        }
        s.request(1,1,2).unwrap();
        s.request(2,65,0).unwrap();
        s.request(3,769,0).unwrap();
        assert!(s.request(3,769,0).is_none());
        s.request(1,1,2).unwrap();
        s.request(2,65,0).unwrap();
        s.request(2,66,0).unwrap();
        assert!(s.request(4,1,0).is_none());
        // Contention cannot block or invalidate the published frame.
        rx.inspect(|_| {
            assert!(!rx.revoke());
            assert!(s.request(1,1,2).is_none());
        }).unwrap();
        s.request(1,1,2).unwrap();
        s.request(2,30028,1).unwrap();
        assert!(s.request(2,0,2).is_none());
        s.request(1,1,2).unwrap();
        s.request(2,30028,1).unwrap();
        s.request(2,0,1).unwrap();
        assert!(s.request(3,769,0).is_none());
        rx.inspect(|f| {
            assert_eq!(f.sequence,1);
            assert!(f.forced);
            assert_eq!(f.cell(0,0).unwrap(), &[30028,1,769]);
            assert_eq!(f.cell(0,1).unwrap(), &[0,1,0]);
        }).unwrap();
    }

    #[test]
    fn tc212_screen_revocation() {
        let (mut s, rx) = ScreenAuthority::provision(1, 1, 0, 4).unwrap();
        s.request(1,1,1).unwrap();
        s.request(2,65,0).unwrap();
        assert!(rx.revoke());
        assert!(s.request(4,0,0).is_none());
        assert!(s.request(1,1,1).is_none());
        assert!(rx.inspect(|_| ()).is_none());
        let (mut other, viewer) = ScreenAuthority::provision(1,1,0,4).unwrap();
        drop(viewer);
        assert!(other.request(1,1,1).is_none());
    }
}
