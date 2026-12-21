#ifndef ANKA_STDARG_H
#define ANKA_STDARG_H
/* TC144: opaque, call-scoped cursor; no pointer arithmetic or byte reconstruction. */
typedef void *va_list;
#define va_start(ap, last) __anka_va_start(ap, last)
#define va_arg(ap, type) __anka_va_arg(ap, type)
#define va_copy(dst, src) __anka_va_copy(dst, src)
#define va_end(ap) __anka_va_end(ap)
#endif
