"""Pinned source diagnostics; never substitutes host headers or execution for Anka.

The unchanged PP136 and AnkaCC sources run through the existing native adapters.
The adapters themselves use the host C compiler. Target/library C is only ever
input to AnkaCC. Incomplete configuration and missing headers stop full units.
"""
import ctypes
import hashlib
import json
import math
import os
from pathlib import Path, PurePosixPath
import posixpath
import re
import shlex
import subprocess
import tarfile
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def dump(path, data):
    Path(path).write_text(json.dumps(data, indent=2, sort_keys=True) + '\n')


def value_file(path):
    result = {}
    for line in Path(path).read_text().splitlines():
        line = line.split('#', 1)[0].strip()
        if not line: continue
        key, value = line.split('=')
        if key in result or not value.isascii() or not value.isdecimal() or not 0 < int(value) <= (1<<63)-1:
            raise ValueError('invalid policy key/value: '+key)
        result[key] = int(value)
    return result


def selected_policy(environment, filename):
    baseline = value_file(ROOT/'config'/filename)
    current = value_file(os.environ.get(environment,ROOT/'config'/filename))
    if set(current)!=set(baseline) or current['version']!=baseline['version']:
        raise ValueError('incomplete or unknown '+filename+' profile')
    return current


def limits(path=None):
    default = json.loads((ROOT / 'config/regex-audit.json').read_text())
    selected = json.loads(Path(path or os.environ.get('ANKA_REGEX_AUDIT_CONFIG',
                          ROOT / 'config/regex-audit.json')).read_text())
    if set(selected) != set(default) or selected['schema'] != 1:
        raise ValueError('unknown or incomplete regex audit policy')
    for key in default:
        if key in ('schema', 'note'):
            continue
        env = 'ANKA_REGEX_AUDIT_' + key.upper()
        if env in os.environ:
            if not os.environ[env].isascii() or not os.environ[env].isdecimal():
                raise ValueError(env + ' must be positive decimal')
            selected[key] = int(os.environ[env])
        n = selected[key]
        if type(n) is not int or not 0 < n <= (1 << 63) - 1:
            raise ValueError(key + ' must be a positive signed-64-bit integer')
    for key in ('compiler_output_bytes', 'native_memory_bytes', 'abi_workspace_bytes'):
        if selected[key] % 4096:
            raise ValueError(key + ' must be page aligned')
    return selected


def read_archive(path, pin, selected, *, only=None):
    path = Path(path)
    if path.stat().st_size > selected['archive_bytes']:
        raise ValueError('archive_bytes policy refuses ' + path.name)
    payload = path.read_bytes()
    if sha(payload) != pin['sha256']:
        raise ValueError('archive SHA-256 mismatch: ' + path.name)
    files, total, count, seen = {}, 0, 0, set()
    with tarfile.open(path) as archive:
        for item in archive:
            count += 1
            name = PurePosixPath(item.name)
            if name.is_absolute() or '..' in name.parts or name.parts[0] != pin['root']:
                raise ValueError('unsafe archive member: ' + item.name)
            if count > selected['archive_members']:
                raise ValueError('archive_members policy exceeded')
            if not item.isfile():
                # No extraction or dereferencing of archive symlinks.
                continue
            total += item.size
            if total > selected['expanded_bytes']:
                raise ValueError('expanded_bytes policy exceeded')
            relative = str(PurePosixPath(*name.parts[1:]))
            if relative in seen:
                raise ValueError('duplicate archive file: ' + relative)
            seen.add(relative)
            if only is None or relative in only:
                files[relative] = archive.extractfile(item).read()
    if only is not None and set(only)-files.keys():
        raise ValueError('missing pinned archive members: '+','.join(sorted(set(only)-files.keys())))
    return files


def acquire(pin, cache, selected, fetch=False):
    path = Path(cache) / pin['archive']
    if path.exists():
        return path
    if not fetch:
        raise ValueError('missing pinned archive: ' + str(path) + '; supply it or use --fetch')
    path.parent.mkdir(parents=True, exist_ok=True)
    # Verification occurs before publishing the cache entry; failures leave none.
    with urlopen(pin['url'], timeout=selected['download_timeout_seconds']) as response:
        data = response.read(selected['archive_bytes'] + 1)
    if len(data) > selected['archive_bytes']:
        raise ValueError('download exceeds archive_bytes')
    if sha(data) != pin['sha256']:
        raise ValueError('download SHA-256 mismatch: ' + pin['archive'])
    with path.open('xb') as output:
        output.write(data)
    return path


