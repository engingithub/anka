#!/usr/bin/env python3
"""Real PP136, both AnkaCC producers and the actual C linker, not guest execution."""
import re,shutil,tempfile,unittest
from pathlib import Path
from anka_uchar_native import ROOT,CASES,LIBRARIES,PROBE,images,pp_run
from anka_uchar_header import verify,PROVIDER_SHA256
from anka_preprocessing_native import Engine
from anka_regex_audit import Compilers,limits
from anka_target_headers import generate
from anka_nano_target import load_profile,header,bundle

class UCharCompiler(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pp=Engine();cls.addClassCleanup(cls.pp.close)
        cls.cc=Compilers(limits());cls.addClassCleanup(cls.cc.close)
    def compile(self,src,reject=False):
        return images(self.pp,self.cc,src,reject)[0]
    def test_header_orders_and_exact_types(self):
        verify()
        for order in (('uchar.h','wchar.h','stdint.h'),('stdint.h','wchar.h','uchar.h')):
            s=''.join('#include <'+x+'>\n' for x in order+('uchar.h',))
            s+='''int same8(unsigned char *a);int same8(char8_t *a);
int same16(uint_least16_t *a);int same16(char16_t *a);
int same32(uint_least32_t *a);int same32(char32_t *a);
int main(){return sizeof(char8_t)+sizeof(char16_t)+sizeof(char32_t)+sizeof(mbstate_t);}
'''
            r=pp_run(self.pp,s);self.assertEqual(r.status,0)
            for name in ('mbrtoc32','c32rtomb'):
                self.assertEqual(len(re.findall(rb'size_t\s+'+name.encode()+rb'\s*\(',r.output)),1)
            self.compile(s.encode())
    def test_incompatible_pointer_and_unselected_api_refused(self):
        for code in (
            'int main(){wchar_t wc;return mbrtoc32(&wc,"A",1,0);}',
            'int main(){char32_t *p;return mbrtowc(p,"A",1,0);}',
            'char32_t c;size_t mbrtoc32(wchar_t *p,const char *s,size_t n,mbstate_t *st);int main(){return 0;}',
            'int main(){char16_t c;return mbrtoc16(&c,"A",1,0);}',
            'int main(){char8_t c;return mbrtoc8(&c,"A",1,0);}',
        ):
            with self.subTest(code=code):
                self.compile(('#include <uchar.h>\n#include <wchar.h>\n'+code+'\n').encode(),True)
    def test_selected_actual_modules_and_linker(self):
        from test_anka110_main_entry import EntryChecks,symbols
        libs=[self.compile((ROOT/p).read_bytes()) for p in LIBRARIES]
        self.assertTrue({'mbrtoc32','c32rtomb','mbrtowc','wcrtomb'}<=symbols(libs[0]).keys())
        EntryChecks.setUpClass()
        try:
            linker=EntryChecks('test_output_capacity_and_unresolved_import_fail_before_output')
            for name in CASES:
                with self.subTest(name=name):
                    app=self.compile((ROOT/name).read_bytes())
                    if name==PROBE:
                        missing=linker.link([app,*libs[1:]])
                        self.assertEqual(missing[0],4);self.assertEqual(missing[3],b'')
                    linked=linker.link([app,*libs]);self.assertEqual(linked[0],0,(name,linked[:3]));self.assertTrue(linked[3])
                    print(name,'AOM',len(app),'linked',len(linked[3]),flush=True)
        finally:EntryChecks.doClassCleanups()
    def test_authorized_include_edges_and_work_override(self):
        source=b'#include <uchar.h>\nint main(){return 42;}\n'
        r=pp_run(self.pp,source);self.assertEqual(r.status,0)
        for name in ('uchar.h','stddef.h','anka/locale_types.h'):
            d=pp_run(self.pp,source,deny=name);self.assertEqual(d.status,2);self.assertEqual(d.output,b'')
        d=pp_run(self.pp,source,selected={'work_steps':r.work-1})
        self.assertNotEqual(d.status,0);self.assertEqual(d.output,b'')
    def test_truthful_header_fact_and_provider_changes(self):
        facts,receipt=generate();self.assertIn(b'#define HAVE_UCHAR_H 1',facts)
        for name in (b'HAVE_MBRTOC32',b'HAVE_C32RTOMB',b'HAVE_WORKING_MBRTOC32',b'HAVE_WORKING_C32RTOMB',b'__STDC_VERSION_UCHAR_H__'):
            self.assertNotIn(b'#define '+name,facts)
        for name in ('uchar.h',*PROVIDER_SHA256):
            self.assertIn('userspace/include/'+name,receipt['providers'])
        profile=load_profile(ROOT/'config/nano-target.json')
        result=header(profile);self.assertIn(b'#define ENABLE_NLS 1',result);self.assertIn(b'#define ENABLE_UTF8 1',result)
        self.assertNotIn(b'#undef HAVE_UCHAR_H',result)
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            for name in ('uchar.h',*PROVIDER_SHA256):
                p=root/'userspace/include'/name;p.parent.mkdir(parents=True,exist_ok=True)
                shutil.copyfile(ROOT/'userspace/include'/name,p)
            verify(root)
            p=root/'userspace/include/uchar.h';data=p.read_bytes()
            p.write_bytes(data.replace(b'unsigned short char16_t',b'unsigned int char16_t'))
            with self.assertRaises(ValueError):verify(root)
            p.write_bytes(data)
            p=root/'userspace/include/anka/locale_types.h'
            p.write_bytes(p.read_bytes().replace(b'unsigned int char32_t',b'unsigned short char32_t'))
            with self.assertRaises(ValueError):verify(root)
    def test_nano_bundle_transitive_header(self):
        profile=load_profile(ROOT/'config/nano-target.json')
        with tempfile.TemporaryDirectory() as d:
            s=Path(d)/'root.c';s.write_bytes(b'#include <config.h>\n#if ENABLE_UTF8 && HAVE_UCHAR_H\n#include <uchar.h>\n#endif\n')
            members,edges,predefines=bundle(s,profile)
            for e in (('root.c',60,'uchar.h','@anka/uchar.h'),('@anka/uchar.h',60,'stddef.h','@anka/stddef.h'),('@anka/uchar.h',60,'anka/locale_types.h','@anka/anka/locale_types.h')):
                self.assertIn(e,edges)
            r=self.pp.run(s.read_bytes(),members.items(),root=s.name,bindings=edges,predefines=predefines)
            self.assertEqual(r.status,0);self.assertIn(b'mbrtoc32',r.output)
if __name__=='__main__':unittest.main(verbosity=2)
