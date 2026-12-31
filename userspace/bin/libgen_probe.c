#include <libgen.h>
#include <stdlib.h>

static int same(char *a,char *b){
    int i=0;
    while(a[i] && a[i]==b[i])i++;
    return a[i]==b[i];
}
static int pair(char *parent,char *leaf){
    return same(parent,"/home/me") && same(leaf,"note");
}
static char *copy_path(char *path){
    int i=0;
    char *p;
    while(path[i])i++;
    p=malloc(i+1);
    if(!p)return 0;
    while(i>=0){p[i]=path[i];i--;}
    return p;
}
int main(void){
    char mode[1];
    char short_input[1];
    char a[]="prefix/a///b//";
    char b[]="a///b//";
    char c[]="////";
    char d[]="//x";
    char e[]="x";
    char f[]="";
    char *one;
    char *two;
    char *part;
    if(read_bytes(mode,1)!=1)return 1;
    if(!same(basename(0),".") || !same(dirname(0),"."))return 2;
    if(!same(basename(f),".") || !same(dirname(e),"."))return 3;
    if(!same(basename(c),"/") || !same(dirname(d),"/"))return 4;
    if(!same(dirname(b),"a"))return 5;
    part=basename(a+7);
    if(part!=a+11 || !same(part,"b"))return 6;
    part[0]='x';
    if(a[11]!='x' || a[6]!='/')return 7;
    one=copy_path("/home/me/note");
    two=copy_path("/home/me/note");
    if(!one || !two)return 8;
    if(!pair(dirname(one),basename(two)))return 9;
    part=basename(two);
    if(part!=two+9 || !same(part,"note"))return 10;
    free(two);
    free(one);
    if(mode[0]=='D')return part[0];
    if(mode[0]=='W')return dirname("a/b")[0];
    if(mode[0]=='U'){
        short_input[0]='z';
        return basename(short_input)[0];
    }
    return 42;
}
