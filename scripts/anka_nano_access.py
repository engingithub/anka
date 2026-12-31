"""TC203. Audit access modes and the selected nano profile."""
import json
from pathlib import Path
import sys

from anka_nano_catalog import sources
from anka_nano_curses import ROOT, project, require, uncomment

FIXTURE = ROOT/'scripts/fixtures/access/nano.json'


def inventory():
    recipe,files = sources()
    functions = {'access','faccessat','euidaccess','eaccess'}
    modes = {'R_OK','W_OK','X_OK','F_OK'}
    sites = project(recipe,files,functions,modes,set(),(),
                    r'ENABLE_(NANORC|LOCKING|BACKUP)|NANO_TINY|HAVE_ACCESS',{})
    sites['checked'] = sorted(functions | modes)
    sites['expressions'] = {}
    for ref in sites['calls']['access']:
        path,line = ref.split(':')
        sites['expressions'][ref] = uncomment(files[path]).decode().splitlines()[int(line)-1].strip()
    return sites


if __name__=='__main__':
    sites = inventory()
    require(sites==json.loads(FIXTURE.read_text()),'review nano access sites')
    Path(sys.argv[1]).write_bytes(FIXTURE.read_bytes())
    print('TC203 active',dict(sites['calls']),'inactive',dict(sites['inactive']))