def uncomment(data):
    """Preserve physical lines/byte positions while masking C comments."""
    out = bytearray(data)
    i, state = 0, 'code'
    while i < len(data):
        c = data[i]
        if state == 'block':
            if data[i:i+2] == b'*/':
                out[i:i+2] = b'  '; i += 2; state = 'code'; continue
            if c not in (10, 13): out[i] = 32
        elif state == 'line':
            if c == 10: state = 'code'
            elif c != 13: out[i] = 32
        elif state in ('string', 'char'):
            if c == 92: i += 2; continue
            if c == (34 if state == 'string' else 39): state = 'code'
        elif data[i:i+2] in (b'/*', b'//'):
            state = 'block' if data[i+1] == 42 else 'line'
            out[i:i+2] = b'  '; i += 2; continue
        elif c in (34, 39): state = 'string' if c == 34 else 'char'
        i += 1
    return bytes(out)


def includes(data):
    # Inventory is conservative across all conditional branches. PP136 determines
    # active edges and reports physical offsets; these are not configure results.
    clean = uncomment(data)
    for m in re.finditer(rb'^[ \t]*#[ \t]*include[ \t]*([<"])([^>"\r\n]+)[>"]', clean, re.M):
        yield (m[1][0], m[2].decode(), clean[:m.start()].count(b'\n') + 1)


def diagnostic_config():
    # Known selections only. No host sizeof, feature-test cache or fake libc ABI.
    from anka_target_headers import generate
    facts,_=generate()
    return facts+b'''/* Partial Anka regex audit configuration; not config.status. */
#ifndef ANKA_REGEX_CONFIGURATION_AUDIT
#error Explicit audit opt-in required
#endif
#define _GL_CONFIG_H_INCLUDED 1
#define ENABLE_NLS 1
#define _GNU_SOURCE 1
#define _REGEX_INCLUDE_LIMITS_H 1
#define _REGEX_LARGE_OFFSETS 1
#define HAVE_STDLIB_H 1
#define HAVE_STRING_H 1
#define HAVE_STRINGS_H 1
#define HAVE_DIRENT_H 1
'''


def selected_port_sources(files, recipe, pin, root=ROOT):
    """Only the explicitly pinned Unicode port may add repository source units."""
    if 'source_mode' not in recipe:
        return files
    if recipe['source_mode'] != 'pinned-anka-unicode-port' or recipe['package'] != 'gnu-unicode':
        raise ValueError('unknown source port recipe')
    manifest=json.loads((root/recipe['source_manifest']).read_text())
    if manifest['archive_sha256']!=pin['sha256'] or manifest['anka_port_revision']!=recipe['anka_port_revision']:
        raise ValueError('Unicode port archive/revision mismatch')
    if sha((root/recipe['generator']).read_bytes())!=recipe['generator_sha256']:
        raise ValueError('Unicode port generator changed')
    for source in manifest['sources']:
        if sha(files[source['source']])!=source['sha256']:raise ValueError('Unicode upstream source changed')
    selected=dict(files)
    allowed={item['path']:item['sha256'] for item in manifest['generated']}
    for unit in recipe['translation_units']:
        name=unit['file']
        if name not in allowed or not name.startswith('userspace/lib/unicode/') or '..' in Path(name).parts:
            raise ValueError('Unicode port source scope')
        data=(root/name).read_bytes()
        if sha(data)!=allowed[name] or sha(data)!=unit['sha256']:raise ValueError('Unicode port source changed')
        selected[name]=data
    return selected


