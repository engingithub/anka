# GNU nano in the browser with xterm.js

**Development path.** Run guest-built GNU nano on Anka64 and use
[xterm.js](https://github.com/xtermjs/xterm.js) to display the terminal in
a browser. The first useful session lets a developer open a delegated file,
edit it, resize the terminal, save and reopen it. Anka64 owns the editor,
screen state, file permissions and session lifetime. The browser renders
terminal output and sends input under an explicit grant.

This selects the frontend from the [earlier console candidates](Anka64-next-session-compiler-shell-ssh.md).
HTTPS for the page and a secure WebSocket for interactive traffic are the
proposed first transport. The [Wayland desktop](WAYLAND.md) is a separate
graphical path. Both must use SM149 from the first authorized session.
Nano's browser milestone can proceed without a compositor, GPU, Unix PTY
or port of a shell.

## What runs where

```text
 Browser member                         Anka64
 +----------------+      WSS      +-------------------------+
 | xterm.js       | <-----------> | Web terminal gateway    |
 | keys and resize|               | bounded per-viewer I/O  |
 +----------------+               +-------------------------+
                                      | input     ^ output
                                      v           |
                                  +-------------------------+
 SM149 Session Authority -------> | Trusted terminal service|
 checks members, routes, grants   | SA148 input, screen copy|
 and operation settlement        +-------------------------+
                                      |           ^
                                      v           |
                                  TC186 screen driver / curses
                                              |
                                   GNU nano application member
                                              |
                                    delegated guest file
```

[SM149](SESSION_AUTHORITY_RUNTIME.md) supplies a trusted in-memory reference
runtime. [SA148](SIGNAL_TERMINAL_RUNTIME.md) integrates terminal input,
geometry and attention with it. [TC186](TC186-curses.md) supplies the
screen interface. The persistent gateway, trusted browser adapter, screen
encoder and live nano session still need implementation. The existing
bounded HTTP examples do not establish an interactive session.

## Session Authority and members

One logical terminal session can outlive a browser connection. SM149
admits a verified stable subject as a **member** of one exact session.
Check the current actor separately. A reused process slot, tab, socket
or session name cannot claim an old member's grants. The following roles
describe terminal policy built on [SM149 rights](SESSION_AUTHORITY.md).
A role label alone confers no authority.

| Participant | Authorized work | Limits |
| --- | --- | --- |
| Nano application member | Receive consented input at the exact terminal endpoint and publish its screen | File and directory grants are independent |
| Controller member | View the terminal and send permitted input, attention and resize requests | One active controller in the first profile |
| Observer member | Receive a separately authorized copy of the current screen | No typing, paste, resize, attention or control takeover |
| Administrator | Admit or remove members and close the session when individually granted those rights | Administration alone gives no viewing, typing or process termination rights |

Start with nano and one controller. Add an observer to test independent
revocation. For example, a developer can show a colleague an unsaved edit.
The colleague can read the screen but cannot press Ctrl+O to save or change
the editor's geometry. Removing the colleague leaves the developer's session
running. Anyone granted screen access can see sensitive file contents.

### Admit, attach and deliver

1. Authenticate against the installation's configured trust anchor. A
   trusted provisioner creates the session and authorizes admission.
   Register the application actor with its exact process generation.
   Authenticate the browser peer and bind it through a trusted adapter
   to a provisioned actor. The reference Kernel methods require trusted
   callers. Never accept browser assertions of identity or serialize
   protected pointers, grants or sealed receipts to JavaScript.
2. Require an attach grant for the membership and a fresh, one-use
   transport. Bind the session, member, lane, epoch, transport incarnation
   and actor. Refuse takeover of a live lane. Check origin and authentication
   on upgrade. An open WebSocket grants no terminal access.
3. Bind controller input to the consenting application member, current
   receiver actor, exact endpoint and event kind. Require source BIND,
   target RECEIVE and native endpoint authorization. Use separate
   `CurrentOnly` bindings for scalar byte input, geometry and attention.
   Check route EMIT on submission and current receive authority at
   consumption. Preserve the original receipt through delivery or discard.
4. Authorize output independently for each viewer. Charge transfers to
   their exact route and owner. Removing control must invalidate pending
   input while allowing separately authorized viewing to continue.
   Revoking view stops new delivery and discards unsent output. Data
   already seen by a browser cannot be recalled.

## Terminal behavior

**Output.** On `AS_PRESENT`, the process-local [screen driver](../userspace/include/anka/screen.h)
reads staged cells, attributes, color pairs, combining marks and cursor
position. Copy validated values into bounded terminal-owned storage.
Never retain a driver reply pointer. Generate a small allowlist of VT
sequences for cursor placement, erasure, attributes and visibility.
Render file contents as text, escaping control characters. Preserve wide
character continuation cells and distinguish UTF-8 bytes from columns.
The gateway forwards ordered bytes to xterm.js through `Terminal.write`.

**Keyboard and resize.** Encode `onData` text as UTF-8 once. Preserve
ordering across chunks, including partial escape sequences. Decode keypad
sequences consistently with the selected terminal modes. Test arrow keys,
Ctrl+O, Enter and Ctrl+X. Route attention according to terminal policy so
one keystroke cannot become both a byte and an interrupt. Validate resize
requests in rows and columns, retain the latest authorized geometry and
redraw at a safe point. Observers may scale their own display locally.

The [SA148 read adapter](../userspace/include/anka/screen_terminal.h)
covers one blocking scalar read per attachment. Polling, deadlines,
keypad decoding and richer events need driver support. Preserve read
interruption and shutdown outcomes. Never silently restart an interrupted
read or redirect an old completion to a new read ticket.

**Flow control.** Bound queued input, paste size, output bytes, screen
dimensions and retained work per member, session and system. Reserve
capacity for control and cleanup. Use xterm.js [write callbacks](https://xtermjs.org/docs/guides/flowcontrol/)
to pace output. A browser acknowledgement never authorizes an operation
or confirms a durable save. If a viewer falls behind, retain a bounded
screen snapshot and resynchronize at a clean record boundary. Dropping
arbitrary bytes can corrupt UTF-8 or leave the parser inside an escape
sequence. A slow observer must not block the controller.

**Browser trust.** Pin and serve reviewed frontend assets separately from
guest-writable files. Isolate the terminal origin, restrict scripts and
disable clipboard commands, automatic links and unnecessary addons.
Treat both terminal output and viewer messages as untrusted. A compromised
controller can exercise its delegated input rights. Review the
[xterm.js security guidance](https://xtermjs.org/docs/guides/security/).

## Disconnect during an edit

Suppose the browser disconnects with unsaved text and a queued Ctrl+O
at epoch 7. Authenticated loss retires that exact route. Receive EOF
alone does not establish full transport failure. Settle pending reads
and partial writes on their original route, preserving committed effects.
Keep nano and its screen alive within the configured retention policy.
Detaching a browser grants no authority to save, kill nano or close the
logical session.

On reattachment, reauthenticate, check membership and quota, provision
fresh grants and transport, and advance the detached lane's epoch without
wrapping. Reset the viewer and send a full screen, modes and cursor
before enabling fresh input. Discard the undelivered epoch-7 keystroke.
A delayed close from epoch 7 cannot detach epoch 8. Never replay input or
append an old write suffix to a new stream.

On expiry, apply the provisioned retention and closure policy. Closing
requires independent session authority. Stop new work, settle outstanding
operations, retire receipts and refund each allocation once after
quiescence. Process termination requires its own authority. Define the
retention interval and unsaved-work policy before deployment.

## Development and acceptance

| Step | Evidence required |
| --- | --- |
| 1. Model authority | Extend Kleis checks for role separation, stale input, actor reuse, control revocation and exact settlement. Include a rejected observer keystroke. |
| 2. Connect the guest screen | Drive TC186 through a bounded local terminal service. Compare text, colors, cursor, combining marks and resize behavior against expected cells. |
| 3. Attach xterm.js | Exercise real duplex I/O, fragmented keys, short writes, a stalled observer and a full queue during detach. Verify that cleanup can still run. |
| 4. Recover an edit | Disconnect before saving, reattach to the same editor, verify the unsaved text, reject stale input and save once using fresh input. |
| 5. Verify nano | On MCPUR2 and standalone QEMU separately, boot and sign in, build nano in the guest, edit multibyte text, save, close and reopen. Compare exact bytes. Test denied access and a failed save that preserves the original. Verify isolation and cleanup. |

The [nano milestone acceptance](NANO_MILESTONE_ROADMAP.md#nano-milestone-acceptance)
remains authoritative. Record any host transport bridge explicitly.
A host kernel bridge, prelinked editor or simulated browser alone cannot
establish guest acceptance.
