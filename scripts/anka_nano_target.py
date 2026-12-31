"""Reviewed nano configuration for diagnostics, never a host configure cache."""
from anka_regex_audit import REGEX_ABI, regex_abi_header
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE_SHA = 'a9affc52c9596ee0682bcdd4ceb3c0b235eb221d83d733dfd9b0dff45897cb0d'
FEATURES = set('BROWSER COLOR COMMENT EXTRA FORMATTER HELP HISTORIES JUSTIFY LINENUMBERS LINTER MOUSE MULTIBUFFER NANORC NLS OPERATINGDIR SPELLER TABCOMP UTF8 WORDCOMPLETION WRAPPING'.split())


def load_profile(path):
    p = json.loads(Path(path).read_text())
    if p['schema'] != 1 or p['archive_sha256'] != ARCHIVE_SHA:
        raise ValueError('unrecognized nano target profile or source identity')
    if p['feature_defines'] != dict([('ENABLE_' + n, '1') for n in FEATURES] + [('NDEBUG', '1')]):
        raise ValueError('full-editor/UTF-8/NLS feature selection changed; review required')
    if set(p['feature_undefines']) != {'DEBUG', 'NANO_TINY', 'HAVE_LIBMAGIC', 'HAVE_MAGIC_H', 'HAVE_LIBZ', 'HAVE_FCHOWN', 'HAVE_FCHMOD'}:
        raise ValueError('disabled feature selection changed; review required')
    if p['predefines'] != {'HAVE_CONFIG_H': '1', 'ANKA_NANO_CONFIGURATION_AUDIT': '1'}:
        raise ValueError('explicit configuration audit predefines required')
    if p['path_configuration']['LOCALEDIR'] != 'anka:/locale' or p['identity_defines'].get('PACKAGE') != '"nano"':
        raise ValueError('unexpected nano message catalog binding')
    if any('LOCALEDIR' in p[k] for k in ('identity_defines','feature_undefines')):
        raise ValueError('conflicting LOCALEDIR decision')
    if p.get('regex_defines') != {'NANO_REG_EXTENDED':'REG_EXTENDED', **REGEX_ABI} or any(
            set(p['regex_defines']).intersection(p[k]) for k in ('identity_defines','feature_undefines')):
        raise ValueError('inconsistent GNU regex ABI or flags')
    allowed = {'HAVE_GETOPT_H':'userspace/include/getopt.h',
               'HAVE_FCNTL_H':'userspace/include/fcntl.h','HAVE_UNISTD_H':'userspace/include/unistd.h',
               'HAVE_CURSES_H':'userspace/include/curses.h','HAVE_STDBOOL_H':'userspace/include/stdbool.h','HAVE_UCHAR_H':'userspace/include/uchar.h','HAVE_LIBINTL_H':'userspace/include/libintl.h','HAVE_STDINT_H':'userspace/include/stdint.h','HAVE_STDIO_H':'userspace/include/stdio.h','HAVE_STDARG_H':'userspace/include/stdarg.h',
               'HAVE_STDLIB_H': 'userspace/include/stdlib.h',
               'HAVE_STRING_H': 'userspace/include/string.h',
               'HAVE_STRINGS_H': 'userspace/include/strings.h',
               'HAVE_DIRENT_H': 'userspace/include/dirent.h',
               'HAVE_ERRNO_H':'userspace/include/errno.h','HAVE_STDDEF_H':'userspace/include/stddef.h',
               'HAVE_LIMITS_H':'userspace/include/limits.h',
               'HAVE_SYS_STAT_H':'userspace/include/sys/stat.h','HAVE_SYS_TYPES_H':'userspace/include/sys/types.h','HAVE_CTYPE_H':'userspace/include/ctype.h','HAVE_LOCALE_H':'userspace/include/locale.h','HAVE_LANGINFO_H':'userspace/include/langinfo.h','HAVE_WCHAR_H':'userspace/include/wchar.h','HAVE_WCTYPE_H':'userspace/include/wctype.h'}
    if p['available_header_defines'] != allowed:
        raise ValueError('available headers changed; inspect the new implementation first')
    for file in allowed.values():
        if not (ROOT / file).is_file():
            raise ValueError('missing claimed header: ' + file)
    defines = {**p['feature_defines'], **p['identity_defines'], **dict.fromkeys(allowed, '1')}
    for name, value in defines.items():
        if not re.fullmatch(r'[A-Z][A-Z0-9_]*', name) or not re.fullmatch(r'1|"[^"\r\n\\]*"', value):
            raise ValueError('invalid configuration token: ' + name)
    if any(n in defines for n in p['feature_undefines'] + p['absent_header_macros']):
        raise ValueError('conflicting target decisions')
    for name in p['absent_header_macros']:
        if not re.fullmatch(r'HAVE_[A-Z0-9_]+', name):
            raise ValueError('invalid absent-header macro')
    from anka_integer_header import verify
    verify(ROOT)
    from anka_nls_header import verify as verify_nls
    verify_nls(ROOT)
    from anka_uchar_header import verify as verify_uchar
    verify_uchar(ROOT)
    return p