def make_bundle(files, root, recipe, config=None, *, generated_headers=None, generation=None):
    inputs = dict(files)
    if (generated_headers is None)!=(generation is None):
        raise ValueError('generated headers require their exact generation receipt')
    if generated_headers is not None:
        package=recipe['package']
        permitted={row['output'] for row in generation['headers']
                   if row['package']==package and row['status']=='generated'}
        if set(generated_headers)!=permitted:raise ValueError('generated header selection mismatch')
        for name,data in generated_headers.items():
            if name in inputs:raise ValueError('generated header would overwrite an upstream member: '+name)
            if generation['outputs_sha256'].get(package+'/'+name)!=sha(data):
                raise ValueError('generated header digest mismatch: '+name)
        inputs.update(generated_headers)
    inputs['@anka/config.h'] = diagnostic_config() if config is None else config
    for p in (ROOT / 'userspace/include').rglob('*.h'):
        inputs['@anka/' + p.relative_to(ROOT / 'userspace/include').as_posix()] = p.read_bytes()
    search = recipe['include_directories']
    members, edges, missing = {}, [], []
    pending = [root]
    while pending:
        requester = pending.pop()
        if requester in members: continue
        members[requester] = inputs[requester]
        for delimiter, spelling, line in includes(inputs[requester]):
            if spelling == 'config.h':
                candidates = ['@anka/config.h']
            else:
                candidates = []
                if delimiter == 34:
                    candidates.append(posixpath.normpath(posixpath.join(posixpath.dirname(requester), spelling)))
                candidates += [directory + '/' + spelling for directory in search]
                candidates.append('@anka/' + spelling)
            target = next((name for name in candidates if name in inputs), None)
            if target:
                edges.append((requester, delimiter, spelling, target))
                pending.append(target)
            else:
                template_names = {spelling.replace('.h', '.in.h'), spelling.replace('/', '_').replace('.h', '.in.h')}
                templates = sorted(n for n in files if any(n.endswith('/' + t) for t in template_names))
                missing.append(dict(requester=requester, line=line, delimiter=chr(delimiter),
                                    spelling=spelling, templates=templates))
    edges=sorted(set(edges))
    if '@anka/config.h' in members:
        from anka_target_headers import diagnostic_bundle_receipt
        members['@anka/config-receipt.json']=diagnostic_bundle_receipt(members['@anka/config.h'],edges)
    if generation is not None:
        from anka_target_headers import canonical
        members['@anka/dependency-headers-receipt.json']=canonical(dict(
            generation=generation,bindings=[list(e) for e in edges],
            assembled_config_sha256=sha(inputs['@anka/config.h'])))
    return members, edges, missing


def compile_native_adapter(path, destination):
    run = subprocess.run(shlex.split(os.environ.get('CC', 'cc')) +
                         ['-std=c99', '-O0', '-fwrapv', '-shared', '-fPIC', str(path), '-o', str(destination)],
                         capture_output=True, text=True)
    if run.returncode:
        raise RuntimeError(run.stderr[-6000:])


