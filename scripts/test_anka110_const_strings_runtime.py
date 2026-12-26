#!/usr/bin/env python3
"""TC159. Native diagnostics of actual guest tools. No host libc substitution."""
import json
import struct
import unittest

import test_anka110_inline_functions_runtime as support
from test_anka110_main_entry import word
from test_anka110_preprocessing import tokens

ROOT = support.ROOT
LIB = b'#include "string.c"\n'
INC = b'#include <string.h>\n#include <strings.h>\n'
HEADERS = ("string.h", "strings.h", "stddef.h")
VIEWS = [(name, (ROOT / "userspace/include" / name).read_bytes()) for name in HEADERS]
EDGES = [("/main.c", 60, name, name) for name in HEADERS]
EDGES += [(name, 60, "stddef.h", "stddef.h") for name in HEADERS[:2]]
API = json.loads((ROOT / "docs/CONST_STRINGS_API.json").read_text())
# ATY1 reference = kind, depth, tag, low and high qualifier words.
TYPES = {"Int": (1,0,0), "Size": (12,0,0), "Mem": (3,1,0), "CMem": (3,1,4),
         "Char": (2,1,0), "CChar": (2,1,4), "State": (2,2,0)}


def signatures(obj):
    pos = word(obj,96) + word(obj,104)*48
    if obj[pos:pos+8] != b"ANKATY1\0":
        raise AssertionError("missing ATY1")
    count, entries = struct.unpack_from("<QQ",obj,pos+24)
    pos += 40
    for _ in range(count):
        pos += 112 + word(obj,pos+88)*176
    rows = {}
    for _ in range(entries):
        name = obj[pos:pos+64].split(b"\0",1)[0].decode()
        arity = word(obj,pos+72)
        rows[name] = (word(obj,pos+64)>>2,
                      [obj[pos+80+96*j:pos+176+96*j] for j in range(arity+1)])
        pos += 80 + 96*(1+max(8,arity))
    if pos != len(obj):
        raise AssertionError("unconsumed type bytes")
    return rows


def reference(kind):
    tag,depth,cv = TYPES[kind]
    return struct.pack("<QQ64xQQ",tag,depth,cv,0)


