"""TC152 reviewed target header, independent of host C data model."""
from pathlib import Path
import hashlib
ROOT=Path(__file__).resolve().parents[1]
# (name group, canonical signed type, width, promoted suffix pair)
ROWS=(
    ('8','signed char',8,'',''),
    ('16','short',16,'',''),
    ('64','long',64,'L','UL'),
    ('LEAST8','signed char',8,'',''),
    ('LEAST16','short',16,'',''),
    ('LEAST32','int',64,'','U'),
    ('LEAST64','long',64,'L','UL'),
    *((f'FAST{n}','int',64,'','U') for n in (8,16,32,64)),
    ('MAX','long',64,'L','UL'),
)
INTTYPES=b"""#ifndef ANKA_INTTYPES_H
#define ANKA_INTTYPES_H
/* TC152: canonical maximum-width aliases are owned by stdint.h. */
#include <stdint.h>
#endif
"""
def names(group):
    if group=='MAX':return 'intmax_t','uintmax_t','INTMAX','UINTMAX'
    base=group.lower()
    if not base.isdecimal():base='_'+base
    return 'int'+base+'_t','uint'+base+'_t','INT'+('_' if not group.isdecimal() else '')+group,'UINT'+('_' if not group.isdecimal() else '')+group
def limits(name,width,suffix,signed):
    maximum=str((1<<(width-int(signed)))-1)+suffix
    lines=[f'#define {name}_MAX {maximum}',f'#define {name}_WIDTH {width}']
    if signed:lines.insert(0,f'#define {name}_MIN (-{maximum} - 1{suffix})')
    return lines
def render():
    lines=['#ifndef ANKA_STDINT_H','#define ANKA_STDINT_H 1',
           '/* TC152: target integer ABI; protected pointers have no integer alias.',
           ' * No exact 32-bit representation; least32 and fast32 are 64-bit.',
           ' * Header version deliberately withheld pending complete-header review. */']
    for group,t,width,s,u in ROWS:
        st,ut,sm,um=names(group)
        lines += [f'typedef {t} {st};',f'typedef unsigned {t.removeprefix("signed ")} {ut};']
        lines += limits(sm,width,s,True)+limits(um,width,u,False)
    for name,width,s,signed in [('SIZE',64,'UL',False),('PTRDIFF',64,'L',True),
                                ('SIG_ATOMIC',64,'',True),('WCHAR',64,'',True),('WINT',64,'',True)]:
        lines+=limits(name,width,s,signed)
    lines+=['/* Validated by PP136 before suffix selection, including in #if. */']
    for name,sm,um in [('8',1,2),('16',3,4),('32',5,6),('64',7,8),('MAX',7,8)]:
        lines += [f'#define INT{name}_C(v) __anka_ic({sm},v)',f'#define UINT{name}_C(v) __anka_ic({um},v)']
    return ('\n'.join(lines+['#endif',''])).encode()

# Canonical providers reviewed with TC152; a change requires explicit review.
PROVIDER_SHA256={
    'limits.h': '577eba7d3e2dce5ff22fb328f6b1721822675ac52782850e9d2ffe806a20d719',
    'stddef.h': '33e28c0be89786057503b7557710428ff06897393152f9f5174a222d93d99354',
    'signal.h': '122c28e7a1d839157d9674af0c434d164f7c34fa509bb748174b071ce2ff265f',
    'anka/locale_types.h': 'a2704190f0480aed289c8af5fb63a5001b5c1bed2db1c553e5d546e42eb469a0',
}
def verify(root=ROOT):
    # Header content, not host availability, provides the selected profile.
    if (root/'userspace/include/stdint.h').read_bytes()!=render():raise ValueError('unreviewed TC152 stdint.h')
    if (root/'userspace/include/inttypes.h').read_bytes()!=INTTYPES:raise ValueError('unreviewed TC152 inttypes.h')
    for name,expected in PROVIDER_SHA256.items():
        if hashlib.sha256((root/'userspace/include'/name).read_bytes()).hexdigest()!=expected:
            raise ValueError('changed TC152 canonical provider: '+name)
