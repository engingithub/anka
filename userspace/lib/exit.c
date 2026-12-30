/* TC189. No host process, callback registry or additional grants. */
#include <anka/stdio_internal.h>

void exit(int status){
    if(si_shutdown()!=0 && status==EXIT_SUCCESS)status=EXIT_FAILURE;
    syscall(0,status,0,0);
    /* SYS_EXIT is terminal. Never resume caller code on a broken transport. */
    abort();
}
