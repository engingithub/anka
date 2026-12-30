#ifndef ANKA_ERRNO_H
#define ANKA_ERRNO_H 1
/* Anka error namespace v1. These are not host errno or backend wire statuses. */
#define EDOM 1
#define EILSEQ 2
#define ERANGE 3
#define EINVAL 4
#define ENOMEM 5
#define E2BIG 6
#define ENOENT 7
#define EACCES 8
#define ENOTSUP 9
#define EIO 10
#define EAGAIN 11
#define EOVERFLOW 12
#define EBADF 13
#define EEXIST 14
#define ENOTTY 15
#define EINTR 16
#define ENOSPC 17
int *__anka_errno_location(void);
#define errno (*__anka_errno_location())
#endif
