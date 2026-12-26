//! TC135 guest regression adapted from Cranelift 17b44382, link_rs031_indexing.
//! Exercise the real typed copy trap. The short case deliberately exceeds a
//! subobject and checks Anka's protection policy, not portable C behavior.
use super::super::compiler_cases::{self, Case, Outcome::*};
use crate::anka64::{
    core::Anka64Core,
    fabric::{AggregateRegion, Fabric},
    scoped_pointers::ScopedPointer,
};
use std::cell::Cell;

// Anka int is eight bytes. Data starts at 16 in a 64-byte local. The
// dynamic index advances another 16. Only the member's end differs.
// The control uses a real two-element Pair array.
const FIT: &[u8] = br#"struct Pair {int lo;int hi;};
struct Box {int prefix[2];struct Pair data[2];int suffix[2];};
int put(struct Pair *p,int i){
    struct Pair v={1229782938247303441,2459565876494606882};
    p[i]=v;
    return 42;
}
int main(void){
    struct Box b={{1,2},{{3,4},{5,6}},{7,8}};
    void *base=b.data;
    return put(base,1);
}
"#;
const SHORT: &[u8] = br#"struct Pair {int lo;int hi;};
struct Box {int prefix[2];int data[3];int suffix[3];};
int put(struct Pair *p,int i){
    struct Pair v={1229782938247303441,2459565876494606882};
    p[i]=v;
    return 42;
}
int main(void){
    struct Box b={{1,2},{3,4,5},{6,7,8}};
    void *base=b.data;
    return put(base,1);
}
"#;

const CASES: &[Case] = &[
    ("16-byte assignment with exactly 16 bytes left", Exit, &[FIT]),
    ("16-byte assignment with only 8 bytes left", Fault, &[SHORT]),
];

// compiler_cases runs each single-module case once on Stage-3 and twice
// on ABI-2. Require a distinct observation for every guest invocation.
const REMAINING: [u64; 6] = [16, 8, 16, 16, 8, 8];

#[derive(Clone, Copy, Default)]
struct Watch {
    parent: Option<ScopedPointer>,
    completed: usize,
}
std::thread_local! {
    static WATCH: Cell<Option<Watch>> = const { Cell::new(None) };
}

pub(crate) struct Snapshot {
    parent: AggregateRegion,
    before: [u8; 64],
    incoming: [u8; 16],
    remaining: u64,
}

// Observe only the test thread. The parent comes from the guest's original
// aggregate registration. Never widen the destination to inspect its guards.
pub(crate) fn before(
    core: &Anka64Core,
    fabric: &Fabric,
    words: &[u64; 16],
    kinds: &[Option<ScopedPointer>; 6],
) -> Option<Snapshot> {
    WATCH.with(|slot| {
        let mut watch = slot.get()?;
        if words[1] == 0 && words[4] == 64 {
            watch.parent = kinds[1];
            slot.set(Some(watch));
            return None;
        }
        if words[1] != 3 {
            return None;
        }
        let parent = watch.parent?;
        let dst = kinds[1]?;
        if dst.words()[0] != parent.words()[0] {
            return None;
        }
        let remaining = REMAINING[watch.completed];
        let member = core.aggregate_view(fabric, parent, 16, 16 + remaining).unwrap();
        let indexed = fabric.scoped_pointers.add(member, core.domain.0, 16).unwrap();
        assert_eq!(dst, indexed, "wrong backing, cursor or narrowed view");
        assert_eq!(words[2..4], dst.words());
        assert!(core.aggregate_region(fabric, dst, remaining, true).is_ok());
        assert!(core.aggregate_region(fabric, dst, remaining + 1, true).is_err());

        let header = core.aggregate_region(fabric, kinds[3].unwrap(), 24, false).unwrap();
        let desc = fabric.aggregate_bytes(header).unwrap();
        assert_eq!(&desc[..8], &135u64.to_le_bytes());
        assert_eq!(&desc[8..16], &16u64.to_le_bytes());
        let source = core.aggregate_region(fabric, kinds[2].unwrap(), 16, false).unwrap();
        let incoming: [u8; 16] = fabric.aggregate_bytes(source).unwrap().try_into().unwrap();
        assert_eq!(&incoming[..8], &[0x11; 8]);
        assert_eq!(&incoming[8..], &[0x22; 8]);

        let parent = core.aggregate_region(fabric, parent, 64, false).unwrap();
        let before: [u8; 64] = fabric.aggregate_bytes(parent).unwrap().try_into().unwrap();
        for (i, word) in before.chunks_exact(8).enumerate() {
            assert_eq!(word, &(i as u64 + 1).to_le_bytes(), "initial word {i}");
        }
        Some(Snapshot { parent, before, incoming, remaining })
    })
}

impl Snapshot {
    // Called before either resume or fault cleanup, while the frame is live.
    pub(crate) fn finish(self, fabric: &Fabric, committed: bool) {
        let mut expected = self.before;
        if self.remaining == 16 {
            expected[32..48].copy_from_slice(&self.incoming);
        }
        let after = fabric.aggregate_bytes(self.parent).unwrap();
        assert_eq!(after, &expected[..], "partial store or damage to neighboring bytes");
        assert_eq!(committed, self.remaining == 16, "unexpected aggregate outcome");
        WATCH.with(|slot| {
            let mut watch = slot.get().unwrap();
            watch.completed += 1;
            watch.parent = None;
            slot.set(Some(watch));
            eprintln!("TC135 checked copy={} remaining={} committed={} verified_bytes=64",
                      watch.completed, self.remaining, committed);
        });
    }
}

#[test]
#[ignore = "TC135 exact fixed point and full-backing snapshots through both guest compilers"]
fn tc135_partial_store_both_compilers() {
    assert!(WATCH.with(|s| s.replace(Some(Watch::default()))).is_none());
    compiler_cases::run("TC135-copy", "tc135-copy-abi2", CASES, super::bundle);
    let watch = WATCH.with(|s| s.take()).unwrap();
    assert_eq!(watch.completed, REMAINING.len(), "missing typed copy observation");
}
