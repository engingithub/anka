#!/usr/bin/env python3
"""Native-only PP136 allocation accounting and pinned GNU regex sweep.

No target source modifications: tag the native adapter's generated C call sites.
Compare each instrumented result with the uninstrumented engine (including maps).
Operator-selected workspace profiles are independent runs, not retries or defaults.
"""
import argparse
import ctypes
from contextlib import contextmanager
import dataclasses
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
import sys

from anka_preprocessing_native import Engine, SOURCE, MANIFEST, policy
from anka_regex_audit import (ROOT, Compilers, limits, read_archive,
                             selected_port_sources, make_bundle, sha, dump, selected_policy, value_file)

PROFILE_C = r'''
typedef struct {word site, begin, end;} allocation;
typedef struct {word calls, allocated, reclaimed, live, peak, failures;} counter;
static counter counters[SITES];
static allocation *allocations;
static size_t length, capacity;
static word high, rewind_calls, slice_site, failed_site, failed_request, failed_used;
static word high_sites[SITES];
void profile_reset(void) {
    free(allocations); allocations=NULL; length=capacity=0;
    memset(counters,0,sizeof(counters)); memset(high_sites,0,sizeof(high_sites));
    high=512; rewind_calls=slice_site=failed_site=failed_request=failed_used=0;
}
static word profile_take(word site,word n) {
    word before=pp_st(0), bad=pp_err(), p=pp_take(n), after=pp_st(0);
    if(site==CLONE_SITE && slice_site) site=slice_site;
    assert(site>0 && site<SITES);
    counter *c=&counters[site]; c->calls++;
    if(!p) {
        if(!bad && pp_err()==14) {
            c->failures++; failed_site=site; failed_request=n; failed_used=before;
        }
        assert(before==after); return p;
    }
    assert(after>=before && after<=pp_man(56));
    word delta=after-before;
    if(delta) {
        if(length==capacity) {
            size_t max=(size_t)(pp_man(56)/8);
            size_t next=capacity ? (capacity>max/2 ? max : capacity*2) : (max<64 ? max : 64);
            assert(next>capacity && next<=SIZE_MAX/sizeof(allocation));
            allocation *a=realloc(allocations,next*sizeof(allocation));
            assert(a); allocations=a; capacity=next;
        }
        allocations[length++]=(allocation){site,before,after};
        c->allocated+=delta; c->live+=delta;
        if(c->live>c->peak) c->peak=c->live;
    }
    if(after>high) {
        high=after;
        for(word i=0;i<SITES;i++) high_sites[i]=counters[i].live;
    }
    return p;
}
static word profile_slice(word site,word t,word end) {
    word old=slice_site; slice_site=site;
    word out=pp_slice(t,end);
    slice_site=old; return out;
}
static word profile_rewind(word mark) {
    word before=pp_st(0); rewind_calls++;
    while(length && allocations[length-1].begin>=mark) {
        allocation a=allocations[--length];
        word delta=a.end-a.begin;
        assert(counters[a.site].live>=delta);
        counters[a.site].live-=delta; counters[a.site].reclaimed+=delta;
    }
    assert(!length || allocations[length-1].end<=mark);
    assert(mark<=before);
    return pp_set(0,mark);
}
word profile_value(word site,word field) {
    if(site==0) {
        word values[]={high,pp_st(0),rewind_calls,failed_site,failed_request,failed_used};
        assert(field>=0 && field<6); return values[field];
    }
    assert(site>0 && site<SITES);
    counter c=counters[site];
    word values[]={c.calls,c.allocated,c.reclaimed,c.live,c.peak,c.failures,high_sites[site]};
    assert(field>=0 && field<7); return values[field];
}
'''

