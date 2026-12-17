#include <sys/types.h>
#include <stddef.h>
#include <limits.h>
#include <errno.h>
#include <errno.h>
int th141_mark(void);
#line 42 "generated-probe.c"
static int th141_origin_line=__LINE__;
static char th141_origin_name[]=__FILE__;
int main(void){
    size_t bytes=3;
    ssize_t count=-1;
    off_t offset=2147483648L;
    ino_t inode=7;
    if(sizeof(bytes)!=8 || sizeof(count)!=8 || sizeof(offset)!=8 || sizeof(inode)!=8){return 1;}
    if(count>=0 || offset<=2147483647L){return 2;}
    if(th141_origin_line!=42 || th141_origin_name[0]!=103){return 3;}
    if(errno!=0){return 4;}
    errno=EINVAL;
    int *saved=&errno;
    if(th141_mark()!=ENOMEM || *saved!=ENOMEM){return 5;}
    *saved=-1;
    if(errno!=-1){return 6;}
    errno=0;
    if(errno!=0){return 7;}
    if(CHAR_BIT!=8 || CHAR_MIN!=0 || CHAR_MAX!=255){return 8;}
    if(SCHAR_MIN!=-128 || SCHAR_MAX!=127 || UCHAR_MAX!=255){return 9;}
    if(SHRT_MIN!=-32768 || SHRT_MAX!=32767 || USHRT_MAX!=65535){return 10;}
    int minimum=INT_MIN;
    unsigned int maximum=UINT_MAX;
    long minimum_long=LONG_MIN;
    unsigned long maximum_long=ULONG_MAX;
    long long minimum_ll=LLONG_MIN;
    unsigned long long maximum_ll=ULLONG_MAX;
    if(minimum>=0 || minimum+INT_MAX!=-1 || maximum/2U!=INT_MAX){return 11;}
    if(minimum_long+LONG_MAX!=-1L || maximum_long/2UL!=LONG_MAX){return 12;}
    if(minimum_ll+LLONG_MAX!=-1LL || maximum_ll/2ULL!=LLONG_MAX){return 13;}
    if(sizeof(UINT_MAX)!=sizeof(unsigned int) || sizeof(ULONG_MAX)!=sizeof(unsigned long)){return 14;}
    return 42;
}
