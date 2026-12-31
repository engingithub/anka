"""TC194. Shared guest cases and exact nano expressions on both native emitters."""
import ast
import re
import sys
from pathlib import Path
from anka_regex_audit import Compilers, ROOT, limits, make_bundle, sha
from anka_preprocessing_native import Engine
from test_anka110_c32_runtime import compile_pair, link, require, static_manifest, sections
from test_anka110_goto_runtime import reject
from test_anka110_control_flow import check_protected_control
from test_anka110_main_entry import EntryChecks


def cases():
    src = (ROOT/'src/anka64/userspace_rebuild/callable_conditional_tests.rs').read_text()
    rows = re.findall(r'\("([^"]+)", (\w+), &\[(.*?)\]\),',src)
    require(len(rows)==len(set(r[0] for r in rows))==16,'TC194 inventory')
    for label,outcome,items in rows:
        if label=='nano':
            require(items=='include_bytes!("../../../scripts/fixtures/callable-conditional/probe.c")',items)
            data=[(ROOT/'scripts/fixtures/callable-conditional/probe.c').read_bytes()]
        else:
            data=ast.literal_eval('['+items+']')
        yield label,outcome,data


def native(out,pp,cc,ld):
    out.mkdir()
    for label,outcome,sources in cases():
        images=[]
        for source in sources:
            members,edges,_=make_bundle({'main.c':source},'main.c',dict(include_directories=[],package='tc194'))
            r=pp.run(members.pop('main.c'),members.items(),root='main.c',bindings=edges)
            require(not r.status,(label,r.status))
            if outcome=='CompileReject':
                reject(cc,r.output,label,{9})
                break
            image,_=compile_pair(cc,r.output,label)
            if label=="nano":
                objects,sites=static_manifest(sections(image)[1])
                require(len(objects)==2 and sites,"probe counters")
            else:
                check_protected_control(image)
            images.append(image)
        else:
            link(ld,images,label)
            if label in ('nano','null call'):
                name=label.split()[0]
                (out/(name+'.aom')).write_bytes(images[0])
                (out/(name+'.bin')).write_bytes(ld.link(images,3)[3])
    # Compile the actual imported FILE signatures even when files.c lacks other headers.
    source=b'#include <stdio.h>\nint finish(int close_out,FILE *s){int (*conclude)(FILE *) = (close_out) ? fclose : fflush;return conclude(s);}\nint main(){return 42;}\n'
    members,edges,_=make_bundle({'main.c':source},'main.c',dict(include_directories=[],package='tc194'))
    r=pp.run(members.pop('main.c'),members.items(),root='main.c',bindings=edges)
    require(not r.status,'stdio.h')
    compile_pair(cc,r.output,'target stdio')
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
