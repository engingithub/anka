#ifndef ANKA_LOCALE_TYPES_H
#define ANKA_LOCALE_TYPES_H
struct __anka_locale_handle;
typedef struct __anka_locale_handle *locale_t;
struct __anka_wctype_handle;
typedef struct __anka_wctype_handle *wctype_t;
struct __anka_wctrans_handle;
typedef struct __anka_wctrans_handle *wctrans_t;
typedef int wchar_t;
typedef int wint_t;
typedef unsigned int char32_t;
typedef struct { unsigned int format; unsigned int prefix; unsigned int remaining;
 unsigned int bounds; unsigned int profile[4]; } mbstate_t;
#define WEOF (-1)
#endif
