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
import time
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
    if selected['abi_table_entries'] > 4096:
        raise ValueError('abi_table_entries exceeds the current request-format bound (4096)')
    return selected


def read_archive(path, pin, selected, *, only=None, usage=None):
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
    if usage is not None:
        usage.update(archive_bytes=len(payload), expanded_regular_bytes=total,
                     archive_members=count, regular_files=len(seen))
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


# TC200. Use the same field names and offset types on both sides of regex.h.
REGEX_ABI = {'_GNU_SOURCE':'1', '_REGEX_LARGE_OFFSETS':'1'}


def regex_abi_header():
    return ''.join('#define '+k+' '+v+'\n' for k,v in REGEX_ABI.items())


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
''' + regex_abi_header().encode() + b'''#define _REGEX_INCLUDE_LIMITS_H 1
#define HAVE_STDLIB_H 1
#define HAVE_STRING_H 1
#define HAVE_STRINGS_H 1
#define HAVE_DIRENT_H 1
''' + (ROOT / 'config/gnulib-fallthrough.h').read_bytes()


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
            # TC163. Only extend the target binding for this helper. Never
            # shadow a package-provided header or expose streq globally.
            if (recipe.get('package') == 'gnu-regex' and requester == 'lib/c32_get_type_test.c'
                    and spelling == 'string.h' and target == '@anka/string.h'):
                target = '@anka/anka/gnulib-string.h'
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
        self.policy = selected_policy('ANKA_COMPILER_RUN_CONFIG','compiler-run.conf')
        structure = selected_policy('ANKA_STRUCTURES_CONFIG','structures.conf')
        self.structures = tuple(structure[k] for k in
                                ('object_bytes','frame_bytes','array_elements','shape_records','nesting'))
        self.geometry(0)  # Refuse impossible reservations before building or copying.
        self.abi = None
        # Separate cleanup ownership when a boundary test uses two audit profiles.
        self.stage_class = type('RegexAuditStage', (NativeLogic,), {})
        try:
            self.stage_class.setUpClass()
            self.stage = self.stage_class('test_truth_tables_precedence_and_normalization')
            original = Path(self.stage_class.temp.name) / 'checks.c'
            code = original.read_text()
            old = 'static word memory[%d]' % (self.stage_class.backing_bytes//8)
            if code.count(old) != 1:
                raise ValueError('native wrapper memory declaration changed')
            # All accesses use sizeof(memory). Only this wrapper declaration is
            # resized; there are no substitutions in guest compiler functions.
            code = code.replace(old, 'static word memory[%d]' % (selected['native_memory_bytes']//8))
            generated = original.with_name('audit-sized.c'); generated.write_text(code)
            compiled = original.with_name('audit-sized.so'); compile_native_adapter(generated, compiled)
            library = ctypes.CDLL(str(compiled))
            for name in ('tc_reset','tc_put','tc_get','tc_copy','tc_compile','tc_sealed'):
                old_fn = getattr(self.stage.lib, name); new_fn = getattr(library, name)
                new_fn.argtypes, new_fn.restype = old_fn.argtypes, old_fn.restype
            self.stage.lib = library
            self.abi = AbiCompiler()
        except Exception:
            self.close()
            raise
        # The current ABI-2 wrapper allocates exact requested capacities. Reuse
        # its v5 request and TC144 call policy instead of rewriting old arrays.
        self.abi.lib.set_source_policy(*(self.policy[k] for k in
            ('bootstrap_source_bytes','producer_source_bytes','application_source_bytes','service_source_bytes')))
        self.controls = [self.policy[k] for k in
            ('control_depth','expression_depth','case_labels','control_fixups','control_work')]
        self.abi.lib.set_controls(*self.controls)
        self.abi.lib.set_workspace_limit(self.policy['workspace_bytes'])
        self.abi.lib.set_workspace_count(selected['abi_table_entries'])
        self.abi.lib.set_structures(*self.structures)

    def geometry(self, source_bytes):
        selected, policy = self.selected, self.policy
        count = selected['abi_table_entries']
        if not 0 < count <= 4096:
            raise ValueError('abi_table_entries exceeds the current request-format bound (4096)')
        extent = 24576 + count * sum((80,16,40,24,48,40,24,64))
        table_extent = (extent+4095)&~4095
        if policy['workspace_bytes'] > selected['abi_workspace_bytes']:
            raise ValueError('abi_workspace_bytes must cover selected compiler workspace_bytes')
        if table_extent > policy['workspace_bytes']:
            raise ValueError('abi_table_entries exceed selected workspace_bytes')
        words = self.header(policy['bootstrap_functions'], policy['bootstrap_fixups'],
            self.structures, tuple(policy[k] for k in ('bootstrap_aliases','bootstrap_locals','bootstrap_enums')))
        if words[2] > policy['bootstrap_table_bytes']:
            raise ValueError('bootstrap table counts exceed selected bootstrap_table_bytes')
        outcap = selected['compiler_output_bytes']
        table = max(self.base, (73728+outcap+4095)&~4095)
        source = (table+policy['bootstrap_table_bytes']+4095)&~4095
        end = source+source_bytes+8
        if end > selected['native_memory_bytes']:
            raise ValueError('native_memory_bytes cannot reserve output, tables and exact source: requested=%d available=%d' %
                             (end, selected['native_memory_bytes']))
        return dict(stage3_memory_bytes=selected['native_memory_bytes'],
                    stage3_output_base=73728, output_capacity_bytes=outcap,
                    stage3_table_base=table, stage3_table_extent_bytes=words[2],
                    stage3_table_reservation_bytes=policy['bootstrap_table_bytes'],
                    stage3_source_base=source, stage3_transport_end_bytes=end,
                    source_envelope_bytes=source_bytes+8,
                    abi_source_backing_bytes=(source_bytes+15)&~7,
                    abi_table_extent_bytes=table_extent,
                    abi_workspace_backing_bytes=(policy['workspace_bytes']+4095)&~4095,
                    abi_workspace_limit_bytes=selected['abi_workspace_bytes'],
                    abi_output_guard_bytes=64)

    @staticmethod
    def counters(get):
        # Current C compiler state addresses; ABI-2 maps the same state into
        # workspace words. These are observed final values, not claimed peaks.
        return dict(output_front_final_bytes=get(49224),
                    scratch_tail_final_offset=get(68456),
                    call_validation_steps=get(69880),
                    control_work_steps=get(69696),
                    control_depth_peak=get(69736), expression_depth_peak=get(69744))

    def compile(self, data):
        if isinstance(data, str): data = data.encode()
        selected, policy = self.selected, self.policy
        if len(data) + 8 > min(selected['compiler_source_bytes'], policy['application_source_bytes']):
            return {name: dict(status=None, category='resource', setting='compiler_source_bytes/application_source_bytes',
                               requested_bytes=len(data)+8,
                               available_bytes=min(selected['compiler_source_bytes'],policy['application_source_bytes']))
                    for name in ('stage3','abi2')}
        geometry = self.geometry(len(data))
        outcap = selected['compiler_output_bytes']
        words = self.header(policy['bootstrap_functions'], policy['bootstrap_fixups'],
            self.structures, (policy['bootstrap_aliases'],policy['bootstrap_locals'],policy['bootstrap_enums']))
        table, source = geometry['stage3_table_base'], geometry['stage3_source_base']
        s = self.stage
        s.reset()
        for i, v in enumerate(self.controls): s.lib.tc_put(69600+8*i,v)
        for i in (5,6,7): words[i] += table-self.base
        for i, v in enumerate(words): s.lib.tc_put(table+8*i,v)
        for at,v in [(73216,table),(68480,2),(68472,outcap),(68488,source),
                     (68496,len(data)),(68456,outcap)]: s.lib.tc_put(at,v)
        start = time.monotonic()
        s.lib.tc_compile(data,len(data)); status = s.lib.tc_get(49176)
        n = s.lib.tc_get(49224) if status == 0 else 0
        if not 0 <= n <= outcap:
            raise ValueError('Stage-3 returned an artifact outside the selected output reservation')
        artifact = ctypes.create_string_buffer(n)
        if n: s.lib.tc_copy(artifact,n)
        result = {'stage3': dict(status=status, cursor=s.lib.tc_get(49152), emitted=status==0,
            artifact_bytes=n, artifact_sha256=sha(artifact.raw) if n else None,
            compile_seconds=time.monotonic()-start,
            resources=dict(geometry, **self.counters(s.lib.tc_get)))}
        start = time.monotonic()
        status, image = self.abi.compile(data,outcap)
        reply = [self.abi.lib.reply_word(i) for i in range(16)]
        result['abi2'] = dict(status=status,cursor=self.abi.lib.position(),emitted=status==0,
            artifact_bytes=len(image),artifact_sha256=sha(image) if image else None,
            compile_seconds=time.monotonic()-start,reply=reply,
            diagnostic_error=self.abi.lib.diagnostic(3),
            resources=dict(geometry, **self.counters(lambda at:self.abi.lib.diagnostic((at-49152)//8))))
        for row in result.values():
            row['category'] = 'accepted_native_diagnostic' if row['status']==0 else 'compiler_diagnostic'
            if row['status'] in (28,34,36):
                row['category'] = 'resource'
                row['setting'] = {28:'bootstrap_functions/bootstrap_fixups',34:'control policy',36:'call policy'}[row['status']]
        if reply[4] == 1:
            result['abi2'].update(category='resource',capacity_request_role=reply[5],
                                  requested_capacity=reply[6])
        return result

    def close(self):
        if self.abi: self.abi.close()
        self.stage_class.doClassCleanups()
