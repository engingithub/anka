#ifndef ANKA_STDINT_H
#define ANKA_STDINT_H 1
/* TC152: target integer ABI; protected pointers have no integer alias.
 * No exact 32-bit representation; least32 and fast32 are 64-bit.
 * Header version deliberately withheld pending complete-header review. */
typedef signed char int8_t;
typedef unsigned char uint8_t;
#define INT8_MIN (-127 - 1)
#define INT8_MAX 127
#define INT8_WIDTH 8
#define UINT8_MAX 255
#define UINT8_WIDTH 8
typedef short int16_t;
typedef unsigned short uint16_t;
#define INT16_MIN (-32767 - 1)
#define INT16_MAX 32767
#define INT16_WIDTH 16
#define UINT16_MAX 65535
#define UINT16_WIDTH 16
typedef long int64_t;
typedef unsigned long uint64_t;
#define INT64_MIN (-9223372036854775807L - 1L)
#define INT64_MAX 9223372036854775807L
#define INT64_WIDTH 64
#define UINT64_MAX 18446744073709551615UL
#define UINT64_WIDTH 64
typedef signed char int_least8_t;
typedef unsigned char uint_least8_t;
#define INT_LEAST8_MIN (-127 - 1)
#define INT_LEAST8_MAX 127
#define INT_LEAST8_WIDTH 8
#define UINT_LEAST8_MAX 255
#define UINT_LEAST8_WIDTH 8
typedef short int_least16_t;
typedef unsigned short uint_least16_t;
#define INT_LEAST16_MIN (-32767 - 1)
#define INT_LEAST16_MAX 32767
#define INT_LEAST16_WIDTH 16
#define UINT_LEAST16_MAX 65535
#define UINT_LEAST16_WIDTH 16
typedef int int_least32_t;
typedef unsigned int uint_least32_t;
#define INT_LEAST32_MIN (-9223372036854775807 - 1)
#define INT_LEAST32_MAX 9223372036854775807
#define INT_LEAST32_WIDTH 64
#define UINT_LEAST32_MAX 18446744073709551615U
#define UINT_LEAST32_WIDTH 64
typedef long int_least64_t;
typedef unsigned long uint_least64_t;
#define INT_LEAST64_MIN (-9223372036854775807L - 1L)
#define INT_LEAST64_MAX 9223372036854775807L
#define INT_LEAST64_WIDTH 64
#define UINT_LEAST64_MAX 18446744073709551615UL
#define UINT_LEAST64_WIDTH 64
typedef int int_fast8_t;
typedef unsigned int uint_fast8_t;
#define INT_FAST8_MIN (-9223372036854775807 - 1)
#define INT_FAST8_MAX 9223372036854775807
#define INT_FAST8_WIDTH 64
#define UINT_FAST8_MAX 18446744073709551615U
#define UINT_FAST8_WIDTH 64
typedef int int_fast16_t;
typedef unsigned int uint_fast16_t;
#define INT_FAST16_MIN (-9223372036854775807 - 1)
#define INT_FAST16_MAX 9223372036854775807
#define INT_FAST16_WIDTH 64
#define UINT_FAST16_MAX 18446744073709551615U
#define UINT_FAST16_WIDTH 64
typedef int int_fast32_t;
typedef unsigned int uint_fast32_t;
#define INT_FAST32_MIN (-9223372036854775807 - 1)
#define INT_FAST32_MAX 9223372036854775807
#define INT_FAST32_WIDTH 64
#define UINT_FAST32_MAX 18446744073709551615U
#define UINT_FAST32_WIDTH 64
typedef int int_fast64_t;
typedef unsigned int uint_fast64_t;
#define INT_FAST64_MIN (-9223372036854775807 - 1)
#define INT_FAST64_MAX 9223372036854775807
#define INT_FAST64_WIDTH 64
#define UINT_FAST64_MAX 18446744073709551615U
#define UINT_FAST64_WIDTH 64
typedef long intmax_t;
typedef unsigned long uintmax_t;
#define INTMAX_MIN (-9223372036854775807L - 1L)
#define INTMAX_MAX 9223372036854775807L
#define INTMAX_WIDTH 64
#define UINTMAX_MAX 18446744073709551615UL
#define UINTMAX_WIDTH 64
#define SIZE_MAX 18446744073709551615UL
#define SIZE_WIDTH 64
#define PTRDIFF_MIN (-9223372036854775807L - 1L)
#define PTRDIFF_MAX 9223372036854775807L
#define PTRDIFF_WIDTH 64
#define SIG_ATOMIC_MIN (-9223372036854775807 - 1)
#define SIG_ATOMIC_MAX 9223372036854775807
#define SIG_ATOMIC_WIDTH 64
#define WCHAR_MIN (-9223372036854775807 - 1)
#define WCHAR_MAX 9223372036854775807
#define WCHAR_WIDTH 64
#define WINT_MIN (-9223372036854775807 - 1)
#define WINT_MAX 9223372036854775807
#define WINT_WIDTH 64
/* Validated by PP136 before suffix selection, including in #if. */
#define INT8_C(v) __anka_ic(1,v)
#define UINT8_C(v) __anka_ic(2,v)
#define INT16_C(v) __anka_ic(3,v)
#define UINT16_C(v) __anka_ic(4,v)
#define INT32_C(v) __anka_ic(5,v)
#define UINT32_C(v) __anka_ic(6,v)
#define INT64_C(v) __anka_ic(7,v)
#define UINT64_C(v) __anka_ic(8,v)
#define INTMAX_C(v) __anka_ic(7,v)
#define UINTMAX_C(v) __anka_ic(8,v)
#endif
