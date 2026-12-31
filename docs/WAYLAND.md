# Wayland on Anka64

**Design proposal.** Run a software Wayland compositor in protected Anka64
userspace. Give a separate display gateway access to the composed output and
a virtual input endpoint. A browser can then display an Anka64 desktop
without owning the windows or deciding which application receives a key.

For interactive nano development, start with the [xterm.js web terminal](WEB_TERMINAL.md).
It sends terminal bytes directly to the browser and shares the SM149
membership model below. Wayland adds graphical composition and pixel delivery.

The first Wayland demonstration would run GNU nano in a graphical
terminal, disconnect the browser during an edit, and resume the same edit
from a newly authorized viewer. This is an independent experiment. The
[nano milestone](NANO_MILESTONE_ROADMAP.md) retains its existing acceptance
criteria on MCPUR2 and standalone QEMU.

## Two places to run the compositor

The [anka-wland session design](https://github.com/engingithub/anka-wland/blob/main/docs/session-design.md)
and [ADR 001](https://github.com/engingithub/anka-wland/blob/main/docs/ADR-001-display-boundary.md)
propose a protected guest relay called `wlandd` for the first passthrough
experiment. Its [W01 investigation](https://github.com/engingithub/anka-wland/blob/main/docs/W01-investigation.md)
exercised a synthetic client against the upstream headless compositor.
The optional QEMU echo checks a transport path. Neither experiment runs
the native compositor described here.

| Question | Passthrough experiment | Proposed native desktop |
| --- | --- | --- |
| Who owns the scene, placement and focus? | Browser compositor | Anka64 compositor |
| What crosses the network? | Relayed protocol operations, buffer data and events | Authorized output pixels, viewer control messages and input samples |
| What survives browser loss? | Membership and processes may survive. Clients must recreate lost display connections and Wayland objects. | Local connections, surfaces and configuration can survive while the compositor, grants and resource policy permit. |
| What does a replacement viewer need? | New compositor state and client setup | A fresh authorized attachment and complete output image |
| Main cost | Browser holds application display state | Guest pays for composition, retained pixels and encoding |

Keep passthrough as a useful protocol reference. Native composition is
closer to upstream wland's session profile in where the scene lives.
Compatibility with its STREAM encoding remains an open choice. A pixel
viewer and a passthrough client cannot be interchanged mid-session.
Both designs use [SM149](SESSION_AUTHORITY.md) for authority. Its
[in-memory runtime](SESSION_AUTHORITY_RUNTIME.md) has selected acceptance
evidence. Display integration, persistent duplex transport and the guest
display services remain proposed.

## Session Authority and members

Every desktop must implement the [SM149 authority contract](SESSION_AUTHORITY.md)
from its first single-viewer run. The desktop is a logical session. Its
members are admitted participants. Windows, sockets and browser tabs have
separate lifetimes. Opening a socket never admits a member.

```text
                  Trusted SM149 Session Authority
                     Desktop session S
                      /             \
       Application member A        Viewer member V
         stable subject A            stable subject V
                |                           |
       current app actor              attachment lane L
       + receiver endpoint            epoch + transport + actor
                |                           |
                +--- consented input <------+
                     via compositor
```

The diagram shows one input binding. The compositor chooses the target
under display policy. The trusted adapter checks that exact choice against
SM149 before delivery. Every compositor or gateway acting on a member's
behalf needs its own authenticated service identity and narrowly scoped
authorization. Running the service confers no administrative rights.

1. **Create and admit.** A trusted provisioner establishes the session and
   grants. An actor with session-wide admission authority admits each
   stable subject into a fresh membership. Removing a member and closing
   the desktop require separate rights. Re-admission gets a new record.
2. **Identify the actor.** Authenticate each current process by slot and
   generation. The reference runtime uses process-backed actors, including
   peers. A trusted display adapter must authenticate the remote viewer and
   bind it to a provisioned actor and transport. SM149's trusted Kernel
   methods are internal. The guest cannot call them by presenting a member ID.
3. **Authorize each direction.** Use member-scoped attach, bind and receive
   rights and route-scoped emit and detach rights. For input from V to A,
   require V's bind permission, A's receive consent, a reserved native
   endpoint and a binding for that event kind. The attached actor needs
   emit authority. Check A's current receive grant again at consumption.
   Keep each outbound image transfer a separately authorized, charged
   operation on V's exact route. Membership alone grants neither direction.
4. **Select the view before encoding.** Display policy associates surfaces
   with their exact owners and authorizes a viewer for an output or a
   particular window. This policy extends SM149 at the display layer.
   An authorized sharing action can allow a colleague to see the terminal
   while excluding the editor, notifications and unrelated overlays.
   Compose from permitted surfaces only. Apply the same filter to full
   refreshes and damage. Never send a full desktop for browser-side cropping.
5. **Revoke independently.** To return a collaborator to observation,
   withdraw control, invalidate its input bindings and discard undelivered
   input while preserving authorized viewing. On view revocation, stop new
   output, discard unsent pixels and settle in-flight transfers. Bytes
   already delivered cannot be recalled. Member removal disables that
   membership's routes. Other members and their grants remain independent.

The initial profile allows one application member and one viewer member.
For [shared sessions](https://github.com/engingithub/anka-wland/blob/main/docs/shared-sessions.md),
give each additional participant independent membership and attachment
state. Keep one authoritative scene and one input arbiter. A second tab
cannot take over an attached lane by claiming the same subject.

## Native data flow

```text
  GNU nano <-> terminal driver <-> graphical terminal    GUI toolkit app
                                         |                    |
                                   Wayland requests and events
                                   protected local IPC + grants
                                         |                    |
                                  +------+--------------------+--+
                                  | Anka64 Wayland compositor    |
                                  | surfaces, focus, scene, seat |
                                  +------------------------------+
                                      |                     ^
                         composed output only        virtual input
                                      v                     |
                                  +------------------------------+
                                  | Anka64 display gateway       |
                                  | HTTPS viewer + WSS transport |
                                  +------------------------------+
                                      |                     ^
                              frames and damage      keys, pointer,
                                      v              resize requests
                                  +------------------------------+
                                  | Browser JS / Wasm + canvas   |
                                  +------------------------------+
```

Each process can start with a single event loop. Keep application dispatch,
compositor scheduling and network writes independent. A future framebuffer
or [GPU backend](WGSL.md) can consume the same output interface. Neither
GPU support nor completion of the [thread roadmap](THREADS.md) is required
to test software composition.

### Application and compositor

Start with one client, one output and one viewer. A client library or
toolkit adapter dispatches events, acknowledges configuration, draws and
commits. A Blitz integration would need its own adapter. Preserve Wayland
object IDs, wire encoding, negotiated versions and event order. Pair each
descriptor argument with an ordered, explicitly delegated Anka object
grant. Resolve it against the connection and acting process incarnation.
Reject missing, extra or unauthorized transfers and retire unused grants.
A numeric object ID conveys no rights. Existing Unix client libraries
would need a transport port.

| First protocol subset | Responsibility |
| --- | --- |
| `wl_display`, `wl_registry`, `wl_callback` | Discover globals, synchronize and pace frames |
| `wl_compositor`, `wl_surface`, `wl_region` | Stage surface state, damage and input regions |
| `wl_shm`, `wl_shm_pool`, `wl_buffer` | Describe bounded pixel storage and its reuse |
| `xdg_wm_base`, `xdg_surface`, `xdg_toplevel` | Assign roles, configure windows and request close |
| `wl_output`, `wl_seat`, `wl_keyboard`, `wl_pointer` | Describe the output and deliver focused input |

Follow the [Wayland core protocol](https://wayland.freedesktop.org/docs/html/apa.html)
and [stable xdg-shell](https://gitlab.freedesktop.org/wayland/wayland-protocols/-/blob/main/stable/xdg-shell/xdg-shell.xml).
For a new toplevel, commit initially without a buffer, receive configure,
acknowledge the applicable serial, then attach and commit the first image.
Advertise only versions and capabilities supported by the implementation.

### Buffer lifetime and presentation

1. The client draws into its pool. The compositor receives a bounded read
   grant. Validate format, dimensions, offset, stride and the last byte of
   the final row with checked arithmetic against the authorized extent.
2. Stage attach, damage and callbacks until commit. Keep the backing live
   throughout the copy. A read grant alone cannot prevent concurrent
   modification. Define a stable snapshot or enforce write exclusion
   during capture, including aliases. Publish the new surface state
   atomically only after successful capture.
3. Use a compositor-owned copy. Send `wl_buffer.release` for a live buffer
   once all compositor uses of its backing have ended. Destroying a pool
   handle cannot free storage still needed by a buffer. Retiring storage,
   refunding its charge and sending a release are separate operations.
4. Recompose affected output regions, including exposed areas after a move
   or unmap. Clip and transform damage to output coordinates. Export only
   authorized composed pixels, with no padding or client mappings.
5. Schedule frame callbacks when the compositor is ready for more drawing.
   Buffer release allows reuse. A frame callback paces drawing. A viewer
   acknowledgement tracks delivery. None substitutes for another.

### Gateway and input

Serve a small viewer over HTTPS and authenticate the WebSocket upgrade.
Bind the authorized transport to one viewer. Start with raw binary rectangles
and a canvas. Measure bandwidth before adding compression. Include output
generation, geometry, frame sequence and base sequence in the viewer
protocol. Bound decoded sizes as well as transmitted bytes.

Keep a bounded output queue. Coalesce unsent damage against the last
known viewer image or replace obsolete queued deltas with a full image.
On a missing base, resize or reconnect, establish a new complete image
before sending dependent deltas. Finish a partially written record on its
original stream or retire that stream. A stalled viewer cannot pin client
buffers or stop control processing.

The gateway validates input structure and submits virtual device events.
The compositor maps coordinates against current geometry, applies focus,
hit testing and grabs, and generates Wayland serials. The browser cannot
name a destination application. A resize requests a geometry change.
The compositor decides output size and sends the appropriate configure
events. Clear held keys, buttons and grabs on attachment loss.

## Route loss, recovery and settlement

Reuse the trusted SM149 service for admission, membership, attachment and
settlement. Keep protocol state in the compositor and transport state in
the gateway. Bind input and output to separate grants. A viewer with only
display authority cannot inject input.

| Event | Required behavior |
| --- | --- |
| Attach | Authenticate the actor and bind the session, membership, lane, epoch and fresh transport incarnation. Refuse takeover of an attached lane. |
| Deliver input | Require target consent, the exact receiving endpoint, event kind and a `CurrentOnly` binding. Recheck the original receipt and current receive authority at delivery. Discard stale events without retargeting them. |
| Lose a peer | Distinguish receive EOF from terminal write failure. Wake a blocked writer on terminal failure. Settle the exact operation, preserving any committed prefix. Authenticated route loss or authorized detach stops new work on that route. |
| Reattach | Recheck membership, grants, actor and quota. Advance the epoch without wrapping. Reject a delayed disconnect or click from the old route. Start a fresh transfer with a full image. |
| Lose an application | Retire its exact connection, scene objects and pending work. A reused process slot or object ID cannot inherit an outstanding result. |
| Close | Reserve independent control capacity. Stop admission and delivery, drain or explicitly discard receipts, quiesce outstanding users and refund each allocation once. Session closure grants no process termination rights. |

For example, if a click from epoch 7 is queued when epoch 8 attaches,
discard the old receipt even if the same window still has focus. Keeping
the window alive preserves the edit without preserving the old input grant.

Charge retained surfaces, pending copies, frame queues, callbacks and work
against explicit owner, session and global limits. Stop accepting excess
data while continuing cleanup. A cancellation request alone cannot prove
that no effect occurred. See the [peer-closure proposal](https://github.com/engingithub/anka-wland/blob/main/docs/peer-closure.md).
A compositor crash is a separate failure from viewer loss. Recovery of
service-owned state after a crash remains open.

## Verification plan

These are proposed finite Kleis and Petri-net experiments. Record the
bounds, initial marking, excluded environmental waits, fairness assumptions
and shortest counterexamples. Check deadlock and starvation separately,
following [AT07](AT07.md). Include a deliberately broken variant of each
safety rule so the checker must find a violation.

| Model | Test and expected result |
| --- | --- |
| WL01 Connection | Remove one member and replay its grant after re-admission. The old route fails while another member continues. |
| WL02 Object identity | Reuse an ID and replay an old completion. The replacement stays unchanged. |
| WL03 Buffers | Destroy a pool during copy. Retain backing until the last reader finishes and refund once. |
| WL04 Commit | Fail capture mid-update. No partial scene becomes visible. |
| WL05 Scheduling | Keep one client busy. Under stated service assumptions another runnable client gets a turn. |
| WL06 Input | Revoke control with a queued key. Viewing continues and the stale key is discarded. |
| WL07 Backpressure | Stall writes and fill data queues. Cleanup and authorized close still progress. |
| WL08 Client failure | Exit with a pending frame. Settle each operation once and reclaim after quiescence. |
| WL09 Reconnection | Inject old input, a partial write and a delayed close. The new viewer starts with a complete image and fresh authority. |

First reproduce W01's 32 × 32 window and one-pixel update against a
headless native output. Compare pixels and protocol ordering. Then exercise
short writes, browser loss and reattachment with a real gateway. Finally
connect the [TC186 screen adapter](TC186-curses.md) through a terminal
driver to a graphical terminal client. Verify that nano retains unsaved
text across viewer loss, accepts fresh input and saves the expected bytes.
Record MCPUR2 and standalone QEMU results separately.

For the shared-session extension, place a distinctive private window
over a shared terminal. Verify its pixels never enter the observer's
decoded frames across damage, resize and reconnect. Remove the observer
while the owner types and verify uninterrupted owner input and display.

Before implementation, choose the protected descriptor-transfer API,
snapshot mechanism, viewer authentication and delegation path, detached
desktop retention policy and frame encoding. Defer DMA-BUF, clipboard,
drag-and-drop and [shared viewing](https://github.com/engingithub/anka-wland/blob/main/docs/shared-sessions.md)
until the single-viewer boundary has evidence.
