"""Actual selected PP136 and AnkaCC native diagnostic bundle for TC154."""
import ctypes,re
from pathlib import Path
from anka_regex_audit import ROOT
from anka_unions_locale_native import HEADERS as TC142_HEADERS
HEADERS=TC142_HEADERS+('uchar.h','stdint.h')
LIBRARIES=('userspace/lib/uchar.c','userspace/lib/multibyte.c','userspace/lib/locale.c','userspace/lib/errno.c')
PROBE='userspace/bin/uchar_probe.c'
CASES=(PROBE,)+tuple('scripts/fixtures/uchar/'+p for p in (
    'input-cell.c','output-cell.c','short-scalar.c','short-encode.c','readonly-encode.c','stale-input.c','overlap-state.c','readonly-state.c','one-past-input.c','overlap-encode.c','short-state.c'))
def pp_run(engine,source,deny=None,**kw):
    if isinstance(source,str):source=source.encode()
    if not source.endswith(b'\n'):source+=b'\n'
    headers=[(n,(ROOT/'userspace/include'/n).read_bytes()) for n in HEADERS]
    edges=[]
    for req,data in [('/main.c',source),*headers]:
        for t in re.findall(rb'^\s*#\s*include\s*<([^>]+)>',data,re.M):
            name=t.decode()
            if name not in HEADERS:raise ValueError('unreviewed TC154 header '+name)
            edge=(req,60,name,name)
            if name!=deny and edge not in edges:edges.append(edge)
    return engine.run(source,headers,bindings=edges,**kw)
def images(engine,cc,source,reject=False):
    r=pp_run(engine,source)
    if r.status:raise ValueError(('PP136',r.status,r.offset))
    rows=cc.compile(r.output)
    if reject:
        if not all(v['status'] and not v['emitted'] for v in rows.values()):raise ValueError(('expected refusal',source,rows))
        return None,rows
    if any(v['status'] for v in rows.values()):raise ValueError(('compiler refusal',source,rows))
    n=rows['stage3']['artifact_bytes'];buf=ctypes.create_string_buffer(n)
    cc.stage.lib.tc_copy(buf,n)
    status,image=cc.abi.compile(r.output,cc.selected['compiler_output_bytes'])
    if status or image!=buf.raw:raise ValueError(('compiler mismatch',status,len(image),n))
    return image,rows
