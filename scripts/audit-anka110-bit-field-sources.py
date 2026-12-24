#!/usr/bin/env python3
"""Pin lexical scalar bit-field candidates in dependency C sources, not a parser."""
import argparse
import json
from pathlib import Path
import re
from anka_regex_audit import ROOT, limits, read_archive, sha
LOCK=ROOT/'third_party/dependencies.lock.json'
NAMES=('nano','gettext','libiconv')
PREFIXES={'nano':('lib/','src/'),'gettext':('gettext-runtime/','gettext-tools/','gnulib-local/'),'libiconv':('lib/','include/')}
LEX=re.compile(r'/\*[\s\S]*?\*/|//[^\n]*|"(?:\\[\s\S]|[^"\\])*"|\'(?:\\[\s\S]|[^\'\\])*\'')
TYPE=r'(?:unsigned(?:\s+(?:char|short(?:\s+int)?|int|long(?:\s+long)?(?:\s+int)?))?|signed(?:\s+(?:char|short(?:\s+int)?|int|long(?:\s+long)?(?:\s+int)?))?|int|char|short(?:\s+int)?|long(?:\s+long)?(?:\s+int)?|_Bool|bool|enum\s+\w+|\w+_t)'
DECL=re.compile(r'(?:(?<=\{)|(?<=;)|(?<=\n)|\A)[ \t]*(?P<type>(?:(?:const|volatile)\s+)*'+TYPE+r')\b(?:\s+(?P<name>[A-Za-z_]\w*(?:\s*\(\s*\w+\s*\))?))?\s*:\s*(?P<width>[^;{}\n]+?)\s*(?=;)',re.M)
def blank(m):return ''.join('\n' if c=='\n' else ' ' for c in m.group())
def hits(raw):
    code=LEX.sub(blank,raw.decode('utf-8',errors='replace'))
    out=[]
    for m in DECL.finditer(code):
        ty=' '.join(m.group('type').split())
        name=' '.join((m.group('name') or '').split())
        width=' '.join(m.group('width').split())
        # This inventory tracks simple declarations only. Exclude label-like
        # syntax and unresolved comma declarators; a compiler must parse them.
        if not width or ',' in width or '?' in width or ':' in width:continue
        if not name and not width.isdigit():continue
        line=code.count('\n',0,m.start('type'))+1
        out.append({'line':line,'type':ty,'name':name,'width':width})
    return out
def scan(paths,policy):
    lock=json.loads(LOCK.read_text())
    result={'schema':1,'scope':'Lexical candidate declarations across conditional branches in selected source/header prefixes; not complete C parsing or effective translation-unit inventory','lock_sha256':sha(LOCK.read_bytes()),'limits':policy,'archives':{}}
    for name,path in paths.items():
        pin=lock['archives'][name]
        if path.stat().st_size!=pin['bytes']:raise ValueError('archive length pin mismatch: '+name)
        usage={}
        files=read_archive(path,pin,policy,usage=usage)
        selected={f:raw for f,raw in files.items() if f.startswith(PREFIXES[name]) and f.endswith(('.c','.h','.h.in'))}
        matches=[{'file':f,'sha256':sha(raw),'hits':found} for f,raw in sorted(selected.items()) if (found:=hits(raw))]
        result['archives'][name]={'filename':pin['archive'],'sha256':pin['sha256'],'archive_usage':usage,'prefixes':PREFIXES[name],'files_scanned':len(selected),'candidates':sum(len(r['hits']) for r in matches),'matches':matches}
        del files,selected
    return result
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in NAMES:p.add_argument('--'+n+'-archive',type=Path,required=True)
    p.add_argument('--policy',type=Path);p.add_argument('--output',type=Path)
    a=p.parse_args()
    result=scan({n:getattr(a,n+'_archive') for n in NAMES},limits(a.policy))
    raw=json.dumps(result,indent=2,sort_keys=True)+'\n'
    if a.output:a.output.write_text(raw)
    else:print(raw,end='')
if __name__=='__main__':main()
