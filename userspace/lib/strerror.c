#include <errno.h>
#include <string.h>

/* Target error numbers only. No shared scratch space or errno writes. */
char *strerror(int errnum){
    if(errnum==0)return "Success";
    if(errnum==EDOM)return "Numerical argument out of domain";
    if(errnum==EILSEQ)return "Invalid byte sequence";
    if(errnum==ERANGE)return "Result out of range";
    if(errnum==EINVAL)return "Invalid argument";
    if(errnum==ENOMEM)return "Cannot allocate memory";
    if(errnum==E2BIG)return "Argument list too long";
    if(errnum==ENOENT)return "No such file or directory";
    if(errnum==EACCES)return "Permission denied";
    if(errnum==ENOTSUP)return "Operation not supported";
    if(errnum==EIO)return "Input/output error";
    if(errnum==EAGAIN)return "Resource temporarily unavailable";
    if(errnum==EOVERFLOW)return "Value too large for data type";
    if(errnum==EBADF)return "Bad file descriptor";
    if(errnum==EEXIST)return "File exists";
    if(errnum==ENOTTY)return "Inappropriate ioctl for device";
    if(errnum==EINTR)return "Interrupted system call";
    if(errnum==ENOSPC)return "No space left on device";
    return "Unknown error";
}
