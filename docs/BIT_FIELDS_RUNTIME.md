# TC156 — protected scalar bit-field runtime

2026-12-24. Implements the selected [TC156 bit-field contract](BIT_FIELDS.md)
in both AnkaCC producers. Corrected protected guest acceptance passed on the
laptop, including the previously failing TC144 test. A new full regression
is deferred to the next integration checkpoint; a fresh pinned dependency
audit remains pending. The user's laptop formal gate
reported 409 positive and 409 explicitly disproved hostile witnesses and
12 Python tests. No Rust compilation or Rust tests were run remotely.

## Compiler and metadata

* Both `ankacc2_stage3.c` and `ankacc2_abi2.c` use the existing checked
  integer constant-expression rules and canonical scalar storage layout.
  Same-rank, same-size units pack from the low bits. Unnamed fields and
  barriers affect geometry but are not named leaves. Direct union fields,
  unsupported kinds, named zero widths, excess widths, and direct field
  address/size queries fail closed.
* Member expressions carry a private unit geometry, not an address of the
  field. Loads project and promote; writes narrow, including signed and bool
  conversion. Compound/post-update lowering passes the evaluated RHS once
  to a single protected read-modify-write rather than two independent calls.
* Aggregate shape rows retain the three-word representation. Kind 7 in
  the low byte denotes a masked scalar leaf; bits 8–14 hold width and
  bits 15–20 shift. Existing kinds 0 (plain) and 1 (pointer) are unchanged.
  Multiple ordered nonoverlapping masks may occupy the same unit.
  Copy/zero affects named masks, not padding or unnamed bits. A pointer
  leaf follows the original TC135 typed transfer path.
* ATY1 v7 is emitted when exported types contain bit-fields; ATY1 v6
  remains the required non-bit-field format. Both readers require v7 if
  and only if a validated bit-field record is present. Local-only bit-fields
  do not force v7 when no such record is emitted. Field word 168 has bit 31
  as marker, bits 0–6 width and bits 7–12 shift. Other bits must be zero.
  AnkaLD and Rust's TypeEvidence replay selected geometry; complete module
  definitions must match exactly. Static scalar field initialization merges
  literal payload, keeping pointer relocations separate.

## Protection and resource boundaries

There is no new opcode, public field pointer, integer ABI, pointer kind,
POSIX semantic, or resource-policy increase. Existing aggregate service
33 has three new modes (7 read, 8 masked assignment, 9 masked arithmetic).
The descriptor in R4 carries width, shift, unit size, signed and boolean
bits; R5 carries the arithmetic selector for mode 9, R6 the evaluated
scalar, and R7 the unsigned/post-result flags. R2/R3 contain a protected
pointer to the **complete narrowed unit**. Other scalar/pointer lanes
are not result capabilities. The kernel validates the saved syscall
image, descriptor and exact view, current union state, current rights,
bounds, alignment, and overlapping protected cells through TC134/TC135
checks. Mode 9 evaluates in the promoted/common 64-bit kind with checked
signed arithmetic. The operation uses one exclusive Fabric borrow and
does not commit a store after a denied validation or arithmetic fault.

The existing aggregate byte-initialization shadow now represents eight
initialized bits per byte (ordinary stores mark all eight). Tracking,
scratch, layout, nesting, work, admission/output and custody ceilings
remain selected through the existing configs. The scalar operation
allocates no scratch storage. Shapes and unions reuse existing charged
descriptor storage; the internal three-word leaf retains its prior
machine size. Masked copy checks source initializedness before commit.
Masked destination units overlapping tags are refused, including when
selecting a union alternative. The existing typed union-transition
path must be used for changing alternatives.

**Contract-refinement limits:** ATY1 and aggregate recipes validate
declared layout, and generated accesses carry the matching unit
geometry. The new scalar service does not independently bind every
local instruction site to its declared bit-field identity: a hand-written
caller with a valid narrowed plain-storage view can supply another
valid mask within its existing scalar authority. That cannot grant
additional backing rights or access a protected cell, but independent
typed-site attestation remains open. Likewise the current TC142 byte
prefix can authorize a common initial sequence only through complete
matching allocation units; partial shared units are conservatively
refused. Heap storage keeps its existing zero-fill/initialization policy;
automatic aggregates have mask-level tracking. These are explicit
limits, not claims of full refinement of every Kleis proposition.

