#include <time.h>
#include <errno.h>

/* TC211. R0 contains one sample or a negative status. No guest address
 * crosses the clock boundary. TC145 operation 12 checks plain write access. */
time_t time(time_t *out){
    time_t seconds;
    if(out && anka_stdio_io(out,0,12,sizeof(time_t))<0){
        errno=EINVAL;
        return -1;
    }
    seconds=syscall(43,0,0,0);
    if(seconds<0){
        if(seconds==-1)errno=EACCES;
        else if(seconds==-2)errno=EOVERFLOW;
        else errno=EIO;
        return -1;
    }
    if(out)*out=seconds;
    return seconds;
}
