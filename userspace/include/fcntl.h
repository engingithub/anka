#ifndef ANKA_FCNTL_H
#define ANKA_FCNTL_H 1
#include <stdio.h>
#include <sys/types.h>
/* Target values, not host flags. A number names a local stream only. */
#define O_RDONLY 0
#define O_WRONLY 1
#define O_RDWR 2
#define O_CREAT 4
#define O_EXCL 8
#define O_TRUNC 16
#define O_APPEND 32
#define O_NONBLOCK 64
#define F_GETFL 1
#define F_SETFL 2
int anka_open2(const char *path,int flags);
int anka_open3(const char *path,int flags,unsigned long mode);
#define ANKA_OPEN_SELECT(a,b,c,f,...) f
#define open(...) ANKA_OPEN_SELECT(__VA_ARGS__,anka_open3,anka_open2,0)(__VA_ARGS__)
int fcntl(int fd,int command,int arg);
int mkstemp(char *path);
int mkstemps(char *path,int suffix);
FILE *anka_fdopen(int fd,const char *mode);
/* Preserve the TC145 handle ABI for clients using stdio.h alone. */
#define fdopen(fd,mode) anka_fdopen(fd,mode)
#endif