class ProfileEngine(Engine):
    def __init__(self, baseline):
        # Reuse the existing adapter's exact generated native C. Only tag
        # syntactically selected allocation/slice calls and the sole rewind.
        # Fail closed on changed source shape; never instrument guest C.
        import tempfile
        self.temp=tempfile.TemporaryDirectory(prefix='anka-pp136-profile-')
        self.sites={}
        src=SOURCE.read_text()
        code=(Path(baseline.temp.name)/'engine.c').read_text()
        clone_site=None
        for fn,wrapper in [('take','profile_take'),('slice','profile_slice')]:
            matches=[m for m in re.finditer(r'\b'+fn+r'\(',src)
                     if not src[:m.start()].endswith('int ')]
            ids=[]
            for m in matches:
                line=1+src.count('\n',0,m.start())
                context=list(re.finditer(r'^int (\w+)\(',src[:m.start()],re.M))[-1][1]
                idx=len(self.sites)+1
                self.sites[idx]={'function':context,'line':line,'kind':fn,
                                 'text':src.splitlines()[line-1].strip()}
                ids.append(idx)
                if fn=='take' and context=='clone':clone_site=idx
            pending=iter(ids)
            code,n=re.subn(r'\bpp_'+fn+r' \( (?!word )',
                           lambda _:wrapper+'('+str(next(pending))+', ',code)
            if n!=len(ids):raise ValueError('mismatched native call sites: '+fn)
        if not clone_site:raise ValueError('missing clone allocation')
        old='pp_set ( 0LL , mark )'
        if code.count(old)!=1:raise ValueError('unrecognized workspace rewind')
        code=code.replace(old,'profile_rewind(mark)')
        old='typedef int64_t word;'
        if code.count(old)!=1:raise ValueError('unrecognized adapter word')
        code=code.replace(old,old+'\nstatic word profile_take(word,word);\n'
                          'static word profile_slice(word,word,word);\n'
                          'static word profile_rewind(word);')
        code+='\n#define SITES '+str(len(self.sites)+1)+'\n#define CLONE_SITE '+str(clone_site)+'\n'+PROFILE_C
        p=Path(self.temp.name)
        (p/'profile.c').write_text(code)
        subprocess.run(shlex.split(os.environ.get('CC','cc'))+
            ['-std=c99','-O2','-fwrapv','-shared','-fPIC',str(p/'profile.c'),'-o',str(p/'profile.so')],check=True)
        self.lib=ctypes.CDLL(str(p/'profile.so'))
        for name in ('reset','put','get','load','copy','pp_main'):
            f=getattr(self.lib,name); oldf=getattr(baseline.lib,name)
            f.argtypes,f.restype=oldf.argtypes,oldf.restype
        self.lib.profile_reset.argtypes=[];self.lib.profile_reset.restype=None
        self.lib.profile_value.argtypes=[ctypes.c_int64,ctypes.c_int64]
        self.lib.profile_value.restype=ctypes.c_int64

    def measured(self,*args,**kw):
        self.lib.profile_reset()
        r=self.run(*args,**kw)
        val=self.lib.profile_value
        fields=('calls','allocated_bytes','reclaimed_bytes','final_bytes','site_peak_bytes','failures','at_global_peak_bytes')
        sites=[dict(site_id=i,**loc,**dict(zip(fields,(val(i,j) for j in range(7)))))
               for i,loc in self.sites.items() if val(i,0)]
        high,final,rewinds,failed,request,used=(val(0,j) for j in range(6))
        assert high==r.workspace_peak
        assert sum(s['final_bytes'] for s in sites)+512==final
        assert sum(s['at_global_peak_bytes'] for s in sites)+512==high
        assert all(s['allocated_bytes']-s['reclaimed_bytes']==s['final_bytes'] for s in sites)
        assert (failed!=0)==(r.status==14)
        return r,dict(peak_bytes=high,final_bytes=final,rewinds=rewinds,
                      refused=None if not failed else dict(site=self.sites[failed],request_bytes=request,
                      aligned_request_bytes=(request+7)&~7,used_bytes=used),
                      initial_header_bytes=512,sites=sites)

def transport_observations(engine,r):
    workspace=engine.lib.get(MANIFEST+48)
    out=engine.lib.get(MANIFEST+32)
    buf=ctypes.create_string_buffer(r.partial_bytes)
    engine.lib.copy(out,buf,r.partial_bytes)
    return dict(partial_sha256=sha(buf.raw), observed_location_records=engine.lib.get(workspace+256),
                observed_logical_name_bytes=engine.lib.get(workspace+264))

