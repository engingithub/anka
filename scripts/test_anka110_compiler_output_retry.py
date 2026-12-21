#!/usr/bin/env python3
"""Actual ABI-2 output/scratch retry replies; native evidence, not guest acceptance."""
import ast
import ctypes
import os
from pathlib import Path
import re
import shlex
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from anka_compiler_policy import selected as compiler_policy
from anka_preprocessing_native import Engine
import test_anka110_strings_compiler as strings

ROOT = Path(__file__).resolve().parents[1]
TABLES = ROOT/'src/anka64/os/compiler_retry/fixtures/producer_tables.c'


class OutputRetry(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        strings.StringCompilerChecks.setUpClass()
        cls.addClassCleanup(strings.StringCompilerChecks.doClassCleanups)
        cls.compiler = strings.StringCompilerChecks('test_decoding_exact_payload_and_one_terminator')
        cls.abi = cls.compiler.abi
        cls.pp = Engine()
        cls.addClassCleanup(cls.pp.close)
        # Exercise allocator boundaries in the unchanged C functions, using the
        # real initialized request and output arena. These wrappers are test-only.
        path = Path(cls.abi.temp.name)
        code = (path/'abi.c').read_text() + r'''
word tc_need(word front,word tail,word capacity,word extra,word first){
    workspace[9]=front;workspace[2413]=tail;workspace[2415]=capacity;
    workspace[3]=first;workspace[3024]=0;
    qoutneed(context,extra);return workspace[3];
}
word tc_reserve(word kind,word front,word tail,word count){
    workspace[0]=0;workspace[3]=0;workspace[9]=front;
    workspace[2413]=tail;workspace[3024]=0;
    if(kind==0)return qtalloc(context,count);
    if(kind==1)return qlliteral(context,39);
    if(kind==2)return qlliteral(context,34);
    return qsgdesc(context,100,1);
}
'''
        (path/'retry.c').write_text(code)
        build = subprocess.run(shlex.split(os.environ.get('CC','cc')) +
            ['-std=c99','-O0','-fwrapv','-shared','-fPIC',str(path/'retry.c'),'-o',str(path/'retry.so')],
            capture_output=True,text=True)
        if build.returncode:
            raise AssertionError(build.stderr[-8000:])
        cls.abi.lib = ctypes.CDLL(str(path/'retry.so'))
        cls.abi.configure_library()
        for name, count in [('tc_need',5),('tc_reserve',4)]:
            fn = getattr(cls.abi.lib,name)
            fn.argtypes = [ctypes.c_int64]*count
            fn.restype = ctypes.c_int64

    def reply(self):
        return [self.abi.lib.reply_word(i) for i in range(16)]

    def output_need(self, source, capacity):
        error, image = self.abi.compile(source, capacity)
        self.assertEqual(error, 1)
        self.assertEqual(image, b'')
        r = self.reply()
        self.assertEqual(r[4:6], [1,3], r)  # NeedCapacity, compiler-output role
        self.assertGreater(r[6], capacity, r)
        self.assertEqual(r[7], 0, r)
        self.assertEqual(r[9], 0, r)
        self.assertLessEqual(r[8], len(source), r)
        guard = ctypes.create_string_buffer(capacity+64)
        self.abi.lib.copy(guard, len(guard))
        self.assertEqual(guard.raw[capacity:], bytes(64))
        return r[6]

    def test_actual_p107_publication_sources_retry_and_capacity_independence(self):
        fixture = (ROOT/'src/anka64/os/compiler_retry/producer_publication_tests.rs').read_text()
        literal = r'"(?:[^"\\]|\\.)*"'
        small = ast.literal_eval(re.search(r'let small=(b'+literal+');',fixture)[1])
        large = re.search(r'let mut large=String::from\(('+literal+r')\);large.push_str\(&('+literal+
                          r')\.repeat\((\d+)\)\);large.push_str\(('+literal+r')\);',fixture)
        self.assertIsNotNone(large)
        large = (ast.literal_eval(large[1])+ast.literal_eval(large[2])*int(large[3])+ast.literal_eval(large[4])).encode()
        root, wrapper = re.search(r'SourceBundleMember::new\(('+literal+r'),(b'+literal+r')\.to_vec\(\)\)',fixture).groups()
        root, wrapper = ast.literal_eval(root), ast.literal_eval(wrapper)
        member = ast.literal_eval(re.search(r'SourceBundleMember::new\(('+literal+r'),source.to_vec',fixture)[1])
        sources = []
        for source in (large,small):
            result = self.pp.run(wrapper,[(member,source)],root=root)
            self.assertEqual(result.status,0)
            sources.append(result.output)
        large, small = sources
        self.assertEqual((len(large),len(small)),(506,125))
        error, reference = self.compiler.compile(large,'stage3')
        self.assertEqual(error,0)
        capacity = int(re.search(r'ab=job_budget\(71,&sa,(\d+)\)',fixture)[1])
        attempts = []
        policy = compiler_policy()
        for _ in range(policy['service_retries']+1):
            self.assertLessEqual(capacity,policy['application_output_bytes'],
                'P107 publication requires more selected application_output_bytes')
            error, image = self.abi.compile(large,capacity)
            attempts.append(capacity)
            if error == 0:
                self.assertEqual(image,reference)
                break
            need = self.output_need(large,capacity)
            # Same page rounding/doubling rule as resources/growth::next_capacity.
            capacity = max((need+4095)&~4095,capacity*2)
        else:
            self.fail('P107 did not reach success within its selected retry budget')
        self.assertEqual(attempts,[4096,8192,16384,32768])
        self.assertEqual(self.abi.compile(large,65536),(0,reference))
        error, reference = self.compiler.compile(small,'stage3')
        self.assertEqual(error,0)
        for capacity in (65536,131072):
            self.assertEqual(self.abi.compile(small,capacity),(0,reference))

    def test_variable_literal_reservation_requests_its_entire_extent(self):
        source = ('int main(){char *p="'+'x'*6000+'";return p[0];}').encode()
        need = self.output_need(source,4096)
        self.assertGreater(need,6000)
        capacity = max(8192,(need+4095)&~4095)
        expected = self.compiler.compile(source,'stage3')
        self.assertEqual(expected[0],0)
        # The first hint covers the failed reservation, not a forecast of all
        # subsequent serialization. Payload emission also needs live scratch.
        need = self.output_need(source,capacity)
        capacity = max(capacity*2,(need+4095)&~4095)
        self.assertEqual(self.abi.compile(source,capacity),expected)

    def test_each_tail_allocator_checks_exact_fit_and_one_word_short(self):
        # Required bytes include the allocator's retained eight-byte emission gap.
        cases = [(0,b'int main(){return 0;}',33,48),
                 (1,b"'A'",0,16), (2,b'"abc"',0,48),
                 (3,b'struct S{int x;};int main(){return 0;}',0,96)]
        for kind, source, count, required in cases:
            for gap in (required,required-8):
                with self.subTest(kind=kind,gap=gap):
                    self.abi.compile(source,4096)
                    self.abi.lib.tc_reserve(kind,112,112+gap,count)
                    if gap == required:
                        self.assertEqual(self.abi.lib.diagnostic(3),0)
                    else:
                        self.assertEqual(self.abi.lib.diagnostic(3),17)
                        self.assertEqual(self.abi.lib.diagnostic(3024),4104)
                        self.assertEqual(self.abi.lib.diagnostic(9),112)
                        self.assertEqual(self.abi.lib.diagnostic(2413),112+gap)

    def test_checked_need_overflow_bad_geometry_and_first_error(self):
        self.abi.compile('int main(){return 0;}',4096)
        maximum = (1<<63)-1
        for front,tail,capacity,extra in [(-1,112,4096,16),(120,112,4096,16),
            (112,5000,4096,16),(112,120,4096,0),(112,120,4096,-1),
            (112,128,4096,8),(maximum-7,maximum-7,maximum,8)]:
            self.assertEqual(self.abi.lib.tc_need(front,tail,capacity,extra,0),19)
            self.assertEqual(self.abi.lib.diagnostic(3024),0)
        self.assertEqual(self.abi.lib.tc_need(112,120,4096,16,27),27)
        self.assertEqual(self.abi.lib.diagnostic(3024),0)
        self.assertEqual(self.abi.lib.tc_need(112,120,4096,48,0),17)
        self.assertEqual(self.abi.lib.diagnostic(3024),4136)

    def test_source_and_representation_refusals_do_not_become_output_retry(self):
        self.abi.compile('int main(){return missing;}',65536)
        self.assertEqual(self.reply()[4],2)
        self.assertEqual(self.reply()[5:8],[0,0,0])
        self.abi.lib.set_workspace_count(1)
        try:
            self.abi.compile('struct A{int a;};struct B{int b;};int main(){return 0;}',65536)
            self.assertEqual(self.reply()[4:10],[3,0,0,0,self.reply()[8],8])
        finally:
            self.abi.lib.set_workspace_count(0)

    def test_later_p107_function_table_case_still_fits_selected_arena(self):
        source = TABLES.read_bytes()
        capacity = compiler_policy()['application_output_bytes']
        error, module = self.abi.compile(source,capacity)
        self.assertEqual(error,0,('P107 shared 65-function source',capacity,self.reply(),
            'select sufficient application_output_bytes in ANKA_COMPILER_RUN_CONFIG'))
        self.assertEqual(strings.word(module,88),65)
        print('P107 output preflight: source_bytes=%d functions=65 output_bytes=%d selected_capacity=%d retained_tail_bytes=%d' %
            (len(source),len(module),capacity,capacity-self.abi.lib.diagnostic(2413)),flush=True)

    def test_p107_table_arena_override_and_capacity_refusal(self):
        source = TABLES.read_bytes()
        baseline = compiler_policy()
        reference = None
        with tempfile.TemporaryDirectory() as directory:
            policy_file = Path(directory)/'compiler-run.conf'
            for capacity in (65536,131072,1048576,2097152):
                policy = dict(baseline,application_output_bytes=capacity)
                policy_file.write_text(''.join('%s=%d\n'%(k,v) for k,v in policy.items()))
                with patch.dict(os.environ,{'ANKA_COMPILER_RUN_CONFIG':str(policy_file)}):
                    chosen = compiler_policy()['application_output_bytes']
                    self.assertEqual(chosen,capacity)
                    if capacity < 1048576:
                        self.output_need(source,chosen)
                    else:
                        error,module = self.abi.compile(source,chosen)
                        self.assertEqual(error,0,self.reply())
                        self.assertEqual(strings.word(module,88),65)
                        if reference is None:reference=module
                        else:self.assertEqual(module,reference)


if __name__ == '__main__':
    unittest.main(verbosity=2)
