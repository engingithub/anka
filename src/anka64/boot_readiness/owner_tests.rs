use super::*;
fn config() -> Config {
    Config { installation: [1; 32], scope: [2; 32], inventory: [3; 32], revision: 1,
        age: 20, max_bytes: 1000, entries: std::array::from_fn(|i| [i as u8 + 4; 32]) }
}
fn n(tick: u64) -> Now { Now { tick, wall: 1000 + tick } }
fn owner() -> Owner { Owner::new(config(), 25, 100, n(0), 41, 42).unwrap() }
fn accepted(o: &mut Owner, q: &Query, at: u64) -> Result<(), ()> {
    o.complete(q, at, 800, true, true, 1, n(at), true)
}
fn candidate() -> Owner {
    let mut o = owner();
    for slot in 1..=12 {
        let q = o.begin(&config(), slot, n(1), true).unwrap();
        accepted(&mut o, &q, 1).unwrap();
    }
    o
}
#[test]
fn br110_owner_twelve_roles_then_exactly_one_final_check() {
    let mut o = candidate(); let v = o.view();
    assert_eq!((v.mode, v.done, v.remaining), (Mode::Candidate, 12, 1));
    assert!(o.check(&config(), v.owner, v.incarnation, n(2), true));
    assert_eq!(o.view().remaining, 0);
    let closed = o.view();
    assert!(!o.check(&config(), v.owner, v.incarnation, n(2), true));
    assert_eq!(closed, o.view());
    assert_eq!((closed.boot, closed.consumed, closed.deadline), (41, 42, 100));
}
#[test]
fn br110_owner_rejects_invalid_config_allocation_and_clock() {
    let c = config();
    for work in [0, 24, 4097, u64::MAX] {
        assert!(Owner::new(c.clone(), work, 100, n(0), 0, 0).is_err());
    }
    for end in [0, 301, u64::MAX] {
        assert!(Owner::new(c.clone(), 25, end, n(0), 0, 0).is_err());
    }
    for age in [0, 301, u64::MAX] {
        let mut x = c.clone(); x.age = age;
        assert!(Owner::new(x, 25, 100, n(0), 0, 0).is_err());
    }
    for bytes in [0, 65537] {
        let mut x = c.clone(); x.max_bytes = bytes;
        assert!(Owner::new(x, 25, 100, n(0), 0, 0).is_err());
    }
    for field in 0..5 {
        let mut x = c.clone();
        match field { 0 => x.installation = [0;32], 1 => x.scope = [0;32],
            2 => x.inventory = [0;32], 3 => x.revision = 0, _ => x.entries[11] = [0;32] }
        assert!(Owner::new(x, 25, 100, n(0), 0, 0).is_err());
    }
    assert!(Owner::new(c, 25, 100, Now { tick: 0, wall: 0 }, 0, 0).is_err());
}
#[test]
fn br110_owner_config_substitutions_close_without_refund() {
    for field in 0..8 {
        let mut o = owner(); let mut c = config();
        match field { 0 => c.installation[31] ^= 1, 1 => c.scope[31] ^= 1,
            2 => c.inventory[31] ^= 1, 3 => c.revision += 1, 4 => c.age += 1,
            5 => c.max_bytes += 1, 6 => c.entries[0][31] ^= 1, _ => c.entries[11][31] ^= 1 }
        assert!(o.begin(&c, 1, n(0), true).is_err());
        assert_eq!((o.view().mode, o.view().remaining), (Mode::Closed, 24));
    }
}
#[test]
fn br110_owner_exact_reply_correlation_rejects_each_substitution() {
    for field in 0..9 {
        let mut o = owner(); let mut q = o.begin(&config(), 1, n(0), true).unwrap();
        match field { 0 => q.owner += 1, 1 => q.incarnation += 1, 2 => q.sequence += 1,
            3 => q.started += 1, 4 => q.slot += 1, 5 => q.entry[31] ^= 1,
            6 => q.config.inventory[31] ^= 1, 7 => q.config.revision += 1,
            _ => q.config.entries[11][31] ^= 1 }
        assert!(accepted(&mut o, &q, 2).is_err());
        assert_eq!((o.view().mode, o.view().remaining), (Mode::Closed, 23));
    }
}
#[test]
fn br110_owner_reply_shape_and_untrusted_evidence_deny() {
    for case in 0..7 {
        let mut o = owner(); let q = o.begin(&config(), 1, n(2), true).unwrap();
        let (bytes, checked, available, source, observed, current) = match case {
            0 => (0, true, true, 1, 2, true), 1 => (1001, true, true, 1, 2, true),
            2 => (800, false, true, 1, 2, true), 3 => (800, true, false, 1, 2, true),
            4 => (800, true, true, 2, 2, true), 5 => (800, true, true, 1, 1, true),
            _ => (800, true, true, 1, 2, false) };
        assert!(o.complete(&q, observed, bytes, checked, available, source, n(2), current).is_err());
        assert_eq!(o.view().mode, Mode::Closed);
    }
    let mut o = owner(); let q = o.begin(&config(), 1, n(2), true).unwrap();
    assert!(o.complete(&q, 4, 800, true, true, 1, n(3), true).is_err());
}
#[test]
fn br110_owner_exclusive_deadline_age_and_clock_rollback() {
    for now in [n(20), n(100), Now { tick: 0, wall: 999 }] {
        let mut o = owner(); let q = o.begin(&config(), 1, n(0), true).unwrap();
        assert!(o.complete(&q, now.tick, 800, true, true, 1, now, true).is_err());
    }
    let mut o = owner(); let q = o.begin(&config(), 1, n(3), true).unwrap();
    assert!(o.complete(&q, 3, 800, true, true, 1, n(2), true).is_err());
    assert_eq!(o.view().last, n(3));
}
#[test]
fn br110_owner_later_observations_never_refresh_earliest_expiry() {
    let mut o = owner();
    let q = o.begin(&config(), 1, n(0), true).unwrap(); accepted(&mut o, &q, 5).unwrap();
    assert_eq!(o.view().expires, 20);
    let q = o.begin(&config(), 2, n(10), true).unwrap(); accepted(&mut o, &q, 19).unwrap();
    assert_eq!(o.view().expires, 20);
    assert!(o.begin(&config(), 3, n(20), true).is_err());
}
#[test]
fn br110_owner_busy_skipped_duplicate_slots_and_replay_are_terminal() {
    for slot in [0, 2, 13, usize::MAX] {
        let mut o = owner(); assert!(o.begin(&config(), slot, n(0), true).is_err());
    }
    let mut o = owner(); let q = o.begin(&config(), 1, n(0), true).unwrap();
    assert!(o.begin(&config(), 1, n(0), true).is_err());
    let v = o.view(); assert!(accepted(&mut o, &q, 1).is_err()); assert_eq!(o.view(), v);
    let mut o = owner(); let q = o.begin(&config(), 1, n(0), true).unwrap();
    accepted(&mut o, &q, 1).unwrap(); assert!(accepted(&mut o, &q, 1).is_err());
}
#[test]
fn br110_owner_cancel_does_not_refill_or_mutate_boot_markers() {
    let mut o = owner(); let q = o.begin(&config(), 1, n(0), true).unwrap();
    o.close(n(2)); let v = o.view();
    o.close(n(100)); assert_eq!(v, o.view());
    assert!(accepted(&mut o, &q, 2).is_err()); assert_eq!(v, o.view());
    assert_eq!((v.boot, v.consumed, v.remaining), (41, 42, 23));
}
#[test]
fn br110_owner_final_check_revalidates_every_binding_and_closes_on_denial() {
    for case in 0..5 {
        let mut o = candidate(); let v = o.view(); let mut c = config();
        if case == 0 { c.inventory[31] ^= 1; }
        assert!(!o.check(&c, v.owner + u64::from(case == 1), v.incarnation + u64::from(case == 2),
            if case == 3 { n(21) } else { n(2) }, case != 4));
        assert_eq!((o.view().mode, o.view().remaining), (Mode::Closed, 0));
    }
}
#[test]
fn br110_owner_exhaustion_sequence_and_age_overflow_fail_closed() {
    let mut o = owner(); o.state.remaining = 0;
    assert!(o.begin(&config(), 1, n(0), true).is_err()); assert_eq!(o.view().remaining, 0);
    let mut o = owner(); o.state.sequence = u64::MAX;
    assert!(o.begin(&config(), 1, n(0), true).is_err()); assert_eq!(o.view().sequence, u64::MAX);
    let near = Now { tick: u64::MAX - 10, wall: 1000 };
    let mut o = Owner::new(config(), 25, u64::MAX, near, 0, 0).unwrap();
    assert!(o.begin(&config(), 1, near, true).is_err());
}
#[test]
fn br110_owner_new_process_local_allocation_cannot_reuse_old_query() {
    let mut a = owner(); let mut b = owner();
    let qa = a.begin(&config(), 1, n(0), true).unwrap();
    let qb = b.begin(&config(), 1, n(0), true).unwrap();
    assert_ne!(qa.owner, qb.owner); assert_ne!(qa.incarnation, qb.incarnation);
    assert!(accepted(&mut b, &qa, 0).is_err());
    assert_eq!(a.view().mode, Mode::Pending);
}
