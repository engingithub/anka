#include <uchar.h>
void *malloc(int bytes);void free(void *pointer);
int main(void){char *p=malloc(8);char32_t c=0;mbstate_t state={0};p[0]=65;free(p);mbrtoc32(&c,p,1,&state);return 99;}
