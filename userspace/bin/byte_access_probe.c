/* BA155: actual guest C positive witness. No host-side substitute. */
#include <string.h>
int main(){
    char b[8]="abc";
    char *p=b;
    int n=254;
    int mode=2;
    if(anka_byte_check(p++,1,2)!=97 || p!=b+1)return 1;
    if(anka_byte_check(p++,n++,3)!=0 || p!=b+2 || n!=255)return 2;
    if(anka_byte_check(b+1,1,2)!=254)return 3;
    if(anka_byte_check(b+1,1,mode)!=254)return 4;
    if(strlen(b)!=3 || strnlen(b,2)!=2)return 5;
    if(anka_byte_check(b+2,n,3)!=0 || anka_byte_check(b+2,1,2)!=255)return 6;
    memset(b,65,3);
    if(memcmp(b,"AAA",3)!=0)return 7;
    memmove(b+1,b,3);
    b[4]=0;
    if(strlen(b)!=4 || strcmp(b,"AAAA")!=0)return 8;
    return 42;
}
