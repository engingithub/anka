"""Selected compiler policy for native diagnostics; Rust remains authoritative."""
import os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def bootstrap_capacity(policy):
    # BT121 version 2, identical to BootstrapTables::structured_capacity.
    f, r, a, l, e = (policy['bootstrap_'+key] for key in
                     ('functions', 'fixups', 'aliases', 'locals', 'enums'))
    if not all(1 <= n <= 4096 for n in (f, r, a, l, e)):
        raise ValueError('bootstrap counts must fit the 1..4096 encoding')
    size = (128 + 144*f + 32*r + 48*a + 40*l + 40*e + 4095) & ~4095
    limit = policy['bootstrap_table_bytes']
    if limit % 4096 or not size <= limit <= 0x1000000:
        raise ValueError(f'bootstrap_table_bytes={limit}, need {size} bytes in a page-aligned reservation')
    return size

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
    bootstrap_capacity(result)
    return result
