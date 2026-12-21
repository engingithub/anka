#!/usr/bin/env python3
"""TC144 native C diagnostics. Rust/guest acceptance is deliberately separate."""
from __future__ import annotations
from anka_compiler_policy import selected as compiler_policy
import ctypes,json,struct,unittest
from pathlib import Path
from anka_preprocessing_native import Engine
from test_anka110_main_entry import symbols,word
from test_anka110_strings_compiler import sections
from test_anka110_static_storage import static_manifest
import test_anka110_structures_compiler as structures
ROOT=Path(__file__).resolve().parents[1]
CASES=json.loads((ROOT/'docs/CALLS_SOURCE_CASES.json').read_text())['cases']
POLICY=compiler_policy()
KEYS=('call_arguments','call_packet_bytes','call_signature_bytes','call_validation_steps')
def preprocess(pp,source):
    members=[('stdarg.h',(ROOT/'userspace/include/stdarg.h').read_bytes())]
    r=pp.run((source.rstrip()+'\n').encode(),members,bindings=[('/main.c',60,'stdarg.h','stdarg.h')])
    if r.status:raise AssertionError(('PP136',r.status,r.member,r.offset))
    return r.output
class Calls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        structures.Structures.setUpClass();cls.addClassCleanup(structures.Structures.doClassCleanups);cls.compiler=structures.Structures()
        cls.pp=Engine();cls.addClassCleanup(cls.pp.close)
    def compile(self,source,profile):return self.compiler.compile(preprocess(self.pp,source),profile)
    def test_complete_sources_compile_and_link_in_both_profiles(self):
        for case in CASES:
            for profile in ('stage3','abi2'):
                print('TC144 native:',profile,case['name'],flush=True)
                with self.subTest(case=case['name'],profile=profile):
                    results=[self.compile(s,profile) for s in case['modules']]
                    if case['expect']=='reject':
                        self.assertTrue(any(e for e,_ in results));self.assertTrue(all(not b for e,b in results if e));continue
                    self.assertTrue(all(e==0 for e,_ in results),[(e,len(b)) for e,b in results])
                    modules=[b for _,b in results]
                    for order in (modules,modules[::-1]):
                        e,_,_,b=self.compiler.c.entry.link(order,3)
                        self.assertEqual(e==0,case['expect']!='link_reject',(e,case['name']))
                        self.assertEqual(bool(b),e==0)
    def test_exact_guest_probe_compiles_in_both_profiles(self):
        for profile in ('stage3','abi2'):
            modules=[]
            for source in ['int twice(int n){return n+n;}',(ROOT/'userspace/bin/calls_probe.c').read_text()]:
                e,b=self.compile(source,profile);self.assertEqual(e,0);modules.append(b)
            self.assertEqual(self.compiler.c.entry.link(modules,3)[0],0)
    def test_static_callback_keeps_import_and_exact_symbol_identity(self):
        source='int unused(int);int twice(int);int (*f)(int)=twice;int main(){return f(21);}'
        for profile in ('stage3','abi2'):
            with self.subTest(profile=profile):
                e,b=self.compile(source,profile);self.assertEqual(e,0)
                table=symbols(b);self.assertIn('twice',table);self.assertNotIn('unused',table)
                self.assertEqual(word(b,table['twice']+72),2)
                self.assertEqual(word(b,table['twice']+80),1)
                self.assertEqual(word(b,table['twice']+120),1)
                objects,_=static_manifest(sections(b)[1])
                self.assertEqual(len(objects),1)
                self.assertEqual(objects[0]['symbol'],list(table).index('f'))
                self.assertEqual(objects[0]['relocations'],[(0,list(table).index('twice'),0,0,0)])
                # The referenced import must resolve; a valid link with a missing
                # definition would silently bind a different function ordinal.
                status,_,_,out=self.compiler.c.entry.link([b],3)
                self.assertNotEqual(status,0);self.assertFalse(out)
                e,definition=self.compile('int twice(int n){return n+n;}',profile)
                self.assertEqual(e,0)
                for order in ([definition,b],[b,definition]):
                    status,_,_,image=self.compiler.c.entry.link(order,3)
                    self.assertEqual(status,0);self.assertTrue(image)

    def test_static_callback_imports_in_aggregates_and_local_statics(self):
        sources=(
            'int unused(int);int twice(int);int (*f[2])(int)={twice,twice};int main(){return f[1](21);}',
            'int twice(int);struct S{int (*f)(int);};struct S s={twice};int main(){return s.f(21);}',
            'int twice(int);int main(){static int (*f)(int)=twice;return f(21);}',
        )
        for source in sources:
            for profile in ('stage3','abi2'):
                with self.subTest(profile=profile,source=source):
                    e,b=self.compile(source,profile);self.assertEqual(e,0)
                    table=symbols(b);self.assertIn('twice',table)
                    objects,_=static_manifest(sections(b)[1])
                    relocs=[r for o in objects for r in o['relocations']]
                    self.assertTrue(relocs)
                    for cell,target,pos,base,length in relocs:
                        self.assertEqual((target,pos,base,length),(list(table).index('twice'),0,0,0))

    def test_static_callback_forward_definition_and_private_refusal(self):
        source='static int twice(int);int (*f)(int)=twice;int twice(int n){return n+n;}int main(){return f(21);}'
        missing='static int twice(int);int (*f)(int)=twice;int main(){return f(21);}'
        for profile in ('stage3','abi2'):
            with self.subTest(profile=profile):
                e,b=self.compile(source,profile);self.assertEqual(e,0)
                table=symbols(b);self.assertEqual(word(b,table['twice']+72),3)
                self.assertEqual(self.compiler.c.entry.link([b],3)[0],0)
                e,b=self.compile(missing,profile);self.assertNotEqual(e,0);self.assertFalse(b)
    def test_native_output_storage_honors_two_mib_selection(self):
        source='int main(){return 42;}'
        self.assertEqual(self.compiler.c.abi.compile(source,capacity=2*1024*1024)[0],0)
        self.assertEqual(self.compiler.c.entry.compiler.compile(source,capacity=2*1024*1024,protected=True)[0],0)
    def test_selected_call_limits_reach_both_compilers(self):
        source='int f(int a,int b,int c,int d,int e,int f,int g,int h,int i){return i;}int main(){return f(1,2,3,4,5,6,7,8,42);}'
        stage=self.compiler.c.entry.compiler;original=stage.reset
        defaults=tuple(POLICY[k] for k in KEYS)
        for index,small in ((0,8),(1,0),(2,176),(3,1)):
            chosen=list(defaults);chosen[index]=small
            def reset():
                original()
                for i,v in enumerate(chosen):stage.lib.tc_put(69800+8*i,v)
            stage.reset=reset;self.compiler.c.abi.lib.set_calls(*chosen)
            try:
                for profile in ('stage3','abi2'):
                    e,b=self.compile(source,profile);self.assertNotEqual(e,0,(index,profile));self.assertFalse(b)
            finally:stage.reset=original;self.compiler.c.abi.lib.set_calls(*defaults)
        for profile in ('stage3','abi2'):self.assertEqual(self.compile(source,profile)[0],0)
if __name__=='__main__':unittest.main(verbosity=2)
