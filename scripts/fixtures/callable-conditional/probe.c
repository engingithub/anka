#include <stddef.h>
typedef void (*functionptrtype)(void);
struct key { functionptrtype func; };
static int calls;
static int tests;
static void hit(void){calls++;}
static functionptrtype lookup(const struct key *sc){
    return (sc) ? sc->func : NULL;
}
static int choose(int x){tests++;return x;}
static functionptrtype checked(void){calls++;return hit;}
typedef struct stream FILE;
int fclose(FILE *s){return 22;}
int fflush(FILE *s){return 20;}
static int finish(int close_out){
    int (*conclude)(FILE *) = (close_out) ? fclose : fflush;
    return conclude(0);
}
int main(void){
    struct key k;
    const struct key *shortcut=&k;
    functionptrtype function;
    k.func=hit;
    function = (shortcut ? shortcut->func : NULL);
    if(!function || function!=hit)return 1;
    function();
    shortcut=0;
    function = (shortcut ? shortcut->func : NULL);
    if(function || lookup(0))return 2;
    function=lookup(&k);
    function();
    function=choose(0)?NULL:hit;
    function();
    function=choose(1)?NULL:checked();
    if(function || tests!=2 || calls!=3)return 3;
    function=choose(1)?(choose(0)?NULL:checked()):NULL;
    if(!function || calls!=4 || tests!=4)return 4;
    function();
    if(calls!=5)return 5;
    return finish(0)+finish(1);
}