def header(profile):
    lines = ['/* Generated from config/nano-target.json for source diagnostics only.',
             ' * Feature requests are not proof of runtime availability.',
             ' * This is NOT a completed Autoconf/gnulib configuration. */',
             '#ifndef ANKA_NANO_CONFIGURATION_AUDIT',
             '#error Anka nano target configuration is incomplete', '#endif',
             '#ifndef ANKA_NANO_CONFIG_H', '#define ANKA_NANO_CONFIG_H 1']
    for name in sorted(profile['feature_undefines'] + profile['absent_header_macros']):
        lines.append('#undef ' + name)
    for group in ('feature_defines', 'identity_defines'):
        for name, value in sorted(profile[group].items()):
            lines.append('#define ' + name + ' ' + value)
    lines.extend(regex_abi_header().splitlines())
    lines.append('#define NANO_REG_EXTENDED ' + profile['regex_defines']['NANO_REG_EXTENDED'])
    lines.append('#define LOCALEDIR "' + profile['path_configuration']['LOCALEDIR'] + '"')
    for name in sorted(profile['available_header_defines']):
        lines.append('#define ' + name + ' 1')
    lines += ['#endif', '']
    from anka_target_headers import generate
    facts,_=generate()
    return facts+'\n'.join(lines).encode()


def bundle(source, profile):
    """Exact literal include edges only; no host paths or unresolved header stubs."""
    root = source.name
    members = {p.name: p.read_bytes() for p in sorted(source.parent.glob('*.h'))}
    members['@anka/config.h'] = header(profile)
    # The pinned release tarball's non-git revision rule produces an empty file.
    members['revision.h'] = b''
    for file in profile['available_header_defines'].values():
        members['@anka/' + Path(file).relative_to('userspace/include').as_posix()] = (ROOT / file).read_bytes()
    # LC_MESSAGES comes from the reviewed locale provider, including its
    # protected locale type definitions. This is a source member, not a HAVE fact.
    members['@anka/anka/locale_types.h'] = (ROOT/'userspace/include/anka/locale_types.h').read_bytes()
    bindings = []
    for requester, data in {root: source.read_bytes(), **members}.items():
        for opening, name in re.findall(rb'^\s*#\s*include\s*([<"])([^>"\r\n]+)[>"]', data, re.M):
            name = name.decode()
            target = '@anka/' + name if opening == b'<' else name
            if target in members:
                bindings.append((requester, opening[0], name, target))
    predefines = ''.join('#define ' + n + ' ' + v + '\n' for n, v in sorted(profile['predefines'].items())).encode()
    bindings=sorted(set(bindings))
    from anka_target_headers import diagnostic_bundle_receipt
    members['@anka/config-receipt.json']=diagnostic_bundle_receipt(members['@anka/config.h'],bindings)
    return members, bindings, predefines


def configuration_slots(template, profile):
    """Every config.h.in slot stays visible; unresolved never means false."""
    groups = {'NANO_REG_EXTENDED':'TC198 bundled GNU regex flags',
              'LOCALEDIR':'TC196 linked message catalog namespace'}
    groups.update(dict.fromkeys(REGEX_ABI,'TC200 shared GNU regex ABI'))
    for name in profile['feature_defines']:
        groups[name] = 'requested feature; dependencies still open'
    for name in profile['identity_defines']:
        groups[name] = 'pinned release identity'
    for name in profile['available_header_defines']:
        groups[name] = 'header exists; current Anka signatures only'
    for name in profile['absent_header_macros']:
        groups[name] = 'header absent in current userspace/include'
    for name in profile['feature_undefines']:
        groups[name] = 'disabled by agreed build selection'
    from anka_target_headers import reviewed_profile
    for slot in reviewed_profile()['slots']:
        if slot['kind'] in ('abi','compiler'):
            groups[slot['name']]='reviewed Anka target '+slot['kind']+' fact'
    names = sorted(set(re.findall(r'^#undef\s+(\w+)', template, re.M)))
    return {name: groups.get(name, 'unresolved target/gnulib configure decision') for name in names}
