#include <uchar.h>
void *malloc(int bytes);
int main(void){char32_t *p=malloc(7);mbstate_t state={0};mbrtoc32(p,"A",1,&state);return 99;}
