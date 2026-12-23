#ifndef ANKA_STDCOUNTOF_H
#define ANKA_STDCOUNTOF_H 1
/* TC151 GNU compatibility interface; not a C23 standard header.
 * Fixed, complete array type only. The operand is never evaluated. */
#include <stddef.h>
#define countof(...) __anka_countof(__VA_ARGS__)
#endif
