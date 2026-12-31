/* TC201. Anka int and long are signed 64-bit. All cursors retain their
 * input object. Only a typed pointer store publishes the stopping point. */
#include <stdlib.h>
#include <limits.h>
#include <errno.h>

static int number_digit(int ch){
    if(ch>='0' && ch<='9')return ch-'0';
    if(ch>='A' && ch<='Z')return ch-'A'+10;
    if(ch>='a' && ch<='z')return ch-'a'+10;
    return 36;
}

long strtol(const char *text, char **endptr, int base){
    const char *p=text;
    const char *stop=text;
    unsigned long limit=LONG_MAX;
    unsigned long value=0;
    unsigned long cutoff;
    unsigned long last;
    int negative=0;
    int overflow=0;
    int prefix=0;
    int digit;

    if(base!=0 && (base<2 || base>36)){
        if(endptr!=0)*endptr=(char *)text;
        errno=EINVAL;
        return 0;
    }
    while(*p==' ' || (*p>=9 && *p<=13))p++;
    if(*p=='+' || *p=='-'){
        negative=(*p=='-');
        p++;
    }
    if(*p=='0'){
        if((base==0 || base==16) && (p[1]=='x' || p[1]=='X'))prefix=16;
        if((base==0 || base==2) && (p[1]=='b' || p[1]=='B'))prefix=2;
        /* Without a following digit the initial zero is still a digit. */
        if(prefix!=0 && number_digit(p[2])<prefix){
            base=prefix;
            p=p+2;
        }
        if(base==0)base=8;
    }
    if(base==0)base=10;
    if(negative)limit=limit+1;
    cutoff=limit/(unsigned long)base;
    last=limit%(unsigned long)base;
    digit=number_digit(*p);
    while(digit<base){
        if(value>cutoff || (value==cutoff && (unsigned long)digit>last))
            overflow=1;
        if(!overflow)value=value*(unsigned long)base+(unsigned long)digit;
        p++;
        stop=p;
        digit=number_digit(*p);
    }
    if(endptr!=0)*endptr=(char *)stop;
    if(overflow){
        errno=ERANGE;
        if(negative)return LONG_MIN;
        return LONG_MAX;
    }
    if(!negative)return (long)value;
    if(value==limit)return LONG_MIN;
    return -(long)value;
}

int atoi(const char *text){
    return (int)strtol(text,0,10);
}
