#include <uchar.h>
int main(void){char *p="x";mbstate_t state={0};c32rtomb(p,65,&state);return 99;}
