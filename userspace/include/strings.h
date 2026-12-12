/* TC134 case-insensitive byte operations use only the C/POSIX ASCII profile.
 * UTF-8 bytes are preserved; this is not Unicode case folding or collation. */
int strcasecmp(char *a,char *b);
int strncasecmp(char *a,char *b,int count);
char *strcasestr(char *s,char *needle);
