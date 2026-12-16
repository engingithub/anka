# Nano target audit results

TC140 implementation checkpoint, 2026-12-15. Native diagnostics of the actual Anka preprocessor and compiler sources.
No Rust build or guest execution. Exit zero reproduces the recorded current profile.
The base below identifies the pre-TC140 tree; toolchain hashes identify these changed sources.

Anka base: `TC139 working tree over uploaded 2026-12-15 source; see toolchain hashes`.

| Probe | Stage-3 status | ABI-2 status |
|---|---:|---:|
| integer_baseline | 0 | 0 |
| local_structure | 0 | 0 |
| typedef | 0 | 0 |
| typedef_structure | 0 | 0 |
| enum | 0 | 0 |
| const_parameter | 0 | 0 |
| volatile_local | 0 | 0 |
| unsigned_int | 0 | 0 |
| short | 0 | 0 |
| long | 0 | 0 |
| boolean_type | 0 | 0 |
| multiple_declarators | 0 | 0 |
| declaration_after_statement | 0 | 0 |
| global_object | 0 | 0 |
| static_local | 0 | 0 |
| extern_object | 0 | 0 |
| static_function | 0 | 0 |
| function_pointer | 10 | 10 |
| variadic_declaration | 10 | 10 |
| void_parameter_list | 0 | 0 |
| for_loop | 0 | 0 |
| do_while | 0 | 0 |
| switch | 0 | 0 |
| break | 0 | 0 |
| continue | 0 | 0 |
| ternary | 0 | 0 |
| compound_assignment | 0 | 0 |
| prefix_increment | 0 | 0 |
| postfix_increment | 0 | 0 |
| integer_cast | 0 | 0 |
| unsigned_suffix | 0 | 0 |
| hex_integer | 0 | 0 |
| octal_integer | 0 | 0 |
| pointer_difference | 9 | 9 |
| pointer_relational | 9 | 9 |
| void_pointer_conversion | 0 | 0 |
| argc_argv_entry | 0 | 0 |
| typedef_tagged_structure | 0 | 0 |
| typedef_enum | 0 | 0 |
| enum_expression | 0 | 0 |
| unary_not | 0 | 0 |
| bitwise_complement | 0 | 0 |
| invalid_octal | 3 | 3 |
| 4_fixed_arguments | 0 | 0 |
| 5_fixed_arguments | 12 | 12 |

Status 0 means parser/emitter acceptance only. Nonzero values are actual
compiler diagnostics, not a claim of a protection violation. Inputs and source
references are in `config/nano-target-probes.json`; controls explicitly isolate
features and are not claimed to be complete upstream translation units.

TC137 scalar diagnostics report `0644` as **420** and reject invalid `09`.
Required values are checked against the recorded probes.
Hexadecimal `0x2a` yields 42. These raw scalar diagnostics do not replace
protected guest acceptance.

Full upstream translation-unit diagnostics:

| Unit | Status | First diagnostic |
|---|---:|---|
| src/browser.c | 2 | #include <regex.h> |
| src/chars.c | 2 | #include <regex.h> |
| src/color.c | 2 | #include <regex.h> |
| src/cut.c | 2 | #include <regex.h> |
| src/files.c | 2 | #include <regex.h> |
| src/global.c | 2 | #include <regex.h> |
| src/help.c | 2 | #include <regex.h> |
| src/history.c | 2 | #include <regex.h> |
| src/move.c | 2 | #include <regex.h> |
| src/nano.c | 2 | #include <regex.h> |
| src/prompt.c | 2 | #include <regex.h> |
| src/rcfile.c | 2 | #include <regex.h> |
| src/search.c | 2 | #include <regex.h> |
| src/text.c | 2 | #include <regex.h> |
| src/utils.c | 2 | #include <regex.h> |
| src/winio.c | 2 | #include <regex.h> |

No successful full translation unit, compiler stage, link or execution is claimed.

The JSON contains the complete config.h.in decision inventory and all-branch
header sites. Unresolved values are not interpreted as successful configure probes.
