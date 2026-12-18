"""TC142 native diagnostics use real PP136 and AnkaCC; never host header fallback."""
from __future__ import annotations
import re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
HEADERS=('stddef.h','errno.h','limits.h','anka/locale_types.h','ctype.h','locale.h','wctype.h','wchar.h','langinfo.h')
LIBRARIES=('errno.c','ctype.c','locale.c','wctype.c','multibyte.c')
def preprocess(engine,source):
    members=[(name,(ROOT/'userspace/include'/name).read_bytes()) for name in HEADERS]
    all_members=[('/main.c',source)]+members
    edges=[]
    for name,data in all_members:
        for match in re.finditer(rb'^\s*#\s*include\s*<([^>]+)>',data,re.M):
            target=match[1].decode()
            if target not in HEADERS:raise ValueError('unauthorized TC142 header '+target)
            edge=(name,60,target,target)
            if edge not in edges:edges.append(edge)
    result=engine.run(source,members,bindings=edges)
    if result.status:raise ValueError(('preprocessing',result.status,result.member,result.offset))
    return result.output
