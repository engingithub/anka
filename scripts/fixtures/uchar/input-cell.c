#include <uchar.h>
void *malloc(int bytes);
int main(void){char *p="A";void *v=&p;const char *q=v;char32_t c=0;mbstate_t state={0};mbrtoc32(&c,q,1,&state);return 99;}
