"""TC154 exact reviewed declarations and canonical type-provider verification."""
import hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
API=(
 ('mbrtoc32','char32_t *out,const char *src,size_t n,mbstate_t *state'),
 ('c32rtomb','char *out,char32_t value,mbstate_t *state'),
)
PROVIDER_SHA256={'stddef.h': '33e28c0be89786057503b7557710428ff06897393152f9f5174a222d93d99354', 'anka/locale_types.h': 'a2704190f0480aed289c8af5fb63a5001b5c1bed2db1c553e5d546e42eb469a0', 'wchar.h': '9973c616927fdb8332b18491851e4e47b158b1b748444b8dc152a84239ca0cdb', 'stdint.h': 'f1688d305ade9cc062987734f57f598475dd7413ed1f4cfd193cecd0034fdac9'}
C32_CLASSES=('alnum','alpha','blank','cntrl','digit','graph','lower','print','punct','space','upper','xdigit')
def render():
    lines=['#ifndef ANKA_UCHAR_H','#define ANKA_UCHAR_H',
           '/* TC154: selected C23 character types and C32 conversions.',
           ' * C8/C16 conversion APIs and complete header-version claims remain separate. */',
           '#include <stddef.h>','#include <anka/locale_types.h>',
           'typedef unsigned char char8_t;','typedef unsigned short char16_t;']
    lines.extend('size_t '+name+'('+args+');' for name,args in API)
    lines.extend(['/* TC163. Selected gnulib callback interface, independent of wctype_t. */',
                  '#include <wchar.h>', 'typedef int (*c32_type_test_t)(wint_t);'])
    lines.extend('int c32is'+name+'(wint_t wc);' for name in C32_CLASSES)
    lines.extend(['c32_type_test_t c32_get_type_test(const char *name);',
                  'int c32_apply_type_test(wint_t wc,c32_type_test_t property);'])
    return ('\n'.join(lines+['#endif',''])).encode()
def verify(root=ROOT):
    if (root/'userspace/include/uchar.h').read_bytes()!=render():
        raise ValueError('unreviewed TC154 uchar.h')
    for name,digest in PROVIDER_SHA256.items():
        if hashlib.sha256((root/'userspace/include'/name).read_bytes()).hexdigest()!=digest:
            raise ValueError('changed TC154 canonical provider: '+name)
