#ifndef ANKA_ARGV_H
#define ANKA_ARGV_H 1
/* Decode an explicitly supplied sequence of NUL-terminated byte strings.
 * Include argv[0] and reserve a final pointer slot for the null sentinel.
 * Caller retains both objects for the lifetime of argv and optarg. */
int anka_argv_decode(char *bytes,int length,char **argv,int slots);
#endif