## Acceptance selections

Historical immutable evidence and formal predecessor pins are unchanged.
[Runtime source ledger](BIT_FIELDS_RUNTIME_SOURCE_PINS.json) binds this
candidate separately. The native TC140 geometry tool was rerun for
TC156 ([preflight](BIT_FIELDS_PREFLIGHT.json)); this does not establish
guest convergence. The focused native runner exercises actual C compiler
emitters and C linker, compares paired AOM bytes, and checks hostile
descriptors, independent modules, width/layout, shape boundaries,
the TC156 positive/fault witness source and predecessor code paths.
All **83** selected Python/native tests across eight suites passed on this
source revision ([log](BIT_FIELDS_NATIVE.log),
[verification](BIT_FIELDS_NATIVE_VERIFICATION.json)). The self-source
preflight passed separately.

```bash
bash scripts/check-anka110-bit-fields.sh
bash scripts/check-anka110-bit-fields-runtime.sh --native
bash scripts/check-anka110-bit-fields-runtime.sh --focused-only
bash scripts/check-anka110-bit-fields-runtime.sh --guest-only
```

The guest selection includes focused storage and protection tests, an
exact comparison of the two successive guest compiler AOM **and** linked
image, the positive probe (expected exit 42), and focused protection
faults through both Stage-3 and ABI-2. Each ABI-2 witness uses isolated
service custody and checks no retained transient bytes at completion.
It does not regard native comparison as guest acceptance. Change-impact
testing calls for a broad regression here because the same aggregate,
union, metadata and compiler paths are used widely:

```bash
bash scripts/check-anka110-bit-fields-runtime.sh --full-regression
```

The default guest watchdog selection is in
`config/bit-fields-acceptance.json`, overridable with
`ANKA_TC156_ACCEPTANCE_CONFIG` and the existing debug watchdog environment
variables. All run, storage, preprocessing, compiler, structure and
application policy overrides remain available. Do not raise limits merely
to claim success. Results and logs are under
`target/bit-fields-acceptance/`; each selection records its own evidence.

## Laptop partial result and fixture correction

The 2026-12-24 laptop selection compiled the Rust test binary, passed all
eight focused tests, established the exact compiler fixed point
(AOM 811,408 bytes; linked image 532,008 bytes), and the Stage-3 positive
probe exited 42. The second case, uninitialized sibling, stopped at PP136
status 9, physical offset 76, before compilation. No ABI-2 witness was
reached. See [laptop partial log](BIT_FIELDS_LAPTOP_PARTIAL.log), with only
trailing whitespace removed for repository hygiene and both hashes recorded.

The actual native PP136 engine reproduced the same refusal on all six
fault witnesses: `ppnormalize` requires a terminal LF for a nonempty C
source member. All six inline C literals in the Rust test now end in LF;
no compiler, linker, kernel, Fabric, formal contract or policy was changed.
The native check passes the **exact** positive and six hostile C inputs
through PP136 and passes its output to both compiler/linker paths. The
missing-LF negative controls continue to fail closed. The guest-only
runner now executes this native compiler/fixture check before Cargo.
See [correction evidence](BIT_FIELDS_FIXTURE_CORRECTION.json) and
[native log](BIT_FIELDS_FIXTURE_CORRECTION_NATIVE.log): nine tests passed.
Earlier native evidence remains a snapshot of the earlier fixture revision;
the updated runtime ledger records the three test/runner source changes.

The corrected guest selection subsequently passed, without changing
production or formal sources. The prior partial result remains historical
evidence.

## Laptop guest acceptance — 2026-12-24

The user's supplied [guest log](BIT_FIELDS_LAPTOP_GUEST.log) records:
* Nine native compiler/fixture checks and all eight focused Rust tests passed.
* Byte-for-byte exact compiler convergence: AOM 811,408 bytes and linked
  image 532,008 bytes.
