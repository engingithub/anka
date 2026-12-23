#!/usr/bin/env python3
"""TC152 actual target PP136 and both C compiler implementations (native diagnostic)."""
import ctypes
import re
import tempfile
import shutil
import unittest
from pathlib import Path
from anka_preprocessing_native import Engine, policy
from anka_regex_audit import Compilers, limits
from anka_integer_header import ROWS, names, PROVIDER_SHA256, verify
from anka_target_headers import generate

ROOT=Path(__file__).resolve().parents[1]
HEADERS=[(n,(ROOT/'userspace/include'/n).read_bytes()) for n in
         ('stdint.h','inttypes.h','stddef.h','limits.h','signal.h','anka/locale_types.h','stdckdint.h','stdcountof.h')]
PREFIX='#include <stdint.h>\n'
CASES=[('INT8',127,''),('UINT8',255,''),('INT16',32767,''),('UINT16',65535,''),
       ('INT32',2**63-1,''),('UINT32',2**64-1,'U'),('INT64',2**63-1,'L'),
       ('UINT64',2**64-1,'UL'),('INTMAX',2**63-1,'L'),('UINTMAX',2**64-1,'UL')]

class IntegerHeaderCompiler(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pp=Engine();cls.addClassCleanup(cls.pp.close)
        cls.cc=Compilers(limits());cls.addClassCleanup(cls.cc.close)
    def pp_run(self,source,**kw):
        source=source.encode() if isinstance(source,str) else source
        if not source.endswith(b'\n'):source+=b'\n'
        bindings=[]
        for requester,data in [('/main.c',source)]+HEADERS:
            for h in re.findall(rb'^\s*#\s*include\s*<([^>]+)>',data,re.M):
                name=h.decode();edge=(requester,60,name,name)
                if edge not in bindings:bindings.append(edge)
        return self.pp.run(source,HEADERS,bindings=bindings,**kw)
    def images(self,source,reject=False):
        pp=self.pp_run(source)
        self.assertEqual(pp.status,0,(source,pp.status,pp.offset))
        rows=self.cc.compile(pp.output)
        if reject:
            for route,row in rows.items():
                self.assertNotEqual(row['status'],0,(route,source,row))
                self.assertFalse(row['emitted'],(route,source,row))
            return
        self.assertEqual([r['status'] for r in rows.values()],[0,0],(source,rows))
        n=rows['stage3']['artifact_bytes'];buf=ctypes.create_string_buffer(n)
        self.cc.stage.lib.tc_copy(buf,n)
        status,image=self.cc.abi.compile(pp.output,self.cc.selected['compiler_output_bytes'])
        self.assertEqual(status,0)
        self.assertEqual(buf.raw,image,source)
        return image
    def test_all_aliases_and_limits(self):
        verify()
        src=PREFIX+'#include <inttypes.h>\n#include <stdint.h>\n'
        decls=[];checks=[]
        for group,t,w,s,u in ROWS:
            for alias,canonical,macro,suffix,signed in zip(names(group)[:2],
                    (t,'unsigned '+t.removeprefix('signed ')),names(group)[2:],(s,u),(True,False)):
                i=len(decls)
                decls.append(f'{alias} f{i}({canonical} v);{canonical} f{i}({alias} v){{return v;}}')
                mx=(1<<(w-int(signed)))-1
                checks += [f'{macro}_MAX != {mx}{suffix}',f'{macro}_WIDTH != {w}']
                if signed:checks.append(f'{macro}_MIN != (-{mx}{suffix}-1{suffix})')
        for c in checks:src+=f'#if {c}\n#error TC152 wrong limit\n#endif\n'
        src+='\n'.join(decls)+'\nint main(){return 42;}'
        self.images(src)
    def test_all_constant_forms_and_ranks(self):
        calls=[];literals=[]
        for name,hi,suffix in CASES:
            for spelling in (str(hi),hex(hi),'0'+oct(hi)[2:],bin(hi),format(hi,',' ).replace(',','\''),'0'):
                macro=f'{name}_C({spelling})'
                calls.append(macro);literals.append(spelling+suffix)
        result=self.pp_run(PREFIX+'\n'.join(calls)+'\n')
        self.assertEqual(result.status,0)
        self.assertEqual(result.output.decode().splitlines()[-len(calls):],literals)
        # Each same-token literal expression is compiled through both exact native paths.
        # Explicit high values exercise the target int/long rank and unsigned selection.
        def source(values):
            return PREFIX+'int main(){'+''.join(f'if(({v})!=({want}))return {i+1};' for i,(v,want) in enumerate(zip(values,literals)))+'return 42;}'
        self.assertEqual(self.images(source(calls)),self.images(source(literals)))
    def test_argument_prescan_and_if(self):
        src=PREFIX+"""#define V 0xff
#define WRAP(x) UINT8_C(x)
#if WRAP(V)!=255 || UINT8_C(V)-256>=0 || UINT64_C(18446744073709551615)!=UINTMAX_MAX
#error TC152 conditional semantics
#endif
int main(){return WRAP(V)-213;}
"""
        self.images(src)
    def test_hostile_tokens_no_output(self):
        for name,hi,_ in CASES:
            for value in (str(hi+1),'-1','+1','1U','1L','1.0','1e0','1+2','(1)','',
                          '1,2','0x','08','0b2',"1''2","0x'1",'18446744073709551616','unknown'):
                source=PREFIX+f'int main(){{return {name}_C({value});}}\n'
                with self.subTest(name=name,value=value):
                    result=self.pp_run(source)
                    self.assertNotEqual(result.status,0,(source,result.output))
                    self.assertEqual(result.output,b'')
        self.assertNotEqual(self.pp_run(PREFIX+'#if UINT8_C(256)\n#endif\n').status,0)
    def test_optional_names_and_pointer_protection(self):
        for n in ('INT32_MIN','INT32_MAX','UINT32_MAX','INT32_WIDTH','UINT32_WIDTH',
                  'INTPTR_MIN','INTPTR_MAX','UINTPTR_MAX','INTPTR_WIDTH','UINTPTR_WIDTH','__STDC_VERSION_STDINT_H__'):
            self.assertEqual(self.pp_run(PREFIX+f'#ifdef {n}\n#error unexpected optional macro\n#endif\n').status,0,n)
        for t in ('int32_t','uint32_t','intptr_t','uintptr_t'):
            self.images(PREFIX+f'int main(){{{t} v=1;return v;}}',reject=True)
        self.images(PREFIX+'int main(){uint64_t v=1;int *p=(int *)v;return *p;}',reject=True)
        self.images(PREFIX+'int main(){int v=1;uint64_t x=(uint64_t)&v;return x;}',reject=True)
    def test_real_probe_and_link(self):
        import test_anka110_main_entry as entry
        image=self.images((ROOT/'userspace/bin/integer_header_probe.c').read_bytes())
        entry.EntryChecks.setUpClass()
        try:
            linker=entry.EntryChecks('test_tc135_frame_walk_preserves_hostile_call_and_overlap_rejection')
            self.assertEqual(linker.link([image],3)[0],0)
        finally:entry.EntryChecks.doClassCleanups()
    def test_config_receipt_and_bounded_refusal(self):
        facts,receipt=generate()
        self.assertIn(b'#define HAVE_STDINT_H 1',facts)
        self.assertIn('userspace/include/stdint.h',receipt['providers'])
        self.assertIn('userspace/system/compiler/ankapp.c',receipt['providers'])
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            for h in (*PROVIDER_SHA256,'stdint.h','inttypes.h'):
                path=root/'userspace/include'/h;path.parent.mkdir(parents=True,exist_ok=True)
                shutil.copyfile(ROOT/'userspace/include'/h,path)
            verify(root)
            path=root/'userspace/include/stdint.h';data=path.read_bytes()
            path.write_bytes(data+b'\n#define UINTPTR_MAX 1\n')
            with self.assertRaises(ValueError):verify(root)
            path.write_bytes(data)
            path=root/'userspace/include/signal.h';path.write_bytes(path.read_bytes().replace(b'typedef int sig_atomic_t;',b'typedef long sig_atomic_t;'))
            with self.assertRaises(ValueError):verify(root)

        source=PREFIX+'UINT64_C(18446744073709551615)\n'
        result=self.pp_run(source)
        self.assertEqual(result.status,0)
        # Use a selected work reservation smaller than the observed work, not a
        # fixed new production ceiling. Refusal publishes no preprocessed bytes.
        cfg=policy()
        rejected=self.pp_run(source,selected={'work_steps':min(cfg['work_steps'],max(1,result.work-1))})
        self.assertNotEqual(rejected.status,0)
        self.assertEqual(rejected.output,b'')
        # A raw numeral fitting the selected token reservation cannot acquire
        # suffix bytes beyond that reservation. Choose a small policy only for
        # this test, keeping normal limits operator-controlled.
        numeral='0'*40+'1'
        if cfg['token_bytes']>=len(numeral)+2:
            src=PREFIX+f'UINT64_C({numeral})\n'
            exact=self.pp_run(src,selected={'token_bytes':len(numeral)+2})
            self.assertEqual(exact.status,0)
            self.assertTrue(exact.output.endswith((numeral+'UL\n').encode()))
            denied=self.pp_run(src,selected={'token_bytes':len(numeral)+1})
            self.assertEqual(denied.status,16)
            self.assertEqual(denied.output,b'')
if __name__=='__main__':unittest.main(verbosity=2)
