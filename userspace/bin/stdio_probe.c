#include <stdio.h>
#include <errno.h>
#include <locale.h>
#include <anka/file.h>
#include <anka/directory.h>
int equal(const char *a,const char *b){int i=0;while(a[i]!=0){if(a[i]!=b[i])return 0;i++;}return b[i]==0;}
int copied(char *out,const char *fmt,...){va_list a;va_list b;int n=0;va_start(a,fmt);va_copy(b,a);n=vsnprintf(out,128,fmt,b);va_end(b);va_end(a);return n;}
int main(){
    char out[128];char small[4];int n=-1;int x=42;void *vp=&x;void *nil=0;char *empty=0;const int *readonly=&n;FILE *f=0;void *root=anka_file_scope();int retained=anka_stdio_io(0,0,7,0);
    if(retained<0)return 34;
    if(stdin!=0 || stdout!=0 || stderr!=0)return 1;
    if(snprintf(out,128,"%d %lu %lld",-9223372036854775807-1,18446744073709551615UL,-7LL)!=44)return 2;
    if(!equal(out,"-9223372036854775808 18446744073709551615 -7"))return 3;
    if(copied(out,"%3$*1$.*2$s %4$ld %4$ld",6,3,"abcdef",42L)!=12)return 4;
    if(!equal(out,"   abc 42 42"))return 5;
    if(snprintf(small,4,"hello")!=5 || !equal(small,"hel"))return 6;
    if(snprintf(0,0,"abc%n",&n)!=3 || n!=3)return 7;
    if(snprintf(out,128,"%0*lX %zu %hhu",4,255UL,7UL,255)!=10)return 8;
    if(!equal(out,"00FF 7 255"))return 9;
    if(snprintf(out,128,"%d%d%d%d%d%d%d%d%d%d%d%d",1,2,3,4,5,6,7,8,9,0,1,2)!=12)return 10;
    if(!equal(out,"123456789012"))return 11;
    if(snprintf(out,128,"%p %p",vp,nil)!=17 || !equal(out,"<protected> (nil)"))return 12;
    if(setlocale(LC_ALL,"C.UTF-8")==0)return 13;
    if(snprintf(out,128,"%lc",8364)!=3 || (unsigned char)out[0]!=226 || (unsigned char)out[2]!=172)return 14;
    n=-1;if(snprintf(out,128,"a%n%f",&n,0)>=0 || n!=-1)return 15;
    if(snprintf(out,128,"%ld",42)>=0)return 16;
    if(snprintf(out,128,"%.0s",empty)!=0)return 17;
    if(snprintf(out,128,"%n",readonly)>=0 || n!=-1)return 18;
    if(anka_directory_refresh(root)!=0 || anka_directory_create(root,"note")!=0)return 19;
    if(fopen("note","w")!=0 || fopen("note","a")!=0)return 20;
    f=fopen("note","r+");if(f==0)return 21;
    if(setvbuf(f,0,_IOFBF,32)!=0)return 22;
    if(anka_stdio_bind(0,f)!=0 || anka_stdio_bind(1,f)!=0 || anka_stdio_bind(2,f)!=0)return 23;
    if(printf("answer=%d\n",42)!=10 || fflush(stdout)!=0)return 24;
    if(ftell(f)!=10 || fseek(f,0,SEEK_SET)!=0)return 25;
    if(fgets(out,128,f)==0 || !equal(out,"answer=42\n"))return 26;
    if(fgetc(f)!=EOF || !feof(f))return 27;
    if(ungetc(255,f)!=255 || feof(f) || fgetc(f)!=255)return 28;
    clearerr(f);if(feof(f)||ferror(f))return 29;
    if(fclose(f)!=0 || stdin!=0 || stdout!=0 || stderr!=0)return 30;
    f=fopen("note","r");if(f==0)return 31;
    if(fread(out,2,5,f)!=5 || out[9]!=10)return 32;
    if(fclose(f)!=0)return 33;
    if(anka_stdio_io(0,0,7,0)!=retained)return 35;
    return 42;
}
