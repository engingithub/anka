"""TC204. Audit path component calls and the selected nano profile."""
import json
from pathlib import Path
import sys

from anka_nano_catalog import sources
from anka_nano_curses import ROOT, project, require, uncomment

FIXTURE = ROOT/'scripts/fixtures/libgen/nano.json'


def inventory():
    recipe,files = sources()
    functions = {'basename','dirname','__xpg_basename'}
    sites = project(recipe,files,functions,set(),set(),(),
                    r'NANO_TINY|HAVE_LIBGEN_H',{})
    sites['checked'] = sorted(functions)
    lines = uncomment(files['src/files.c']).decode().splitlines()
    sites['ownership'] = {str(i):lines[i-1].strip() for i in
                          (238,239,244,245,246,247,345,346,351,360,368,371,377)}
    return sites


if __name__=='__main__':
    sites = inventory()
    require(sites==json.loads(FIXTURE.read_text()),'review nano libgen sites')
    Path(sys.argv[1]).write_bytes(FIXTURE.read_bytes())
    print('TC204 active',dict(sites['calls']),'inactive',dict(sites['inactive']))
