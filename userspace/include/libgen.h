#ifndef ANKA_LIBGEN_H
#define ANKA_LIBGEN_H 1
/* Pass a writable, terminated path. The borrowed result may point inside it
 * or to a read-only fallback. Keep the original pointer for free(). */
char *basename(char *path);
char *dirname(char *path);
#endif
