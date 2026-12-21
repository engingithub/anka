#include <stdarg.h>
typedef int (*Callback)(int);
int twice(int n);
Callback callbacks[2]={twice,twice};
int nine(int a,int b,int c,int d,int e,int f,int g,int h,int i){return a+b+c+d+e+f+g+h+i;}
int invoke(Callback callback,int value){return callback(value);}
int read_next(va_list cursor){return va_arg(cursor,int);}
int typed(int count,...){
    va_list cursor;va_list copy;
    va_start(cursor,count);va_copy(copy,cursor);
    int first=read_next(cursor);int again=va_arg(copy,int);
    int *pointer=va_arg(cursor,int*);
    Callback callback=va_arg(cursor,Callback);
    va_end(copy);va_end(cursor);
    if(first!=again)return 1;
    return callback(first)+*pointer;
}
int main(){
    if(nine(1,2,3,4,5,6,7,8,6)!=42)return 1;
    if(invoke(callbacks[1],21)!=42)return 2;
    int (*indirect)(int,...)=typed;
    int n=2;
    if(indirect(3,20,&n,twice)!=42)return 3;
    return 42;
}
