#include <stdckdint.h>
#include <limits.h>

/* Guest acceptance: actual arithmetic, writeback and observable effects.
 * No host compiler, runtime helper or raw pointer casts. */
int *result_once(int *p,int *count){*count=*count+1;return p;}
int signed_once(int value,int *count){*count=*count+1;return value;}
unsigned long unsigned_once(unsigned long value,int *count){*count=*count+1;return value;}

int main(){
    int s; unsigned long u; signed char c; unsigned char uc;
    short h; unsigned short uh; long l; long long ll;
    unsigned int ui; unsigned long long ull;
    _Bool overflow;
    if(ckd_add(&s,ULONG_MAX,INT_MIN)||s!=INT_MAX)return 1;
    if(ckd_add(&u,-1,1U)||u!=0U)return 2;
    if(!ckd_add(&s,INT_MAX,1)||s!=INT_MIN)return 3;
    if(!ckd_add(&u,ULONG_MAX,1U)||u!=0U)return 4;
    if(!ckd_add(&c,SCHAR_MAX,1)||c!=SCHAR_MIN)return 5;
    if(!ckd_add(&uc,UCHAR_MAX,1)||uc!=0)return 6;
    if(!ckd_add(&h,SHRT_MIN,-1)||h!=SHRT_MAX)return 7;
    if(!ckd_add(&uh,USHRT_MAX,1)||uh!=0)return 8;
    if(ckd_sub(&s,ULONG_MAX,ULONG_MAX)||s!=0)return 9;
    if(ckd_sub(&s,-1,INT_MIN)||s!=INT_MAX)return 10;
    if(!ckd_sub(&u,0,1U)||u!=ULONG_MAX)return 11;
    if(!ckd_sub(&s,INT_MIN,1)||s!=INT_MAX)return 12;
    if(!ckd_sub(&u,ULONG_MAX,-1)||u!=0U)return 13;
    if(ckd_sub(&ll,LLONG_MIN,LLONG_MIN)||ll!=0)return 14;
    if(!ckd_sub(&c,128,0)||c!=SCHAR_MIN)return 15;
    if(ckd_sub(&h,0,32768U)||h!=SHRT_MIN)return 16;
    if(!ckd_mul(&s,INT_MIN,-1)||s!=INT_MIN)return 17;
    if(ckd_mul(&s,INT_MIN,1U)||s!=INT_MIN)return 18;
    if(!ckd_mul(&u,4294967296UL,4294967296UL)||u!=0U)return 19;
    if(ckd_mul(&u,ULONG_MAX,0)||u!=0U)return 20;
    if(ckd_mul(&s,0U,INT_MIN)||s!=0)return 21;
    if(!ckd_mul(&uc,-1,1U)||uc!=255)return 22;
    if(!ckd_mul(&h,256,128)||h!=SHRT_MIN)return 23;
    if(ckd_mul(&uh,255U,257U)||uh!=USHRT_MAX)return 24;
    if(ckd_mul(&l,LONG_MAX,1)||l!=LONG_MAX)return 25;
    if(ckd_add(&ui,UINT_MAX,0)||ui!=UINT_MAX)return 26;
    if(ckd_mul(&ull,ULLONG_MAX,1)||ull!=ULLONG_MAX)return 27;
    int rc=0;int ac=0;int bc=0;
    overflow=ckd_add(result_once(&s,&rc),signed_once(INT_MAX,&ac),unsigned_once(1U,&bc));
    if(!overflow||s!=INT_MIN||rc!=1||ac!=1||bc!=1)return 29;
    overflow=ckd_sub(result_once(&s,&rc),signed_once(INT_MIN,&ac),unsigned_once(1U,&bc));
    if(!overflow||s!=INT_MAX||rc!=2||ac!=2||bc!=2)return 30;
    overflow=ckd_mul(result_once(&s,&rc),signed_once(INT_MIN,&ac),unsigned_once(2U,&bc));
    if(!overflow||s!=0||rc!=3||ac!=3||bc!=3)return 31;
    int v[2];v[0]=11;v[1]=22;int i=0;int a=5;int b=7;
    if(ckd_add(&v[i++],a++,b++)||v[0]!=12||v[1]!=22||i!=1||a!=6||b!=8)return 32;
    if(ckd_add(&v[0],v[0],1)||v[0]!=13)return 33;
    if(sizeof(ckd_mul(&v[i++],a++,b++))!=sizeof(_Bool)||i!=1||a!=6||b!=8)return 34;
    if(0&&ckd_sub(&v[i++],a++,b++))return 35;
    if(i!=1||a!=6||b!=8)return 36;
    volatile short vs=1;short * const hp=&h;
    if(ckd_add(&vs,20,22)||vs!=42)return 37;
    if(ckd_mul(hp,6,7)||h!=42)return 38;
    typedef unsigned long count_t;count_t count;
    if(ckd_add(&count,40,2U)||count!=42U)return 39;
    enum E{EONE=1};enum E e=EONE;
    if(ckd_add(&s,+e,41)||s!=42)return 40;
    if(ckd_add(&s,(int)ckd_mul(&u,2U,3U),42)||s!=42||u!=6U)return 41;
    signed char sb=-128;unsigned char ub=255;
    if(ckd_add(&s,sb,ub)||s!=127)return 43;
    if(ckd_mul(&s,sb,ub)||s!=-32640)return 44;
    short sh=-32768;unsigned short us=65535;
    if(ckd_sub(&s,us,sh)||s!=98303)return 45;
    unsigned char bytes[3];bytes[0]=17;bytes[2]=19;
    if(!ckd_add(&bytes[1],255,1)||bytes[1]!=0||bytes[0]!=17||bytes[2]!=19)return 46;
    short halves[3];halves[0]=71;halves[2]=73;
    if(!ckd_mul(&halves[1],256,128)||halves[1]!=SHRT_MIN||halves[0]!=71||halves[2]!=73)return 47;
    int *heap=malloc(8);
    if(heap==0)return 48;
    if(ckd_mul(heap,6,7)||*heap!=42)return 49;
    free(heap);
    return 42;
}
