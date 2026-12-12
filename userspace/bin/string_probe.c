/* TC134 acceptance program, compiled and executed by both protected producers. */
#include "string.h"
#include "strings.h"
int unevaluated_external();
char *literal_after_return(){return "persistent";}
int four_views(char *a,char *b,char *c,char *d){return a[0]+b[0]+c[0]+d[0];}
int main(){
    char exact[3]="abc";char padded[8]="a";char embedded[]="a\0b";
    char buf[32]="abc";char tokens[]="a,b;c";char other[]="x,y";
    char *p=0;char *q=0;char *state=0;char *second=0;
    char *u="\u0130" "zmir";
    if((sizeof(embedded)!=4)||(sizeof(exact)!=3)||(exact[2]!=99)||(padded[7]!=0)){return 1;}
    if((sizeof("a\0b")!=4)||(sizeof *(&"abc"+1)!=4)||((*(&"abc"+0))[2]!=99)){return 2;}
    if((embedded[2]!=98)||(embedded[3]!=0)||('\377'!=255)||('\n'!=10)){return 3;}
    if((strlen(u)!=6)||(u[0]!=196)||(u[1]!=176)||(strlen("\U0001F600")!=4)){return 4;}
    if((strlen(literal_after_return())!=10)||(four_views("a","b","c","d")!=394)){return 5;}
    if((strnlen(exact,3)!=3)||(strnlen(buf,2)!=2)||(strcmp("a","b")>=0)){return 6;}
    if((strncmp("abc","abd",2)!=0)||(strcmp("\377","\376")<=0)){return 7;}
    if((strcasecmp("AbC","aBc")!=0)||(strncasecmp("ABx","abY",2)!=0)){return 8;}
    if(memcpy(buf,"abc",4)!=buf){return 9;}
    if(memmove(buf+1,buf,4)!=buf+1){return 10;}
    if(strcmp(buf,"aabc")!=0){return 11;}
    memmove(buf,buf+1,4);if(strcmp(buf,"abc")!=0){return 12;}
    memset(buf,511,6);if((buf[5]!=255)||(memcmp(buf,"\377",1)!=0)){return 13;}
    memset_explicit(buf,0,32);if(buf[31]!=0){return 14;}
    if((memchr("abc",98,3)==0)||(memchr("abc",120,3)!=0)){return 15;}
    if(memccpy(buf,"abc",98,8)!=buf+2){return 16;}
    if((buf[0]!=97)||(buf[1]!=98)||(buf[2]!=0)){return 17;}
    if(strcpy(buf,"ab")!=buf){return 18;}
    if(strcat(buf,"cd")!=buf){return 19;}
    if(strncat(buf,"efg",2)!=buf){return 20;}
    if(strcmp(buf,"abcdef")!=0){return 21;}
    strncpy(buf,"x",6);if((buf[0]!=120)||(buf[5]!=0)){return 22;}
    strncpy(buf,"ab",1);if((buf[0]!=97)||(buf[1]!=0)){return 23;}
    p="ababa";
    if((strchr(p,98)!=p+1)||(strrchr(p,98)!=p+3)||(strchr(p,0)!=p+5)){return 24;}
    if((strstr(p,"ba")!=p+1)||(strcasestr(p,"BA")!=p+1)){return 25;}
    if((strspn(p,"ab")!=5)||(strcspn(p,"b")!=1)||(strpbrk(p,"b")!=p+1)){return 26;}
    if((strstr(p+6,"")!=p+6)||(strnlen(p+6,0)!=0)||(memmove(p+6,p+6,0)!=p+6)){return 27;}
    if(strtok_r(tokens,",;",&state)!=tokens){return 28;}
    if(strtok_r(other,",",&second)!=other){return 29;}
    if(strtok_r(0,";",&state)!=tokens+2){return 30;}
    if(strtok_r(0,",",&second)!=other+2){return 31;}
    if(strtok_r(0,",",&state)!=tokens+4){return 32;}
    if((strtok_r(0,0,&state)!=0)||(strtok_r(0,0,&second)!=0)){return 33;}
    strcpy(tokens,"a,b;c");if(strtok(tokens,",")!=tokens){return 34;}
    if(strtok(0,";")!=tokens+2){return 35;}
    if((strtok(0,",")!=tokens+4)||(strtok(0,0)!=0)){return 36;}
    p=strdup("owned");if((p==0)||(strcmp(p,"owned")!=0)){return 37;}
    p[0]=79;q=strndup(p,2);if((q==0)||(strcmp(q,"Ow")!=0)){return 38;}
    free(p);if(strcmp(q,"Ow")!=0){return 39;}free(q);
    p=malloc(5000);if(p==0){return 40;}
    memset(p,65,5000);memmove(p+1,p,4999);
    if((p[0]!=65)||(p[4999]!=65)){return 41;}
    free(p);if(sizeof(unevaluated_external())!=8){return 42;}return 0;
}
