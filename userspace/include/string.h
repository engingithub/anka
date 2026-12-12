/* TC134 Anka protected C profile: int is signed 64-bit, char is an unsigned
 * byte. Counts are nonnegative and at most INT64_MAX. const/size_t and general
 * locale/wide-character interfaces belong to the type/libc roadmap.
 * Link the explicitly supplied /lib/string.c module; no ambient host libc. */
int strlen(char *s);
int strnlen(char *s,int count);
int strcmp(char *a,char *b);
int strncmp(char *a,char *b,int count);
void *memcpy(void *dst,void *src,int count);
void *memmove(void *dst,void *src,int count);
void *memset(void *dst,int byte,int count);
void *memset_explicit(void *dst,int byte,int count);
int memcmp(void *a,void *b,int count);
void *memchr(void *s,int byte,int count);
void *memccpy(void *dst,void *src,int byte,int count);
char *strcpy(char *dst,char *src);
char *strncpy(char *dst,char *src,int count);
char *strcat(char *dst,char *src);
char *strncat(char *dst,char *src,int count);
char *strchr(char *s,int byte);
char *strrchr(char *s,int byte);
char *strstr(char *s,char *needle);
int strspn(char *s,char *accept);
int strcspn(char *s,char *reject);
char *strpbrk(char *s,char *accept);
char *strtok(char *s,char *delimiters);
char *strtok_r(char *s,char *delimiters,char **state);
char *strdup(char *s);
char *strndup(char *s,int count);
