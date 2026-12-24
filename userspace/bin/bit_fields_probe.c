struct Flags {
    unsigned a : 3;
    signed int b : 4;
    unsigned : 2;
    unsigned c : 4;
    unsigned : 0;
    _Bool flag : 1;
    signed char tiny : 3;
    int *p;
};
struct GlobalFlags { unsigned a : 3; int b : 4; unsigned : 0; unsigned c : 4; };
struct AltA { unsigned a:3; unsigned b:4; int tail; };
struct AltB { unsigned a:3; unsigned b:4; int other; };
union Alternatives { struct AltA a; struct AltB b; };
struct GlobalFlags global_flags = { .a=3, .b=-2, .c=9 };
struct Flags *pick(struct Flags *p, int *n) { *n=*n+1; return p; }
int operand(int *n) { *n=*n+1; return 5; }
int main() {
    int x=42;
    int bases=0;
    int operands=0;
    struct Flags a={.a=7,.b=-3,.c=15,.flag=1,.tiny=-2,.p=&x};
    struct Flags b=a;
    if (b.a!=7 || b.b!=-3 || b.c!=15 || b.flag!=1 || b.tiny!=-2 || *b.p!=42) {return 1;}
    if (pick(&b,&bases)->a++!=7 || b.a!=0 || bases!=1) {return 2;}
    if ((pick(&b,&bases)->b+=operand(&operands))!=2 || bases!=2 || operands!=1 || b.b!=2) {return 3;}
    if ((b.c=31)!=15 || (b.flag=256)!=1 || (b.tiny=-5)!=3) {return 4;}
    if (b.a-1!=-1 || a.a!=7 || a.b!=-3 || *b.p!=42) {return 5;}
    if (global_flags.a!=3 || global_flags.b!=-2 || global_flags.c!=9) {return 6;}
    struct GlobalFlags c={1,2,3};
    if (sizeof(c)!=16 || c.a!=1 || c.b!=2 || c.c!=3) {return 7;}
    union Alternatives u={.a={.a=3,.b=6,.tail=42}};
    if (u.a.b!=6 || u.b.a!=3) {return 8;}
    u.a.a+=2;
    union Alternatives v=u;
    if (v.a.a!=5 || v.b.b!=6 || v.a.tail!=42) {return 9;}
    return *b.p;
}
