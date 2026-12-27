/* TC163 standalone provider. Omit this module when linking gnulib's own
 * get/apply pair. The packed prefix identifies spelling, never authority. */
#include <uchar.h>
int __anka_c32_name(const char *name);

c32_type_test_t c32_get_type_test(const char *name){
    int key=__anka_c32_name(name);
    int n=key>>48;
    int word=key&281474976710655;
    if((n==5)&&(word==470121606241)){return c32isalnum;}
    if((n==5)&&(word==418364025953)){return c32isalpha;}
    if((n==5)&&(word==461413379170)){return c32isblank;}
    if((n==5)&&(word==465776701027)){return c32iscntrl;}
    if((n==5)&&(word==499984591204)){return c32isdigit;}
    if((n==5)&&(word==448562033255)){return c32isgraph;}
    if((n==5)&&(word==491328597868)){return c32islower;}
    if((n==5)&&(word==500068610672)){return c32isprint;}
    if((n==5)&&(word==499884389744)){return c32ispunct;}
    if((n==5)&&(word==435459027059)){return c32isspace;}
    if((n==5)&&(word==491328139381)){return c32isupper;}
    if((n==6)&&(word==127996055348344)){return c32isxdigit;}
    return (c32_type_test_t)0;
}
