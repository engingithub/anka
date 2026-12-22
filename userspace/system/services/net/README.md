# Protected network services

This directory contains C implementations of bounded Ethernet, IPv4 and
transport/application compositions for Anka64. The virtual NIC driver and
fabric mediate frame ownership and DMA; guest code receives authorized memory
and typed socket operations, not direct access to host networking.

| Source | Responsibility |
| --- | --- |
| [ethernet.c](ethernet.c), [arp.c](arp.c) | Frame parsing/composition and ARP |
| [ipv4.c](ipv4.c), [icmp.c](icmp.c), [udp.c](udp.c) | IPv4, ICMP echo and UDP |
| [tcp.c](tcp.c), [tcp_session.c](tcp_session.c) | Bounded TCP transitions and frame serialization |
| [socket.c](socket.c) | Socket reference interfaces |
| [httpd.c](httpd.c), [httpd_protected.c](httpd_protected.c), [httpd_socket.c](httpd_socket.c) | HTTP demonstration and protected application paths |
| [http_reply.h](http_reply.h) | Shared response construction |
| [frame_service.c](frame_service.c) | Protected frame-service composition |

## Reference compositions

The frame service accepts a frame and offers at most one reply on the
selected bounded ARP, ICMP or UDP route. The driver owns the virtual NIC.
The bounded TCP replay composes the separate TCP service and protected HTTP
application, producing committed frames for the selected `/alive` exchange.
It is not a production, general-purpose TCP implementation.

For the public deterministic replay on the developer machine:

```bash
export CARGO_TARGET_DIR="$PWD/target/development-build"
cargo run --release --locked -- rebuild --run --tcp-replay examples/tcp-alive.replay \
  --include userspace/include/stdlib.h --include userspace/system/services/net/http_reply.h \
  userspace/system/services/net/tcp_session.c userspace/system/services/net/httpd_socket.c \
  > /tmp/anka-tcp-alive.capture
cmp examples/tcp-alive.expected /tmp/anka-tcp-alive.capture
```

The [TCP session gate](../../../../scripts/check-anka108-tcp-session.sh) tests
real guest execution, drops, quota release and stale delivery. The
[packet service gate](../../../../scripts/check-anka108-packet-service.sh)
tests the NIC/frame composition. Run real witnesses on the developer machine.

## Storage clients and authority

Protected socket queues have configurable charged policies; queue capacities,
typed-copy limits, frame boundaries and application request bounds are distinct.
The outbound Select, artifact Upload and artifact Download programs live in
[bin](../../../bin/README.md). They use separate permission checks; authorization
to select an object does not automatically authorize upload or execution.
Stored restart reconstructs a fresh accounted guest under independent boot
authority. See [acceptance records](../../../../docs/ACCEPTANCE.md).

The common [session-authority model](../../../../docs/SESSION_AUTHORITY.md)
is independent of HTTP, terminal and window protocols. No HTTP session
management service or POSIX signal policy is implied by the network demos.
Hosted identity, real provider permissions and runtime migration are documented
in [SETUP.md](../../../../SETUP.md).

The [previous network README](../../../../docs/history/readme-2026-12-22/userspace__system__services__net.md)
preserves detailed protocol boundaries, frame recipes, socket limits and
historical evidence.
