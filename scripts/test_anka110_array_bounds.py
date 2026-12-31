"""TC197. Shared guest cases and exact nano expressions on both native emitters."""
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
    src = (ROOT/'src/anka64/userspace_rebuild/array_bounds_tests.rs').read_text()
    rows = re.findall(r'\("([^"]+)", (\w+), &\[(.*?)\]\),',src)
    require(len(rows)==len(set(r[0] for r in rows))==25,'TC197/TC200 inventory')
    for label,outcome,items in rows:
        if label=='nano':
            require(items=='include_bytes!("../../../scripts/fixtures/array-bounds/probe.c")',items)
            data=[(ROOT/'scripts/fixtures/array-bounds/probe.c').read_bytes()]
        else:
            data=ast.literal_eval('['+items+']')
        yield label,outcome,data


def native(out,pp,cc,ld):
    out.mkdir()
    for label,outcome,sources in cases():
        images=[]
        for source in sources:
            members,edges,_=make_bundle({'main.c':source},'main.c',dict(include_directories=[],package='tc197'))
            r=pp.run(members.pop('main.c'),members.items(),root='main.c',bindings=edges)
            require(not r.status,(label,r.status))
            if outcome=='CompileReject':
                reject(cc,r.output,label,{'incomplete':{33},'missing':{9},'runtime':{33},'division':{33},'zero':{13},'scalar index':{9},'bitfield':{9},
                        'bad width':{13},'bad division':{33},'duplicate':{10},
                        'tag definition':{10},'named operand':{10}}[label])
                break
            image,_=compile_pair(cc,r.output,label)
            # A literal bound must produce identical code, frame and relocation data.
            size={'nano':4,'local':7,'unevaluated':4,'matrix':3,'global':5,
                  'shadow':3,'single':1,'literal':16,'outside':4,
                  'anonymous':16,'verify':8,'nested':16,'rollback':9}[label]
            literal,n=re.subn(rb'\[sizeof.+?\](?=;)',f'[{size}]'.encode(),r.output)
            require(n==(2 if label=='nano' else 1),(label,n))
            reference,_=compile_pair(cc,literal,label+' literal')
            require(image==reference,label+' changed artifact')
            print('Accepted',label,len(image))
            images.append(image)
        else:
            link(ld,images,label)
            if label in ('nano','outside'):
                name=label.split()[0]
                (out/(name+'.aom')).write_bytes(images[0])
                (out/(name+'.bin')).write_bytes(ld.link(images,3)[3])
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
