#ifndef ANKA_MESSAGES_H
#define ANKA_MESSAGES_H
/* Linked UTF-8 catalogs. NULL queries, "" selects the first language.
 * C/POSIX messages always use the original. C.UTF-8 uses this selection.
 * Results are borrowed. No directory or environment authority is acquired. */
char *anka_message_language(const char *language);
#endif
