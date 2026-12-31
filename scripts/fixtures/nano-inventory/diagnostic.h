/* TC199 diagnostic declarations only. Never include in a target build. */
void qsort(void *base,size_t n,size_t size,int (*cmp)(const void *,const void *));
char *realpath(const char *,char *);
int strncasecmp(const char *,const char *,size_t);
char *strcasestr(const char *,const char *);
ssize_t getline(char **,size_t *,FILE *);
int wctomb(char *,wchar_t);
extern WINDOW *curscr;
char *dirname(char *);
char *basename(char *);
int access(const char *,int);
int chdir(const char *);
time_t time(time_t *);
typedef struct {size_t gl_pathc;char **gl_pathv;} glob_t;
enum { GLOB_ERR=1,GLOB_NOCHECK=2,GLOB_NOMATCH=3 };
int glob(const char *,int,void *,glob_t *);
void globfree(glob_t *);
int sscanf(const char *,const char *,...);
size_t mbstowcs(wchar_t *,const char *,size_t);
