"""TC207. Audit realpath calls and the selected nano profile."""
import json
from pathlib import Path
import sys

from anka_nano_catalog import sources
from anka_nano_curses import ROOT, project, require, uncomment

FIXTURE = ROOT/'scripts/fixtures/realpath/nano.json'


def inventory():
    recipe,files = sources()
    functions = {'realpath'}
    modes = set()
    sites = project(recipe,files,functions,modes,set(),(),
                    r'ENABLE_(BROWSER|LOCKING)|NANO_TINY|HAVE_REALPATH',{})
    sites['checked'] = sorted(functions | modes)
    sites['expressions'] = {}
    for ref in sites['calls']['realpath']:
        path,line = ref.split(':')
        sites['expressions'][ref] = uncomment(files[path]).decode().splitlines()[int(line)-1].strip()
    return sites


if __name__=='__main__':
    sites = inventory()
    require(sites==json.loads(FIXTURE.read_text()),'review nano realpath sites')
    Path(sys.argv[1]).write_bytes(FIXTURE.read_bytes())
    print('TC207 active',dict(sites['calls']),'inactive',dict(sites['inactive']))
