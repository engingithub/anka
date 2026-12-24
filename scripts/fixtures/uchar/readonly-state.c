#include <uchar.h>
void *malloc(int bytes);
int main(void){char *p="0123456789012345678901234567890123456789012345678901234567890123";void *v=p;mbstate_t *q=v;char32_t c=0;mbrtoc32(&c,"A",1,q);return 99;}
