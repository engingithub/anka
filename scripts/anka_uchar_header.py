"""TC154 exact reviewed declarations and canonical type-provider verification."""
import hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
API=(
 ('mbrtoc32','char32_t *out,const char *src,size_t n,mbstate_t *state'),
 ('c32rtomb','char *out,char32_t value,mbstate_t *state'),
)
PROVIDER_SHA256={'stddef.h': '33e28c0be89786057503b7557710428ff06897393152f9f5174a222d93d99354', 'anka/locale_types.h': 'a2704190f0480aed289c8af5fb63a5001b5c1bed2db1c553e5d546e42eb469a0', 'wchar.h': 'd1b7f56e24bef6454500a33526ab3290b470d6d89c982faf67f6e554864a170a', 'stdint.h': 'f1688d305ade9cc062987734f57f598475dd7413ed1f4cfd193cecd0034fdac9'}
C32_CLASSES=('alnum','alpha','blank','cntrl','digit','graph','lower','print','punct','space','upper','xdigit')
C32_CASE=('c32toupper','c32tolower')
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
    lines.append('wint_t btoc32(int c);')
    lines.append('/* TC164. Single-character case conversion in the current LC_CTYPE. */')
    lines.extend('wint_t '+name+'(wint_t wc);' for name in C32_CASE)
    return ('\n'.join(lines+['#endif',''])).encode()
def verify(root=ROOT):
    if (root/'userspace/include/uchar.h').read_bytes()!=render():
        raise ValueError('unreviewed TC154 uchar.h')
    for name,digest in PROVIDER_SHA256.items():
        if hashlib.sha256((root/'userspace/include'/name).read_bytes()).hexdigest()!=digest:
            raise ValueError('changed TC154 canonical provider: '+name)


def select_case_sources(units, root=ROOT):
    """Explicit Anka case profile. Keep the upstream dependency audit intact.

    Select the shared wrapper once. Other dependencies (including TC142)
    remain the link driver's responsibility. Verify the reviewed identities
    independently of the type-compatible classifier callbacks.
    """
    import json
    spec=json.loads((root/'config/c32case-providers.json').read_bytes())
    wrapper='userspace/lib/c32_case.c'
    excluded=['lib/'+name+'.c' for name in C32_CASE]
    required={wrapper, 'userspace/lib/wctype.c', 'userspace/lib/ctype.c',
              'userspace/lib/locale.c', 'userspace/lib/unicode/toupper.c',
              'userspace/lib/unicode/tolower.c'}
    if (spec['schema']!=1 or spec['profile']!='anka-c32-simple' or
            spec['symbols']!={name:wrapper for name in C32_CASE} or
            spec['exclude']!=excluded or set(spec['sha256'])!=required):
        raise ValueError('unreviewed C32 case provider selection')
    for path,digest in spec['sha256'].items():
        if hashlib.sha256((root/path).read_bytes()).hexdigest()!=digest:
            raise ValueError('changed C32 case provider: '+path)
    units=list(units)
    if len(set(units))!=len(units) or (wrapper in units and set(units).intersection(excluded)):
        raise ValueError('conflicting C32 case providers')
    selected=[name for name in units if name not in excluded]
    if wrapper not in selected:
        selected.append(wrapper)
    return selected


BTOWC_PROVIDER = 'userspace/lib/btowc.c'
BTOWC_UPSTREAM = ('lib/btowc.c', 'lib/btoc32.c')


def select_btowc_sources(units, root=ROOT):
    """Choose exactly one protected provider for the two byte conversions."""
    import json
    units = list(units)
    spec = json.loads((root/'config/btowc-providers.json').read_bytes())
    if spec != {'schema': 1, 'symbols': dict.fromkeys(('btowc', 'btoc32'), BTOWC_PROVIDER),
                'exclude': list(BTOWC_UPSTREAM),
                'sha256': hashlib.sha256((root/BTOWC_PROVIDER).read_bytes()).hexdigest()}:
        raise ValueError('unreviewed byte conversion provider')
    if len(set(units)) != len(units) or (
            BTOWC_PROVIDER in units and set(units).intersection(BTOWC_UPSTREAM)):
        raise ValueError('conflicting byte conversion providers')
    plan = [u for u in units if u not in BTOWC_UPSTREAM]
    if BTOWC_PROVIDER not in plan:
        plan.append(BTOWC_PROVIDER)
    return plan
