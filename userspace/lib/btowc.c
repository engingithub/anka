/* TC176. A single initial-state byte completes a character in C, POSIX
 * and C.UTF-8 exactly in the ASCII range. Check the full int before any
 * narrowing. No decoder state or locale handle is needed. */
#include <uchar.h>

wint_t btowc(int c){
    if(c<0 || c>127){return WEOF;}
    return c;
}

wint_t btoc32(int c){
    return btowc(c);
}
