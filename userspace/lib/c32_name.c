/* TC163. Internal, authorized narrow string observation. No prefix
 * match is possible before observing NUL, even for an overlong name. */
#include <uchar.h>

int __anka_c32_name(const char *name){
    int n=0;
    int word=0;
    int byte=anka_byte_check(name,1,2);
    while(byte!=0){
        if(n<6){word=word|(byte<<(n*8));}
        /* Read through the first terminator even for an unknown long name.
         * No read crosses an authorized span or a protected pointer cell. */
        if(n==9223372036854775807){anka_byte_check(0,1,0);return 0;}
        n=n+1;
        byte=anka_byte_check(name+n,1,2);
    }
    if((n!=5)&&(n!=6)){return 0;}
    return word|(n<<48);
}
