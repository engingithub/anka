#!/usr/bin/env python3
"""Actual ABI-2 table-growth replies under the service directory and policies.

Native C evidence only: this does not execute protected cleanup, publication or
the guest compiler fixed point. The existing Rust acceptance checks those paths.
"""
import ctypes
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
import unittest

from anka_compiler_policy import selected as compiler_policy
from anka_stdio_native import ROOT, Engine, preprocess, LIBRARIES
from test_anka110_subscript import AbiCompiler
import test_anka110_main_entry as main_entry


def service_counts():
    """Read the authoritative initial directory instead of a larger test default."""
    source = (ROOT/'src/anka64/compiler_adapter/resources/growth/workspace.rs').read_text()
    found = re.findall(r'fn compiler_with_limit\(limit:u64\)[^{]+\{\s*Self::new\(\[([0-9,\s]+)\],limit\)', source)
    if len(found) != 1:
        raise ValueError('compiler initial-directory definition changed; update the native preflight')
    counts = [int(x) for x in found[0].split(',')]
    if len(counts) != 7 or any(n < 1 or n > 4096 for n in counts):
        raise ValueError('invalid current workspace directory')
    return counts


def workspace_bytes(counts):
    # Current directory schema: seven tables plus the function-frame companion.
    used = 24576 + sum(n*s for n, s in zip(counts, (80,16,40,24,48,40,24))) + counts[0]*64
    return (used+4095)&~4095


