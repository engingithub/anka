"""TC195. Shared guest cases and exact nano expressions on both native emitters."""
import ast
import re
import sys
from pathlib import Path
from anka_regex_audit import Compilers, ROOT, limits, make_bundle, sha
from anka_preprocessing_native import Engine
from test_anka110_c32_runtime import compile_pair, link, require
from test_anka110_goto_runtime import reject
from test_anka110_main_entry import EntryChecks


def cases():
    src = (ROOT/'src/anka64/userspace_rebuild/command_identity_tests.rs').read_text()
    rows = re.findall(r'\("([^"]+)", (\w+), &\[(.*?)\]\),',src)
    require(len(rows)==len(set(r[0] for r in rows))==12,'TC195 inventory')
    for label,outcome,items in rows:
        if 'include_bytes!' in items:
            names=re.findall(r'include_bytes!\("\.\./\.\./\.\./([\w./-]+)"\)',items)
            require(names and len(names)==items.count('include_bytes!'),items)
            data=[(ROOT/name).read_bytes() for name in names]
        else:
            data=ast.literal_eval('['+items+']')
        yield label,outcome,data


def native(out,pp,cc,ld):
    out.mkdir()
    for label,outcome,sources in cases():
        images=[]
        for source in sources:
            members,edges,_=make_bundle({'main.c':source},'main.c',dict(include_directories=[],package='tc195'))
            r=pp.run(members.pop('main.c'),members.items(),root='main.c',bindings=edges)
            require(not r.status,(label,r.status))
            if outcome=='CompileReject':
                reject(cc,r.output,label,{9})
                break
            image,_=compile_pair(cc,r.output,label)
            images.append(image)
        else:
            link(ld,images,label,reject=outcome=='LinkReject')
            if outcome!='LinkReject':
                for i,image in enumerate(images):
                    (out/f'{label}-{i}.aom').write_bytes(image)
                (out/(label+'.bin')).write_bytes(ld.link(images,3)[3])
    (out/'inputs.sha256').write_text(''.join(f'{sha(p.read_bytes())}  {p.name}\n' for p in sorted(out.iterdir())))


if __name__=='__main__':
    pp=Engine()
    try:
        cc=Compilers(limits())
        try:
            EntryChecks.setUpClass()
            try:
                native(Path(sys.argv[1]),pp,cc,EntryChecks('test_output_capacity_and_unresolved_import_fail_before_output'))
            finally:
                EntryChecks.doClassCleanups()
        finally:
            cc.close()
    finally:
        pp.close()
