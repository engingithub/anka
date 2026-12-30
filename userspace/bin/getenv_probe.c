#include <stdlib.h>
#include <errno.h>

static int same(const char *a,const char *b){
    int i=0;
    if(!a || !b)return 0;
    while(a[i] && a[i]==b[i])i++;
    return a[i]==b[i];
}

int main(void){
    char *mode=getenv("MODE");
    char input[1];
    char *home;
    char *term;
    char mutable[]="TERM=bad";
    errno=EIO;
    if(getenv("PATH") || getenv("") || getenv("HOME=") || getenv("home") ||
       getenv("HOM") || getenv("HOME2") || errno!=EIO)return 1;
    if(mode==0){
        if(getenv("HOME") || getenv("TERM") || getenv("NO_COLOR"))return 2;
        if(putenv("TERM=vt220") || !same(getenv("TERM"),"vt220"))return 3;
        return 42;
    }
    if(read_bytes(input,1)!=1 || input[0]!='!')return 14;
    home=getenv("HOME");
    if(!same(home,"/guest") || !same(getenv("TERM"),"ansi"))return 4;
    if(!same(getenv("NO_COLOR"),"") || !same(getenv("NANO_NOCATCH"),"1"))return 5;
    if(!same(getenv("SPELL"),"a=b") || !same(getenv("TMPDIR"),"/tmp"))return 6;
    if(!same(getenv("XDG_CONFIG_HOME"),"/cfg") || !same(getenv("XDG_DATA_HOME"),"/data"))return 7;
    if(putenv(mutable)!=-1 || errno!=EINVAL || !same(getenv("TERM"),"ansi"))return 8;
    if(putenv("=bad")!=-1 || putenv("TERM")!=-1)return 9;
    if(putenv("TERM=vt220"))return 10;
    term=getenv("TERM");
    if(!same(term,"vt220") || putenv("TERM=xterm"))return 11;
    if(!same(getenv("TERM"),"xterm") || !same(term,"vt220") || !same(home,"/guest"))return 12;
    if(mode[0]=='W')home[0]='X';
    if(mode[0]=='L')term[0]='X';
    if(mode[0]=='F')free(anka_string_state(0,2));
    if(mode[0]!='R')return 13;
    return 42;
}
