"""TC201. Pinned integer conversion calls and nano's parsing helpers."""
import json
from pathlib import Path
import sys

from anka_nano_catalog import sources
from anka_nano_curses import ROOT, project, require, uncomment

FIXTURE = ROOT/'scripts/fixtures/strtol/nano.json'


def inventory():
    recipe, files = sources()
    functions = set('''atoi atol atoll atof strtol strtoul strtoll strtoull strtoimax strtoumax
        strtof strtod strtold wcstol wcstoul wcstoll wcstoull wcstoimax wcstoumax
        wcstof wcstod wcstold scanf fscanf sscanf vscanf vfscanf vsscanf
        parse_num parse_line_column'''.split())
    sites = project(recipe,files,functions,{'ERANGE'},set(),(),
                    r'ENABLE_(LINTER|HISTORIES|NANORC|COLOR)|HAVE_STDLIB_H',{})
    lines = {p:uncomment(files[p]).decode().splitlines() for p in sites['members']}
    sites['references'] = {}
    for group in ('calls','data','inactive'):
        for refs in sites[group].values():
            for ref in refs:
                path,n = ref.split(':')
                sites['references'][ref] = lines[path][int(n)-1].strip()
    for helper in ('parse_num','parse_line_column'):
        refs = sites['calls'][helper]
        declarations = [s for s in refs if sites['references'][s].startswith('bool ')]
        require(len(declarations)==2,helper)
        sites.setdefault('helper_declarations',{})[helper] = declarations
        sites['calls'][helper] = [s for s in refs if s not in declarations]
    sites['checked_functions'] = sorted(functions)
    return sites


if __name__=='__main__':
    sites = inventory()
    require(sites==json.loads(FIXTURE.read_text()),'review numeric dependencies')
    Path(sys.argv[1]).write_bytes(FIXTURE.read_bytes())
    print('TC201 active',dict(sites['calls']),'inactive',dict(sites['inactive']))
