#include <stdlib.h>
#include <stddef.h>

static int numbers(const void *a, const void *b) {
    int x = *(const int *)a;
    int y = *(const int *)b;
    if (x < y) return -17;
    if (x > y) return 25;
    return 0;
}

static int names(const void *a, const void *b) {
    const char *x = *(const char *const *)a;
    const char *y = *(const char *const *)b;
    if (!x) return y ? -1 : 0;
    if (!y) return 1;
    return x[0]-y[0];
}

static int first(const void *a, const void *b) {
    return *(const char *)a - *(const char *)b;
}

int main(void) {
    char mode[1];
    int (*missing)(const void *, const void *) = 0 ? numbers : ((void *)0);
    char **list;
    char *local[3];
    int v[5];
    char raw[]="z00a11c22";
    char block[]="z123456789abcdefa123456789abcdeZ";
    char *gone;
    if (read_bytes(mode,1)!=1) return 1;
    v[0]=9; v[1]=-1; v[2]=5; v[3]=5; v[4]=2;
    if (mode[0]=='C') qsort(v,2,sizeof(int),missing);
    if (mode[0]=='W') qsort("ab",2,1,first);
    if (mode[0]=='B') qsort(v,6,sizeof(int),numbers);
    if (mode[0]=='N') qsort(0,2,1,first);
    if (mode[0]=='Z') qsort(v,2,0,numbers);
    if (mode[0]=='O') qsort(v,(size_t)-1,sizeof(int),numbers);
    if (mode[0]=='D') {
        gone = malloc(2);
        if (!gone) return 2;
        free(gone);
        qsort(gone,2,1,first);
    }
    local[0]="z"; local[1]="b"; local[2]="a";
    if (mode[0]=='P') qsort(local,2,1,first);
    if (mode[0]=='S') qsort(local,4,sizeof(char *),names);
    if (mode[0]=='M') return anka_byte_check(local,8,6);
    if (mode[0]=='T') {
        gone=malloc(1);
        if (!gone) return 10;
        local[1]=gone;
        free(gone);
        qsort(local,3,sizeof(char *),names);
    }
    if (mode[0]!='R') return 3;
    qsort(0,0,1,first);
    qsort(v,1,sizeof(int),numbers);
    qsort(v,5,sizeof(int),numbers);
    if (v[0]!=-1 || v[1]!=2 || v[2]!=5 || v[3]!=5 || v[4]!=9) return 4;
    qsort(block,2,16,first);
    if (block[0]!=97 || block[15]!=90 || block[16]!=122 || block[31]!=102) return 11;
    qsort(raw,3,3,first);
    if (raw[0]!='a' || raw[2]!='1' || raw[3]!='c' || raw[6]!='z' || raw[8]!='0') return 5;
    qsort(local,3,sizeof(char *),names);
    if (local[0][0]!='a' || local[1][0]!='b' || local[2][0]!='z') return 6;
    list=malloc(4*sizeof(char *));
    if (!list) return 7;
    list[0]=local[2]; list[1]=local[1]; list[2]=0; list[3]=local[0];
    qsort(list,4,sizeof(char *),names);
    if (list[0] || list[1]!=local[0] || list[2]!=local[1] || list[3]!=local[2]) return 8;
    if (list[3][0]!='z') return 9;
    free(list);
    return 42;
}
