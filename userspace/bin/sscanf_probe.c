#include <stdio.h>
#include <errno.h>
#include <limits.h>

static int colors(void){
    unsigned short r=101;
    unsigned short g=102;
    unsigned short b=103;
    const char *fmt="#%1hX%1hX%1hX";
    errno=EDOM;
    if(sscanf("#0aF",fmt,&r,&g,&b)!=3)return 1;
    if(r!=0 || g!=10 || b!=15 || errno!=EDOM)return 2;
    if(sscanf("#BcZ",fmt,&r,&g,&b)!=2)return 3;
    if(r!=11 || g!=12 || b!=15)return 4;
    if(sscanf("#1",fmt,&r,&g,&b)!=1 || r!=1 || g!=12)return 5;
    if(sscanf("bad",fmt,&r,&g,&b)!=0 || r!=1)return 6;
    if(sscanf("",fmt,&r,&g,&b)!=EOF)return 7;
    if(sscanf("#",fmt,&r,&g,&b)!=EOF)return 8;
    if(sscanf("#fff0",fmt,&r,&g,&b)!=3 || r!=15 || g!=15 || b!=15)return 9;
    return 0;
}

static int numbers(void){
    int n=0;
    long big=0;
    unsigned long u=0;
    unsigned short h=123;
    signed char small=0;
    if(sscanf("  -42 0x2a 077","%d %li %lo",&n,&big,&u)!=3)return 10;
    if(n!=-42 || big!=42 || u!=63)return 11;
    if(sscanf("10000","%hx",&h)!=EOF || errno!=ERANGE || h!=123)return 12;
    if(sscanf("FFFF","%hX",&h)!=1 || h!=65535)return 13;
    if(sscanf("-128","%hhd",&small)!=1 || small!=-128)return 14;
    if(sscanf("-9223372036854775808","%ld",&big)!=1 || big!=LONG_MIN)return 15;
    if(sscanf("18446744073709551615","%lu",&u)!=1 || u!=ULONG_MAX)return 16;
    if(sscanf("9 10000","%d%hx",&n,&h)!=1 || n!=9 || h!=65535 || errno!=ERANGE)return 17;
    if(sscanf("0xa","%1x%*c%hx",&n,&h)!=EOF || errno!=EINVAL || n!=9)return 18;
    return 0;
}

static int bounds(void){
    int n=71;
    char buf[4]="xyz";
    const unsigned short locked=11;
    unsigned short *nil=0;
    if(sscanf("A","%hX",&locked)!=EOF || errno!=EINVAL || locked!=11)return 19;
    if(sscanf("A","%hX",nil)!=EOF || errno!=EINVAL)return 20;
    if(sscanf("A","%hX")!=EOF || errno!=EINVAL)return 21;
    if(sscanf("99","%n",&n)!=EOF || errno!=EINVAL || n!=71)return 22;
    if(sscanf("abcd","%s",buf)!=EOF || errno!=EINVAL || buf[0]!='x')return 23;
    if(sscanf("abc 9%","%3s %d%%",buf,&n)!=2 || n!=9 || buf[2]!='c' || buf[3])return 24;
    if(sscanf("8!XY","%*d!%2c",buf)!=1 || buf[0]!='X' || buf[1]!='Y' || buf[2]!='c')return 25;
    if(sscanf("  ","%d",&n)!=EOF || n!=9)return 26;
    if(sscanf("123","%9223372036854775808d",&n)!=EOF || errno!=E2BIG || n!=9)return 27;
    return 0;
}

int main(void){
    int rc=colors();
    if(rc)return rc;
    rc=numbers();
    if(rc)return rc;
    rc=bounds();
    if(rc)return rc;
    return 42;
}
