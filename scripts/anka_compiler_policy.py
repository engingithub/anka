"""Selected compiler policy for native diagnostics; Rust remains authoritative."""
import os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def selected():
    default=ROOT/'config/compiler-run.conf'
    expected={line.split('=',1)[0] for line in default.read_text().splitlines() if line and not line.startswith('#')}
    value=os.environ.get('ANKA_COMPILER_RUN_CONFIG',str(default))
    if not value:raise ValueError('ANKA_COMPILER_RUN_CONFIG must name a file')
    result={}
    for line in Path(value).read_text().splitlines():
        if not line or line.startswith('#'):continue
        key,sep,n=line.partition('=')
        if not sep or key not in expected or key in result or not n.isascii() or not n.isdecimal():
            raise ValueError('invalid compiler policy entry '+line)
        result[key]=int(n)
    if set(result)!=expected or result['version']!=5 or any(n<=0 or n>(1<<63)-1 for n in result.values()):
        raise ValueError('complete positive compiler policy version 5 required')
    return result
