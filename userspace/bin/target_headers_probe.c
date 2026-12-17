#include <sys/types.h>
#include <stddef.h>
#include <errno.h>
#include <errno.h>
int th141_mark(void);
#line 42 "generated-probe.c"
static int th141_origin_line=__LINE__;
static char th141_origin_name[]=__FILE__;
int main(void){
    size_t bytes=3;
    ssize_t count=-1;
    off_t offset=2147483648L;
    ino_t inode=7;
    if(sizeof(bytes)!=8 || sizeof(count)!=8 || sizeof(offset)!=8 || sizeof(inode)!=8){return 1;}
    if(count>=0 || offset<=2147483647L){return 2;}
    if(th141_origin_line!=42 || th141_origin_name[0]!=103){return 3;}
    if(errno!=0){return 4;}
    errno=EINVAL;
    int *saved=&errno;
    if(th141_mark()!=ENOMEM || *saved!=ENOMEM){return 5;}
    *saved=-1;
    if(errno!=-1){return 6;}
    errno=0;
    if(errno!=0){return 7;}
    return 42;
}
