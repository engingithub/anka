#!/usr/bin/env python3
"""Bounded pinned lexical inventory for TC152 (not active branch selection)."""
import argparse
import json
from pathlib import Path
import re
from anka_regex_audit import ROOT, limits, read_archive, sha

LOCK=ROOT/'third_party/dependencies.lock.json'
MEMBERS={
    'nano':{'lib/regex_internal.h','lib/regex.h','lib/regcomp.c','lib/regexec.c','lib/intprops.h','lib/stdint.in.h'},
    'gettext':{'gettext-runtime/intl/gmo.h','gettext-runtime/intl/loadmsgcat.c','gettext-runtime/intl/gnulib-lib/printf-args.h','gettext-runtime/intl/gnulib-lib/stdint.in.h'},
    'libiconv':{'lib/iconv.c','include/iconv.h.in','srclib/stdint.in.h'}
}
LEX=re.compile(r'/\*[\s\S]*?\*/|//[^\n]*|"(?:\\[\s\S]|[^"\\])*"|\'(?:\\[\s\S]|[^\'\\])*\'')
TOK=re.compile(r'\b(?:u?int(?:[0-9]+|_least[0-9]+|_fast[0-9]+|max|ptr)_t|(?:U?INT(?:[0-9]+|_LEAST[0-9]+|_FAST[0-9]+|MAX|PTR)|SIZE|PTRDIFF|WCHAR|WINT|SIG_ATOMIC)_(?:MIN|MAX|WIDTH|C)|nls_uint32|UINT_MAX_32_BITS|postorder|mark_opt_subexp|regoff_t|Idx|__STDC_VERSION_STDINT_H__)\b')
INC=re.compile(r'^[ \t]*#[ \t]*include[ \t]*[<"](?:stdint|inttypes)\.h[>"]',re.M)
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
            token=re.search(r'(?:stdint|inttypes)\.h',m.group()).group() if pattern is INC else m.group()
            lines.setdefault(n,set()).add(token)
    return [{'line':n,'tokens':sorted(ts)} for n,ts in sorted(lines.items())]
def scan(paths,selected):
    lock=json.loads(LOCK.read_text())
    result={'schema':1,'scope':'Selected source/template lexical inventory only; comments/literals excluded; no active-branch or compilation claims','lock_sha256':sha(LOCK.read_bytes()),'archives':{},'selected_limits':selected}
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
