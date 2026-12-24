#!/usr/bin/env python3
"""Bounded pinned lexical inventory for TC153 (not active branch selection)."""
import argparse
import json
from pathlib import Path
import re
from anka_regex_audit import ROOT, limits, read_archive, sha

LOCK=ROOT/'third_party/dependencies.lock.json'
MEMBERS={
    'nano':{'src/definitions.h','src/nano.c','lib/gettext.h','lib/regex_internal.h','lib/regcomp.c','lib/regex.c'},
    'gettext':{'gettext-runtime/intl/'+p for p in ('libgnuintl.in.h','gettext.c','dgettext.c','dcgettext.c','ngettext.c','dngettext.c','dcngettext.c','textdomain.c','bindtextdom.c','gmo.h','dcigettext.c','loadmsgcat.c','plural.c','plural-exp.c','gnulib-lib/printf-args.h')},
}
LEX=re.compile(r'/\*[\s\S]*?\*/|//[^\n]*|"(?:\\[\s\S]|[^"\\])*"|\'(?:\\[\s\S]|[^\'\\])*\'')
TOK=re.compile(r'\b(?:gettext|dgettext|dcgettext|ngettext|dngettext|dcngettext|textdomain|bindtextdomain|bind_textdomain_codeset|libintl_[a-z_]+|ENABLE_NLS|HAVE_LIBINTL_H|ENABLE_UTF8|LC_MESSAGES|nls_uint32|MO_REVISION_NUMBER|_MAGIC|_MAGIC_SWAPPED|Plural_Expression|plural_eval|HAVE_POSIX_PRINTF|int32_t|uint32_t)\b')
INC=re.compile(r'^[ \t]*#[ \t]*include[ \t]*[<"](?:libintl|gettext)\.h[>"]',re.M)
def blank(m):
    return ''.join('\n' if c=='\n' else ' ' for c in m.group())
def hits(raw):
    source=raw.decode('utf-8',errors='replace')
    code=LEX.sub(blank,source)
    comments=LEX.sub(lambda m:blank(m) if m.group().startswith('/') else m.group(),source)
    lines={}
    for pattern,data in ((TOK,code),(INC,comments)):
        for m in pattern.finditer(data):
            n=data.count('\n',0,m.start())+1
            token=re.search(r'(?:libintl|gettext)\.h',m.group()).group() if pattern is INC else m.group()
            lines.setdefault(n,set()).add(token)
    return [{'line':n,'tokens':sorted(ts)} for n,ts in sorted(lines.items())]
def scan(paths,selected):
    lock=json.loads(LOCK.read_text())
    result={'schema':1,'scope':'Selected source/template lexical inventory only; comments/literals excluded; no active-branch or compilation claims','lock_sha256':sha(LOCK.read_bytes()),'archives':{},'selected_limits':selected}
    config=ROOT/'config/nano-target.json'
    cfg=json.loads(config.read_text())
    result['nano_target']={'sha256':sha(config.read_bytes()),'selection':{k:cfg['feature_defines'][k] for k in ('ENABLE_NLS','ENABLE_UTF8')},'libintl_header_absent':'HAVE_LIBINTL_H' in cfg['absent_header_macros']}
    if set(result['nano_target']['selection'].values())!={'1'}:raise ValueError('TC153 requires selected NLS and UTF-8')
    for name,path in paths.items():
        pin=lock['archives'][name]
        if path.stat().st_size!=pin['bytes']:raise ValueError('archive length pin mismatch: '+name)
        usage={}
        files=read_archive(path,pin,selected,only=MEMBERS[name],usage=usage)
        result['archives'][name]={'filename':pin['archive'],'sha256':pin['sha256'],'archive_usage':usage,'files_scanned':len(files),
          'matches':[{'file':file,'sha256':sha(raw),'hits':hits(raw)} for file,raw in sorted(files.items())]}
    return result
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in MEMBERS:p.add_argument('--'+name+'-archive',type=Path,required=True)
    p.add_argument('--policy',type=Path)
    p.add_argument('--output',type=Path)
    args=p.parse_args()
    result=scan({n:getattr(args,n+'_archive') for n in MEMBERS},limits(args.policy))
    raw=json.dumps(result,indent=2,sort_keys=True)+'\n'
    if args.output:args.output.write_text(raw)
    else:print(raw,end='')
if __name__=='__main__':main()
