"""Canonical TC153 declaration-only target provider, not a translation runtime."""
import hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
# GNU plain-C public routes, fixed canonical Anka TC137 ranks.
API=(
    ('gettext','const char *msgid'),
    ('dgettext','const char *domain, const char *msgid'),
    ('dcgettext','const char *domain, const char *msgid, int category'),
    ('ngettext','const char *singular, const char *plural, unsigned long n'),
    ('dngettext','const char *domain, const char *singular, const char *plural, unsigned long n'),
    ('dcngettext','const char *domain, const char *singular, const char *plural, unsigned long n, int category'),
    ('textdomain','const char *domain'),
    ('bindtextdomain','const char *domain, const char *directory'),
    ('bind_textdomain_codeset','const char *domain, const char *codeset'),
)
PROVIDER_SHA256={
    'locale.h': '1dbe239278798b6a045fbc056e5cd879e6b46bf18a6c5c5959f3e231e708a7c7',
    'anka/locale_types.h':'a2704190f0480aed289c8af5fb63a5001b5c1bed2db1c553e5d546e42eb469a0',
}
def render():
    lines=['#ifndef ANKA_LIBINTL_H','#define ANKA_LIBINTL_H',
           '/* TC153: declarations only; a separately admitted provider must supply',
           ' * the actual translations. No fallback implementation or runtime claim. */',
           '#include <locale.h>']
    lines.extend('char *libintl_'+name+'('+args+');' for name,args in API)
    lines.extend('#define '+name+' libintl_'+name for name,_ in API)
    return ('\n'.join(lines+['#endif',''])).encode()
def verify(root=ROOT):
    if (root/'userspace/include/libintl.h').read_bytes()!=render():
        raise ValueError('unreviewed TC153 libintl.h')
    for name,digest in PROVIDER_SHA256.items():
        if hashlib.sha256((root/'userspace/include'/name).read_bytes()).hexdigest()!=digest:
            raise ValueError('changed TC153 canonical provider: '+name)