class ConstRuntime(support.CompilerRuntime):
    suite = "TC159"
    guest = ROOT / "src/anka64/userspace_rebuild/const_strings_tests.rs"

    def preprocess(self, source):
        if source.startswith(b'#include "string.c"'):
            return self.pp.run(source,[("string.c",(ROOT/"userspace/lib/string.c").read_bytes())],
                               bindings=[("/main.c",34,"string.c","string.c")])
        if source.startswith(b"#include <"):
            return self.pp.run(source,VIEWS,bindings=EDGES)
        return self.pp.run(source,bindings=[])

    def test_01_preprocessor_and_authority(self):
        source = INC + b"""#include <string.h>
#if __ANKA_C23_SEARCH__ != 1 || !defined(strchr)
#error TC159
#endif
strchr(a++,x)
(strchr)(a,x)
#undef strchr
strchr(a,x)
"""
        r = self.preprocess(source)
        self.assertEqual(r.status,0,r)
        tail = tokens(b"__anka_c23_strchr((a++),(x)) (strchr)(a,x) strchr(a,x)")
        self.assertEqual(tokens(r.output)[-len(tail):],tail)
        for work in (r.work-1, r.work, r.work+1):
            result = self.pp.run(source,VIEWS,bindings=EDGES,selected={"work_steps":work})
            self.assertEqual(result.status==0,work>=r.work)
            self.assertEqual(result.output,r.output if work>=r.work else b"")
        for edges in ([], [e for e in EDGES if e[0]!="string.h"]):
            r = self.pp.run(source,VIEWS,bindings=edges)
            self.assertNotEqual(r.status,0)
            self.assertFalse(r.output)

    def test_02_every_reference_and_cross_producer_link(self):
        self.assertEqual(len(API),28)
        providers = []
        callers = []
        source = INC + b"size_t f(const char *msgctxt){size_t msgctxt_len=strlen(msgctxt)+1;return msgctxt_len;}int main(void){return f(\"a\");}\n"
        # Force imports even when unused declarations are elided. This function
        # is type-checked and linked only. It is never called by main.
        values = dict(Int="0", Size="n", Char="d", Mem="d", CMem="s", CChar="s", State="state")
        calls = "".join(row["name"]+"("+",".join(values[k] for k in row["params"])+");"
                        for row in API)
        source += ("void all_api(char *d,const char *s,size_t n,char **state){"+
                   calls+"return;}\n").encode()
        for path in support.PROFILES:
            lib = self.emit(LIB,path)
            providers.append(lib)
            table = signatures(lib)
            for row in API:
                expected = [reference(k) for k in [row['result']]+row['params']]
                self.assertEqual(table[row['name']],(0,expected),(path,row['name']))
            obj = self.emit(source,path)
            imports = signatures(obj)
            for row in API:
                key = row["name"]
                self.assertEqual(imports[key],table[key],(path,key))
            callers.append(obj)
        for obj in callers:
            for lib in providers:
                self.link([obj,lib])
                self.link([lib,obj])
        self.link([callers[0],providers[0]],True,1)

    def test_03_qualifier_controls(self):
        for path in support.PROFILES:
            for expr in ("strchr(p,0)", "strrchr(p,0)", "strstr(p,p)", "strpbrk(p,p)", "memchr(p,0,1)"):
                with self.subTest(path=path,expr=expr):
                    for ty in ("const char *","char *"):
                        source = "int main(void){"+ty+"p=\"a\";char *q="+expr+";return q!=0;}\n"
                        self.emit(INC+source.encode(),path,ty.startswith("const"))
            for src in (
                b"int main(){const char *p=\"a\";*strchr(p,97)=0;return 0;}",
                b"int main(){const char *p=\"a\";return strcpy(p,p)!=0;}",
                b"int main(){const char *p=\"a\";return strtok(p,p)!=0;}",
                b"int main(){int n=0;char *p=(char *)n;return 0;}",
                b"int main(){void *p=(void *)(2<1);return 0;}",
                b"int main(){char *p=(char *)1;return 0;}",
                b"int main(){int (*f)(const char *)=strlen;return 0;}",
                b"int main(){return strlen(42);}",
            ):
                self.emit(INC+src+b"\n",path,True)
            self.emit(b"char *strchr(char *p,int c);int main(){return __anka_c23_strchr(\"a\",97)!=0;}\n",path,True)
            self.emit(INC+b"#undef strchr\nint main(){const char *p=\"a\";char *q=strchr(p,0);return q!=0;}\n",path)

    def test_04_call_argument_evidence(self):
        for path in support.PROFILES:
            src = b"unsigned long length(const char *s){return 42;}int main(void){return length(0);}\n"
            obj = self.emit(src,path)
            self.link([obj])
            at = word(obj,56)+32
            for _ in range(word(obj,word(obj,56)+24)):
                at += 32+word(obj,at+24)*32
            self.assertEqual(obj[at:at+24],bytes(24))
            cm = at+24
            self.assertEqual((word(obj,cm),word(obj,cm+56)),(144,1))
            site = cm+72+word(obj,cm+48)*16
            self.assertEqual(word(obj,site+112),1)
            self.assertEqual(obj[site+128:site+224],reference('CChar'))
            for off, forged in ((0,3),(8,2),(80,0),(80,8),(88,1)):
                bad = bytearray(obj)
                struct.pack_into("<Q",bad,site+128+off,forged)
                self.link([bytes(bad)],True)

    def test_05_rust_guest_sources_native_preflight(self):
        self.check_guest_members()


if __name__ == "__main__":
    unittest.main(verbosity=2)
