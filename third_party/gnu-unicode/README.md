# GNU Unicode tables for Anka

Unicode 17.0.0 tables from gnulib bundled with the pinned GNU nano 9.3 archive. These remain third-party sources with Anka port revision 1. `userspace/lib/unicode/manifest.json` records each upstream and generated source hash. Original copyright notices remain in the C files; `COPYING.LIB` contains LGPL 2.1.

The port replaces packed host-layout pointer casts with typed array indexing and keeps 32-bit bitmap payloads on Anka’s 64-bit `int` model. No host character classification or locale data supplies guest answers. All sixteen translation units must be compiled by AnkaCC. C/POSIX and C.UTF-8 are the implemented profiles; this is not a gettext or libiconv port.

Regenerate using `python3 scripts/generate-anka110-unicode.py --archive "$HOME/Downloads/nano-9.3.tar.xz"`. Native preflight checks all bitmap values and records both compiler outputs. Guest acceptance remains separate.
