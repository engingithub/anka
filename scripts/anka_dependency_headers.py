"""Pinned package templates using reviewed Anka facts and TH141 generation limits.

Generated declarations are not runtime providers. Diagnostic mode emits complete
headers individually and records unresolved ones; production refuses any gap.
"""
from pathlib import Path
import json

from anka_target_headers import (ROOT, Budget, PLACEHOLDER, canonical, generate,
                                policy, render, sha)

MANIFEST=ROOT/'config/dependency-headers.json'

# Reviewed target decisions, not operator resource settings. None means unknown.
# Absence refers to the current Anka runtime, not a decision to disable NLS.
DECISIONS={
    'libgnuintl.h':{'ENHANCE_LOCALE_FUNCS':'0','HAVE_ASPRINTF':'0',
        'HAVE_NEWLOCALE':'0','HAVE_POSIX_PRINTF':'0','HAVE_SNPRINTF':'0','HAVE_WPRINTF':'0'},
    'iconv.h':{'BROKEN_WCHAR_H':'0','DLL_VARIABLE':'','EILSEQ':'2',
        'ICONV_CONST':'','USE_MBSTATE_T':None},
    'localcharset.h':{},
}
PATHS={
    'libgnuintl.h':('gnu-gettext','gettext','gettext-runtime/intl/libgnuintl.in.h',
                   'gettext-runtime/intl/libgnuintl.h'),
    'iconv.h':('gnu-libiconv','libiconv','include/iconv.h.in','include/iconv.h'),
    'localcharset.h':('gnu-libiconv','libiconv','libcharset/include/localcharset.h.in',
                      'libcharset/include/localcharset.h'),
}


def profile():
    data=json.loads(MANIFEST.read_text())
    if data['schema']!=1 or data['anka_port_revision']!=1:
        raise ValueError('unreviewed dependency-header profile')
    if [h['name'] for h in data['headers']]!=sorted(PATHS):
        raise ValueError('unknown, missing or duplicate dependency header')
    for h in data['headers']:
        name=h['name']
        if tuple(h[k] for k in ('package','archive','template','output'))!=PATHS[name]:
            raise ValueError('unreviewed package/template/output selection: '+name)
        wanted=DECISIONS[name]
        if [s['name'] for s in h['slots']]!=sorted(wanted):
            raise ValueError('unknown, missing or duplicate package slot: '+name)
        for s in h['slots']:
            n=s['name'];v=wanted[n]
            if s['style']!='token':raise ValueError('upstream substitutions must be token slots')
            if v is None:
                if s['state']!='unknown' or 'value' in s:raise ValueError('unreviewed wide-character ABI')
            else:
                if s['value']!=v or s['state']!=('absent' if s['kind']=='runtime' else 'present'):
                    raise ValueError('unreviewed package decision: '+n)
                if s['provider'] not in ('config/dependency-headers.json','userspace/include/errno.h'):
                    raise ValueError('unreviewed package fact provider: '+n)
            if n.startswith('HAVE_'):
                if s['kind']!='runtime' or s.get('evidence_kind')!='reviewed-absence':
                    raise ValueError('package runtime absence lacks reviewed evidence')
            elif s['kind'] not in ('selection','abi'):
                raise ValueError('unreviewed package fact kind: '+n)
    return data


