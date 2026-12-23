#!/usr/bin/env python3
"""TC151 lexical source inventory. Pin and existing configurable audit limits first."""
import argparse
import json
from pathlib import Path
import re
from anka_regex_audit import ROOT, limits, read_archive, sha

LOCK=ROOT/'third_party/dependencies.lock.json'
LEX=re.compile(r'/\*[\s\S]*?\*/|//[^\n]*|"(?:\\[\s\S]|[^"\\])*"|\'(?:\\[\s\S]|[^\'\\])*\'')
TOK=re.compile(r'\b(?:countof|_Countof|__countof|__countof__|_gl_verify_is_array)\b')
INC=re.compile(r'^[ \t]*#[ \t]*include[ \t]*[<"]stdcountof\.h[>"]',re.M)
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
            lines.setdefault(n,set()).add('stdcountof.h' if pattern is INC else m.group())
    return [{'line':n,'tokens':sorted(ts)} for n,ts in sorted(lines.items())]
def scan(paths,selected):
    lock=json.loads(LOCK.read_text())
    result={'schema':1,'scope':'lexical, not active PP branches; nano lib/src C/header templates and gettext gnulib stdcountof templates only',
            'lock_sha256':sha(LOCK.read_bytes()),'archives':{},'selected_limits':selected}
    for name,path in paths.items():
        pin=lock['archives'][name]
        if path.stat().st_size != pin['bytes']:
            raise ValueError('archive length pin mismatch: '+name)
        usage={}
        if name=='gettext':
            only={'gettext-runtime/gnulib-lib/stdcountof.in.h','gettext-tools/gnulib-lib/stdcountof.in.h'}
        else:
            only=None
        files=read_archive(path,pin,selected,only=only,usage=usage)
        rows=[]; checked=0
        for file,raw in sorted(files.items()):
            if name=='nano' and (not file.startswith(('lib/','src/')) or not file.endswith(('.c','.h','.in.h'))):
                continue
            checked+=1
            found=hits(raw)
            if found or file.endswith('stdcountof.in.h'):
                rows.append({'file':file,'sha256':sha(raw),'hits':found})
        result['archives'][name]={'filename':pin['archive'],'sha256':pin['sha256'],
                                  'archive_usage':usage,'files_scanned':checked,'matches':rows}
    return result
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--nano-archive',type=Path)
    p.add_argument('--gettext-archive',type=Path)
    p.add_argument('--policy',type=Path,help='existing regex audit configuration; env overrides still apply')
    p.add_argument('--output',type=Path)
    args=p.parse_args()
    paths={name:path for name,path in (('nano',args.nano_archive),('gettext',args.gettext_archive)) if path is not None}
    if not paths: p.error('supply at least one pinned archive')
    result=scan(paths,limits(args.policy))
    raw=json.dumps(result,indent=2,sort_keys=True)+'\n'
    if args.output: args.output.write_text(raw)
    else: print(raw,end='')
if __name__=='__main__': main()
