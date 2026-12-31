"""TC196 nano message catalog inventory under the pinned target profile."""
import json
import os
from pathlib import Path
import re
import sys
from anka_nano_curses import project, ROOT, read_archive, limits, sha, require, uncomment

FIXTURE = ROOT/'scripts/fixtures/nano-catalog/nano.json'


def sources():
    lock = json.loads((ROOT/'third_party/dependencies.lock.json').read_bytes())
    package = lock['packages']['gnu-regex']
    raw = (ROOT/package['build_recipe']).read_bytes()
    require(sha(raw)==package['build_recipe_sha256'], 'recipe')
    pin = lock['archives']['nano']
    archive = ROOT/'third_party/distfiles'/pin['archive']
    if not archive.exists():
        archive = Path.home()/'Downloads'/pin['archive']
    files = read_archive(Path(os.environ.get('ANKA_NANO_ARCHIVE',archive)),pin,limits())
    recipe = json.loads(raw)
    return recipe,files


def inventory():
    from anka_gettext_catalog import admit,policy
    recipe,files=sources()
    api=set('_ N_ P_ gettext_noop gettext dgettext dcgettext ngettext dngettext dcngettext textdomain bindtextdomain bind_textdomain_codeset setlocale nl_langinfo catopen catgets catclose'.split())
    data=set('LOCALEDIR LC_ALL LC_MESSAGES LC_CTYPE CODESET'.split())
    switches={}
    for name in ('fcntl','signal'):
        switches.update(re.findall(r'^#define (F_GETFL|F_SETFL|SIG\w+|SA_\w+) (\d+)$',
                                   (ROOT/f'userspace/include/{name}.h').read_text(),re.M))
    sites=project(recipe,files,api,data,set(),(),r'NLS|LIBINTL|LOCALE|LANGINFO',switches)
    for group in ('calls','inactive'):
        for name,refs in list(sites[group].items()):
            uses=[x for x in refs if not x.startswith('src/definitions.h:')]
            if uses:
                sites[group][name]=uses
            else:
                del sites[group][name]
    sites['macros']={str(i):s for i,s in enumerate(files['src/definitions.h'].decode().splitlines(),1)
                     if i in (77,79,80,86,87)}
    sites['catalogs']={}
    for path,raw in sorted(files.items()):
        if path.startswith('po/') and path.endswith('.gmo'):
            row=dict(bytes=len(raw),sha256=sha(raw))
            try:
                lang,rule,n=admit(raw,dict(policy()))
                row.update(language=lang,rule=rule,records=n)
            except ValueError as e:
                row.update(refused=str(e))
            sites['catalogs'][path]=row
    return sites


def pack(languages):
    """Select exact admitted members of the pinned release, in language order."""
    from anka_gettext_catalog import generate,policy
    selected=policy()
    require(0<len(languages)<=selected['catalogs'],'catalog count')
    records=json.loads(FIXTURE.read_bytes())['catalogs']
    _,files=sources()
    items=[]
    for lang in languages:
        eligible=[path for path,r in records.items() if r.get('language')==lang]
        require(len(eligible)==1,'missing or ambiguous language '+lang)
        path=eligible[0]
        require(sha(files[path])==records[path]['sha256'],path)
        items.append(('nano',files[path]))
    return generate(items,selected)


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('inventory',type=Path)
    parser.add_argument('--pack',type=Path)
    parser.add_argument('--language',action='append',default=[])
    args=parser.parse_args()
    result=inventory()
    require(result==json.loads(FIXTURE.read_text()),'review catalog inventory')
    print('TC196 selected', {k:len(v) for k,v in result['calls'].items()})
    require(bool(args.pack)==bool(args.language),'select both --pack and --language')
    if args.pack:
        require(args.pack.resolve()!=args.inventory.resolve(),'output alias')
        source,receipt=pack(args.language)
        args.pack.write_bytes(source)
        print(json.dumps(receipt,indent=2))
    args.inventory.write_bytes(FIXTURE.read_bytes())