def row(r):
    return dict(status=r.status, member=r.member,offset=r.offset,
                presumed_line=r.presumed_line,presumed_name=r.presumed_name,
                output_bytes=len(r.output),partial_bytes=r.partial_bytes,
                work=r.work,workspace_peak=r.workspace_peak,
                output_sha256=sha(r.output) if r.status==0 else None,
                location_records=len(r.locations),logical_name_bytes=len(r.logical_names),
                location_map_sha256=sha(json.dumps(r.locations,separators=(',',':')).encode()) if r.status==0 else None,
                logical_names_sha256=sha(r.logical_names) if r.status==0 else None)

@contextmanager
def selected_pp_environment(cfg):
    # The receipt must record the same policy that the engine actually uses.
    updates={'ANKA_PP_'+k.upper():str(v) for k,v in cfg.items()}
    old={k:os.environ.get(k) for k in updates}
    os.environ.update(updates)
    try: yield
    finally:
        for k,v in old.items():
            if v is None: os.environ.pop(k,None)
            else: os.environ[k]=v

def receipt_without_pp_policy(data,cfg):
    from anka_target_headers import canonical
    r=json.loads(data)
    generation=r['generation']
    digest=generation.pop('identity_sha256')
    if digest!=sha(canonical(generation)):
        raise ValueError('invalid receipt identity')
    if generation['source_policies'].pop('preprocessing')!=cfg:
        raise ValueError('receipt policy does not match selected profile')
    return r

@contextmanager
def selected_compiler_environment(path):
    if path is None:
        yield
        return
    old=os.environ.get('ANKA_COMPILER_RUN_CONFIG')
    os.environ['ANKA_COMPILER_RUN_CONFIG']=str(path.resolve())
    try: yield
    finally:
        if old is None:os.environ.pop('ANKA_COMPILER_RUN_CONFIG',None)
        else:os.environ['ANKA_COMPILER_RUN_CONFIG']=old

def compiler_origins(c,r,inputs):
    names=sorted(inputs)
    for v in c.values():
        if 'cursor' not in v:continue
        pos=v['cursor']
        v['effective_site']=dict(offset=pos,line=r.output[:pos].count(b'\n')+1,
            text=r.output[r.output.rfind(b'\n',0,pos)+1:].split(b'\n',1)[0].decode('utf-8','replace'))
        for start,stop,m,off,physical,line,name_at,name_len in r.locations:
            if start<=pos<stop:
                name=names[m]; data=inputs[name]
                v['origin']=dict(member=name,offset=off,physical_line=physical,presumed_line=line,
                    text=data[data.rfind(b'\n',0,off)+1:].split(b'\n',1)[0].decode('utf-8','replace'))
                break

def service_projection(cfg,unit,members,bindings,predefines):
    # Source-derived conservative maximum quote, not a Rust preflight.
    # Mirrors source_bundle::{canonical_size,manifest_semantic_len,machine_geometry}
    # and source_bundle/storage.rs; service maximum comes from its selected policy.
    compiler=selected_policy('ANKA_COMPILER_RUN_CONFIG','compiler-run.conf')
    page=lambda n:(n+4095)&~4095
    word=lambda n:(max(n,1)+7)&~7
    inputs=dict(members,**{'@predefines':predefines})
    length=lambda n:len(n.encode())
    maximum=page(compiler['service_source_bytes']-8)
    if maximum>cfg['output_bytes']:raise ValueError('service output geometry refused')
    manifest=word(256+len(inputs)*32+len(bindings)*40+sum(map(length,inputs))+length(unit)+
                  sum(length(e[2]) for e in bindings))
    canonical=8+21*8+24+8+length(unit)+8+length('@predefines')+sum(
        16+length(n)+len(b) for n,b in inputs.items())+sum(
        32+sum(length(e[i]) for i in (0,2,3)) for e in bindings)
    # Maximum permitted image length (manifest anchor 0x100000); actual image
    # is smaller. These constants are current representation/accounting rules.
    ram=65536+sum(page(n) for n in (1048576,manifest,maximum,cfg['workspace_bytes'],
        cfg['location_records']*64,cfg['logical_name_bytes'],96))+sum(
        page(max(1,len(b))) for b in inputs.values())+cfg['stack_bytes']+4096
    charge=(ram+4*1024*1024+cfg['call_depth']*4096+cfg['trace_slice']*4096+
        (len(inputs)+16)*65536+2*manifest+3*maximum+3*canonical+
         3*cfg['location_records']*64+3*cfg['logical_name_bytes'])
    return dict(scope='source-derived maximum charge; not actual Fabric admission',
        maximum_output_capacity=maximum,initial_capacity=min(65536,maximum),
        attempts_limit=compiler['service_retries'],canonical_bundle_bytes=canonical,
        manifest_backing_bytes=manifest,maximum_ram_bytes=ram,maximum_transient_quote_bytes=charge,
        source_sha256={n:sha((ROOT/n).read_bytes()) for n in (
          'src/anka64/source_bundle.rs','src/anka64/source_bundle/storage.rs',
          'src/anka64/source_bundle/growth.rs','src/anka64/os/compiler_retry/service.rs')})

