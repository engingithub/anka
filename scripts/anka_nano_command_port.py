"""TC195. Apply the reviewed command edits on top of the TC193 signal port."""
import json
import os
from pathlib import Path
import re
import runpy
import sys

from anka_nano_curses import ROOT, header, load_profile, limits, make_bundle, read_archive, sha, require, Engine, Compilers
from anka_nano_signal_port import port as signal_port
from anka_nano_commands import FIXTURE

MARKER = b'anka_nano_implant_command'
PROVIDER = ROOT/'userspace/lib/nano_command.c'


def port(files, attempts):
    inventory = json.loads(FIXTURE.read_bytes())
    for path,digest in inventory['members'].items():
        require(sha(files[path])==digest and MARKER not in files[path],path)
    result = dict(files)
    result['src/nano.c'] = signal_port(files['src/nano.c'],attempts)
    def replace(site,old,new):
        path,n = site.split(':')
        lines = result[path].splitlines(keepends=True)
        i = int(n)-1
        require(lines[i].count(old)==1,site)
        lines[i] = lines[i].replace(old,new)
        result[path] = b''.join(lines)
    declaration = b'void implant(const char *string);'
    replace('src/prototypes.h:608',declaration,declaration+b' void '+MARKER+b'(void);')
    for row in inventory['casts']:
        require(row['active'] and row['expression']=='(functionptrtype)implant',row)
        replace(row['site'],row['expression'].encode(),MARKER)
    for row in inventory['null_commands']:
        require(row['active'],row)
        replace(row['site'],b'NULL',b'(functionptrtype)0')
    for row in inventory['direct_calls']:
        path,n = row['site'].split(':')
        require(result[path].splitlines()[int(n)-1]==files[path].splitlines()[int(n)-1],row)
    # TC209. AnkaCC distinguishes the void pointer NULL from a null callback.
    call = b'glob(expanded, GLOB_ERR|GLOB_NOCHECK, NULL, &files)'
    replace('src/rcfile.c:984',call,call.replace(b'NULL',b'0'))
    result['src/revision.h'] = b''
    result['src/anka_nano_command.c'] = PROVIDER.read_bytes()
    return result


def main_port(variant):
    """TC198. Spell out the implicit result of reaching the end of C main."""
    name = 'src/nano.c'
    source = variant[name]
    tail = b'\t\tprocess_a_keystroke();\n\t}\n}\n'
    require(source.endswith(tail) and source.count(b'int main(int argc, char **argv)') == 1,
            'review nano main epilogue')
    return {**variant, name: source[:-2] + b'\treturn 0;\n}\n'}


def main_limits():
    from anka_regex_audit import value_file
    selected = limits()
    # The cumulative nano audit now emits a full module. Preserve explicit
    # audit overrides, even when their arena is too small.
    if not any(k in os.environ for k in ('ANKA_REGEX_AUDIT_CONFIG','ANKA_REGEX_AUDIT_COMPILER_OUTPUT_BYTES')):
        selected['compiler_output_bytes'] = value_file(
            ROOT/'docs/pp136-workspace/nano-main-compiler-run.conf')['application_output_bytes']
    return selected


def audit(out):
    lock = json.loads((ROOT/'third_party/dependencies.lock.json').read_bytes())
    package = lock['packages']['gnu-regex']
    raw = (ROOT/package['build_recipe']).read_bytes()
    require(sha(raw)==package['build_recipe_sha256'],'recipe')
    recipe = json.loads(raw)
    recipe.update(include_directories=['src','lib'])
    pin = lock['archives']['nano']
    archive = ROOT/'third_party/distfiles'/pin['archive']
    if not archive.exists():
        archive = Path.home()/'Downloads'/pin['archive']
    selected = main_limits()
    files = read_archive(Path(os.environ.get('ANKA_NANO_ARCHIVE',archive)).expanduser(),pin,selected)
    policy = Path(os.environ.get('ANKA_NANO_SIGNALS_CONFIG',ROOT/'config/nano-signals.conf'))
    settings = [s for s in policy.read_text().splitlines() if s and not s.startswith('#')]
    require(len(settings)==1 and re.fullmatch(r'work_attempts=[1-9][0-9]*',settings[0]),'signal policy')
    variant = main_port(port(files,int(settings[0].split('=')[1])))
    profile = load_profile(ROOT/'config/nano-target.json')
    pre = ''.join('#define '+k+' '+v+'\n' for k,v in sorted(profile['predefines'].items())).encode()
    origin = runpy.run_path(str(ROOT/'scripts/audit-anka110-regex.py'))['compiler_sites']
    report = dict(changes={p:sha(b) for p,b in variant.items() if files.get(p)!=b},units={})
    pp = Engine()
    try:
        cc = Compilers(selected)
        try:
            for unit in ('nano','prompt','browser','help','rcfile'):
                name = 'src/'+unit+'.c'
                members,edges,_ = make_bundle(variant,name,recipe,header(profile))
                inputs = dict(members, **{'@predefines':pre})
                r = pp.run(members.pop(name),members.items(),root=name,bindings=edges,predefines=pre)
                row = dict(status=r.status,member=r.member,offset=r.offset)
                report['units'][name] = row
                if r.status:
                    print(name,row)
                    require(unit=='rcfile' and r.status==2 and r.member==name,'unexpected PP136 stop')
                    continue
                require(not re.search(rb'\(\s*functionptrtype\s*\)\s*implant',r.output),name)
                require(r.output.count(MARKER)==(3 if unit=='rcfile' else 2),name)
                row['preprocessed'] = sha(r.output)
                rows = cc.compile(r.output)
                origin(rows,r,inputs)
                row['compiler'] = rows
                for key,item in rows.items():
                    pos = item.get('origin') or {}
                    print(name,key,item['status'],pos.get('physical_site'))
                    require(item['category']!='resource',name)
                    if unit=='nano':
                        require(item['status']==0 and item['artifact_bytes']>0 and item['at_end_of_input'],item)
                if unit=='prompt':
                    require(rows['stage3']['status']==0 and rows['stage3']['artifact_bytes']>0,'prompt object')
                for field in ('status','cursor','artifact_sha256'):
                    require(rows['stage3'][field]==rows['abi2'][field],field)
        finally:
            cc.close()
    finally:
        pp.close()
        out.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')


if __name__=='__main__':
    audit(Path(sys.argv[1]))
