#include <stdlib.h>
#include <wchar.h>
#include <locale.h>
#include <errno.h>

int main(void) {
    char mode[1];
    char bytes[5];
    char shortbuf[1];
    char uninit[1];
    char *p;
    wchar_t wide[4];
    wchar_t one[1];
    wchar_t value = 0;
    if (read_bytes(mode,1)!=1) return 1;
    if (!setlocale(LC_CTYPE,"C")) return 2;
    bytes[0]=77;
    if (wctomb(bytes,128)!=-1 || errno!=EILSEQ || bytes[0]!=77) return 3;
    errno=0;
    if (mbstowcs(0,"\xc2\x80",0)!=(size_t)-1 || errno!=EILSEQ) return 4;
    if (!setlocale(LC_CTYPE,"C.UTF-8")) return 5;
    shortbuf[0]=65;
    if (mode[0]=='W') return wctomb("x",65);
    if (mode[0]=='U') return mbstowcs(0,shortbuf,0);
    if (mode[0]=='B') return wctomb(shortbuf,8364);
    if (mode[0]=='O') return mbstowcs(one,"A",2);
    if (mode[0]=='I') return mbstowcs(0,uninit,0);
    if (mode[0]=='N') return mbstowcs(0,0,0);
    if (mode[0]=='D') {
        p=malloc(2);
        if (!p) return 6;
        p[0]=0;
        free(p);
        return mbstowcs(0,p,0);
    }
    errno=EDOM;
    if (wctomb(0,-1)!=0 || errno!=EDOM) return 7;
    if (mbstowcs(one,uninit,0)!=0) return 8;
    if (mbstowcs(one,shortbuf,1)!=1 || one[0]!=65) return 9;
    if (mbstowcs(0,"A\xc2\xa2\xe2\x82\xac\xf0\x9f\x98\x80",0)!=4) return 10;
    wide[3]=75;
    if (mbstowcs(wide,"\xc2\xa2\xf0\x9f\x98\x80",4)!=2) return 11;
    if (wide[0]!=162 || wide[1]!=128512 || wide[2]!=0 || wide[3]!=75) return 12;
    if (mbstowcs(one,"Z\xff",1)!=1 || one[0]!=90 || errno!=EDOM) return 13;
    if (mbstowcs(0,"\xe2\x82",0)!=(size_t)-1 || errno!=EILSEQ) return 14;
    wide[1]=77;
    if (mbstowcs(wide,"A\xed\xa0\x80",3)!=(size_t)-1 || wide[0]!=65 || wide[1]!=77) return 15;
    bytes[4]=77;
    if (wctomb(bytes,128512)!=4 || bytes[0]!=240 || bytes[1]!=159 ||
        bytes[2]!=152 || bytes[3]!=128 || bytes[4]!=77) return 16;
    if (wctomb(bytes,55296)!=-1 || bytes[0]!=240 || errno!=EILSEQ) return 17;
    if (wctomb(bytes,0)!=1 || bytes[0]!=0 || bytes[1]!=159) return 18;
    if (mbrtowc(&value,"\xc2",1,0)!=(size_t)-2) return 19;
    if (mbstowcs(0,"ABC",1)!=3) return 20;
    if (mbrtowc(&value,"\xa2",1,0)!=1 || value!=162) return 21;
    return 42;
}
