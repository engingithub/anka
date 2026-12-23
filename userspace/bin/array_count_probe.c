#include <stdcountof.h>

typedef int Row[4];
struct Box { Row rows[3]; int one[1]; };
static int global[3][4];
static int calls;
static Row *lookup(void) {
    calls++;
    return global;
}
/* These declarations need the compiler's integer-constant-expression path. */
enum Counts { WIDTH=countof(Row), HEIGHT=countof(global) };
static int inferred[]={2,4,6};
static unsigned long saved=countof(inferred);
static int by_type[countof(int[5])];

int main(void) {
    struct Box box;
    Row *nullrow=0;
    Row *p=global;
    int i=0;
    int local[countof(Row)];
    if (WIDTH!=4 || HEIGHT!=3 || saved!=3 || countof(by_type)!=5) return 1;
    if (countof(box.rows)!=3 || countof(box.rows[0])!=4 || countof(box.one)!=1) return 2;
    if (countof(global[i++])!=4 || i!=0) return 3;
    if (countof(*p++)!=4 || p!=global) return 4;
    if (countof(*nullrow)!=4 || countof(*lookup())!=4 || calls!=0) return 5;
    if (countof("a" "b")!=3 || countof("a\0b")!=4) return 6;
    if (countof(local)!=4 || countof(int[countof(local)])!=4) return 7;
    if (!(countof(local)-5>0)) return 8;
    local[3]=42;
    return local[3];
}
