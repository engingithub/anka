#ifndef ANKA_SYS_STAT_H
#define ANKA_SYS_STAT_H 1
#include <sys/types.h>
/* FM150 selected compatibility projection, not POSIX kernel credentials.
 * Full stat requires trusted access and modification times; absent evidence
 * reports ENOTSUP. No integer-descriptor, UID/GID, links or special files.
 */
#ifndef ANKA_WALL_TIME_TYPES
#define ANKA_WALL_TIME_TYPES 1
typedef long time_t;
struct timespec { time_t tv_sec; long tv_nsec; };
#endif
typedef unsigned long dev_t;
typedef unsigned long mode_t;
struct stat {
    mode_t st_mode;
    off_t st_size;
    dev_t st_dev;
    ino_t st_ino;
    struct timespec st_atim;
    struct timespec st_mtim;
};
#define st_atime st_atim.tv_sec
#define st_mtime st_mtim.tv_sec
#define S_IFMT 61440
#define S_IFREG 32768
#define S_IFDIR 16384
#define S_IFLNK 40960
#define S_IFCHR 8192
#define S_IFBLK 24576
#define S_IFIFO 4096
#define S_IFSOCK 49152
#define S_ISREG(m) (((m)&S_IFMT)==S_IFREG)
#define S_ISDIR(m) (((m)&S_IFMT)==S_IFDIR)
#define S_ISLNK(m) (((m)&S_IFMT)==S_IFLNK)
#define S_ISCHR(m) (((m)&S_IFMT)==S_IFCHR)
#define S_ISBLK(m) (((m)&S_IFMT)==S_IFBLK)
#define S_ISFIFO(m) (((m)&S_IFMT)==S_IFIFO)
#define S_ISSOCK(m) (((m)&S_IFMT)==S_IFSOCK)
#define S_IRUSR 256
#define S_IWUSR 128
#define S_IXUSR 64
#define S_IRGRP 32
#define S_IWGRP 16
#define S_IXGRP 8
#define S_IROTH 4
#define S_IWOTH 2
#define S_IXOTH 1
#define S_IRWXU 448
#define S_IRWXG 56
#define S_IRWXO 7
int stat(const char *path,struct stat *out);
int lstat(const char *path,struct stat *out);
int anka_stat_at(void *scope,const char *path,struct stat *out);
int anka_fstat(void *handle,struct stat *out);
int mkdir(const char *path,mode_t mode);
/* Explicitly unsupported mutation; no kernel operation. */
int chmod(const char *path,mode_t mode);
/* No fchown/fchmod/futimens integer-descriptor ABI is selected. */
#endif
