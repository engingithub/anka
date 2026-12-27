/* TC163. Run as an ordinary protected application with the real TC142 tables. */
#include <uchar.h>
#include <locale.h>
#include <errno.h>
#include <wchar.h>
#include <uchar.h>

int custom(wint_t wc){return wc+1;}
int test_class(const char *key,c32_type_test_t predicate,wint_t yes,wint_t no){
    c32_type_test_t prop=c32_get_type_test(key);
    if(prop==0){return 0;}
    if(prop!=predicate){return 0;}
    if(c32_apply_type_test(yes,prop)==0){return 0;}
    if(c32_apply_type_test(no,prop)!=0){return 0;}
    return 1;
}
int main(void){
    c32_type_test_t saved=c32_get_type_test("alpha");
    mbstate_t state={0};
    wchar_t wc=0;
    if(saved==0){return 1;}
    if(c32_apply_type_test(304,saved)!=0){return 2;}
    if(c32_apply_type_test(41,custom)!=42){return 3;}
    if(c32_get_type_test("")!=0||c32_get_type_test("Alpha")!=0){return 4;}
    if(c32_get_type_test("alph")!=0||c32_get_type_test("alphax")!=0){return 5;}
    if(c32_get_type_test("xdigitlong")!=0){return 6;}
    errno=ENOMEM;
    if(!test_class("alnum",c32isalnum,57,33)){return 10;}
    if(!test_class("alpha",c32isalpha,65,57)){return 11;}
    if(!test_class("blank",c32isblank,9,10)){return 12;}
    if(!test_class("cntrl",c32iscntrl,127,32)){return 13;}
    if(!test_class("digit",c32isdigit,48,65)){return 14;}
    if(!test_class("graph",c32isgraph,33,32)){return 15;}
    if(!test_class("lower",c32islower,97,65)){return 16;}
    if(!test_class("print",c32isprint,32,127)){return 17;}
    if(!test_class("punct",c32ispunct,33,65)){return 18;}
    if(!test_class("space",c32isspace,10,65)){return 19;}
    if(!test_class("upper",c32isupper,90,97)){return 20;}
    if(!test_class("xdigit",c32isxdigit,102,103)){return 21;}
    if(errno!=ENOMEM){return 22;}
    if(setlocale(LC_ALL,"C.UTF-8")==0){return 23;}
    if(!c32_apply_type_test(304,saved)){return 24;}
    if(c32isdigit(1633)||c32isxdigit(65313)){return 25;}
    if(c32isalpha(WEOF)||c32isalpha(55296)||c32isprint(57343)||c32isalpha(1114112)){return 26;}
    if(!mbsinit(0)||!mbsinit(&state)){return 27;}
    if(mbrtowc(&wc,"\xc4",1,&state)!=-2||mbsinit(&state)){return 28;}
    if(mbrtowc(&wc,"\xb0",1,&state)!=1||!mbsinit(&state)||wc!=304){return 29;}
    return 42;
}
