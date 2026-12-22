#!/usr/bin/env python3
"""SA148: actual PP136, both native C emitters, and ankald diagnostics.
Guest execution and protected pointer authentication are separate.
"""
import ctypes
import re
import struct
import unittest
from pathlib import Path
from anka_preprocessing_native import Engine
from anka_regex_audit import Compilers, limits
import test_anka110_main_entry as entry

ROOT=Path(__file__).resolve().parents[1]
HEADERS=('signal.h','errno.h','anka/signal_adapter.h',
         'anka/signal_internal.h','anka/native_event.h')
MODULES=('userspace/lib/signal.c','userspace/lib/signal_native.c',
         'userspace/lib/errno.c','userspace/bin/signal_adapter_probe.c')

class SignalRuntime(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cc=Compilers(limits());cls.addClassCleanup(cls.cc.close)
        cls.pp=Engine();cls.addClassCleanup(cls.pp.close)
        entry.EntryChecks.setUpClass();cls.addClassCleanup(entry.EntryChecks.doClassCleanups)
        cls.linker=entry.EntryChecks('test_tc135_frame_walk_preserves_hostile_call_and_overlap_rejection')
    def prepare(self,data):
        if isinstance(data,str):data=data.encode()
        if not data.endswith(b'\n'):data+=b'\n'
        members=[(n,(ROOT/'userspace/include'/n).read_bytes()) for n in HEADERS]
        bindings=[]
        for name,src in [('/main.c',data)]+members:
            for m in re.finditer(rb'^\s*#\s*include\s*<([^>]+)>',src,re.M):
                n=m[1].decode();self.assertIn(n,HEADERS)
                bindings.append((name,60,n,n))
        result=self.pp.run(data,members,bindings=sorted(set(bindings)))
        self.assertEqual(result.status,0,(result.status,result.offset))
        return result.output
    def images(self,source,reject=False):
        data=self.prepare(source);rows=self.cc.compile(data)
        if reject:
            for row in rows.values():
                self.assertIsNotNone(row['status'])
                self.assertNotEqual(row['status'],0)
                self.assertFalse(row['emitted'])
            return None
        self.assertEqual([r['status'] for r in rows.values()],[0,0],rows)
        n=rows['stage3']['artifact_bytes'];buf=ctypes.create_string_buffer(n)
        self.cc.stage.lib.tc_copy(buf,n)
        status,image=self.cc.abi.compile(data,self.cc.selected['compiler_output_bytes'])
        self.assertEqual(status,0);self.assertEqual(buf.raw,image)
        return image
    def test_adapter_modules_and_link(self):
        images=[self.images((ROOT/n).read_bytes()) for n in MODULES]
        for modules in ([images[0],images[2],images[3]],images):
            status,_,_,linked=self.linker.link(modules,3)
            self.assertEqual(status,0);self.assertTrue(linked)
        print('SA148: four byte-identical AOMs; local and native-bridge module sets link',flush=True)
    def test_const_aggregate_pointer_read(self):
        self.images('struct S{void (*f)(int);int n;}; int f(const struct S *s){struct S a;a=*s;return a.n;} int main(){return 0;}')
        self.images('struct S{int n;}; int f(const struct S *s){struct S a;a.n=2;*s=a;return 0;} int main(){return 0;}',reject=True)
    def test_native_result_span_and_arity(self):
        for body in ('int a[6];return anka_native_event_io(9,0,0,0,0,a);',
                     'const unsigned long a[6];return anka_native_event_io(9,0,0,0,0,a);',
                     'unsigned long a[6];return anka_native_event_io(9,0,0,0,a);',
                     'unsigned long a[6];return anka_native_event_io(a,0,0,0,0,a);',
                     'unsigned long a[6];int i=0;return anka_native_event_io(i++,i++,0,0,0,a);'):
            self.images('int main(){'+body+'}',reject=True)
        image=self.images('int main(){unsigned long a[6];return anka_native_event_io(9,0,0,0,0,a);}')
        at,n=entry.word(image,32),entry.word(image,40)
        code=struct.unpack_from('<'+'I'*(n//4),image,at)
        traps=[i for i,w in enumerate(code) if w>>26==57]
        # Frame operations also trap; select by immediately preceding syscall MOVI.
        def syscall(i,number):return code[i-1]==((22<<26)|number)
        check=[i for i in traps if code[i-4]==((22<<26)|30)]
        native=[i for i in traps if syscall(i,38)]
        self.assertEqual(len(check),1);self.assertEqual(len(native),1)
        self.assertLess(check[0],native[0])
        snapshots=code[native[0]+1:native[0]+13]
        self.assertEqual(len(snapshots),12)
        for lane in range(6):
            addr,store=snapshots[lane*2:lane*2+2]
            self.assertEqual(addr>>26,45)
            self.assertEqual((addr>>22)&15,8)
            self.assertEqual(store,((43<<26)|(lane<<22)|(8<<18)|3))
        writes=[w for w in code[native[0]+1:] if w>>26==43 and (w>>22)&15==4 and (w>>18)&15==6 and w&3==3]
        self.assertEqual(len(writes),6)
    def test_unselected_surface_is_not_invented(self):
        for body in ('return kill(0,SIGINT);','return raise(SIGINT);','return SIGSTOP;','return SA_RESTART;'):
            self.images('#include <signal.h>\nint main(){'+body+'}',reject=True)

if __name__=='__main__':unittest.main(verbosity=2)