def generate_dependency_headers(archives, *, selected=None, mode='diagnostic', compiler_images=None):
    """One selected cumulative budget, exact archive/template pins, no host probe.

    The return values may be published only together. No output is published by
    this function; any refusal discards the entire candidate. Archive expansion
    uses the existing independently configurable regex-audit admission policy.
    """
    from anka_regex_audit import limits, read_archive
    p=policy(selected);selection={k:v for k,v in p.items() if k!='version'}
    facts,target=generate(selected=selection,mode=mode,compiler_images=compiler_images)
    spec=profile();lock=json.loads((ROOT/'third_party/dependencies.lock.json').read_text())
    if lock['schema']!=1:raise ValueError('unknown dependency lock')
    count=len(target['profile']['slots'])+sum(len(h['slots']) for h in spec['headers'])
    if count>p['schema_entries']:raise ValueError('generation schema_entries exhausted')
    # Check unresolved contracts before production candidates can be published.
    if mode=='production' and any(s['state']=='unknown' for h in spec['headers'] for s in h['slots']):
        raise ValueError('dependency configuration unresolved: iconv.h USE_MBSTATE_T (wide-character ABI)')
    admitted=limits();templates={};archive_pins={}
    for key in sorted({h['archive'] for h in spec['headers']}):
        if key not in archives:raise ValueError('missing pinned dependency archive: '+key)
        names={h['template'] for h in spec['headers'] if h['archive']==key}
        templates[key]=read_archive(archives[key],lock['archives'][key],admitted,only=names)
        archive_pins[key]=lock['archives'][key]
    # Evidence binds the actual current target header/runtime inventory, including
    # absence decisions. A later provider addition invalidates this receipt.
    providers={str(f.relative_to(ROOT)):sha(f.read_bytes()) for parent in
               ('userspace/include','userspace/lib') for f in sorted((ROOT/parent).rglob('*'))
               if f.is_file() and f.suffix in ('.h','.c')}
    b=Budget(p);b.work=target['work'];b.peak=target['workspace_peak']
    b.generated=len(facts);b.entries=len(target['profile']['slots']);b.retained=len(facts)
    retained_inputs=sum(len(v) for group in templates.values() for v in group.values())
    retained_inputs+=len(canonical(spec))+len(canonical(lock))+len(canonical(providers))
    b.reserve(b.retained+retained_inputs);b.retained+=retained_inputs;b.use(retained_inputs)
    outputs={'anka-target.h':facts};rows=[]
    for h in spec['headers']:
        template=templates[h['archive']][h['template']]
        if sha(template)!=h['template_sha256'] or len(template)!=h['template_bytes']:
            raise ValueError('package template identity mismatch: '+h['template'])
        requested={m[1].decode() for m in PLACEHOLDER.finditer(template)}
        if requested!={s['name'] for s in h['slots']}:
            raise ValueError('package template/slot set mismatch: '+h['name'])
        unresolved=sorted(s['name'] for s in h['slots'] if s['state']=='unknown')
        row={k:h[k] for k in ('name','package','archive','template','template_sha256','output','slots')}
        row.update(unresolved=unresolved,status='blocked' if unresolved else 'generated')
        if unresolved:
            b.use(len(template)+len(h['slots']));b.entries+=len(h['slots'])
        else:
            content,_=render(template,h['slots'],selection,budget=b)
            outputs[h['package']+'/'+h['output']]=content
            row.update(output_sha256=sha(content),output_bytes=len(content))
        rows.append(row)
    receipt=dict(schema=1,phase='TH141 dependency headers',mode=mode,
        manifest_sha256=sha(MANIFEST.read_bytes()),generator_sha256=sha(Path(__file__).read_bytes()),
        profile=spec,archives=archive_pins,archive_policy=admitted,
        dependencies=lock,target_generation=target,providers=providers,headers=rows,
        outputs_sha256={n:sha(v) for n,v in sorted(outputs.items())},
        selected_headers_complete=all(r['status']=='generated' for r in rows),
        configuration_complete=False,policy=p)
    # Account for retained metadata and serialization as well as rendered bytes.
    # Fixed-size numeric usage placeholders bound the final decimal field widths.
    reserved=dict(receipt,work=(1<<63)-1,workspace_peak=(1<<63)-1,
                  generated_bytes=(1<<63)-1,schema_entries=(1<<63)-1,identity_sha256='0'*64)
    def max_width_numbers(value):
        if type(value) is int:return (1<<63)-1
        if isinstance(value,dict):return {k:max_width_numbers(v) for k,v in value.items()}
        if isinstance(value,list):return [max_width_numbers(v) for v in value]
        return value
    encoded=len(canonical(max_width_numbers(reserved)))
    b.reserve(b.retained+2*encoded);b.use(encoded)
    receipt.update(work=b.work,workspace_peak=b.peak,generated_bytes=b.generated,schema_entries=b.entries)
    receipt['identity_sha256']=sha(canonical(receipt))
    return outputs,receipt


def package_members(outputs,receipt,package):
    """Select complete generated members for one already selected package."""
    names={r['output'] for r in receipt['headers'] if r['package']==package and r['status']=='generated'}
    result={name:outputs[package+'/'+name] for name in sorted(names)}
    if any(sha(data)!=receipt['outputs_sha256'][package+'/'+name] for name,data in result.items()):
        raise ValueError('generated member/receipt mismatch')
    return result


def verify_dependency_headers(outputs,receipt,archives,**selection):
    current,proof=generate_dependency_headers(archives,**selection)
    if outputs!=current or receipt!=proof:raise ValueError('stale dependency headers or generation receipt')
    return True
