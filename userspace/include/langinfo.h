#ifndef ANKA_LANGINFO_H
#define ANKA_LANGINFO_H
#include <anka/locale_types.h>
typedef int nl_item;
#define CODESET 0
#define RADIXCHAR 1
#define THOUSEP 2
#define YESEXPR 3
#define NOEXPR 4
#define CRNCYSTR 5
#define D_T_FMT 6
#define D_FMT 7
#define T_FMT 8
#define AM_STR 9
#define PM_STR 10
char *nl_langinfo(nl_item item);
char *nl_langinfo_l(nl_item item,locale_t locale);
#endif
