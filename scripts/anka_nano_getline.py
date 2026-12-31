"""TC202. Audit caller ownership, delimiter handling and the selected nano profile."""
import json
from pathlib import Path
import sys

from anka_nano_catalog import sources
from anka_nano_curses import ROOT, project, require, uncomment

FIXTURE = ROOT/'scripts/fixtures/getline/nano.json'


def inventory():
    recipe,files = sources()
    functions = {'getline','getdelim'}
    sites = project(recipe,files,functions,set(),set(),(),
                    r'ENABLE_(HISTORIES|NANORC)|HAVE_(GETLINE|GETDELIM)',{})
    sites['checked'] = sorted(functions)
    sites['buffers'] = {}
    for unit,line,first,last,buf,stream in [
            ('history',280,274,295,'stanza','histories'),
            ('history',416,409,455,'phrase','registry'),
            ('rcfile',1385,1381,1685,'buffer','rcstream')]:
        path = 'src/'+unit+'.c'
        ref = f'{path}:{line}'
        source = uncomment(files[path]).decode().splitlines()
        require(ref in sites['calls']['getline'] and
                f'char *{buf} = NULL;' in source[first-1] and
                f'free({buf});' in source[last-1],ref)
        sites['buffers'][ref] = {str(i):source[i-1].strip() for i in range(first,last+1)
            if i in (first,line,last) or any(s in source[i-1] for s in
                ('size_t dummy =','size_t size =',f'fclose({stream})','recode_NUL_to_LF(',
                 'stanza[--read]', 'buffer[length - 1]', 'buffer[--length]'))}
    return sites


if __name__=='__main__':
    sites = inventory()
    require(sites==json.loads(FIXTURE.read_text()),'review nano line-reader sites')
    Path(sys.argv[1]).write_bytes(FIXTURE.read_bytes())
    print('TC202 active',dict(sites['calls']),'inactive',dict(sites['inactive']))
