#!/usr/bin/env python3
"""TH141 native diagnostics of the actual guest preprocessor and both AnkaCCs."""
import ast
import json
import re
import unittest
from pathlib import Path
from anka_preprocessing_native import Engine, ROOT
from test_anka110_preprocessing import tokens

HEADERS=('errno.h','limits.h','stddef.h','sys/types.h')

def header_bundle(source):
    members={'@anka/'+n:(ROOT/'userspace/include'/n).read_bytes() for n in HEADERS}
    bindings=[]
    for requester,data in {'/main.c':source,**members}.items():
        for spelling in re.findall(rb'^\s*#\s*include\s*<([^>]+)>',data,re.M):
            n=spelling.decode()
            if n in HEADERS:bindings.append((requester,60,n,'@anka/'+n))
    return members,sorted(set(bindings))

class LineControl(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.engine=Engine();cls.addClassCleanup(cls.engine.close)
    def check(self,s,want,**kw):
        r=self.engine.run(s.encode() if isinstance(s,str) else s,**kw)
        self.assertEqual(r.status,0,(r.status,r.member,r.offset,r.work,r.workspace_peak))
        self.assertEqual(tokens(r.output),want)
        return r
    def reject(self,s,status=24,**kw):
        r=self.engine.run(s.encode() if isinstance(s,str) else s,**kw)
        self.assertEqual(r.status,status,(s,r.status));self.assertEqual(r.output,b'');self.assertEqual(r.locations,())
    def test_next_line_decimal_maximum_and_number_only_retains_name(self):
        self.check('#line 00042 "plural.y"\n__LINE__ __FILE__\n#line 2147483647\n__LINE__\n__LINE__\n',
                   ['42','"plural.y"','2147483647','2147483648'])
    def test_macro_operands_and_builtin_invocation_location(self):
        self.check('#define NUM 42\n#define FILE "plural.y"\n#define L __LINE__\n#line NUM FILE\nL __FILE__\n', ['42','"plural.y"'])
        self.check('#define BOTH 123 "macro.y"\n#line BOTH\n__LINE__ __FILE__\n',['123','"macro.y"'])
        self.check('#define ID(x) x\n#line 12\nID(__LINE__)\n',['12'])
        self.check('#if defined(__LINE__) && defined(__FILE__)\n__LINE__\n#endif\n',['2'])
    def test_all_invalid_directive_shapes_have_no_output(self):
        for value in ('0','2147483648','999999999999999999999','-1','+1','0x10','42U','1+2','1 "a" "b"','1 L"a"','1 "x" junk','1 "\\0"','1 "\\q"','1 "\\x"','1 "\\400"','1 "\\uD800"','1 "\\U00110000"'):
            with self.subTest(value=value):self.reject('#line '+value+'\nint x;\n')
        self.reject('# 12 "gnu.c" 1\n',6)
    def test_builtins_cannot_be_redefined_or_undefined(self):
        for name in ('__LINE__','__FILE__'):
            self.reject('#define '+name+' 3\n',12)
            self.reject('#undef '+name+'\n',12)
    def test_inactive_line_does_not_expand_or_apply(self):
        self.check('#if 0\n#line bad(1/0) "fake"\n#endif\n__LINE__ __FILE__\n',['4','"/main.c"'])
    def test_physical_newlines_survive_splicing_comments_and_crlf(self):
        self.check('#line 10 "x"\r\n/*a\r\nb*/ __LINE__ \\\r\n__LINE__\r\n',['11','12'])
        self.check('#line \\\n42 "x"\n__LINE__\n',['42'])
    def test_include_restores_parent_and_label_never_grants_header_authority(self):
        body=b'#line 90 "child-label"\n__LINE__ __FILE__\n'
        source='#line 40 "forged"\n#include "h"\n__LINE__ __FILE__\n'
        self.check(source,['90','"child-label"','41','"forged"'],members=[('h',body)],bindings=[('/main.c',34,'h','h')])
        self.reject(source,2,members=[('h',body),('forged',b'')],bindings=[('forged',34,'h','h')])
    def test_repeated_include_has_fresh_logical_state(self):
        self.check('#include "h"\n#include "h"\n__LINE__\n',
            ['1','"h"','70','1','"h"','70','3'],members=[('h',b'__LINE__ __FILE__\n#line 70 "inner"\n__LINE__\n')],bindings=[('/main.c',34,'h','h')])
    def test_empty_unicode_and_escaped_names_are_exact_bytes(self):
        for text,want in [('""',b''),('"a\\\"b\\\\c"',b'a"b\\c'),('"İzmir"','İzmir'.encode()),('"\\u0130zmir"','İzmir'.encode()),('"\\x41\\101"',b'AA')]:
            r=self.engine.run(('#line 2 '+text+'\n__FILE__\n').encode());self.assertEqual(r.status,0)
            # Decode serialized octal/ASCII escapes as bytes, not Python Unicode escapes.
            t=r.output.strip();out=bytearray();i=1
            while i<len(t)-1:
                if t[i]==92:
                    i+=1
                    if 48<=t[i]<=55:out.append(int(t[i:i+3],8));i+=3
                    else:out.append(t[i]);i+=1
                else:out.append(t[i]);i+=1
            self.assertEqual(bytes(out),want)
            loc=r.locations[-1];self.assertEqual(r.logical_names[loc[6]:loc[6]+loc[7]],want)
    def test_map_covers_exact_output_and_keeps_original_member_offset(self):
        source=b'#line 31 "../../private"\nint n=__LINE__;\n'
        r=self.engine.run(source);self.assertEqual(r.status,0)
        records=[v for v in r.locations if r.output[v[0]:v[1]].strip()==b'31']
        self.assertEqual(len(records),1);record=records[0]
        self.assertEqual(record[2:6],(0,source.index(b'__LINE__'),2,31))
        self.assertEqual(r.logical_names[record[6]:record[6]+record[7]],b'../../private')
    def test_failure_diagnostic_keeps_physical_and_presumed_identity(self):
        source=b'#line 91 "generated.y"\n#include "denied.h"\n'
        r=self.engine.run(source,bindings=[])
        self.assertEqual(r.status,2);self.assertEqual(r.output,b'');self.assertEqual(r.locations,())
        self.assertEqual(r.member,'/main.c');self.assertGreaterEqual(r.offset,source.index(b'#include'))
        self.assertEqual((r.presumed_line,r.presumed_name),(91,'generated.y'))
    def test_each_selected_limit_and_exact_boundary(self):
        source=b'#line 42 "label"\n__LINE__ __FILE__\n'
        r=self.engine.run(source);self.assertEqual(r.status,0)
        for key,exact,status in [('logical_name_bytes',len(r.logical_names),26),('location_records',len(r.locations),25),('output_bytes',len(r.output),7),('workspace_bytes',r.workspace_peak,14),('work_steps',r.work,15)]:
            with self.subTest(key=key):
                good=self.engine.run(source,selected={key:exact});self.assertEqual(good.status,0)
                smaller=exact-(8 if key=='workspace_bytes' else 1)
                self.reject(source,status,selected={key:smaller})
                self.assertEqual(self.engine.run(source,selected={key:exact*2}).output,r.output)
    def test_large_label_has_no_hidden_four_kib_ceiling(self):
        label='x'*5002
        r=self.check('#line 42 "'+label+'"\n__FILE__\n',['"'+label+'"'])
        self.assertEqual(len(r.logical_names),5009)
        self.reject('#line 42 "'+label+'"\n__FILE__\n',26,selected={'logical_name_bytes':5008})
    def test_invalid_profiles_refuse_before_native_memory(self):
        for key,value in [('location_records',1<<63),('logical_name_bytes',0),('location_records',(1<<63)//64)]:
            with self.assertRaises(ValueError):self.engine.run(b'x\n',selected={key:value})

class HeaderCompilers(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from test_anka110_static_storage import StaticStorage
        StaticStorage.setUpClass();cls.addClassCleanup(StaticStorage.doClassCleanups)
        cls.native=StaticStorage('test_templates_nulls_const_and_one_past')
        cls.pp=Engine();cls.addClassCleanup(cls.pp.close)
    def compile(self,source,profile):
        data=source.encode();members,bindings=header_bundle(data)
        r=self.pp.run(data,members.items(),bindings=bindings);self.assertEqual(r.status,0)
        return self.native.compile(r.output.decode(),profile)
    def test_real_headers_canonical_aliases_and_errno_lvalue_in_both_compilers(self):
        cases=json.loads((ROOT/'docs/TARGET_HEADERS_SOURCE_CASES.json').read_text())['cases']
        lib=(ROOT/'userspace/lib/errno.c').read_text()
        for profile in ('stage3','abi2'):
            for c in cases:
                if c['id'] not in ('TH141-S001','TH141-S004','TH141-S006','TH141-S007','TH141-S008'):continue
                with self.subTest(profile=profile,case=c['id']):
                    modules=[self.compile(c['source'],profile),self.compile(lib,profile)]
                    self.native.link(modules)
    def test_cross_module_errno_accessor_shares_exactly_one_static_cell(self):
        sources=['#include <errno.h>\nint mark(){errno=ENOMEM;return errno;}\n',
                 '#include <errno.h>\nint mark();int main(){int before=errno;int v=mark();int *p=&errno;*p=-1;return before==0 && v==ENOMEM && errno==-1;}\n',
                 (ROOT/'userspace/lib/errno.c').read_text()]
        for profile in ('stage3','abi2'):
            for order in (sources,sources[::-1]):
                _,objects,_=self.native.link([self.compile(s,profile) for s in order])
                self.assertEqual(len(objects),1);self.assertEqual(objects[0]['data'],bytes(8))
                self.assertEqual(objects[0]['writable'],1)
    def test_exact_guest_acceptance_modules_compile_and_link_in_both_profiles(self):
        sources=[(ROOT/'userspace/bin/target_headers_probe.c').read_text(),
                 '#include <errno.h>\nint th141_mark(void){errno=ENOMEM;return errno;}\n',
                 (ROOT/'userspace/lib/errno.c').read_text()]
        for profile in ('stage3','abi2'):
            with self.subTest(profile=profile):
                self.native.link([self.compile(s,profile) for s in sources])
    def test_type_identity_is_rank_sensitive_not_just_width(self):
        a='#include <sys/types.h>\nsize_t f(size_t x){return x;}\n'
        for profile in ('stage3','abi2'):
            for spelling,admit in [('unsigned long',True),('unsigned int',False)]:
                b=spelling+' f('+spelling+' x);int main(){return f(42);}\n'
                mods=[self.compile(a,profile),self.compile(b,profile)]
                result=self.native.c.entry.link(mods,3)
                self.assertEqual(result[0]==0,admit)
    def test_header_order_and_missing_pointer_integer_contract(self):
        for headers in ('#include <stddef.h>\n#include <sys/types.h>\n', '#include <sys/types.h>\n#include <stddef.h>\n'):
            source=headers+headers+'int main(){size_t n=1;ptrdiff_t d=-1;ino_t i=3;return sizeof(n)==8 && sizeof(d)==8 && sizeof(i)==8;}\n'
            for profile in ('stage3','abi2'):self.native.link([self.compile(source,profile)])
        r=self.pp.run(b'#include <stdint.h>\nuintptr_t x;\n',bindings=[])
        self.assertEqual(r.status,2)

if __name__=='__main__':unittest.main(verbosity=2)
