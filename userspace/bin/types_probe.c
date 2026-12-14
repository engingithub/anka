typedef unsigned long size_t;
typedef struct Item { short count; unsigned char flag; const char *name; } Item;
typedef enum Mode { NEGATIVE=-2, READY=NEGATIVE+44, NEXT } Mode;
short narrow(short n);
_Bool truth(_Bool n);
int total(int values[2+1]);
int main(void) {
    size_t bytes=sizeof(Item), word=sizeof(long long);
    short s=65535;
    unsigned short us=65537;
    signed char sc=255;
    unsigned char uc=511;
    _Bool b=256;
    volatile int observed=41;
    const int stable=42;
    Item item={READY,255,"nano"};
    Mode mode=READY;
    int values[2+1];
    int outer=1;
    { typedef long Local; Local outer=42; observed=outer; }
    values[0]=20;values[1]=20;values[2]=2;
    if((bytes!=32)|(word!=8)|(sizeof(short)!=2)|(sizeof(_Bool)!=1)){return 1;}
    if((s!=-1)|(us!=1)|(sc!=-1)|(uc!=255)|(b!=1)){return 2;}
    if((0644!=420)|(0xFF!=255)|(0b101010!=42)|(1'024!=1024)){return 3;}
    if((18446744073709551615U+1U)!=0){return 4;}
    if((18446744073709551615U/2U)!=9223372036854775807){return 5;}
    if((18446744073709551615U%10U)!=5){return 6;}
    if(((unsigned long)-1<1)|(1U>18446744073709551615U)){return 7;}
    if((-8>>2)!=-2){return 8;}
    if((narrow(65535)!=-1)|(truth(256)!=1)|(total(values)!=42)){return 9;}
    if((observed!=42)|(stable!=42)|(outer!=1)|(item.count!=42)|(mode!=42)){return 10;}
    if((0&&(1/0))|(!(1||(1/0)))|(sizeof(1/0)!=8)){return 11;}
    return 42;
}
short narrow(short n){return n;}
_Bool truth(_Bool n){return n;}
int total(int values[3]){return values[0]+values[1]+values[2];}