def growth_diagnostic(base,args,kw,projection,direct):
    cfg=kw['selected']; remaining=cfg['work_steps']; capacity=projection['initial_capacity']
    rows=[]
    for _ in range(projection['attempts_limit']):
        if remaining<=0:break
        r=base.run(*args,**dict(kw,selected=dict(cfg,work_steps=remaining),capacity=capacity))
        assert 0<=r.work<=remaining
        remaining-=r.work
        rows.append(dict(capacity=capacity,**row(r),semantic_remaining=remaining))
        if r.status==0:
            assert r.output==direct.output and r.locations==direct.locations and r.logical_names==direct.logical_names
            break
        if r.status!=7 or r.partial_bytes!=capacity or capacity>=projection['maximum_output_capacity']:break
        capacity=min(capacity*2,projection['maximum_output_capacity'])
    return dict(scope='native semantic fuel only; no guest dispatch, timing or quota acceptance',
                attempts=rows,cumulative_semantic_work=cfg['work_steps']-remaining,
                passed=bool(rows and rows[-1]['status']==0))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--archives-dir',type=Path,required=True)
    p.add_argument('--workspace-bytes',type=int,action='append',default=[],
                   help='additional explicit diagnostic profile; default policy is always run first')
    p.add_argument('--compiler-run-config',type=Path,
                   help='explicit independent C compiler diagnostic profile after PP success')
    p.add_argument('--unit',action='append',help='exact recipe unit(s); default all 47')
    p.add_argument('--service-growth',action='store_true',help='measure native semantic work across the existing service output-growth sequence')
    p.add_argument('--storage-profile',type=Path,help='compare derived quote to explicit existing storage profile (no quota admission)')
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    selected=limits()
    lock=json.loads((ROOT/'third_party/dependencies.lock.json').read_text())
    recipe_path=ROOT/lock['packages']['gnu-regex']['build_recipe']
    assert sha(recipe_path.read_bytes())==lock['packages']['gnu-regex']['build_recipe_sha256']
    recipe=json.loads(recipe_path.read_text())
    pin=lock['archives'][recipe['archive']]
    files=selected_port_sources(read_archive(a.archives_dir/pin['archive'],pin,selected),recipe,pin)
    for source in recipe['included_implementation_files']+recipe['translation_units']:
        if sha(files[source['file']])!=source['sha256']:raise ValueError('source pin mismatch: '+source['file'])
    hist=json.loads((ROOT/'docs/UCHAR_DEPENDENCY_AUDIT.json').read_text())
    historical={r['file']:r for r in hist['packages']['gnu-regex']['rows']}
    units=[u['file'] for u in recipe['translation_units']]
    if a.unit:
        if not set(a.unit)<=set(units):raise ValueError('unknown unit')
        units=[u for u in units if u in a.unit]
    policies=[policy()]+[policy({'workspace_bytes':v}) for v in a.workspace_bytes]
    historical_policy=hist['packages']['gnu-regex']['preprocessing_policy']
    receipt_name='@anka/config-receipt.json'
    original={}
    with selected_pp_environment(historical_policy):
        for unit in units:
            members,bindings,_=make_bundle(files,unit,recipe)
            if {n:sha(b) for n,b in sorted(members.items())}!=historical[unit]['member_sha256']:
                raise ValueError('historical effective input changed: '+unit)
            original[unit]=(members,bindings)
    predefines=b'#define ANKA_REGEX_CONFIGURATION_AUDIT 1\n#define HAVE_CONFIG_H 1\n'
    report=dict(scope='native PP136 diagnostic only; no guest execution or Rust build/test',
                archive=pin,recipe_sha256=sha(recipe_path.read_bytes()),
                engine_sha256=sha(SOURCE.read_bytes()),
                adapter_sha256=sha((ROOT/'scripts/anka_preprocessing_native.py').read_bytes()),
                script_sha256=sha(Path(__file__).read_bytes()),selected_audit_limits=selected,profiles=[])
    with selected_compiler_environment(a.compiler_run_config):
        cfgpath=Path(os.environ.get('ANKA_COMPILER_RUN_CONFIG',ROOT/'config/compiler-run.conf'))
        report['independent_compiler_diagnostic_policy']=dict(
            sha256=sha(cfgpath.read_bytes()),policy=selected_policy('ANKA_COMPILER_RUN_CONFIG','compiler-run.conf'),
            explicit_override=a.compiler_run_config is not None)
    base=Engine(); prof=ProfileEngine(base); compilers=None
    try:
        for cfg in policies:
            rows=[]
            for unit in units:
                with selected_pp_environment(cfg):
                    members,bindings,_=make_bundle(files,unit,recipe)
                previous=historical[unit]
                old,old_bindings=original[unit]
                if bindings!=old_bindings or {n:b for n,b in members.items() if n!=receipt_name}!={
                        n:b for n,b in old.items() if n!=receipt_name}:
                    raise ValueError('semantic input changed: '+unit)
                if receipt_name in members:
                    if receipt_without_pp_policy(members[receipt_name],cfg)!=receipt_without_pp_policy(
                            old[receipt_name],historical_policy):
                        raise ValueError('non-PP receipt fields changed: '+unit)
                args=(members[unit],[(n,b) for n,b in members.items() if n!=unit])
                kw=dict(root=unit,bindings=bindings,predefines=predefines,selected=cfg)
                r=base.run(*args,**kw); rr,m=prof.measured(*args,**kw)
                observed=transport_observations(base,r)
                if r!=rr or observed!=transport_observations(prof,rr):
                    raise AssertionError('instrumentation changed result: '+unit)
                result=dict(file=unit,**row(r),**observed,profile=m,adapter_result_exact=True,
                    receipt_sha256=sha(members[receipt_name]) if receipt_name in members else None)
                if cfg==hist['packages']['gnu-regex']['preprocessing_policy']:
                    prev=previous['preprocessing']
                    for k in ('status','member','offset','work','workspace_peak','partial_bytes'):
                        if result[k]!=prev[k]: raise AssertionError('historical result changed: '+unit+' '+k)
                    if r.status==0 and previous.get('preprocessed_sha256'):
                        assert result['output_sha256']==previous['preprocessed_sha256']
                    result['matches_TC154']=True
                if a.service_growth or a.storage_profile:
                    projection=service_projection(cfg,unit,members,bindings,predefines)
                    if a.storage_profile:
                        storage=value_file(a.storage_profile)
                        projection.update(storage_profile=storage,storage_profile_sha256=sha(a.storage_profile.read_bytes()),
                            transient_headroom_bytes=storage['transient_bytes']-projection['maximum_transient_quote_bytes'])
                    result['service_projection']=projection
                    if a.service_growth and r.status==0:
                        result['service_growth']=growth_diagnostic(base,args,kw,projection,r)
                if r.status==0 and previous['preprocessing']['status']!=0:
                    with selected_compiler_environment(a.compiler_run_config):
                        if compilers is None:compilers=Compilers(selected)
                        result['compiler']=compilers.compile(r.output)
                    compiler_origins(result['compiler'],r,dict(members,**{'@predefines':predefines}))
                rows.append(result)
                print(f"{cfg['workspace_bytes']} {unit}: {r.status} peak={r.workspace_peak} final={m['final_bytes']}",flush=True)
            report['profiles'].append(dict(policy=cfg,rows=rows))
            dump(a.output,report)
    finally:
        prof.lib.profile_reset();prof.close();base.close()
        if compilers:compilers.close()

if __name__=='__main__':main()
