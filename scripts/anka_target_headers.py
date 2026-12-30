"""TH141 deterministic target configuration and exact generation provenance.

This host build tool reads reviewed Anka facts. It never executes host configure
or treats a header as a runtime provider. Target C still goes through AnkaCC.
"""
import hashlib
import json
import os
from pathlib import Path
import re

ROOT=Path(__file__).resolve().parents[1]
PLACEHOLDER=re.compile(rb'@([A-Za-z_][A-Za-z_0-9]*)@')
KEYS={'version','generated_bytes','schema_entries','workspace_bytes','work_steps'}

def sha(data):return hashlib.sha256(data).hexdigest()
def canonical(value):return (json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=True)+'\n').encode()

def policy(overrides=None):
    path=Path(os.environ.get('ANKA_TARGET_HEADERS_CONFIG',ROOT/'config/target-headers.conf'))
    p={}
    for line in path.read_text().splitlines():
        line=line.split('#',1)[0].strip()
        if not line:continue
        key,value=line.split('=')
        if key not in KEYS or key in p or not value.isascii() or not value.isdecimal():raise ValueError('invalid generation policy')
        p[key]=int(value)
    if set(p)!=KEYS:raise ValueError('incomplete generation policy')
    for key in KEYS-{'version'}:
        env='ANKA_TH_'+key.upper()
        if env in os.environ:
            v=os.environ[env]
            if not v.isascii() or not v.isdecimal():raise ValueError('invalid '+env)
            p[key]=int(v)
    for key,value in (overrides or {}).items():
        if key not in KEYS-{'version'}:raise ValueError('unknown generation limit')
        p[key]=value
    if p['version']!=1 or any(type(v) is not int or not 0<v<1<<63 for v in p.values()):raise ValueError('unrepresentable generation policy')
    return p

class Budget:
    def __init__(self,p):
        self.p=p;self.work=0;self.peak=0
        self.generated=0;self.entries=0;self.retained=0
    def use(self,n):
        if n<0 or n>self.p['work_steps']-self.work:raise ValueError('generation work_steps exhausted')
        self.work+=n
    def reserve(self,n):
        if n<0 or n>self.p['workspace_bytes']:raise ValueError('generation workspace_bytes exhausted')
        self.peak=max(self.peak,n)


def render(template,slots,selected=None,*,budget=None):
    """All placeholders required; unknown is not false. No partial header returned.

    Templates use whole-line directive slots or token slots explicitly selected
    by the schema. Unused facts are allowed, unsorted/duplicate facts are not.
    """
    p=policy(selected);b=budget if budget is not None else Budget(p)
    if b.p!=p:raise ValueError('generation policy differs from selected aggregate budget')
    if len(slots)>p['schema_entries']-b.entries:raise ValueError('generation schema_entries exhausted')
    names=[s['name'] for s in slots]
    if names!=sorted(set(names)):raise ValueError('schema must be uniquely sorted')
    b.reserve(b.retained+len(template)+len(canonical(slots)));b.use(len(template)+len(slots))
    values={}
    for s in slots:
        required={'name','kind','state','style'}
        if not required<=s.keys() or s.keys()-required-{'provider','value','parameters','evidence_kind'}:
            raise ValueError('unknown or incomplete fact schema')
        name=s['name'];kind=s['kind'];state=s['state'];style=s['style']
        if not re.fullmatch(r'[A-Za-z_][A-Za-z_0-9]*',name):raise ValueError('invalid macro name')
        if kind not in ('header','runtime','abi','compiler','selection','identity') or state not in ('unknown','absent','present'):
            raise ValueError('invalid fact kind/state')
        if style not in ('presence','numeric','helper','token'):raise ValueError('invalid macro style')
        # Evidence kinds are explicit; a header provider is never runtime evidence.
        if kind=='runtime':
            evidence=s.get('evidence_kind')
            if state=='present' and evidence!='guest-runtime':raise ValueError('runtime fact requires guest-runtime evidence')
            if state=='absent' and evidence!='reviewed-absence':raise ValueError('runtime absence requires reviewed-absence evidence')
        if state=='unknown':continue
        if not s.get('provider'):raise ValueError('resolved fact lacks a provider')
        value=s.get('value','1') if state=='present' else '0'
        if not isinstance(value,str) or '\n' in value or '\r' in value or '\0' in value or '@' in value:
            raise ValueError('invalid replacement token')
        if style=='presence':text='#define '+name+' '+value if state=='present' else '#undef '+name
        elif style=='numeric':
            if not re.fullmatch(r'[0-9]+',value):raise ValueError('numeric fact must be decimal')
            text='#define '+name+' '+value
        elif style=='helper':
            params=s.get('parameters',[])
            if state!='present' or len(params)!=len(set(params)) or any(not re.fullmatch(r'[A-Za-z_]\w*',q) for q in params):raise ValueError('invalid helper')
            text='#define '+name+'('+','.join(params)+') '+value
        elif style=='token':text=value
        else:raise ValueError('invalid macro style')
        values[name]=text.encode();b.use(len(text))
    requested=[m[1].decode() for m in PLACEHOLDER.finditer(template)]
    unresolved=sorted(set(requested)-values.keys())
    if unresolved:raise ValueError('unresolved required slots: '+','.join(unresolved))
    # Compute exact result size before building it. Selected limit does not grow.
    length=len(template)
    for m in PLACEHOLDER.finditer(template):length+=len(values[m[1].decode()])-len(m[0])
    if length>p['generated_bytes']-b.generated:raise ValueError('generation generated_bytes exhausted')
    b.reserve(b.retained+len(template)+len(canonical(slots))+sum(map(len,values.values()))+length);b.use(length)
    output=PLACEHOLDER.sub(lambda m:values[m[1].decode()],template)
    if PLACEHOLDER.search(output):raise ValueError('unresolved output placeholder')
    b.generated+=length;b.entries+=len(slots);b.retained+=length
    return output,dict(policy=p,work=b.work,workspace_peak=b.peak)