* All seven witnesses through Stage-3 and all seven through ABI-2: the
  positive witness exited 42 and each of the six fault witnesses returned
  ProtectionFault as asserted by the test.
* All seven ABI-2 storage checkpoints reported zero transient bytes.
* Guest elapsed 638.94 seconds, watchdog exit 0, guest-only selection passed.

The [verification record](BIT_FIELDS_LAPTOP_GUEST_VERIFICATION.json)
binds the uploaded log, normalized stored log and verified source pins in
the supplied source archive. This is laptop-reported execution evidence,
not a remote Rust test or a reconstruction of the raw guest artifacts.
The full regression subsequently reported 2,599 passed, one failed
(`anka64::calls::tests::tc144_call_contract_mutations_and_limits_fail_closed`),
58 ignored, watchdog exit 101, in 3,265.05 seconds. This is not a passing
full regression. The previously documented refinement limits remain.

## TC144 regression correction — 2026-12-24

The preserved indirect-spill TC144 fixture has two identical ATY1 v6
records with no bit-fields. Its old mutation 4 toggles the low version
byte to 7. TC156 had allowed both versions syntactically but only checked
the v7 requirement in the bit-field branch, allowing ordinary evidence to
claim v7. Source inspection identifies this as the likely failing assertion;
the supplied regression summary does not contain the panic line.

The native C linker reproduced acceptance when both copies' versions were
changed together (status 0), ruling out a mere exact-copy mismatch. Rust
TypeEvidence and AnkaLD now enforce canonical version selection in their
existing bounded traversal: v6 for ordinary evidence and v7 only if a
validated bit-field record is present. The original TC144 mutation and
all four resource-limit assertions are unchanged. Both compiler producers,
wire layout, existing resource policies and protected aggregate operations
are unchanged. The additional state is one local flag, with no extra
traversal or configurable budget increase.

The native tests now assert ordinary/v7 refusal on the exact immutable
indirect-spill fixtures from both producers, downgrade/unknown-version
refusal, ordinary record acceptance, a real unnamed bit-field barrier,
and the local-only distinction. Rust metadata coverage is expanded and
the exact original TC144 test is added to the TC156 focused selection.

See [correction evidence](BIT_FIELDS_REGRESSION_FIX.json), the native
snapshot made before laptop revalidation. The earlier guest evidence binds
the earlier implementation and is not silently promoted to acceptance of
the corrected source.

## Corrected laptop acceptance — 2026-12-24

The [new developer transcript](BIT_FIELDS_CORRECTED_LAPTOP.log) and
[verification record](BIT_FIELDS_CORRECTED_LAPTOP_VERIFICATION.json)
establish that both the focused-only and guest-only selections passed
after the correction was extracted. All nine distinct focused tests
passed in each selection, including the unmodified TC144 call contract
mutation and limits test, and all nine native compiler fixture checks
passed in the guest selection. The exact complete-byte compiler fixed
point remained 811,408 AOM bytes and 532,008 linked image bytes. Both
paths executed all seven cases: exit 42 for the positive probe and six
ProtectionFault results; every ABI-2 case reclaimed all transient
storage. The guest test finished in 617.00 seconds (watchdog exit 0,
617.025 seconds).

The corrected source is accepted at the focused and protected guest
checkpoint under change-impact-based testing. The original broad
regression remains historical (2,599 passed, one failed, 58 ignored);
the formerly failing test now passes on the corrected source. A corrected
full regression has not been run and is deferred to the next broad
integration checkpoint. Only laptop-reported Rust evidence is recorded;
the raw laptop result JSON and source snapshot were not supplied, so
the provenance record identifies the delivered and locally verified
source hashes, not independently downloaded laptop bytes.

## Nano continuation

The original pinned PP136 diagnostic is immutable. Attempting its
historical-input replay on this working tree refused with
`historical effective input changed: lib/regex.c`; no new regex verdict
is inferred. Perform a fresh locked-source dependency audit after guest
acceptance rather than replace that historical input pin. Actual protected
dependency builds and the interactive nano milestone remain open.
