#ifndef ANKA_UNISTD_H
#define ANKA_UNISTD_H 1
#include <sys/types.h>
#define STDIN_FILENO 0
#define STDOUT_FILENO 1
#define STDERR_FILENO 2
#define F_OK 0
#define X_OK 1
#define W_OK 2
#define R_OK 4
pid_t getpid(void);
int close(int fd);
ssize_t read(int fd,void *dest,size_t bytes);
int isatty(int fd);
int dup2(int fd,int target);
int chdir(const char *path);
int access(const char *path,int mode);
int unlink(const char *path);
struct timespec;
int futimens(int fd,const struct timespec *times);
#endif
