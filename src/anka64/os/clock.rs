//! TC211. A trusted launch chooses one wall clock for one protected child.
//! The host source is never consulted by the virtual or unbound paths.
use super::{Kernel, ProcessKey, ProcessState};
use std::num::NonZeroU64;
use std::time::{SystemTime, UNIX_EPOCH};

#[derive(Debug)]
pub struct ClockAuthority(Source);

#[derive(Clone, Debug)]
enum Source {
    Host,
    Virtual { seconds: Option<i64>, rate: NonZeroU64, remaining: u64 },
}

impl ClockAuthority {
    /// Explicitly permit observation of host UTC, including clock adjustments.
    pub fn host_wall() -> Self { Self(Source::Host) }

    /// Unix epoch in seconds plus completed guest instructions divided by rate.
    pub fn virtual_wall(epoch: i64, ticks_per_second: u64) -> Option<Self> {
        let rate = NonZeroU64::new(ticks_per_second)?;
        if epoch < 0 { return None; }
        Some(Self(Source::Virtual { seconds: Some(epoch), rate, remaining: rate.get() }))
    }
}

#[derive(Clone, Debug)]
pub(super) struct Binding {
    owner: ProcessKey,
    source: Source,
}

// Negative results are private wire statuses. Only nonnegative seconds succeed.
const DENIED: i64 = -1;
const OVERFLOW: i64 = -2;
const UNAVAILABLE: i64 = -3;

fn host_seconds(now: SystemTime) -> i64 {
    match now.duration_since(UNIX_EPOCH) {
        Ok(d) => i64::try_from(d.as_secs()).unwrap_or(OVERFLOW),
        Err(_) => UNAVAILABLE,
    }
}

impl Binding {
    pub(super) fn commit(&mut self) {
        if let Source::Virtual { seconds, rate, remaining } = &mut self.source {
            *remaining -= 1;
            if *remaining == 0 {
                *remaining = rate.get();
                *seconds = seconds.and_then(|s| s.checked_add(1));
            }
        }
    }

    fn read(&self, caller: ProcessKey) -> i64 {
        if self.owner != caller { return DENIED; }
        match &self.source {
            Source::Host => host_seconds(SystemTime::now()),
            Source::Virtual { seconds, .. } => seconds.unwrap_or(OVERFLOW),
        }
    }
}

impl Kernel {
    pub(crate) fn bind_clock(&mut self, key: ProcessKey, grant: ClockAuthority) -> Result<(), ()> {
        let p = self.processes.get_mut(key.slot).ok_or(())?;
        if p.generation != key.generation || p.state != ProcessState::Running
            || !p.core.protected_application() || p.clock.is_some() {
            return Err(());
        }
        p.clock = Some(Binding { owner: key, source: grant.0 });
        Ok(())
    }

    pub(super) fn clock_result(&self, slot: usize) -> u64 {
        let p = &self.processes[slot];
        let key = ProcessKey { slot, generation: p.generation };
        p.clock.as_ref().map_or(DENIED, |b| b.read(key)) as u64
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn tc211_clock_boundaries() {
        assert!(ClockAuthority::virtual_wall(-1, 1).is_none());
        assert!(ClockAuthority::virtual_wall(0, 0).is_none());
        let owner = ProcessKey { slot: 1, generation: 2 };
        let mut b = Binding { owner, source: ClockAuthority::virtual_wall(0, 3).unwrap().0 };
        assert_eq!(b.read(ProcessKey { slot: 0, ..owner }), DENIED);
        assert_eq!(b.read(ProcessKey { generation: 3, ..owner }), DENIED);
        for tick in 0..13 {
            assert_eq!(b.read(owner), tick / 3);
            assert_eq!(b.read(owner), tick / 3);
            b.commit();
        }
        b.source = ClockAuthority::virtual_wall(i64::MAX, 1).unwrap().0;
        assert_eq!(b.read(owner), i64::MAX);
        b.commit();
        b.commit();
        assert_eq!(b.read(owner), OVERFLOW);
        b.source = ClockAuthority::virtual_wall(11, u64::MAX).unwrap().0;
        b.commit();
        assert_eq!(b.read(owner), 11);
    }

    #[test]
    fn tc211_clock_host_conversion() {
        use std::time::Duration;
        assert_eq!(host_seconds(UNIX_EPOCH), 0);
        assert_eq!(host_seconds(UNIX_EPOCH + Duration::new(17, 999_999_999)), 17);
        assert_eq!(host_seconds(UNIX_EPOCH - Duration::from_secs(1)), UNAVAILABLE);
    }
}
