#ifndef ANKA_STDIO_H
#define ANKA_STDIO_H
#include <stddef.h>
#include <stdarg.h>
struct __anka_FILE;
typedef struct __anka_FILE FILE;
#ifndef ANKA_SSIZE_T_DEFINED
#define ANKA_SSIZE_T_DEFINED 1
typedef long ssize_t;
#endif
typedef long fpos_t;
#define EOF (-1)
#define SEEK_SET 0
#define SEEK_CUR 1
#define SEEK_END 2
#define _IOFBF 0
#define _IOLBF 1
#define _IONBF 2
/* A query, not a hidden allocation ceiling. */
int __anka_stdio_bufsiz(void);
#define BUFSIZ (__anka_stdio_bufsiz())
extern FILE *stdin;
extern FILE *stdout;
extern FILE *stderr;
FILE *fopen(const char *path,const char *mode);
FILE *anka_fopen_at(void *scope,const char *path,const char *mode);
/* This target attaches a protected handle, never a host/integer descriptor. */
FILE *fdopen(void *handle,const char *mode);
int anka_stdio_bind(int number,FILE *stream);
int anka_stdio_observe(void);
int fclose(FILE *stream);
int fflush(FILE *stream);
size_t fread(void *out,size_t size,size_t count,FILE *stream);
size_t fwrite(const void *src,size_t size,size_t count,FILE *stream);
int fgetc(FILE *stream);
int getc(FILE *stream);
int getchar(void);
int fputc(int c,FILE *stream);
int putc(int c,FILE *stream);
int putchar(int c);
ssize_t getline(char **lineptr,size_t *capacity,FILE *stream);
char *fgets(char *out,int n,FILE *stream);
int fputs(const char *src,FILE *stream);
int puts(const char *src);
int ungetc(int c,FILE *stream);
int feof(FILE *stream);
int ferror(FILE *stream);
void clearerr(FILE *stream);
long ftell(FILE *stream);
int fseek(FILE *stream,long offset,int whence);
int fgetpos(FILE *stream,fpos_t *out);
int fsetpos(FILE *stream,const fpos_t *pos);
void rewind(FILE *stream);
int setvbuf(FILE *stream,char *buffer,int mode,size_t size);
void setbuf(FILE *stream,char *buffer);
void flockfile(FILE *stream);
int ftrylockfile(FILE *stream);
void funlockfile(FILE *stream);
int sscanf(const char *input,const char *format,...);
int snprintf(char *out,size_t size,const char *format,...);
int sprintf(char *out,const char *format,...);
int printf(const char *format,...);
int fprintf(FILE *stream,const char *format,...);
int vsnprintf(char *out,size_t size,const char *format,va_list args);
int vsprintf(char *out,const char *format,va_list args);
int vprintf(const char *format,va_list args);
int vfprintf(FILE *stream,const char *format,va_list args);
#endif
