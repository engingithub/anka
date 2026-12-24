#include <uchar.h>
void *malloc(int bytes);
int main(void){char *p="A";void *v=&p;char32_t *q=v;mbstate_t state={0};mbrtoc32(q,"A",1,&state);return 99;}
