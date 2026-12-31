void *malloc(int bytes);
void free(void *pointer);
void *realloc(void *pointer, unsigned long bytes);
void *calloc(unsigned long count, unsigned long size);
void abort(void);
#define EXIT_SUCCESS 0
#define EXIT_FAILURE 1
void exit(int status);
char *getenv(const char *name);
/* Anka subset: only an immutable NAME=VALUE literal may be retained. */
int putenv(char *assignment);
long strtol(const char *text, char **endptr, int base);
int atoi(const char *text);
/* Canonical size_t and wchar_t spellings without extra header dependencies. */
unsigned long mbstowcs(int *out, const char *src, unsigned long n);
int wctomb(char *out, int value);
void qsort(void *base, unsigned long count, unsigned long width,
           int (*compare)(const void *, const void *));
char *realpath(const char *path, char *resolved);
