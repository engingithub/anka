#include <config.h>
#include <regex.h>
int main(void){
    regex_t re;
    regmatch_t m[1];
    if(regcomp(&re,"a",REG_EXTENDED)!=0)return 1;
    int result=regexec(&re,"ba",1,m,0);
    regfree(&re);
    if(result!=0)return 2;
    if(m[0].rm_so!=1||m[0].rm_eo!=2)return 3;
    return 42;
}
