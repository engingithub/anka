#!/usr/bin/env python3
"""Lexical inventory of exact pinned selected sources; no preprocessing, build or network."""
import argparse, hashlib, io, json, re, tarfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
LOCK=ROOT/'third_party/dependencies.lock.json'
PACKAGES=('gnu-regex','gnu-gettext','gnu-libiconv','gnu-unicode')
INVENTORY=ROOT/'docs/SIGNAL_ADAPTER_SOURCE_INVENTORY.json'
# Strings, chars and comments, keeping line geometry. Include edges are
# recognized separately from comment-stripped text.
LEX=re.compile(r'/\*[\s\S]*?\*/|//[^\n]*|"(?:\\[\s\S]|[^"\\])*"|\'(?:\\[\s\S]|[^\'\\])*\'')
TOK=re.compile(r'\b(?:sigaction|sigprocmask|sigfillset|sigemptyset|sigaddset|sigdelset|sigismember|sig_atomic_t|sigset_t|siginfo_t|raise|kill|sigsuspend|sigwait|sigwaitinfo|sigtimedwait|sigpending|alarm|pthread_sigmask|SIG[A-Z0-9_]+|SA_[A-Z_]+)\b|\bsignal(?=\s*\()')
INC=re.compile(r'^[ \t]*#[ \t]*include[ \t]*[<"]signal\.h[>"]',re.M)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def blank(m):return ''.join('\n' if c=='\n' else ' ' for c in m.group())
def hits(data):
    text=data.decode('utf-8',errors='replace')
    comments=LEX.sub(lambda m:blank(m) if m.group().startswith(('/',)) else m.group(),text)
    code=LEX.sub(blank,text)
    found={}
    for pattern,src in ((TOK,code),(INC,comments)):
        for m in pattern.finditer(src):
            token='signal.h' if pattern is INC else m.group()
            found.setdefault(src.count('\n',0,m.start())+1,set()).add(token)
    return [{'line':line,'tokens':sorted(tokens)} for line,tokens in sorted(found.items())]
def scan(archives):
    lock=json.loads(LOCK.read_text()); result={'schema':1,'scope':'selected recipe C sources and included implementation files; nano editor units and all src headers; lexical, not active configuration or exhaustive transitive headers',
        'lock_sha256':sha(LOCK.read_bytes()),'archives':{},'recipes':{},'files':{}}
    wanted={k:{} for k in lock['archives']}
    def request(arc,scope,item):
        name=item['file'];entry=wanted[arc].setdefault(name,{'scopes':[],'sha256':item['sha256']})
        if entry['sha256']!=item['sha256']:raise ValueError('conflicting pin: '+name)
        entry['scopes'].append(scope)
    def store(arc,name,raw,entry):
        digest=sha(raw)
        if entry.get('sha256',digest)!=digest:raise ValueError('source hash mismatch: '+name)
        result['files'][arc+':'+name]={'sha256':digest,'scopes':sorted(set(entry['scopes'])),'hits':hits(raw)}
    for package in PACKAGES:
        recipe=ROOT/lock['packages'][package]['build_recipe']
        raw=recipe.read_bytes()
        if sha(raw)!=lock['packages'][package]['build_recipe_sha256']:raise ValueError('recipe hash mismatch: '+package)
        result['recipes'][package]=sha(raw)
        p=json.loads(raw)
        for item in p['translation_units']+p.get('included_implementation_files',[]):
            if package=='gnu-unicode':
                store('anka-port',item['file'],(ROOT/item['file']).read_bytes(),{'scopes':[package],'sha256':item['sha256']})
            else:request(p['archive'],package,item)
        for item in p.get('nano_header_probe_units',[]):request(p['archive'],'nano-editor',item)
    for arc,meta in lock['archives'].items():
        path=archives[arc]
        with path.open('rb') as stream:raw=stream.read(meta['bytes']+1)
        if len(raw)!=meta['bytes'] or sha(raw)!=meta['sha256']:raise ValueError('archive pin mismatch: '+arc)
        result['archives'][arc]={'filename':meta['archive'],'sha256':meta['sha256']}
        prefix=meta['root']+'/'
        seen=set()
        with tarfile.open(fileobj=io.BytesIO(raw),mode='r|*') as tar:
            for member in tar:
                if not member.isfile() or not member.name.startswith(prefix):continue
                name=member.name[len(prefix):]
                entry=wanted[arc].get(name)
                if arc=='nano' and re.fullmatch(r'src/[^/]+\.h',name):
                    entry=entry or {'scopes':['nano-header']}
                if entry is None:continue
                if name in seen:raise ValueError('duplicate archive member: '+name)
                seen.add(name)
                store(arc,name,tar.extractfile(member).read(),entry)
        if set(wanted[arc])-seen:raise ValueError('missing pinned sources: '+str(sorted(set(wanted[arc])-seen)))
    return result
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for arc in ('nano','gettext','libiconv'):
        meta=json.loads(LOCK.read_text())['archives'][arc]
        parser.add_argument('--'+arc+'-archive',type=Path,default=ROOT/'third_party/distfiles'/meta['archive'])
    parser.add_argument('--check',action='store_true');args=parser.parse_args()
    result=scan({key:getattr(args,key+'_archive') for key in ('nano','gettext','libiconv')})
    content=json.dumps(result,indent=2,sort_keys=True)+'\n'
    if args.check:
        if INVENTORY.read_text()!=content:raise SystemExit('source inventory drift')
    else:INVENTORY.write_text(content)
    files=result['files'];matched={name:row['hits'] for name,row in files.items() if row['hits']}
    print(f'{len(files)} pinned files scanned; {len(matched)} files with lexical hits')
    for name,found in matched.items():print(name,', '.join(sorted({t for h in found for t in h['tokens']})))
if __name__=='__main__':main()