def reviewed_profile():
    p=json.loads((ROOT/'config/target-headers.json').read_text())
    if p['schema']!=1:raise ValueError('unknown target header profile')
    abi={'char_bytes':1,'short_bytes':2,'int_bytes':8,'long_bytes':8,'long_long_bytes':8,'pointer_bytes':16,
         'size_t':'unsigned long','ptrdiff_t':'long','ssize_t':'long','off_t':'long','ino_t':'unsigned long','wchar_t':'int','wint_t':'int','mbstate_t_bytes':64}
    if p['abi']!=abi:raise ValueError('unreviewed target ABI')
    expected={'HAVE_STDBOOL_H':'userspace/include/stdbool.h','HAVE_UCHAR_H':'userspace/include/uchar.h','HAVE_LIBINTL_H':'userspace/include/libintl.h','HAVE_STDINT_H':'userspace/include/stdint.h','HAVE_STDIO_H':'userspace/include/stdio.h','HAVE_STDARG_H':'userspace/include/stdarg.h',
              'HAVE_ERRNO_H':'userspace/include/errno.h','HAVE_LIMITS_H':'userspace/include/limits.h',
              'HAVE_STDDEF_H':'userspace/include/stddef.h','HAVE_SYS_STAT_H':'userspace/include/sys/stat.h','HAVE_SYS_TYPES_H':'userspace/include/sys/types.h','HAVE_CTYPE_H':'userspace/include/ctype.h','HAVE_LOCALE_H':'userspace/include/locale.h','HAVE_LANGINFO_H':'userspace/include/langinfo.h','HAVE_WCHAR_H':'userspace/include/wchar.h','HAVE_WCTYPE_H':'userspace/include/wctype.h'}
    widths={'SIZEOF_INT':'8','SIZEOF_LONG':'8','SIZEOF_VOID_P':'16','SIZEOF_WCHAR_T':'8','SIZEOF_WINT_T':'8'}
    if set(s['name'] for s in p['slots'])!=set(expected)|set(widths)|{'_GL_GNUC_PREREQ'}:raise ValueError('unreviewed target facts')
    for s in p['slots']:
        n=s['name']
        if s['state']!='present':raise ValueError('reviewed target fact state mismatch')
        if s['style']!=('presence' if n in expected else 'numeric' if n in widths else 'helper'):
            raise ValueError('reviewed target fact style mismatch')
        if n in expected and (s['kind']!='header' or s['value']!='1' or s['provider']!=expected[n] or not (ROOT/expected[n]).is_file()):raise ValueError('unverified target header')
        if n in widths and (s['kind']!='abi' or s['value']!=widths[n]):raise ValueError('target ABI mismatch')
        if n=='_GL_GNUC_PREREQ' and (s['kind']!='compiler' or s['value']!='0' or s['parameters']!=['major','minor']):raise ValueError('AnkaCC is not GCC')
    from anka_integer_header import verify
    verify(ROOT)
    from anka_nls_header import verify as verify_nls
    verify_nls(ROOT)
    from anka_uchar_header import verify as verify_uchar
    verify_uchar(ROOT)
    return p


