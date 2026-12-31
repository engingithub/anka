"""TC208. Audit chdir calls and the selected nano profile."""
import json
from pathlib import Path
import sys

from anka_nano_catalog import sources
from anka_nano_curses import ROOT, project, require, uncomment

FIXTURE = ROOT/'scripts/fixtures/chdir/nano.json'


def inventory():
    recipe,files = sources()
    functions = {'chdir'}
    modes = set()
    sites = project(recipe,files,functions,modes,set(),(),
                    r'ENABLE_OPERATINGDIR|NANO_TINY|HAVE_CHDIR',{})
    sites['checked'] = sorted(functions | modes)
    sites['expressions'] = {}
    for ref in sites['calls']['chdir']:
        path,line = ref.split(':')
        sites['expressions'][ref] = uncomment(files[path]).decode().splitlines()[int(line)-1].strip()
    return sites


if __name__=='__main__':
    sites = inventory()
    require(sites==json.loads(FIXTURE.read_text()),'review nano chdir sites')
    Path(sys.argv[1]).write_bytes(FIXTURE.read_bytes())
    print('TC208 active',dict(sites['calls']),'inactive',dict(sites['inactive']))
