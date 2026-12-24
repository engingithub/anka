#include <uchar.h>
#include <locale.h>
int main(void){char b[3];mbstate_t state={0};if(setlocale(LC_CTYPE,"C.UTF-8")==0){return 1;}c32rtomb(b,128512,&state);return 99;}
