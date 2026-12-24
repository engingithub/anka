#include <uchar.h>
void *malloc(int bytes);
int main(void){mbstate_t state={0};void *v=&state.format;char *q=v;c32rtomb(q,65,&state);return 99;}
