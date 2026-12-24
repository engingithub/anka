#include <uchar.h>
int main(void){mbstate_t state={0};mbrtoc32(&state.format,"A",1,&state);return 99;}
