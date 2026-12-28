/* TC164. Protected target application. Success is exit 42. */
#include <uchar.h>
#include <locale.h>
#include <errno.h>
#include <uchar.h>

typedef wint_t (*case_fn)(wint_t);
int evaluations;
wint_t once(void){
    evaluations=evaluations+1;
    return 97;
}

int basic_cases(case_fn upper,case_fn lower){
    int c=0;
    int up=0;
    int down=0;
    while(c<128){
        up=c;
        down=c;
        if((97<=c)&&(c<=122)){up=c-32;}
        if((65<=c)&&(c<=90)){down=c+32;}
        if(upper(c)!=up||lower(c)!=down){return 0;}
        c=c+1;
    }
    if(upper(WEOF)!=WEOF||lower(WEOF)!=WEOF){return 0;}
    if(upper(-2)!=-2||lower(-2)!=-2){return 0;}
    if(upper(55296)!=55296||lower(57343)!=57343){return 0;}
    if(upper(56448)!=56448||lower(56575)!=56575){return 0;}
    if(upper(1114112)!=1114112||lower(1114112)!=1114112){return 0;}
    if(upper(4294967393)!=4294967393||lower(-4294967297)!=-4294967297){return 0;}
    return 1;
}

int unicode_cases(case_fn upper,case_fn lower){
    if(upper(233)!=201||lower(201)!=233){return 0;}
    if(upper(223)!=223||lower(304)!=105){return 0;}
    if(upper(305)!=73||lower(7838)!=223){return 0;}
    if(upper(962)!=931||upper(963)!=931||lower(931)!=963){return 0;}
    if(upper(1072)!=1040||lower(1040)!=1072){return 0;}
    if(upper(64259)!=64259){return 0;}
    if(upper(66600)!=66560||lower(66560)!=66600){return 0;}
    if(upper(128512)!=128512||lower(1114111)!=1114111){return 0;}
    if(upper(55295)!=55295||lower(57344)!=57344){return 0;}
    return 1;
}

int main(void){
    case_fn upper=c32toupper;
    case_fn lower=c32tolower;
    locale_t local=0;
    if(upper==0||lower==0||upper==lower){return 1;}
    if(setlocale(LC_ALL,"C")==0){return 17;}
    errno=ENOMEM;
    if(c32toupper(once())!=65||evaluations!=1){return 2;}
    if(c32tolower(90)!=122||!basic_cases(upper,lower)){return 3;}
    if(upper(233)!=233||lower(304)!=304||errno!=ENOMEM){return 4;}
    if(setlocale(LC_NUMERIC,"C.UTF-8")==0){return 5;}
    if(upper(233)!=233||lower(304)!=304){return 6;}
    if(setlocale(LC_CTYPE,"C.UTF-8")==0){return 7;}
    errno=ENOMEM;
    if(c32toupper(233)!=201||c32tolower(304)!=105){return 8;}
    if(!basic_cases(upper,lower)){return 9;}
    if(!unicode_cases(upper,lower)){return 10;}
    if(errno!=ENOMEM){return 11;}
    local=newlocale(LC_ALL_MASK,"C",0);
    if(local==0){return 12;}
    uselocale(local);
    if(upper(233)!=233||lower(304)!=304){return 13;}
    uselocale(LC_GLOBAL_LOCALE);
    freelocale(local);
    if(upper(233)!=201||lower(304)!=105){return 14;}
    if(setlocale(LC_ALL,"C")==0){return 15;}
    if(upper(233)!=233||lower(304)!=304){return 16;}
    return 42;
}
