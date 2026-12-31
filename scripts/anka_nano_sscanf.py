"""TC210. Audit sscanf calls and the selected nano profile."""
import json
from pathlib import Path
import sys

from anka_nano_catalog import sources
from anka_nano_curses import ROOT, project, require, uncomment

FIXTURE = ROOT/'scripts/fixtures/sscanf/nano.json'


def inventory():
    recipe,files = sources()
    functions = {'sscanf'}
    modes = set()
    sites = project(recipe,files,functions,modes,set(),(),
                    r'ENABLE_NANORC|ENABLE_COLOR|NANO_TINY',{})
    sites['checked'] = sorted(functions | modes)
    sites['expressions'] = {}
    for ref in sites['calls']['sscanf']:
        path,line = ref.split(':')
        sites['expressions'][ref] = uncomment(files[path]).decode().splitlines()[int(line)-1].strip()
    return sites


if __name__=='__main__':
    sites = inventory()
    require(sites==json.loads(FIXTURE.read_text()),'review nano sscanf sites')
    Path(sys.argv[1]).write_bytes(FIXTURE.read_bytes())
    print('TC210 active',dict(sites['calls']),'inactive',dict(sites['inactive']))
