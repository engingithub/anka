#ifndef ANKA_LIMITS_H
#define ANKA_LIMITS_H 1
/* TC137 integer model: unsigned plain char; 16-bit short; 64-bit int/long.
 * These are type bounds, not configurable allocation or compiler budgets.
 * TC142 supports one-byte C and up to four-byte UTF-8 encodings. */
#define CHAR_BIT 8
#define SCHAR_MIN (-127 - 1)
#define SCHAR_MAX 127
#define UCHAR_MAX 255
#define CHAR_MIN 0
#define CHAR_MAX UCHAR_MAX
#define SHRT_MIN (-32767 - 1)
#define SHRT_MAX 32767
#define USHRT_MAX 65535
#define INT_MIN (-9223372036854775807 - 1)
#define INT_MAX 9223372036854775807
#define UINT_MAX 18446744073709551615U
#define LONG_MIN (-9223372036854775807L - 1L)
#define LONG_MAX 9223372036854775807L
#define ULONG_MAX 18446744073709551615UL
#define LLONG_MIN (-9223372036854775807LL - 1LL)
#define LLONG_MAX 9223372036854775807LL
#define ULLONG_MAX 18446744073709551615ULL
#define MB_LEN_MAX 4
#endif
