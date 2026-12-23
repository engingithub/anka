#!/usr/bin/env python3
"""FM150 exact PP136 + both native AnkaCC compiler/linker paths, no Rust."""
import unittest
import subprocess,tempfile
from pathlib import Path
from anka_preprocessing_native import Engine
from anka_regex_audit import includes
import test_anka110_strings_compiler as strings
from test_anka110_strings_compiler import sections
ROOT=Path(__file__).resolve().parents[1]
HEADERS=('sys/stat.h','sys/types.h','stddef.h','anka/metadata.h','anka/path.h',
         'stdlib.h','errno.h','limits.h','dirent.h')
LIBS=('stat.c','dirent.c','errno.c')
def preprocess(engine,source,root='/bin/fm150.c'):
    members=[('/include/'+n,(ROOT/'userspace/include'/n).read_bytes()) for n in HEADERS]
    members += [('/lib/'+n,(ROOT/'userspace/lib'/n).read_bytes()) for n in LIBS]
    edges=[]
    for requester,data in [(root,source)]+members:
        for delimiter,spelling,_ in includes(data):
            if delimiter==60 and spelling in HEADERS:
                edges.append((requester,delimiter,spelling,'/include/'+spelling))
            elif delimiter==34 and spelling.startswith('../lib/') and spelling[7:] in LIBS:
                edges.append((requester,delimiter,spelling,spelling[2:]))
    return engine.run(source,root=root,members=members,bindings=sorted(set(edges)))
class MetadataCompiler(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        strings.StringCompilerChecks.setUpClass()
        cls.addClassCleanup(strings.StringCompilerChecks.doClassCleanups)
        cls.c=strings.StringCompilerChecks('test_decoding_exact_payload_and_one_terminator')
        cls.pp=Engine();cls.addClassCleanup(cls.pp.close)
    def module(self,source,path,profile):
        p=preprocess(self.pp,source,path);self.assertEqual(p.status,0,p)
        status,module=self.c.compile(p.output.decode(),profile)
        self.assertEqual(status,0,(path,profile,status))
        code,meta=sections(module);self.assertTrue(code and meta)
        return module
    def test_host_projection_known_unknown_range_and_denial(self):
        with tempfile.TemporaryDirectory() as directory:
            binary=Path(directory)/'fm-projection'
            subprocess.run(['cc','-std=c11','-funsigned-char','-fno-builtin','-I',str(ROOT/'userspace/include'),
                            str(ROOT/'scripts/file-metadata-native-witness.c'),'-o',str(binary)],check=True)
            subprocess.run([str(binary)],check=True)
    def test_header_layout_and_actual_library_both_paths(self):
        caller=(ROOT/'userspace/bin/file_metadata_probe.c').read_bytes()
        for profile in ('stage3','abi2'):
            with self.subTest(profile=profile):
                c=self.module(caller,'/bin/fm150.c',profile)
                self.assertEqual(self.c.entry.link([c],3)[0],0)
    def test_separate_modules_mixed_paths(self):
        source=b'#include <sys/stat.h>\nint main(){struct stat s;return stat("/file",&s);}\n'
        for a,b in [('stage3','abi2'),('abi2','stage3')]:
            with self.subTest(provider=a,caller=b):
                modules=[self.module(b'#include "../lib/stat.c"\n','/bin/stat.c',a),
                         self.module(b'#include "../lib/dirent.c"\n','/bin/dir.c',a),
                         self.module(b'#include "../lib/errno.c"\n','/bin/error.c',a),
                         self.module(source,'/bin/main.c',b)]
                self.assertEqual(self.c.entry.link(modules,3)[0],0)
if __name__=='__main__':unittest.main(verbosity=2)
