#include <inttypes.h>
#include <stdint.h>
#include <inttypes.h>
#include <stddef.h>
#include <limits.h>
#include <signal.h>
#include <anka/locale_types.h>
#include <stdckdint.h>
#include <stdcountof.h>

#if defined(INT32_MAX) || defined(UINT32_WIDTH) || defined(INTPTR_MAX) || defined(UINTPTR_WIDTH)
#error fabricated integer representation
#endif
#if UINT8_C(255) != 255 || UINT16_C(0xffff) != 65535 || UINT32_C(4294967296) != 4294967296U
#error bad promoted constants
#endif
#if UINT64_C(18'446'744'073'709'551'615) != UINT64_MAX || INTMAX_MIN != LONG_MIN
#error bad maximum width
#endif
#if UINT_LEAST32_WIDTH != 64 || INT_FAST8_WIDTH != 64 || PTRDIFF_WIDTH != 64
#error bad width
#endif
#if UINT8_C(255)-256 >= 0 || UINT32_C(0)-1 <= 0
#error bad preprocessing signedness
#endif

intmax_t tc152_max(long value);
long tc152_max(intmax_t value){return value;}
int_least32_t tc152_least(int value);
int tc152_least(int_least32_t value){return value;}
uint_fast16_t tc152_fast(unsigned int value);
unsigned int tc152_fast(uint_fast16_t value){return value;}

int main(){
    if(sizeof(int8_t)!=1 || sizeof(uint8_t)!=1 || sizeof(int16_t)!=2 || sizeof(uint16_t)!=2)return 1;
    if(sizeof(int64_t)!=8 || sizeof(uint64_t)!=8 || sizeof(int_least32_t)!=8 || sizeof(int_fast8_t)!=8)return 2;
    if(sizeof(void *)!=16 || sizeof(size_t)!=8 || sizeof(ptrdiff_t)!=8)return 3;
    if(sizeof(sig_atomic_t)!=8 || sizeof(wchar_t)!=8 || sizeof(wint_t)!=8)return 4;
    if(INT8_MIN!=-128 || INT16_MIN!=-32768 || INT64_MIN!=LONG_MIN || INT_LEAST32_MAX!=INT_MAX)return 5;
    if(UINT8_MAX-256>=0 || UINT16_C(0xffff)-65536>=0 || UINT32_C(0)-1<=0)return 6;
    if(UINT64_C(18446744073709551615)!=ULONG_MAX || INT64_C(0x7fff'ffff'ffff'ffff)!=LONG_MAX)return 7;
    if(tc152_max(INTMAX_C(42))!=42 || tc152_least(INT32_C(4294967296))!=4294967296 || tc152_fast(42)!=42)return 8;
    uint8_t small=0;
    if(!ckd_add(&small,UINT8_C(255),1) || small!=0)return 9;
    uint_least32_t wide=0;
    if(ckd_add(&wide,UINT32_C(4294967295),1) || wide!=UINT32_C(4294967296))return 10;
    uint16_t a[3]={1,2,3};uint16_t *p=a;
    if(countof(a)!=3 || p[2]!=3)return 11;
    return 42;
}
