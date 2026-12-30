# TC186 — GNU nano 9.3 screen interface

The diagnostic nano target selects Anka's `curses.h`. This is a source-level
subset for the pinned nano configuration. There is no ncurses ABI dependency.
Stock nano sources and the default compiler and application policies are unchanged.

## Inventory

`--gnu` verifies the pinned archive and records source locations in
`inventory.json`. Counts cover 16 C files plus definitions.h and prototypes.h,
counting a shared header once. PP136 selects source markers under the target
feature guards. The scanner counts direct occurrences from a reviewed vocabulary,
excludes comments and literals, and separates guard and inactive references.
The marker projection is never compiled. A separate pass processes the full
original units against the target headers and the bundled regex.h.

### 44 functions with 276 references

| Name | Uses | Name | Uses | Name | Uses |
| --- | ---: | --- | ---: | --- | ---: |
| `beep` | 14 | `curs_set` | 9 | `delwin` | 6 |
| `doupdate` | 4 | `endwin` | 2 | `getmouse` | 1 |
| `halfdelay` | 1 | `has_colors` | 3 | `init_pair` | 4 |
| `initscr` | 1 | `isendwin` | 2 | `keypad` | 5 |
| `mouseinterval` | 2 | `mousemask` | 2 | `mvwaddch` | 7 |
| `mvwaddnstr` | 9 | `mvwaddstr` | 13 | `mvwprintw` | 7 |
| `napms` | 16 | `newwin` | 5 | `nodelay` | 10 |
| `noecho` | 1 | `nonl` | 1 | `raw` | 2 |
| `refresh` | 1 | `scrollok` | 4 | `start_color` | 1 |
| `typeahead` | 1 | `ungetch` | 1 | `waddch` | 3 |
| `waddnstr` | 4 | `waddstr` | 24 | `wattroff` | 21 |
| `wattron` | 21 | `wclrtoeol` | 2 | `wenclose` | 2 |
| `wgetch` | 7 | `wmouse_trafo` | 7 | `wmove` | 17 |
| `wnoutrefresh` | 13 | `wprintw` | 2 | `wredrawln` | 5 |
| `wrefresh` | 10 | `wscrl` | 3 |  |  |

### 67 types, macros and constants with 1025 references

| Name | Uses | Name | Uses | Name | Uses |
| --- | ---: | --- | ---: | --- | ---: |
| `ALL_MOUSE_EVENTS` | 1 | `A_BOLD` | 4 | `A_ITALIC` | 1 |
| `A_NORMAL` | 5 | `A_REVERSE` | 7 | `BUTTON1_CLICKED` | 1 |
| `BUTTON1_RELEASED` | 1 | `BUTTON4_PRESSED` | 2 | `BUTTON5_PRESSED` | 1 |
| `COLORS` | 5 | `COLOR_BLACK` | 6 | `COLOR_BLUE` | 1 |
| `COLOR_CYAN` | 1 | `COLOR_GREEN` | 1 | `COLOR_MAGENTA` | 1 |
| `COLOR_PAIR` | 4 | `COLOR_RED` | 2 | `COLOR_WHITE` | 4 |
| `COLOR_YELLOW` | 2 | `COLS` | 110 | `ERR` | 25 |
| `FALSE` | 319 | `KEY_A1` | 1 | `KEY_A3` | 1 |
| `KEY_B2` | 1 | `KEY_BACKSPACE` | 6 | `KEY_BEG` | 1 |
| `KEY_BTAB` | 1 | `KEY_C1` | 1 | `KEY_C3` | 1 |
| `KEY_CANCEL` | 2 | `KEY_DC` | 8 | `KEY_DOWN` | 8 |
| `KEY_END` | 13 | `KEY_ENTER` | 3 | `KEY_EOL` | 1 |
| `KEY_F` | 29 | `KEY_F0` | 6 | `KEY_HOME` | 12 |
| `KEY_IC` | 6 | `KEY_LEFT` | 5 | `KEY_MOUSE` | 7 |
| `KEY_NPAGE` | 8 | `KEY_PPAGE` | 8 | `KEY_RESIZE` | 1 |
| `KEY_RIGHT` | 5 | `KEY_SBEG` | 1 | `KEY_SCANCEL` | 1 |
| `KEY_SDC` | 1 | `KEY_SDOWN` | 1 | `KEY_SEND` | 1 |
| `KEY_SF` | 1 | `KEY_SHOME` | 1 | `KEY_SIC` | 1 |
| `KEY_SLEFT` | 1 | `KEY_SNEXT` | 1 | `KEY_SPREVIOUS` | 1 |
| `KEY_SR` | 1 | `KEY_SRIGHT` | 1 | `KEY_SSUSPEND` | 1 |
| `KEY_SUP` | 1 | `KEY_SUSPEND` | 1 | `KEY_UP` | 8 |
| `LINES` | 36 | `MEVENT` | 1 | `TRUE` | 308 |
| `WINDOW` | 17 |  |  |  |  |

