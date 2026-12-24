#ifndef ANKA_LIBINTL_H
#define ANKA_LIBINTL_H
/* TC153: declarations only; a separately admitted provider must supply
 * the actual translations. No fallback implementation or runtime claim. */
#include <locale.h>
char *libintl_gettext(const char *msgid);
char *libintl_dgettext(const char *domain, const char *msgid);
char *libintl_dcgettext(const char *domain, const char *msgid, int category);
char *libintl_ngettext(const char *singular, const char *plural, unsigned long n);
char *libintl_dngettext(const char *domain, const char *singular, const char *plural, unsigned long n);
char *libintl_dcngettext(const char *domain, const char *singular, const char *plural, unsigned long n, int category);
char *libintl_textdomain(const char *domain);
char *libintl_bindtextdomain(const char *domain, const char *directory);
char *libintl_bind_textdomain_codeset(const char *domain, const char *codeset);
#define gettext libintl_gettext
#define dgettext libintl_dgettext
#define dcgettext libintl_dcgettext
#define ngettext libintl_ngettext
#define dngettext libintl_dngettext
#define dcngettext libintl_dcngettext
#define textdomain libintl_textdomain
#define bindtextdomain libintl_bindtextdomain
#define bind_textdomain_codeset libintl_bind_textdomain_codeset
#endif
