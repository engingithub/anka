# TC167 explicit discard

Stage3 qcfbinary and ABI2 q63 consume one cast operand through q47 at
precedence 11. For an unqualified base type of void (type 3), they keep the
operand code, clear constant and null evidence, and return a non-lvalue void
type. No instruction is required for the conversion itself. A pointer to void
has a different type and still goes through the pointer conversion rules.
Existing expression-depth and work accounting covers each nested cast.

Thus (void)x++ performs one update. (void)(x+1) discards the sum, whereas
(void)x+1 attempts arithmetic on void and fails. A discarded protected read
or indirect call still has to perform its usual checks. Existing rules for
void calls, static initializers and integer constant expressions are unchanged.

## Evidence

The Kleis model starts with the outcome of ordinary operand evaluation. It
retains the ordered trace identity, store identity and protected packet.
These are abstract inputs. The model checks the discard transition, consumer
rules and backend agreement predicate. It does not prove that either C
parser implements the transition or that an actual machine load faults.

Run from the repository root with KLEIS_BIN set to the executable and
KLEIS_ROOT set to the directory containing stdlib/prelude.kleis.

    bash scripts/check-anka110-void-discard-runtime.sh --all

The laptop runner checks formal assertions and their negations, native
storage, matching AOM bytes and diagnostics, work exhaustion, object casts,
Rust storage preflight, exact fixed point and protected execution. The 20
shared programs cover nine normal exits (42), two required protection faults
and nine compile errors. Native tests compare compiled objects for the two
fault cases. Only guest execution checks the faults. The nested postfix
test also compares the complete AOM to plain x++ and checks the exact work
budget and one step less. No resource profile is modified.

For separate stages use --formal, --native, --quick (through Rust storage),
or --guest-only (storage and protected execution). Each run prints its log
directory under target/void-discard-acceptance by default. The wider release
library regression is separate.

    bash scripts/check-anka110-void-discard-runtime.sh --storage-only
    bash scripts/check-anka110-void-discard-runtime.sh --library-only

Both modes use config/compiler-storage-large.conf when
ANKA_COMPILER_STORAGE_CONFIG is unset. They retain the caller's service memory
and Cargo target settings. The first runs FM150 and TC145 with exact names
and uncaptured diagnostics. The second repeats that check before running the
ordinary release library serially. It stops if either preflight fails.
