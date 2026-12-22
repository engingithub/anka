> **Historical snapshot (2026-12-22).** Former `userspace/system/services/net/README.md`. This preserves the pre-refresh explanation and checkpoint history; status claims and commands may be superseded. Relative Markdown links have been rebased. See the [live README](../../../userspace/system/services/net/README.md) and [acceptance records](../../ACCEPTANCE.md) for current guidance.

# /system/services/net

## Current integration status (2026-12-05)

The HB117 selected image travels through the real typed-socket/NIC/TCP/file path. The existing /alive service witness is a separate accepted networking result, not evidence that the new public boot command has run.

**Real HB117 hosted boot acceptance passed on the laptop (2026-12-05):**
initial guest exit 42, fresh-process guest exit 42 with a separate consumed attempt,
and denied boot after revocation. The selected runtime is the observation-repair
candidate; explicit migration committed at version 4 while preserving enrollment
and prior attempt history. Its full Rust gate passed 2,202 tests (22 ignored),
the build and seven CLI checks; all Python suites passed. The issuer, Keycloak
administration and compilation are not ordinary boot actions.

Boot permission is deliberately revoked after acceptance. Preserve the three
runtime executables, instance-02 state, earlier failed reports, and
`target/hosted-runtime-04/acceptance`. SU116/HB117, the operator connection and RM118
were previously merged; the observation repair and evidence update are also
merged by developer confirmation (2026-12-06).
See [accepted evidence](../../ACCEPTANCE.md#hb117-live-accepted) and
[post-acceptance operation](../../../SETUP.md#hosted-boot-accepted).
Binary distribution/service packaging, stronger provider rollback protection,
native/FPGA boot and the full backup restore drill remain separate work.
Earlier slice-specific acceptance and limitations below are historical.

Home of the user-space networking stack.

Implemented progression:

- `ethernet.c` — Phase 9.4a: finite NIC RX, Ethernet length validation, EtherType extraction and dispatch
- `arp.c` — Phase 9.4b: Ethernet/IPv4 ARP validation plus authorized local reply TX
- `ipv4.c` — Phase 9.4c: fixed-IHL IPv4 validation, checksum and local protocol dispatch
- `icmp.c` — Phase 9.4c: validated ICMP echo request/reply through authorized NIC TX
- `udp.c` — Phase 9.4d: strict IPv4 UDP validation and one-shot payload reflection on development port 49152
- `tcp.c` — Phase 9.4e: single passive TCP connection with handshake, in-order ACK, and FIN close on development port 49153
- `socket.c` — Phase 9.4f: process-facing single stream socket over exact IPC + explicitly shared memory

- `httpd.c` — Phase 9.4g: implemented `/alive` HTTP service over the original socket IPC/shared-buffer ABI
- `httpd_protected.c` — protected typed-input/output HTTP application; ordinary rebuild, link and finite-input execution accepted in the user-reported local run; see the separately accepted socket/NIC service below

The original stack and its CC_B witnesses remain the protocol regression oracle.
Phase 10.8's bounded protected rebuild is also accepted and closed; the sections
below distinguish the legacy shared-buffer ABI from the protected copy-based path.

These are real Anka64 system services, not examples. The end-to-end target is:

`GET /alive HTTP/1.1` -> `Anka64 is alive.`

## Phase 9.4a Ethernet boundary

The first executable Ethernet service consumes one frame through `SYS_NIC_RX`.
The virtual NIC presents exactly:

`dst MAC[6] | src MAC[6] | EtherType[2] | payload`

Preamble/SFD/IFG and FCS are outside the guest-visible frame. Untagged frames
must be 14..1514 bytes. EtherType is decoded in network byte order from bytes
12 and 13. The current one-shot dispatch result is:

- `1` — ARP (`0x0806`)
- `2` — IPv4 (`0x0800`)
- `3` — structurally valid but currently unknown EtherType
- `64` — malformed Ethernet length
- `100 + status` — `SYS_NIC_RX` failed

Those exit values are an executable Phase 9.4a witness, not the eventual
inter-service IPC ABI.

The original CC_B witness has no preprocessor/header inclusion step, so `ethernet.c` is a
self-contained translation unit. The current protected toolchain now supports explicit source-bundle includes
and separate modules; migrating these original witnesses requires explicit
startup/device/IPC contracts as well as recompilation.

The Phase 9.4a Rust witness boots the service with an exact virtual-NIC
execution environment: a DMA buffer at virtual address `0x10000`, NIC_RX handle
`0:0`, and WRITE-buffer handle `1:0`. This is a deterministic bootstrap
convention for the current single-service witness; it is not ambient authority
and it is not derived from the logical pathname.

## Phase 9.4b ARP boundary

`arp.c` is the first bidirectional user-space network service.  It consumes one
Ethernet frame through `SYS_NIC_RX`, accepts only the frozen Ethernet/IPv4 ARP
subset, and transmits a reply through `SYS_NIC_TX` only when all of these hold:

- the guest-visible Ethernet frame is 42..1514 bytes,
- EtherType is ARP (`0x0806`),
- HTYPE is Ethernet (`1`),
- PTYPE is IPv4 (`0x0800`),
- HLEN is `6` and PLEN is `4`,
- opcode is request (`1`), and
- target IPv4 is the service's configured local address.

The Phase 9.4b executable witness uses local identity
`02:00:00:00:00:02` / `10.0.0.2`.  A reply swaps peer/local identity in the ARP
payload, sets opcode `2`, addresses the Ethernet reply to the request's ARP
sender MAC, and preserves the incoming frame length (including any padding).
Incoming ARP replies and requests for another IPv4 address never trigger TX.

The one-shot result tags are:

- `1` — local request validated and one ARP reply committed through NIC TX
- `2` — valid ARP request for another IPv4 address, ignored
- `3` — supported ARP packet that is not a request, no reply
- `64` — malformed/unsupported Ethernet+ARP structure
- `100 + status` — `SYS_NIC_RX` failed
- `120 + status` — `SYS_NIC_TX` failed

For the Phase 9.4b test runtime, the empty process capability table receives one
combined NIC_RX|NIC_TX handle at `0:0` and one RW DMA-buffer handle at `1:0`.
The buffer remains mapped at virtual `0x10000`.  These are explicit bootstrap
authorities, not authority derived from `/system/services/net/arp`.

In this standalone Phase 9.4b witness, `arp.c` validates the
small Ethernet envelope it depends on directly.  This does not move Ethernet
or ARP parsing into Rust and does not establish a second kernel protocol path.


## Phase 9.4c IPv4 + ICMP boundary

The first IPv4 stack accepts only version 4 with IHL 5, a contained total
length, valid 20-byte header checksum, no fragmentation, and the configured
local destination `10.0.0.2`.  Options and fragment reassembly are deferred.
`ipv4.c` exposes the generic one-shot dispatch witness; local protocol 1 is
ICMP.

`icmp.c` is independently runnable and therefore validates the small
Ethernet+IPv4 envelope it depends on before interpreting ICMP.  A reply is sent
only for checksum-valid type-8/code-0 echo requests with at least the fixed
8-byte ICMP header.  The reply uses local MAC/IP as source, the request peer as
destination, preserves identifier/sequence/payload, recomputes both ICMP and
IPv4 checksums, and leaves Ethernet padding beyond IPv4 total length untouched.
Odd-length ICMP payloads are supported by the Internet checksum implementation.

As in 9.4b, this duplicate envelope check is a temporary composition seam in the
original standalone CC_B profile. The later socket/HTTP service has exact-peer
IPC; the protected migration must preserve or explicitly refine that contract.


## Phase 9.4d UDP boundary

`udp.c` is the first transport-layer user-space witness. It accepts only the
strict Phase 9.4c IPv4 subset, protocol 17, and a UDP datagram whose length is
at least 8 bytes and exactly consumes the IPv4 payload. IPv4 UDP checksum zero
is accepted as the protocol-defined "checksum omitted" case; a supplied
checksum must validate over the IPv4 pseudo-header plus the complete UDP
datagram.

The first endpoint is deliberately a development witness, not a socket table:
UDP destination port `49152` reflects the opaque payload to the request sender.
The reply swaps UDP source/destination ports, uses local MAC/IP as source,
recomputes IPv4 and UDP checksums, resets TTL to 64, and preserves Ethernet
padding outside IPv4 total length. Anka emits a real nonzero UDP checksum even
when the IPv4 request omitted one.

As with ARP and ICMP, `udp.c` independently validates the small Ethernet/IPv4
envelope under the original standalone CC_B profile. The newer protected toolchain has
a guest linker; that does not automatically migrate this startup/device ABI. The fixed port is configuration for this executable witness;
it is not kernel policy and creates no authority.


## Phase 9.4e TCP boundary

`tcp.c` is the first persistent stateful network service. It accepts one
passive connection on development port `49153` and implements
`LISTEN -> SYN_RCVD -> ESTABLISHED -> CLOSED`. The first stack supports only
the strict fixed-header IPv4/TCP subset: data offset 5, mandatory TCP
pseudo-header checksum, exact saved peer IPv4/port tuple, exact final handshake
ACK, and in-order payload/FIN sequence numbers. TCP options, retransmission,
out-of-order queues, multiple connections, congestion control, are deferred by this standalone TCP witness; the socket layer is implemented
separately below.

The executable witness uses deterministic local ISS `0x414e4b41`. SYN and FIN
each consume one receive sequence number; accepted data advances `RCV.NXT` by
its exact byte count. SYN-ACK and ACK replies are rebuilt as 40-byte IPv4/TCP
packets in 60-byte Ethernet frames with zero padding, preventing received data
from leaking into padding when a shorter control reply is emitted.

The service remains ordinary user-space C with explicit NIC_RX|NIC_TX and RW
DMA-buffer authority. TCP state changes protocol behavior only; it creates no
new capability or kernel authority.


## Phase 9.4f socket boundary

`socket.c` is the first process-facing network abstraction. It owns the same
strict single-connection TCP state machine and all NIC authority, but exposes
only CONNECTED, DATA(length), SEND(length), and CLOSED to one exact client
incarnation. A 1024-byte object is explicitly mapped into both domains as the
stream buffer. The ordinary client has no NIC/DMA capability and never supplies
TCP sequence or acknowledgement numbers.

The Phase 9.4f witness client is `userspace/bin/socket_echo.c`: it waits for
CONNECTED, receives four opaque stream bytes (`ping`) via DATA(4), writes
`pong` into the shared buffer, issues SEND(4), and waits for CLOSED. The socket
service alone turns those bytes into TCP and advances SND.NXT. The implemented Phase 9.4g HTTP service consumes this seam.


## Phase 9.4g HTTP boundary

`httpd.c` is the first application-layer service using the Phase 9.4f socket
boundary. It has no NIC or DMA capability and sees only CONNECTED, DATA(n),
SEND(n), CLOSED plus the explicitly shared 1024-byte stream buffer.

The first route is intentionally small: one complete bounded
`GET /alive HTTP/1.1` request ending in `\r\n\r\n` returns a 200 response whose
body is exactly `Anka64 is alive.`. Header bytes are opaque. Other first
requests receive a bounded 404. Request reassembly across multiple socket DATA
events, pipelining, request bodies, persistent HTTP connections, TLS, and
concurrent clients are deferred.


## Accepted protected HTTP application boundary

`httpd_protected.c` ports the same bounded `/alive` decision and exact 200/404
response bytes to authenticated `char *` accesses and typed `read_bytes` /
`write_bytes`. A private 1024-byte local buffer holds one finite request image.
Input beyond 1024 bytes is detected with a separate one-byte probe and produces
no response; empty input also rejects. Other malformed/nonmatching nonempty
requests receive the existing 404. This is the intentionally narrow original
HTTP subset, not a complete HTTP parser or TCP reassembly implementation.

From the repository root:

```sh
printf 'GET /alive HTTP/1.1\r\n\r\n' > /tmp/anka-request.txt
cargo run --release -- rebuild --run --input /tmp/anka-request.txt \
  --include userspace/system/services/net/http_reply.h userspace/system/services/net/httpd_protected.c
```

This command runs the real protected guest application through ordinary compiler
admission, publication, guest linking and C startup. The input file supplies a
finite private stream, **not a NIC or a socket connection**. The input copy is
explicitly authorized, charged, attached to the exact child incarnation before
execution, and destroyed before its machine reservation is refunded.

The original `socket.c`/`httpd.c` handshake retains shared-memory permissions;
SEND notification is not architectural revocation. The protected socket/NIC
migration now has a checked typed endpoint/copy contract. The separate S4 release witness verified
Ethernet/TCP `/alive` through the virtual NIC in 124.61s.

## Accepted protected socket composition

Keep the legacy sources and their protocol tests as the reference. The
private-input protected HTTP application is accepted. The S1 kernel endpoint
provides separate receive/send operations on private protected spans. The S2 guest, `httpd_socket.c`, accumulates up to 1024 bytes in a local array,
scans once to the first CRLF CRLF, and sends one response from a protected
heap buffer across short writes. Its bundle includes `http_reply.h` (shared
with the finite-input fixture) and `stdlib.h`. It retries would-block and
does not wait for FIN. The bounded host transport supplies already ordered
bytes and captures transmitted prefixes; it does not emulate TCP or a NIC.
Run `bash scripts/check-anka108-socket-http.sh --real` for the isolated socket
guest witness. For the complete bounded TCP path use the replay below.


## Protected frame service

`frame_service.c` receives one Ethernet frame and offers at most one reply:
local ARP, IPv4/ICMP echo, or IPv4/UDP echo on 49152. The UDP payload is at
most 1472 bytes for a 1514-byte frame. The guest receives private heap bytes;
the driver owns the virtual NIC and runs its RX/TX syscalls. S4 uses a separate
TCP publication. The combined S3/S5 release witness passed in 85.25s.

From the repository root, use a binary Ethernet frame without preamble or FCS:

```bash
cargo run --release -- rebuild --run --frame request.bin \
  --include userspace/include/stdlib.h userspace/system/services/net/frame_service.c > reply.bin
```

Stdout is the exact virtual NIC TX frame, or empty for a classified drop.
Diagnostics and the guest decision go to stderr. An intentional drop or a
successful reply is a successful CLI operation; malformed run results, quotas
and DMA failures are errors. For the discovery-checked release acceptance, run
`bash scripts/check-anka108-packet-service.sh --real`.

## Stateful `/alive` replay

`tcp_session.c` implements the bounded TCP transition and frame serializer.
`httpd_socket.c` remains a separate protected application. The example below
rebuilds and links both, injects raw Ethernet frames into one virtual NIC,
starts HTTP while the peer remains open, and checks every emitted frame.
Input lines are `rx HEX` or one `serve` scheduling point; output is a sequence
of two-byte big-endian lengths followed by exact committed frames. No host
network configuration is needed.

```bash
cargo run --release -- rebuild --run --tcp-replay examples/tcp-alive.replay \
  --include userspace/include/stdlib.h --include userspace/system/services/net/http_reply.h \
  userspace/system/services/net/tcp_session.c userspace/system/services/net/httpd_socket.c \
  > /tmp/anka-tcp-alive.capture
cmp examples/tcp-alive.expected /tmp/anka-tcp-alive.capture
```

For development acceptance use `bash scripts/check-anka108-tcp-session.sh --real`
instead: it additionally checks drops, checkpoint preservation, quota release
and stale delivery, with one bootstrap. The public demo uses a fixed initial
sequence number and one connection; it is not an Internet-facing TCP server.

## Outbound storage clients and queue capacity

Protected socket queues are configurable from 1 to 65536 bytes per direction,
subject to owner/global admission; the default is 1024 bytes. One guest typed
copy remains bounded to 1024 bytes. These queue/copy policies are distinct from
the legacy shared buffer and from the HTTP application's 1024-byte request bound.

The fixed-route outbound adapter supports separate Select, artifact Upload and
artifact Download modes. `storage_select.c` has accepted guest/file evidence. `storage_upload.c`
now has accepted GA110 evidence for real compiler output, three bounded Append
chunks, 64/1024-byte queues, and recovered publication after reply loss and file
reopen. Artifact authority uses a separate default-deny verifier; a Select grant
cannot authorize upload. Every frame uses the bounded NIC Driver/Fabric path.
The driver reclaims diagnostic trace history only at clean, fully drained command
boundaries; faults, live work and unconsumed frames prevent collection.

Reproduce with `bash scripts/check-anka110-guest-artifact.sh --real` from the
repository root. The host test peer bridges the virtual NIC to a real localhost
TCP/file service using deterministic trusted evidence. This is not a general
Internet-facing TCP stack, production credential provider or authenticated HTTP
endpoint. The distinct `storage_download.c` mode and GD110 adapter now have
accepted charged retrieval, with separate SR110 execute admission for live launch.
RR110 persists that pump and the target before destroying the original compiler,
then reconstructs a fresh accounted guest under boot authority. Its real witness
passed in 92.13s across service-only, guest-only and combined restarts, using the
same typed-socket/NIC/file path and retaining the peer charge across service-only
restart. Run `bash scripts/check-anka110-stored-restart.sh --real` from the
repository root. This does not supply whole-machine reboot or general TCP.
See [DN-72](../../../DESIGN_NOTES.md#stored-restart-runtime).

## Real credential integration and boot boundary

LK110 passed all ten real Keycloak/holder/local-grant/CC2/typed-socket/NIC/file
cases and is merged to `main`. It extends the hosted read witness with actual
credential verification and final E11 checks; it does not turn the legacy network
stack into a general TLS service or grant production boot/execute authority.
The trusted hosted verifier/transport uses Rust/Python and host crypto/network
facilities. Native boot must explicitly supply those functions before workload
admission. See [accepted scope](../../ACCEPTANCE.md#lk110-laptop-acceptance)
and [boot first, then compiler enrichment](../../../DESIGN_NOTES.md#boot-then-compiler-plan).

Current setup/boot acceptance is maintained in [the central checkpoint](../../ACCEPTANCE.md#current-checkpoint); historical guest witnesses above do not
constitute whole-machine boot acceptance.

The current hosted boot integration and remaining acceptance are tracked in
[the complete boot path](../../../SETUP.md#hosted-boot-critical-path);
this directory does not supply enrollment or boot authority.
