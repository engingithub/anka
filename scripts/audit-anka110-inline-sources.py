#!/usr/bin/env python3
"""Revalidate the seven exact active first-diagnostic sites from the pinned audit.

No archive extraction to disk, networking, C compilation, or lexical claims
about inactive branches. Archive limits use the existing regex audit policy.
"""
import argparse
import json
from pathlib import Path
import re
from anka_regex_audit import ROOT, limits, read_archive, sha
LOCK=ROOT/'third_party/dependencies.lock.json'
AUDIT=ROOT/'docs/POST_TC156_DEPENDENCY_AUDIT.json'
CONTROL=ROOT/'docs/POST_TC156_DEPENDENCY_AUDIT_INLINE_CONTROLS.json'
PROVENANCE=ROOT/'docs/POST_TC156_DEPENDENCY_AUDIT_PROVENANCE.json'
def sites(audit):
    found=[]
    for package,record in sorted(audit['packages'].items()):
        for row in record['rows']:
            paths=row.get('compiler') or {}
            if not isinstance(paths,dict):continue
            c=[paths.get(path) or {} for path in ('stage3','abi2')]
            origins=[x.get('origin') or {} for x in c]
            if not all(x.get('status')==10 and not x.get('emitted') for x in c):continue
            if not all(re.search(r'\binline\b',x.get('physical_site',{}).get('text','')) for x in origins):continue
            if origins[0]!=origins[1] or c[0]['cursor']!=c[1]['cursor']:raise ValueError('producer origins disagree')
            if row['preprocessing']['status']!=0:raise ValueError('preprocessing not successful')
            origin=origins[0]
            found.append({'package':package,'unit':row['file'],'member':origin['member'],'line':origin['physical_line'],'text':origin['physical_site']['text'],'cursor':c[0]['cursor'],'status':[10,10],'preprocessed_sha256':row.get('preprocessed_sha256')})
    return found
def scan(paths,policy):
    lock=json.loads(LOCK.read_text())
    audit=json.loads(AUDIT.read_text())
    prov=json.loads(PROVENANCE.read_text())
    if sha(AUDIT.read_bytes())!=prov['raw_audit_sha256'] or sha(CONTROL.read_bytes())!=prov['inline_controls_sha256']:raise ValueError('historical evidence drift')
    if audit['archives']!=lock['archives']:raise ValueError('archive lock drift')
    records=sites(audit)
    if len(records)!=7:raise ValueError('unexpected historical active site count')
    names={'gnu-regex':'nano','gnu-gettext':'gettext'}
    required={n:set() for n in lock['archives']}
    for r in records: required[names[r['package']]].add(r['member'])
    archives={}
    for name,pin in lock['archives'].items():
        path=Path(paths[name])
        if path.stat().st_size>policy['archive_bytes']:raise ValueError('archive_bytes policy refuses '+name)
        if path.stat().st_size!=pin['bytes']:raise ValueError('length pin mismatch '+name)
        usage={}
        members=read_archive(path,pin,policy,only=required[name],usage=usage)
        for r in records:
            if names[r['package']]==name:
                raw=members[r['member']]
                if raw.decode('utf-8').splitlines()[r['line']-1].strip()!=r['text'].strip():raise ValueError('physical source line mismatch')
                r['member_sha256']=sha(raw)
        archives[name]={'sha256':pin['sha256'],'usage':usage}
    return {'schema':1,'scope':'Exact previously reached PP136/Stage-3/ABI-2 first-diagnostic sites; not an exhaustive inline-token inventory or a new compiler audit','audit_sha256':sha(AUDIT.read_bytes()),'control_sha256':sha(CONTROL.read_bytes()),'lock_sha256':sha(LOCK.read_bytes()),'limits':policy,'archives':archives,'sites':records}
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('nano','gettext','libiconv'):p.add_argument('--'+n+'-archive',required=True,type=Path)
    p.add_argument('--policy',type=Path);p.add_argument('--output',type=Path)
    args=p.parse_args()
    result=scan({n:getattr(args,n+'_archive') for n in ('nano','gettext','libiconv')},limits(args.policy))
    raw=json.dumps(result,indent=2,sort_keys=True)+'\n'
    if args.output:args.output.write_text(raw)
    else:print(raw,end='')
if __name__=='__main__':main()