def generate(*,selected=None,compiler_images=None,bindings=(),mode='diagnostic'):
    """Return immutable bytes plus a complete reproducible recipe receipt.

    Production generation of this small Anka fact header requires exact caller
    supplied AnkaCC image bytes. It does not imply a complete upstream config.h.
    """
    if mode not in ('diagnostic','production'):raise ValueError('unknown generation mode')
    if mode=='production' and (not compiler_images or set(compiler_images)!={'stage3','abi2'} or any(not b for b in compiler_images.values())):
        raise ValueError('exact AnkaCC images required for production generation')
    profile=reviewed_profile();template=(ROOT/'config/templates/anka-target.h.in').read_bytes()
    output,usage=render(template,profile['slots'],selected)
    lock=json.loads((ROOT/'third_party/dependencies.lock.json').read_text())
    providers={s['provider'] for s in profile['slots']}
    providers.update(('userspace/lib/stdio.c','userspace/lib/format.c','userspace/include/inttypes.h','userspace/include/signal.h','userspace/include/anka/locale_types.h','scripts/anka_integer_header.py','scripts/anka_nls_header.py','scripts/anka_uchar_header.py','userspace/lib/uchar.c','userspace/lib/multibyte.c',
                      'userspace/include/anka/gnulib-string.h','userspace/lib/c32_lookup.c',
                      'userspace/lib/c32_name.c','userspace/lib/c32_apply.c','userspace/lib/c32_class.c','userspace/lib/wctype.c','config/stdio.conf',
                      'userspace/lib/errno.c','userspace/lib/stat.c','userspace/include/anka/metadata.h','userspace/system/compiler/ankacc2_stage3.c','userspace/system/compiler/ankacc2_abi2.c',
                      'userspace/system/compiler/ankapp.c','userspace/system/compiler/ankald.c',
                      'scripts/anka_target_headers.py','config/nano-target.json','config/preprocessing.conf','userspace/lib/unicode/profile.json','config/locale.conf'))
    # TC164. Include the implementation and mapping inputs in the receipt.
    # A HAVE_UCHAR_H fact alone makes no claims about provider availability.
    providers.update(('config/btowc-providers.json','userspace/lib/btowc.c','config/c32case-providers.json','userspace/lib/c32_case.c','userspace/include/wctype.h',
                      'userspace/lib/ctype.c','userspace/lib/locale.c',
                      'userspace/lib/unicode/toupper.c','userspace/lib/unicode/tolower.c',
                      'userspace/lib/unicode/manifest.json','third_party/gnu-unicode/build.json'))
    identities={n:sha((ROOT/n).read_bytes()) for n in sorted(providers)}
    edges=[list(e) for e in bindings]
    if edges!=sorted(edges) or len(edges)!=len(set(tuple(e) for e in edges)):raise ValueError('binding identity must be uniquely sorted')
    for requester,delimiter,spelling,target in edges:
        if not requester or delimiter not in (34,60) or not spelling or not target:raise ValueError('invalid generated header binding')
    from anka_preprocessing_native import policy as preprocessing_policy
    source_policies={'preprocessing':preprocessing_policy()}
    for env,name in (('ANKA_COMPILER_RUN_CONFIG','compiler-run.conf'),('ANKA_STRUCTURES_CONFIG','structures.conf'),('ANKA_STDIO_CONFIG','stdio.conf')):
        source_policies[name]=sha(Path(os.environ.get(env,ROOT/'config'/name)).read_bytes())
    receipt=dict(schema=1,phase='TH141',mode=mode,profile=profile,template_sha256=sha(template),
        generator_sha256=sha(Path(__file__).read_bytes()),providers=identities,dependencies=lock,
        compiler_images={n:sha(b) for n,b in sorted((compiler_images or {}).items())},
        bindings=edges,source_policies=source_policies,output_sha256=sha(output),output_bytes=len(output),**usage)
    # The receipt is part of the publication identity; no cache keyed by name.
    receipt['identity_sha256']=sha(canonical(receipt))
    return output,receipt


def verify(output,receipt,**selection):
    actual,current=generate(**selection)
    if output!=actual or receipt!=current:raise ValueError('stale generated header or recipe identity')
    return True


def diagnostic_bundle_receipt(config,bindings):
    """Retain generation evidence as an unbound immutable bundle member.

    This metadata is never an include grant. Canonical bundle identity then
    covers the reviewed recipe as well as the assembled diagnostic config.
    """
    _,receipt=generate(bindings=bindings)
    return canonical(dict(generation=receipt,assembled_config_sha256=sha(config)))
