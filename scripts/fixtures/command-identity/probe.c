#include <stddef.h>
typedef void (*functionptrtype)(void);
void anka_nano_implant_command(void);
struct key { functionptrtype func; const char *expansion; };
void bind_string(struct key *newsc,const char *text);
int is_string(const struct key *newsc);
static int score;
static void ordinary(void){score++;}
static void implant(const char *string){score=score+string[0]-'0';}
static const struct key *first_sc_for(const struct key *list,functionptrtype function){
    if(list->func==function)return list;
    return NULL;
}
static int dispatch(const struct key *shortcut,int lookup){
    functionptrtype function=(shortcut ? shortcut->func : NULL);
    if(!function)return 0;
    if(function==anka_nano_implant_command){
        if(lookup)implant(first_sc_for(shortcut,function)->expansion);
        else implant(shortcut->expansion);
        return 1;
    }
    function();
    return 2;
}
int main(void){
    struct key first;
    struct key second;
    struct key normal;
    bind_string(&first,"1");
    bind_string(&second,"3");
    normal.func=ordinary;
    normal.expansion=NULL;
    if(first.func!=second.func || first.func!=anka_nano_implant_command)return 1;
    if(!is_string(&first) || is_string(&normal) || first.func==ordinary)return 2;
    if(dispatch(NULL,0)!=0 || score!=0)return 3;
    if(dispatch(&first,0)!=1 || score!=1)return 4;
    if(dispatch(&second,1)!=1 || score!=4)return 5;
    if(dispatch(&normal,0)!=2 || score!=5)return 6;
    normal.func=(functionptrtype)0;
    if(dispatch(&normal,1)!=0 || score!=5)return 7;
    return 42;
}