The six inactive optional functions are `define_key`, `key_defined`,
`set_escdelay`, `tgetstr`, `tigetstr` and `use_default_colors`.

## Driver contract

Attach one synchronous process-local driver through [screen.h](../userspace/include/anka/screen.h)
before calling `initscr`. The application must provision its own driver.
Attachment grants no terminal authority. The driver supplies geometry, handles
presentation, cursor, mouse selection, sleep, beep, suspension and resume,
and returns bytes or Anka events. It cannot retain the reply pointer or
reenter mutating screen operations. Raw byte input without echo, newline
translation or typeahead interruption is part of this contract.

Each window owns a cell plane. `wnoutrefresh` stages a window, `wredrawln`
stages selected rows and `doupdate` requests presentation. During presentation
the driver can read scalar, style and combining fields and query color pairs.
A zero base scalar marks a wide character continuation. The target library
uses its multibyte decoder, width tables and bounded formatter. Invalid
encodings or excess combining marks return ERR. Earlier writes may remain.

The driver caller supplies the cell budget in int words. Each cell costs
two words plus the selected combining capacity. Allow for root and staged
planes plus live windows. A geometry change needs two replacement planes
while the old planes remain live. Allocation failure preserves the previous
geometry. Delete and recreate windows that no longer fit. The palette
(including pair zero), window descriptors and formatting scratch are separate
heap allocations. `endwin` suspends presentation. `anka_screen_close` releases
the screen, windows and palette.

Input uses milliseconds, with -1 for blocking and zero for polling. There is
one pushback slot and one pending mouse receipt. The optional
[terminal adapter](../userspace/include/anka/screen_terminal.h) requires a
bound SM149 session and handles only blocking scalar reads. Interruption
preserves the key field. Timed reads, mouse payloads and actual screen
presentation require a session driver. The probe supplies a deterministic
driver. A browser terminal and interactive nano launch remain open.

## Reproduction

Run from the repository root. Each invocation prints its evidence directory.

- `bash scripts/check-anka110-curses-runtime.sh --gnu` reads the pinned
  nano-9.3.tar.xz from third_party/distfiles or ~/Downloads, or use
  ANKA_NANO_ARCHIVE. It writes inventory.json, nano.json and functions.json.
- `--formal` checks the Kleis model and its negations. KLEIS_BIN selects
  the executable and KLEIS_ROOT contains stdlib/prelude.kleis.
- `--native` checks header selection, runs the host algorithm probe,
  compares target objects from both compilers and links reference images.
- `--probe` also runs the SA148 interrupted terminal callback and a guest
  ankald link followed by two protected screen launches. The guest link
  must match the reference before publication. Both launches must exit 42
  with empty byte output and the expected code and literal permissions.
- `--all` includes all of the above. The application profile selects a
  65536-byte child stack for the probe. Guest execution verifies that choice.

## Remaining source blockers

The GNU audit passes when it reproduces the expected partial build.
The nano diagnostic profile allows 1024 bootstrap function records.
At the observed compiler stops chars.c needs 548 and winio.c needs 522.
The audit checks each exact count, one below it and the default 512.

| First observed result | Units |
| --- | --- |
| Matching objects | color.c, cut.c, move.c |
| Missing fcntl.h | files.c, nano.c, text.c |
| Missing unistd.h | browser.c, utils.c |
| Missing time.h or glob.h | search.c and rcfile.c respectively |
| Declaration lookup | chars.c (strncasecmp), global.c (atoi), history.c (getenv) |
| Array bound | help.c (sizeof expression), winio.c (MB_CUR_MAX) |
| Return of NULL | prompt.c |

Start the next header audit with fcntl.h because it blocks the entry unit
and two other units. Recheck full units after each change to expose later
dependencies.
