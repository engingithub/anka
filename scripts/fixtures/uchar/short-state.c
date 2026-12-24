#include <uchar.h>
void *malloc(int bytes);
int main(void){mbstate_t *p=malloc(63);char32_t c=0;mbrtoc32(&c,"A",1,p);return 99;}
