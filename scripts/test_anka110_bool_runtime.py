#!/usr/bin/env python3
"""Native TC158 diagnostics with the same sources as the two protected guest runs."""
import struct
import unittest

import test_anka110_inline_functions_runtime as support
from test_anka110_main_entry import word, symbols
from test_anka110_preprocessing import tokens
from test_anka110_static_storage import static_manifest
from test_anka110_strings_compiler import sections
from anka_target_headers import generate
from anka_nano_target import load_profile, header

ROOT = support.ROOT
HEADER = (ROOT / "userspace/include/stdbool.h").read_bytes()
EDGE = [("/main.c", 60, "stdbool.h", "stdbool.h")]


class BooleanRuntime(support.CompilerRuntime):
    suite = "TC158"
    guest = ROOT / "src/anka64/userspace_rebuild/bool_tests.rs"

    def preprocess(self, source):
        if source.startswith(b"#include <stdbool.h>"):
            return self.pp.run(source, [("stdbool.h", HEADER)], bindings=EDGE)
        return self.pp.run(source, bindings=[])

    def test_guest_modules_and_both_link_orders(self):
        self.check_guest_members()

    def test_typed_constants_and_macro_rescan(self):
        for expr, want in (
            ("true", "yes"), ("false", "no"), ("bool", "no"), ("true2", "no"),
            ("True", "no"), ("defined(true)", "no"), ("defined(false)", "no"),
            ("defined(bool)", "no"), ("true || (1/0)", "yes"), ("false && (1/0)", "no"),
            ("CAT(tr,ue)", "yes"), ("CAT(fal,se)", "no"), ("tr\\\nue", "yes"),
        ):
            s = ("#define CAT(a,b) a##b\n#if "+expr+"\nyes\n#else\nno\n#endif\n").encode()
            r = self.preprocess(s)
            self.assertEqual((r.status, tokens(r.output)), (0, [want]), expr)
        r = self.preprocess(b"#define true 0\n#define false 1\n#if defined(true) && !true && false\nok\n#endif\n#undef true\n#undef false\nbool t=true;bool f=false;\n")
        self.assertEqual((r.status, tokens(r.output)), (0, tokens(b"ok bool t=true;bool f=false;")))
        for expr in (b"false || (1/0)", b"true && (1/0)"):
            r = self.preprocess(b"#if "+expr+b"\nwrong\n#endif\n")
            self.assertNotEqual(r.status, 0)
            self.assertFalse(r.output)

    def test_authorized_header_and_selected_work(self):
        src = b"#include <stdbool.h>\n#if true\nbool x=false;\n#endif\n"
        r = self.preprocess(src)
        self.assertEqual((r.status, tokens(r.output)), (0, tokens(b"bool x=false;")))
        denied = self.pp.run(src, [("stdbool.h", HEADER)], bindings=[])
        self.assertNotEqual(denied.status, 0)
        self.assertFalse(denied.output)
        for work in (r.work-1, r.work, r.work+1):
            v = self.pp.run(src, [("stdbool.h", HEADER)], bindings=EDGE, selected={"work_steps": work})
            self.assertEqual(v.status == 0, work >= r.work)
            self.assertEqual(v.output, r.output if work >= r.work else b"")
        facts, receipt = generate()
        self.assertIn(b"#define HAVE_STDBOOL_H 1", facts)
        self.assertIn("userspace/include/stdbool.h", receipt["providers"])
        self.assertIn(b"#define HAVE_STDBOOL_H 1", header(load_profile(ROOT/"config/nano-target.json")))

    def test_lexical_type_and_authority_refusals(self):
        for code in (
            "int bool;", "int true;", "typedef int false;", "unsigned bool a;", "bool bool a;",
            "long bool a;", "bool _Bool a;", "struct S{bool a:2;};",
            "int f(){true=0;return 1;}", "int f(){return false++;}",
            "int f(){int *p=true;return 0;}", "int f(){int *p=!false;return 0;}",
            "int f(){int *p=0;return true==p;}", "int f(){return true();}",
            "int f(){const bool b=false;b=1;return b;}",
            "int f(){bool (*p)(bool)=true;return 1;}",
            "int f(){bool b=false;int *p=0;return b==p;}",
            "bool f(bool);int f(bool);",
        ):
            for path in support.PROFILES:
                with self.subTest(code=code, path=path):
                    self.emit((code+"\n").encode(), path, True)

    def test_null_literal_provenance(self):
        for path in support.PROFILES:
            for code in (
                "int main(){int *p=0;p=1>2;return 0;}",
                "int main(){int *p=0;p=(1>=2);return 0;}",
                "int main(){int *p=(true==false);return 0;}",
                "int main(){int *p=1-1;return 0;}",
                "int main(){int *p=-(1-1);return 0;}",
                "int main(){int *p=!0;return 0;}",
                "int main(){int *p=~0;return 0;}",
                "int main(){int *p=false&&true;return 0;}",
                "int main(){int *p=0;return p==(1>2);}",
                "int main(){int *p=0;return (1>2)==p;}",
                "int take(int *p){return 42;}int main(){return take(1>2);}",
                "int main(){bool (*f)(bool)=(1>2);return 0;}",
            ):
                with self.subTest(path=path, code=code):
                    self.emit((code+"\n").encode(), path, reject=True)
            for code in (
                "int main(){int *p=0;p=(false);return (p==false)+(0==p);}",
                "int take(int *p){return 42;}int main(){return take(false);}",
                "int main(){bool (*f)(bool)=false;return 0;}",
                "int main(){bool b=1>2;return b+(1-1);}",
            ):
                with self.subTest(path=path, code=code):
                    self.link([self.emit((code+"\n").encode(), path)])

    def test_alias_canonical_bytes_and_cross_producer_link(self):
        src = b"bool flip(bool x){return !x;}\n"
        peers = []
        for path in support.PROFILES:
            obj = self.emit(src, path)
            self.assertEqual(obj, self.emit(src.replace(b"bool", b"_Bool"), path))
            self.assertEqual(struct.unpack_from("<3Q", obj, symbols(obj)["flip"]+112), (5,1,5))
            app = self.emit(b"_Bool flip(_Bool);int main(void){return 41+flip(false);}\n", path)
            peers.append((obj, app))
            static = self.emit(b"static const bool flags[4]={0,256,1UL<<63,false};int main(){return flags[1];}\n", path)
            objects, _ = static_manifest(sections(static)[1])
            self.assertEqual([o["data"] for o in objects], [bytes([0,1,1,0])])
        for provider, consumer in ((0,1),(1,0)):
            self.link([peers[provider][0], peers[consumer][1]])
            self.link([peers[consumer][1], peers[provider][0]])

    def test_linker_rejects_mutated_fixed_tail_and_va_evidence(self):
        src = b"bool f(bool b,...){void *p;__anka_va_start(p,b);int x=__anka_va_arg(p,int);__anka_va_end(p);return b+x;}int main(void){return f(false,true);}\n"
        for path in support.PROFILES:
            obj = self.emit(src, path)
            self.link([obj])
            self.link([obj], True, 1)
            # Walk frame records and the empty literal/static sections.
            start = word(obj,56)
            pos = start+32
            for _ in range(word(obj,start+24)):
                pos += 32+word(obj,pos+24)*32
            self.assertEqual(obj[pos:pos+24], bytes(24))
            cm = pos+24
            self.assertEqual(word(obj,cm),144)
            pos = cm+72+word(obj,cm+48)*16
            sites = {}
            for _ in range(word(obj,cm+56)):
                sites[word(obj,pos+8)] = pos
                pos += 128+word(obj,pos+112)*96
            call, va = sites[0], sites[1]
            self.assertEqual(word(obj,call+112),2)
            for at, expected, forged in ((call+128,5,1), (call+224,1,5), (va+16,1,5)):
                self.assertEqual(word(obj,at), expected)
                changed = bytearray(obj)
                struct.pack_into("<Q", changed, at, forged)
                self.link([bytes(changed)], True)

    def test_compiler_work_boundary(self):
        keys = support.CONTROL
        limits = [self.policy[k] for k in keys]
        cc = self.entry.compiler
        source = b"static inline bool test(bool x){return !x;}int main(void){return 41+test(false);}\n"
        for path in support.PROFILES:
            try:
                reference = self.emit(source, path)
                used = cc.lib.tc_get(69696) if path=="stage3" else self.abi.lib.diagnostic((69696-49152)//8)
                self.assertGreater(used, 1)
                for n in (used-1, used, used+1):
                    cc.control_limits = limits[:-1]+[n]
                    self.abi.lib.set_controls(*cc.control_limits)
                    image = self.emit(source, path, n < used)
                    if n >= used:
                        self.assertEqual(image, reference)
            finally:
                cc.control_limits = None
                self.abi.lib.set_controls(*limits)


if __name__ == "__main__":
    unittest.main(verbosity=2)