class Compilers:
    """Existing native transports with explicit source and buffer reservations.

    Only diagnostic host-array bounds change. All guest compiler functions and
    request formats remain those emitted by the existing native adapters.
    """
    def __init__(self, selected):
        from test_anka110_short_circuit import NativeLogic
        from test_anka110_subscript import AbiCompiler
        from test_anka110_bootstrap_tables import header, BASE
        self.selected, self.base, self.header = selected, BASE, header
        NativeLogic.setUpClass()
        self.stage_class = NativeLogic
        self.stage = NativeLogic('test_truth_tables_precedence_and_normalization')
        self.abi = AbiCompiler()
        # Grow/shrink the adapter's arrays to the explicit diagnostic policy,
        # without changing source semantics or the fixed ABI envelope offsets.
        for original, newname, replacements in [
            (Path(NativeLogic.temp.name) / 'checks.c', 'sized', {
                'static word memory[2097152]': 'static word memory[%d]' % (selected['native_memory_bytes']//8),
                '16777208': str(selected['native_memory_bytes']-8),
                '16777216': str(selected['native_memory_bytes'])}),
            (Path(self.abi.temp.name) / 'abi.c', 'sized', {
                'workspace[262144], output[196608]': 'workspace[%d], output[%d]' %
                    (selected['abi_workspace_bytes']//8, selected['compiler_output_bytes']//8),
                '1572864': str(selected['compiler_output_bytes'])})]:
            code = original.read_text()
            for old, new in replacements.items():
                # These tokens occur only in the wrapper, not adapted guest code.
                if old.isdecimal():
                    code, count = re.subn(r'(?<![\w])' + old + r'(?![\w])', new, code)
                    expected = 1 if old == '16777216' else 2
                    if count != expected:
                        raise ValueError('native wrapper bound changed: ' + old)
                else:
                    if code.count(old) != 1: raise ValueError('native wrapper shape changed: ' + old)
                    code = code.replace(old, new)
            generated = original.with_name(newname + '.c'); generated.write_text(code)
            compiled = original.with_name(newname + '.so'); compile_native_adapter(generated, compiled)
            library = ctypes.CDLL(str(compiled))
            if original.name == 'abi.c':
                self.abi.lib = library; self.abi.configure_library()
            else:
                for name in ('tc_reset','tc_put','tc_get','tc_copy','tc_compile','tc_sealed'):
                    old = getattr(self.stage.lib, name); new = getattr(library, name)
                    new.argtypes, new.restype = old.argtypes, old.restype
                self.stage.lib = library
        self.policy = selected_policy('ANKA_COMPILER_RUN_CONFIG','compiler-run.conf')
        structure = selected_policy('ANKA_STRUCTURES_CONFIG','structures.conf')
        self.structures = tuple(structure[k] for k in
                                ('object_bytes','frame_bytes','array_elements','shape_records','nesting'))
        self.abi.lib.set_source_policy(*(self.policy[k] for k in
            ('bootstrap_source_bytes','producer_source_bytes','application_source_bytes','service_source_bytes')))
        self.controls = [self.policy[k] for k in
            ('control_depth','expression_depth','case_labels','control_fixups','control_work')]
        self.abi.lib.set_controls(*self.controls)
        self.abi.lib.set_workspace_limit(self.policy['workspace_bytes'])
        self.abi.lib.set_workspace_count(selected['abi_table_entries'])
        self.abi.lib.set_structures(*self.structures)

    def compile(self, data):
        if isinstance(data, str): data = data.encode()
        selected, policy = self.selected, self.policy
        if len(data) + 8 > min(selected['compiler_source_bytes'], policy['application_source_bytes']):
            return {name: dict(status=None, category='resource', setting='compiler_source_bytes/application_source_bytes',
                               requested_bytes=len(data)+8) for name in ('stage3','abi2')}
        if policy['workspace_bytes'] > selected['abi_workspace_bytes']:
            raise ValueError('abi_workspace_bytes must cover selected compiler workspace_bytes')
        extent = 24576 + selected['abi_table_entries'] * sum((80,16,40,24,48,40,24,64))
        if (extent+4095)&~4095 > min(policy['workspace_bytes'], selected['abi_workspace_bytes']):
            raise ValueError('abi_table_entries exceed selected workspace_bytes')
        outcap = selected['compiler_output_bytes']
        words = self.header(policy['bootstrap_functions'], policy['bootstrap_fixups'],
            self.structures, (policy['bootstrap_aliases'],policy['bootstrap_locals'],policy['bootstrap_enums']))
        table = (73728 + outcap + 4095) & ~4095
        source = (table + words[2] + 4095) & ~4095
        if source + len(data) + 8 > selected['native_memory_bytes']:
            raise ValueError('native_memory_bytes cannot reserve output, tables and exact source')
        s = self.stage
        s.reset()
        for i, v in enumerate(self.controls): s.lib.tc_put(69600+8*i,v)
        for i in (5,6,7): words[i] += table-self.base
        for i, v in enumerate(words): s.lib.tc_put(table+8*i,v)
        for at,v in [(73216,table),(68480,2),(68472,outcap),(68488,source),
                     (68496,len(data)),(68456,policy['application_source_bytes'])]: s.lib.tc_put(at,v)
        s.lib.tc_compile(data,len(data)); status = s.lib.tc_get(49176)
        result = {'stage3': dict(status=status, cursor=s.lib.tc_get(49152), emitted=status==0)}
        status, image = self.abi.compile(data,outcap)
        result['abi2'] = dict(status=status,cursor=self.abi.lib.position(),emitted=status==0)
        for row in result.values():
            row['category'] = 'accepted_native_diagnostic' if row['status']==0 else 'compiler_diagnostic'
        return result

    def close(self):
        self.abi.close(); self.stage_class.doClassCleanups()
