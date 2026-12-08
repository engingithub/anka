# Anka64 next-session note: compiler, development shell and remote sessions

Recorded: 2026-12-06. Discussion seed for the next session, not an approved implementation specification.

## Current checkpoint

Engin confirmed TC127 / TC-6 scalar `>` and `>=` comparisons merged to main. All six original TC-1 through TC-6 compiler items have passed laptop acceptance and been merged. This does not establish full ISO C conformance.

## Direction to elaborate next session

Coordinate compiler enhancements with a more useful development shell. As guest C becomes capable enough for larger userspace programs, use those programs and the shell workflow to drive language and library requirements. Consider a familiar Bash/Zsh-like experience and, eventually, remote access through SSH.

The proposed next compiler priority is connecting the existing foundational Kleis contracts to a concrete C data model and protected value-copy implementation: integer widths/conversions, object layout, aggregate assignment and preservation or exclusion of protected pointer metadata. Protection remains mandatory; incompatibilities with standard C should be explicit and may call for protected library alternatives informed by Rust library patterns.

## Proposed sequence, subject to further discussion

1. Concrete data model and protected copying.
2. Small protected text, argument, formatting and collection libraries.
3. Durable shell workflow: select/edit source bundles, build, link, run, inspect diagnostics/results, preserve named revisions and explicitly retire artifacts.
4. Streams, pipelines, cancellation and job control with explicit ownership and resource accounting.
5. Local and remote session contracts.
6. SSH integration after transport, authentication and session authority boundaries are defined.

The existing development shell can improve alongside the guest compiler. A shell need not itself be written in C. A familiar shell language and an unchanged port of Bash or Zsh are separate goals; no port or compatibility layer has been selected.

## Questions to carry forward

- What executable identity, execution authority and resource profile does a shell command receive?
- Which capabilities authorize redirection and durable writes?
- How do pipeline buffering, backpressure, cancellation and failure propagation work?
- Who owns background jobs, retained artifacts and their allowances?
- What authority can scripts receive or delegate?
- Which terminal and process facilities are needed for the desired interactive experience?
- How do SSH transport/authentication map to an authorized Anka session?
- What happens to running jobs on disconnect, reconnect, expiry or revocation?

An SSH login must not implicitly grant enrollment, boot or unrestricted artifact authority. Keycloak administration remains an external operator prerequisite, not a boot action. Preserve existing identities, provider journals and installed selections.

## Candidate milestone

Open a development session, edit a small program, build and run it, disconnect, then return to the preserved project without weakening Anka's protection model.

## Working agreement

Elaborate in the next session; no implementation requested tonight. Continue Kleis-first development, changed-files ZIP delivery and laptop-run Rust compilation/tests. Treat this note as a discussion starting point, not a commitment to every proposed feature or ordering.

## Follow-up checkpoint, 2026-12-07

The next-session discussion has now advanced to ordinary files. OF128 Kleis
contracts passed, and OF128-R1's host-side Rust service passed laptop acceptance:
create/write/close/reopen/read, a fresh-process read, focused regressions and the
full release suite (2,268 passed, zero failed, 24 ignored). OF128 merge to main is confirmed by the developer. See [ordinary-file scope and remaining work](ORDINARY_FILES.md).

Guest C file bindings, trust-anchor authorization integration, truncate/unlink,
published-version reclamation and shell file workflows remain open. R1's explicit
lab authority is not production login. Remote access must authenticate through the
configured trust anchor; accepting an independent SSH key must not establish Anka
identity. A Zanzibar-style policy provider could complement this architecture,
but does not replace protected handles, Fabric checks or trust-anchor login.

The original proposed sequence above remains a discussion seed, not a fixed
implementation order; the accepted ordinary-file work is the current checkpoint.

## Current ordinary-file priorities, 2026-12-07

The [ordinary-file roadmap](ORDINARY_FILES_ROADMAP.md) supersedes the earlier
proposed ordering for this part of the project. Start with process/thread-aware
concurrency and lifetime contracts, implement bounded multiple handles with
snapshot readers and safe reclamation, then connect protected guest C access.
Use `cat`, `wc`, literal-search `grep`, `head` and `tail` as initial clients.

File following needs explicit append/truncate/replacement semantics; thread
sharing needs cursor, delegation and in-flight buffer rules. Neither threads nor
remote storage are prerequisites for the first tools. Efficient page storage,
database transactions and remote sessions remain later distinct milestones.
