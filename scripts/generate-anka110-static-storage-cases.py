#!/usr/bin/env python3
"""Keep laptop guest source cases byte-identical to the reviewed TC140 contract."""
import json
from pathlib import Path
import argparse
root=Path(__file__).resolve().parents[1]
rows=json.loads((root/'docs/STATIC_STORAGE_SOURCE_CASES.json').read_text())['cases']
out=['// Generated from docs/STATIC_STORAGE_SOURCE_CASES.json. Do not edit by hand.\n',
     'pub(crate) struct Case { pub label:&\'static str, pub modules:&\'static [&\'static [u8]], pub outcome:u8 }\n',
     'pub(crate) const CASES:&[Case]=&[\n']
for row in rows:
    outcome={'accept':0,'reject':1,'reject_at_link':2}[row['expected']['compile']]
    sources=','.join('b'+json.dumps(s,ensure_ascii=True) for s in row['modules'].values())
    out.append('    Case{label:'+json.dumps(row['id'])+',modules:&['+sources+'],outcome:'+str(outcome)+'},\n')
out.append('];\n');text=''.join(out)
p=root/'src/anka64/userspace_rebuild/static_storage_cases.rs'
a=argparse.ArgumentParser();a.add_argument('--check',action='store_true');args=a.parse_args()
if args.check:
    if not p.exists() or p.read_text()!=text:raise SystemExit('TC140 guest cases are stale')
else:p.write_text(text)
