#include <unistd.h>

/* SYS_GETPID reads the issuing process only. All argument words are zero. */
pid_t getpid(void){
    return (pid_t)syscall(42,0,0,0);
}
