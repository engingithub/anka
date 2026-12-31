/* TC199 diagnostic declarations only. Never include in a target build. */
int strncasecmp(const char *,const char *,size_t);
char *strcasestr(const char *,const char *);
int wctomb(char *,wchar_t);
extern WINDOW *curscr;
time_t time(time_t *);
int sscanf(const char *,const char *,...);
size_t mbstowcs(wchar_t *,const char *,size_t);