class WorkspaceRetry(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.abi = AbiCompiler(); cls.addClassCleanup(cls.abi.close)
        cls.pp = Engine(); cls.addClassCleanup(cls.pp.close)
        cls.policy = compiler_policy()
        cls.initial = service_counts()
        # Test entry for boundary arithmetic and sticky errors. It uses the real
        # qtabneed function and current initialized request, not a replacement.
        path = Path(cls.abi.temp.name)
        code = (path/'abi.c').read_text() + r'''
word tc_table_need(word table,word minimum,word first){
    workspace[3]=first;workspace[3025]=0;workspace[3026]=0;
    qtabneed(context,table,minimum);return workspace[3];
}
'''
        (path/'workspace-retry.c').write_text(code)
        build = subprocess.run(shlex.split(os.environ.get('CC','cc')) +
            ['-std=c99','-O0','-fwrapv','-shared','-fPIC',str(path/'workspace-retry.c'),'-o',str(path/'workspace-retry.so')],
            capture_output=True,text=True)
        if build.returncode:
            raise AssertionError(build.stderr[-6000:])
        cls.abi.lib = ctypes.CDLL(str(path/'workspace-retry.so'))
        cls.abi.configure_library()
        cls.abi.lib.tc_table_need.argtypes = [ctypes.c_int64]*3
        cls.abi.lib.tc_table_need.restype = ctypes.c_int64

    def attempt(self, source, counts, limit=None):
        limit = self.policy['workspace_bytes'] if limit is None else limit
        self.assertLessEqual(workspace_bytes(counts), limit)
        self.abi.lib.set_workspace_limit(limit)
        self.abi.lib.set_workspace_counts((ctypes.c_int64*7)(*counts))
        error, artifact = self.abi.compile(source, self.policy['application_output_bytes'])
        reply = [self.abi.lib.reply_word(i) for i in range(16)]
        row = dict(counts=list(counts), workspace_bytes=workspace_bytes(counts),
                   status=error, cursor=self.abi.lib.position(), reply=reply[4:10],
                   records=self.abi.lib.diagnostic(15), fields=self.abi.lib.diagnostic(16))
        if error:
            self.assertEqual(artifact,b''); self.assertEqual(reply[7],0)
        return artifact, row

    def grow(self, counts, row, limit):
        status, role, minimum, used, _, diagnostic = row['reply']
        self.assertEqual((status,used,diagnostic),(1,0,0),row)
        self.assertIn(role,range(32,39),row)
        table = role-32
        self.assertGreater(minimum,counts[table],row)
        self.assertLessEqual(minimum,4096,row)
        selected = list(counts)
        selected[table] = max(minimum,min(4096,counts[table]*2))
        if workspace_bytes(selected)>limit:
            raise ValueError('workspace_bytes refuses requested directory growth')
        return selected

    def complete(self, source, counts, limit=None):
        limit = self.policy['workspace_bytes'] if limit is None else limit
        rows = []
        for _ in range(self.policy['service_retries']+1):
            artifact,row = self.attempt(source,counts,limit); rows.append(row)
            if row['status']==0:
                self.assertEqual(row['cursor'],len(source))
                return artifact,rows
            counts = self.grow(counts,row,limit)
        self.fail('source did not complete within selected service_retries: '+repr(rows))

    def test_record_growth_for_struct_union_array_and_function_signature(self):
        cases = [b'struct A{int x;};struct B{int y;};int main(){return 0;}\n',
                 b'union A{int x;};union B{int y;};int main(){return 0;}\n',
                 b'typedef int A[2];typedef int B[3];int main(){return 0;}\n',
                 b'int f(int a);int g(char a);int main(){return 0;}\n']
        for source in cases:
            with self.subTest(source=source):
                small=list(self.initial);small[4]=1
                actual,rows=self.complete(source,small)
                self.assertEqual(rows[0]['reply'][:3],[1,36,2])
                expected,_=self.complete(source,self.initial)
                self.assertEqual(actual,expected)

    def test_signature_requests_whole_field_reservation_before_mutation(self):
        source=b'int f(int a,int b,int c);int main(){return 0;}\n'
        small=list(self.initial);small[5]=1
        actual,rows=self.complete(source,small)
        self.assertEqual(rows[0]['reply'][:3],[1,37,4])
        self.assertEqual((rows[0]['records'],rows[0]['fields']),(0,0))
        self.assertEqual(actual,self.complete(source,self.initial)[0])

    def test_nested_record_and_array_rehome_request_field_growth(self):
        cases=[b'struct O{int a;struct I{int b;int c;} d;int e;};int main(){return 0;}\n',
               b'struct O{int a;int b[2][3];int c;};int main(){return 0;}\n']
        for source in cases:
            with self.subTest(source=source):
                small=list(self.initial);small[5]=3
                actual,rows=self.complete(source,small)
                self.assertEqual(rows[0]['reply'][:3],[1,37,4])
                self.assertEqual(rows[0]['fields'],3)
                self.assertEqual(actual,self.complete(source,self.initial)[0])

    def test_encoding_ceiling_invalid_need_and_first_error_stay_terminal(self):
        self.attempt(b'int main(){return 0;}\n',self.initial)
        for table,minimum in [(-1,1),(7,1),(4,0),(4,self.initial[4]),(4,4097),(4,(1<<63)-1)]:
            self.assertEqual(self.abi.lib.tc_table_need(table,minimum,0),8)
            self.assertEqual(self.abi.lib.diagnostic(3025),0)
            self.assertEqual(self.abi.lib.diagnostic(3026),0)
        self.assertEqual(self.abi.lib.tc_table_need(4,33,27),27)
        self.assertEqual(self.abi.lib.diagnostic(3025),0)
        self.assertEqual(self.abi.lib.tc_table_need(4,4096,0),20)
        self.assertEqual((self.abi.lib.diagnostic(3025),self.abi.lib.diagnostic(3026)),(36,4096))

    def test_selected_workspace_ceiling_refuses_without_silent_increase(self):
        source=b'int f(int a,int b,int c);int main(){return 0;}\n'
        counts=[1]*7;limit=workspace_bytes(counts)
        _,row=self.attempt(source,counts,limit)
        # A genuine compiler hint can be valid while the selected byte quota
        # refuses its growth. Use a larger signature to exceed the spare page.
        params=','.join('int a%d'%i for i in range(200))
        source=('int f('+params+');int main(){return 0;}\n').encode()
        _,row=self.attempt(source,counts,limit)
        self.assertEqual(row['reply'][:3],[1,37,201])
        with self.assertRaisesRegex(ValueError,'workspace_bytes'):
            self.grow(counts,row,limit)
        self.assertEqual(self.abi.lib.diagnostic(3026),201)
        actual,_=self.complete(source,counts,2*1024*1024)
        enough=list(self.initial);enough[5]=256
        self.assertEqual(actual,self.complete(source,enough,2*1024*1024)[0])

    def test_all_stdio_sources_retry_from_service_counts_and_match_fixtures(self):
        cases=[(n[:-2],(ROOT/'userspace/lib'/n).read_bytes()) for n in LIBRARIES]
        cases.append(('probe',(ROOT/'userspace/bin/stdio_probe.c').read_bytes()))
        close=(ROOT/'userspace/bin/stdio_close_probe.c').read_bytes()
        cases.extend([('close_control',close),('close_stale',b'#define ANKA_STDIO_REUSE_CLOSED 1\n'+close)])
        for name,source in cases:
            with self.subTest(unit=name):
                data=preprocess(self.pp,source)
                actual,rows=self.complete(data,self.initial)
                self.assertEqual(actual,(ROOT/'src/anka64/userspace_rebuild/stdio_fixtures'/(name+'.aom')).read_bytes())
                print('TC145 workspace preflight: '+json.dumps(dict(unit=name,source_bytes=len(data),
                    attempts=rows,artifact_bytes=len(actual),artifact_sha256=hashlib.sha256(actual).hexdigest())),flush=True)

    def test_complete_changed_producer_compiles_and_links_with_selected_policy(self):
        main_entry.EntryChecks.setUpClass()
        self.addCleanup(main_entry.EntryChecks.doClassCleanups)
        compiler=main_entry.EntryChecks.compiler
        frames=compiler.producer_frames()  # Real Stage-3, protected producer profile 3.
        size=compiler.lib.tc_get(49224);buf=ctypes.create_string_buffer(size);compiler.lib.tc_copy(buf,size)
        self.assertLessEqual(size,self.policy['producer_output_bytes'])
        source=(ROOT/'userspace/system/compiler/ankacc2_abi2.c').read_bytes()
        self.assertLessEqual(len(source)+8,self.policy['producer_source_bytes'])
        status,entry,code,image=main_entry.EntryChecks().link([buf.raw],profile=2,
            capacity=self.policy['producer_output_bytes'])
        self.assertEqual(status,0);self.assertEqual(entry,0)
        print('TC145 producer preflight: '+json.dumps(dict(source_bytes=len(source),aom_bytes=size,
            image_bytes=len(image),code_bytes=code,frame_count=len(frames),
            source_sha256=hashlib.sha256(source).hexdigest(),image_sha256=hashlib.sha256(image).hexdigest())),flush=True)


if __name__=='__main__':
    unittest.main(verbosity=2)
