#!/usr/bin/env python3
"""Native AOM fixtures for short real-machine checks; not guest-build evidence."""
from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path
from anka_preprocessing_native import Engine
from anka_unions_locale_native import ROOT, LIBRARIES, preprocess
from test_anka110_unions_locale_compiler import Unions
from test_anka110_static_storage import static_manifest
DEST=ROOT/'src/anka64/userspace_rebuild/unions_locale_fixtures'
CASES=[
 ('union_assignment','int main(){union U{int n;int *p;};union U a={.n=42};union U b={.p=0};b=a;return b.n;}',False,False),
 ('invalid_bool','int main(){union U{unsigned char c;_Bool b;};union U u={.c=2};return u.b;}',True,False),
 ('valid_bool_zero','int main(){union U{unsigned char c;_Bool b;};union U u={.c=0};return 42+u.b;}',False,False),
 ('valid_bool_one','int main(){union U{unsigned char c;_Bool b;};union U u={.c=1};return 41+u.b;}',False,False),
 ('typed_null','union U{int n;int *p;};union U a;union U b={.p=0};int main(){if(a.n!=0||b.p!=0){return 1;}return 42;}',False,False),
 ('scalar_cannot_forge','int main(){union U{int n;int *p;};union U u={.n=0};if(u.p==0){return 42;}return 1;}',True,False),
 ('inactive_pointer','int main(){union U{int *a;char b;};int n=42;union U u={.a=&n};u.b=0;return *u.a;}',True,False),
 ('static_alias','union U{int n;int *p;};union U u={.n=42};int *p=&u.n;int main(){return *p;}',False,False),
 ('static_alias_switch','union U{int n;int *p;};union U u={.n=42};int *p=&u.n;int main(){u.p=0;return *p;}',True,False),
 ('nested_static_alias','union U{int n;int *p;};struct S{int pad;union U u;};struct S s={.u.n=42};int *p=&s.u.n;int main(){return *p;}',False,False),
 ('saved_pointee','int main(){union U{int n;int *p;};int n=42;union U u={.p=&n};int *p=u.p;u.n=0;return *p;}',False,False),
 ('common_prefix','struct A{int *p;int n;};struct B{int *p;char c;};union U{struct A a;struct B b;};int main(){int n=42;union U u={.a={&n,7}};return *u.b.p;}',False,False),
 ('nested_initializer','union I{int n;int *p;};struct S{int pad;union I u;};union O{int n;struct S s;};int main(){int n=42;union O o={.s.u.p=&n};int *p=o.s.u.p;o.n=0;return *p;}',False,False),
 ('array_initializer','union U{int n;int *p[2];};int main(){int a=19;int b=23;union U u={.p={&a,&b}};return *u.p[0]+*u.p[1];}',False,False),
 ('record_initializer','union U{int n;int *p;};struct S{int pad;union U u;};int main(){int n=42;struct S a={9,{.p=&n}};struct S b={.u.p=&n};return *a.u.p+*b.u.p-42;}',False,False),
 ('saved_member_alias','union U{int n;int *p;};int main(){int n=42;union U u={.p=&n};int **p=&u.p;u.n=0;return **p;}',True,False),
 ('outside_common_prefix','struct A{int n;int *p;};struct B{int n;int other;int *p;};union U{struct A a;struct B b;};int main(){int n=42;union U u={.a={7,&n}};return *u.b.p;}',True,False),
 ('adjacent_plain_leaves','struct S{unsigned char a;unsigned char b;};union U{struct S bytes;unsigned short value;};int main(){union U u={.bytes={42,0}};return u.value;}',False,False),
 ('complete',(ROOT/'userspace/bin/unions_locale_probe.c').read_text(),False,True),
 ('invalid_ctype','#include <ctype.h>\nint main(){return isalpha(-2);}',True,True),
 ('readonly_query','#include <locale.h>\nint main(){char *p=setlocale(LC_ALL,0);p[0]=65;return 42;}',True,True),
 ('expired_query','#include <locale.h>\nint main(){char *p=setlocale(LC_ALL,0);setlocale(LC_ALL,"C.UTF-8");return p[0];}',True,True),
 # Loading a retired opaque token fails the core ownership check before another syscall.
 ('expired_locale','#include <locale.h>\nint main(){locale_t p=newlocale(LC_ALL_MASK,"C",0);freelocale(p);uselocale(p);return 42;}',True,True),
]
def generate(check=False):
    Unions.setUpClass();pp=Engine();u=Unions();files={};records=[];evidence=[]
    policy=(1048576,131056,65536,2048,64)
    try:
        library=[ROOT/'userspace/lib'/name for name in LIBRARIES]+sorted((ROOT/'userspace/lib/unicode').glob('*.c'))
        for profile in ('stage3','abi2'):
            libs=[]
            for p in library:
                source=preprocess(pp,p.read_bytes());status,module=u.compile(source,profile,policy)
                if status:raise AssertionError((profile,str(p),status))
                filename=profile+'-lib-'+p.stem+'.aom';files[filename]=module;libs.append(filename)
            for name,source,fault,needs in CASES:
                print('TC142 native fixture:',profile,name,flush=True)
                expanded=preprocess(pp,(source.rstrip()+"\n").encode());status,module=u.compile(expanded,profile,policy)
                if status:raise AssertionError((profile,name,status))
                filename=profile+'-'+name+'.aom';files[filename]=module;members=[filename]+(libs if name=='complete' else [m for m in libs if m.endswith(('-errno.aom','-locale.aom','-ctype.aom'))] if needs else [])
                result=u.c.entry.link([files[m] for m in members],3)
                if result[0]:raise AssertionError((profile,name,'link',result[0]))
                objects,_=static_manifest(result[3][(result[2]+7)&~7:])
                if name.startswith('static_alias') or name=='nested_static_alias':assert any(any(o['guards']) for o in objects),(profile,name)
                records.append((profile+'/'+name,members,fault))
                evidence.append({'name':profile+'/'+name,'modules':len(members),'source_bytes':len(expanded),'code_bytes':result[2],'image_bytes':len(result[3]),'static_bytes':sum(o['length'] for o in objects),'expected_fault':fault})
        lines=['// Generated native-emitted fixtures. Guest compiler acceptance is separate.\n',"pub(crate) struct Case {pub name:&'static str,pub modules:&'static [&'static [u8]],pub fault:bool}\n",'pub(crate) const CASES:&[Case]=&[\n']
        for name,members,fault in records:lines.append('Case{name:'+json.dumps(name)+',modules:&['+','.join('include_bytes!("'+m+'")' for m in members)+'],fault:'+str(fault).lower()+'},\n')
        lines.append('];\n');files['mod.rs']=''.join(lines).encode()
        manifest={'task':'TC142','evidence':'native C emitters and guest C linker; no Rust execution','cases':evidence,'files':[{'name':name,'sha256':hashlib.sha256(data).hexdigest(),'bytes':len(data)} for name,data in sorted(files.items())]}
        files['manifest.json']=(json.dumps(manifest,indent=2)+'\n').encode()
        if check:
            for name,data in files.items():assert (DEST/name).read_bytes()==data,('stale fixture',name)
        else:
            DEST.mkdir(parents=True,exist_ok=True)
            for name,data in files.items():(DEST/name).write_bytes(data)
            (ROOT/'docs/UNIONS_LOCALE_EXECUTION_PREFLIGHT.json').write_text(json.dumps(manifest,indent=2)+'\n')
    finally:pp.close();Unions.doClassCleanups()
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');a=p.parse_args();generate(a.check)
