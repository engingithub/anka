#!/usr/bin/env python3
"""Pinned lexical Unicode surface inventory (not active configuration or build)."""
import argparse
import json
from pathlib import Path
import re
from anka_regex_audit import ROOT, limits, read_archive, sha
LOCK=ROOT/'third_party/dependencies.lock.json'
NAMES=('nano','gettext','libiconv')
PREFIXES={'nano':('lib/','src/'),'gettext':('gettext-runtime/intl/',),'libiconv':('lib/','include/')}
LEX=re.compile(r'/\*[\s\S]*?\*/|//[^\n]*|"(?:\\[\s\S]|[^"\\])*"|\'(?:\\[\s\S]|[^\'\\])*\'')
TOK=re.compile(r'\b(?:char8_t|char16_t|char32_t|mbstate_t|mbrtoc8|mbrtoc16|mbrtoc32|c8rtomb|c16rtomb|c32rtomb|HAVE_UCHAR_H|HAVE_MBRTOC32|HAVE_C32RTOMB|REPLACE_MBRTOC32|REPLACE_C32RTOMB|GNULIB_MBRTOC32|GNULIB_C32RTOMB|__STDC_UTF_16__|__STDC_UTF_32__|_GL_WCHAR_T_IS_UCS4)\b')
INC=re.compile(r'^[ \t]*#[ \t]*include[ \t]*[<"]uchar\.h[>"]',re.M)
def blank(m):return ''.join('\n' if c=='\n' else ' ' for c in m.group())
def hits(raw):
    source=raw.decode('utf-8',errors='replace')
    code=LEX.sub(blank,source)
    comments=LEX.sub(lambda m:blank(m) if m.group().startswith('/') else m.group(),source)
    lines={}
    for pat,data in ((TOK,code),(INC,comments)):
        for m in pat.finditer(data):
            n=data.count('\n',0,m.start())+1
            lines.setdefault(n,set()).add('uchar.h' if pat is INC else m.group())
    return [{'line':n,'tokens':sorted(ts)} for n,ts in sorted(lines.items())]
def scan(paths,policy):
    lock=json.loads(LOCK.read_text())
    result={'schema':1,'scope':'All .c/.h/.in.h C source and header template members in selected prefixes, lexical across branches; no configuration or build claim','lock_sha256':sha(LOCK.read_bytes()),'limits':policy,'archives':{}}
    cfg=ROOT/'config/nano-target.json'
    features=json.loads(cfg.read_text())['feature_defines']
    profile={k:features[k] for k in ('ENABLE_NLS','ENABLE_UTF8')}
    if set(profile.values())!={'1'}:raise ValueError('NLS and UTF8 must remain selected')
    result['nano_target']={'sha256':sha(cfg.read_bytes()),'features':profile}
    for name,path in paths.items():
        pin=lock['archives'][name]
        if path.stat().st_size!=pin['bytes']:raise ValueError('archive length pin mismatch: '+name)
        usage={}
        files=read_archive(path,pin,policy,usage=usage)
        selected={f:raw for f,raw in files.items() if f.startswith(PREFIXES[name]) and f.endswith(('.c','.h','.h.in'))}
        matches=[]; counts={}
        for f,raw in sorted(selected.items()):
            found=hits(raw)
            if not found:continue
            template=f.endswith(('.in.h','.h.in'))
            matches.append({'file':f,'sha256':sha(raw),'template':template,'hits':found})
            for token in {t for h in found for t in h['tokens']}:
                k='template' if template else 'source'
                counts.setdefault(token,{'source':0,'template':0})[k]+=1
        result['archives'][name]={'filename':pin['archive'],'sha256':pin['sha256'],'archive_usage':usage,'prefixes':PREFIXES[name],'files_scanned':len(selected),'token_file_counts':counts,'matches':matches}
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
