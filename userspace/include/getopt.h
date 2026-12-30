#ifndef ANKA_GETOPT_H
#define ANKA_GETOPT_H 1
#define no_argument 0
#define required_argument 1
#define optional_argument 2
struct option {
    const char *name;
    int has_arg;
    int *flag;
    int val;
};
/* argv is a writable vector of protected pointers. Option and argument
 * bytes are borrowed. Set optind to zero to start a fresh scan. */
extern char *optarg;
extern int optind;
extern int optopt;
int getopt_long(int argc,char **argv,const char *shorts,
                const struct option *options,int *index);
#endif
