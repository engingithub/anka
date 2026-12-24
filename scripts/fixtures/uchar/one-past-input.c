#include <uchar.h>
int main(void){char data[1];char32_t c=0;mbstate_t state={0};data[0]=65;mbrtoc32(&c,data+1,1,&state);return 99;}
