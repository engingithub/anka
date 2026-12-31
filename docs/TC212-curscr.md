# TC212 protected curscr and terminal screen authority

GNU nano 9.3 uses `wrefresh(curscr)` in `full_refresh()` at
`src/winio.c:3464`. The [ncurses refresh manual](https://invisible-island.net/ncurses/man/curs_refresh.3x.html)
and [implementation](https://github.com/mirror/ncurses/blob/master/ncurses/base/lib_refresh.c)
describe a full repaint of the composed screen. Copying the root at this
point would overwrite staged subwindows.

## Guest contract

Successful initscr publishes a distinct opaque identity. Only wrefresh
recognizes it. Drawing, input, staging and deletion reject it. The identity
survives resize and suspension. A suspended screen refuses a forced refresh.
Successful close clears it. A failed presentation keeps the redraw pending
until a successful presentation. The driver can query anka_screen_forced
only inside AS_PRESENT. Ordinary windows keep their TC186 behavior.

A driver may return anka_screen_publish(y,x) from AS_PRESENT to send the
stage to an explicitly provisioned receiver. Local drivers can continue
to consume the stage directly. The public C variable confers no kernel
rights. The output adapter sends no pointers, terminal escapes or input.

## Authority and resource bounds

The issuer supplies rows, columns, combining slots and a total word budget
to ScreenAuthority::provision. Two planes need 2 × rows × columns ×
(2 + slots) 64-bit words plus fixed control structures. Overflow, empty
geometry, excess capacity and failed plane reservations reject the grant.
The guest cannot increase the allocation. A different geometry needs a
matching grant. Each frame uses two calls plus one per cell and one per
stored combining scalar. There is no accumulated frame queue.

The development runner binds one writer to the protected child's slot and
generation before it executes. Input and clock permissions remain separate.
The default runner grants no screen. Exit, fault and reclaim release the
writer. The issuer can revoke through the receiver or drop it. Inspection
and revocation use a nonblocking lock. Retry revocation if it returns false.
The receiver retains only the last completed frame, including after exit.

Protected syscall 44 consumes untagged R0 through R3. R1 selects the operation.
Malformed tags fault. A denied or invalid transaction returns -1. A failed
writer request requires a fresh begin. Success returns zero.

| Operation | R2 | R3 |
| --- | --- | --- |
| 1 begin | rows | columns |
| 2 next row-major cell | scalar or continuation zero | resolved style |
| 3 append mark | scalar | zero |
| 4 commit | cursor row | cursor column |
| 5 commit with full repaint | cursor row | cursor column |

Bits 0–2 hold attributes, 3–10 foreground, 11–18 background. Zero must
follow a nonzero cell of matching style in the same row. The kernel
checks structure, non-control Unicode scalars, capacity, exact completion,
cursor bounds and sequence overflow. C handles character width and mark
classification. Consumers must treat cells as data. The receiver is a
latest-frame interface. Physical terminal rendering, interactive input
integration and boot acceptance on MCPUR2 and standalone QEMU remain open.

## Acceptance

Run `bash scripts/check-anka110-curscr-runtime.sh` with one option.

* `--native` checks host behavior, paired Stage3/ABI2 builds, provider
  bindings, negative links and a 28-module link reference.
* `--probe` adds kernel tests and guest link equality before executing
  the guest image. L uses a local driver, D has no grant, G has incompatible
  geometry and P publishes four frames. LDGPPD checks isolation. Each
  mode must exit 42. The final P frame preserves B, a wide character,
  its combining accent, the continuation cell, style and cursor.
* `--formal` checks 20 local Kleis examples and their negations.
* `--gnu` checks the pinned site census and full TC199 inventory.
* `--all` combines these with clock regression tests and a qemu-kernel build check.

Eleven of sixteen editor units compile directly. The direct graph resolves
901 of 1,121 imports. With diagnostic objects all 1,726 imports resolve
without ABI conflicts, including winio.c to curses.c. Profile 3 requires
int main(void) and rejects nano's two-argument main with status 8.
No projected binary is published or executed.
