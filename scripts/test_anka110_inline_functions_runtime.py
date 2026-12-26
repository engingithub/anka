#!/usr/bin/env python3
"""TC157 laptop preflight through PP136, both C producers and the actual C linker."""
import ast
import ctypes
import os
from pathlib import Path
import re
import struct
import unittest

from anka_compiler_policy import selected
from anka_preprocessing_native import Engine
from test_anka110_main_entry import symbols, word
import test_anka110_strings_compiler as native

ROOT = Path(__file__).resolve().parents[1]
GUEST = ROOT / "src/anka64/userspace_rebuild/inline_functions_tests.rs"
PROFILES = ("stage3", "abi2")
CONTROL = ("control_depth", "expression_depth", "case_labels", "control_fixups", "control_work")


class CompilerRuntime(unittest.TestCase):
    guest = GUEST
    suite = "TC157"

    @classmethod
    def setUpClass(cls):
        cls.policy = selected()
        path = Path(os.environ.get("ANKA_STRUCTURES_CONFIG", ROOT / "config/structures.conf"))
        config = dict(line.split("=", 1) for line in path.read_text().splitlines()
                      if line and not line.startswith("#"))
        cls.structures = tuple(int(config[k]) for k in
                               ("object_bytes", "frame_bytes", "array_elements", "shape_records", "nesting"))
        cls.tables = tuple(cls.policy[k] for k in ("bootstrap_aliases", "bootstrap_locals", "bootstrap_enums"))
        native.StringCompilerChecks.setUpClass()
        cls.addClassCleanup(native.StringCompilerChecks.doClassCleanups)
        tools = native.StringCompilerChecks("test_decoding_exact_payload_and_one_terminator")
        cls.entry, cls.abi, cls.pp = tools.entry, tools.abi, Engine()
        cls.addClassCleanup(cls.pp.close)
        cls.abi.lib.set_structures(*cls.structures)
        print(cls.suite, "selected compiler policy", cls.policy, "structures", cls.structures, flush=True)

    def preprocess(self, source):
        return self.pp.run(source, root="main.c", bindings=[])

    def emit(self, source, path, reject=False):
        self.assertTrue(source.endswith(b"\n"))
        pp = self.preprocess(source)
        self.assertEqual(pp.status, 0, (pp, source))
        cap = self.policy["application_output_bytes"]
        if path == "abi2":
            status, image = self.abi.compile(pp.output, cap)
        else:
            cc = self.entry.compiler
            status, image = cc.compile(pp.output, cap, protected=True, structures=self.structures, counts=self.tables)
            if not status:
                size = cc.lib.tc_get(49224)
                buf = ctypes.create_string_buffer(size)
                cc.lib.tc_copy(buf, size)
                image = buf.raw
        self.assertEqual(bool(status), reject, (path, status, source))
        if reject:
            self.assertEqual(image, b"")
        else:
            self.assertEqual(word(image, 8), 6)
            self.assertEqual(word(image, 24), len(image))
        return image

    def link(self, inputs, reject=False, work=None):
        status, entry, code, image = self.entry.link(inputs, 3, type_work=work)
        self.assertEqual(bool(status), reject, (status, entry, code))
        self.assertEqual(bool(image), not reject)
        return status, image

    def check_guest_members(self):
        raw = self.guest.read_text().split("const CASES:", 1)[1].split("\n];", 1)[0]
        rows = re.findall(r'\("([^"]+)", (\w+), &\[\s*(.*?)\s*\]\),', raw, re.S)
        self.assertGreater(len(rows), 0)
        self.assertEqual(len(rows), raw.count('("'))
        for label, expected, members in rows:
            sources = ast.literal_eval("[" + members + "]")
            self.assertTrue(sources)
            self.assertIn(expected, ("CompileReject", "LinkReject", "Exit", "Fault"))
            for path in PROFILES:
                with self.subTest(label=label, path=path):
                    modules = [self.emit(src, path, expected == "CompileReject") for src in sources]
                    if expected == "CompileReject":
                        continue
                    for order in (modules, modules[::-1]):
                        self.link(order, expected == "LinkReject")

class InlineRuntime(CompilerRuntime):
    def test_exact_guest_members(self):
        self.check_guest_members()

    def test_declaration_folds(self):
        for path in PROFILES:
            for decl in (
                "inline static int inline f(void){return 42;}",
                "static int f(void);extern inline int f(void){return 42;}",
                "static inline int f(void);int f(void){return 42;}",
                "int f(void);int inline f(void){return 42;}",
                "inline int f(void){return 42;}int f(void);",
                "inline extern int f(void){return 42;}",
                "static inline int f(void),g(void);int f(void){return 42;}",
            ):
                with self.subTest(path=path, decl=decl):
                    blob = self.emit((decl + "int main(void){return f();}\n").encode(), path)
                    self.assertEqual(word(blob, symbols(blob)["f"]+72), 3 if "static" in decl else 1)
                    self.link([blob])
            for decl in (
                "inline int object;", "int inline (*p)(int);", "typedef inline int T;",
                "inline typedef int T;", "inline int;", "struct S{inline int v;};",
                "int f(inline int x);", "inline int main(void);", "inline int f(void);",
                "extern inline int f(void);", "extern static inline int f(void);",
                "static static inline int f(void);", "register inline int f(void);",
                "int f(void);static inline int f(void){return 42;}",
                "inline int f(char);inline int f(int x){return x;}",
                "inline int f(void){return 0;}inline int f(void){return 1;}",
                "inline int f(void){static int n;return n;}",
                "static int n;inline int f(void){return n;}",
                "static int n;inline int f(void){return sizeof(n);}",
                "int use(void){static inline int f(void);return 0;}",
                "int use(void){inline int f(void){return 0;}return 0;}",
                "int use(void){{extern int f(void);}return f();}",
                "int use(void){inline int f(void);return 0;}",
                "int use(void){int n=0;return n();}",
            ):
                with self.subTest(path=path, decl=decl):
                    self.emit((decl + "int main(void){return 42;}\n").encode(), path, True)

    def test_symbol_evidence_and_relocations(self):
        for path in PROFILES:
            with self.subTest(path=path):
                used = self.emit(b"inline int f(int x){return 7;}int main(){int (*p)(int)=f;return p(f(21));}\n", path)
                f = symbols(used)["f"]
                self.assertEqual(struct.unpack_from("<4Q", used, f+72), (2, 1, 0, 0))
                self.assertEqual(word(used, 104), 2)
                self.assertEqual(word(used, word(used, 56)+24), 1)
                self.assertEqual({word(used, word(used, 96)+i*48+24) for i in range(2)}, {1, 2})
                self.assertEqual(self.link([used], True)[0], 4)
                # A declaration may never be substituted for a live relocation.
                changed = bytearray(used)
                struct.pack_into("<Q", changed, f+80, 3)
                self.assertEqual(self.link([bytes(changed)], True)[0], 2)
                provider = self.emit(b"int f(int n){return n+1;}\n", path)
                self.link([used, provider])
                unused = self.emit(b"inline int f(int n){return n+1;}\n", path)
                pos = symbols(unused)["f"]
                self.assertEqual(struct.unpack_from("<4Q", unused, pos+72), (2, 3, 0, 0))
                self.assertEqual(word(unused, 40), 0)
                app = self.emit(b"int main(void){return 42;}\n", path)
                self.link([unused, app])
                wrong = self.emit(b"int f(char n){return n;}\n", path)
                self.assertEqual(self.link([unused, app, wrong], True)[0], 5)
                self.assertEqual(self.link([used, wrong], True)[0], 5)
                for at, value in ((72, 1), (88, 1), (96, 4), (104, 1)):
                    corrupt = bytearray(unused)
                    struct.pack_into("<Q", corrupt, pos+at, value)
                    self.link([app, bytes(corrupt)], True)

    def test_charged_replay_and_refusal(self):
        original = [self.policy[k] for k in CONTROL]
        cc = self.entry.compiler
        source = b"inline int f(int x){return x;}int main(void){return 42;}\n"
        try:
            for path in PROFILES:
                # Measure this workload, then check both sides of its boundary.
                self.emit(source, path)
                spent = (cc.lib.tc_get(69696) if path == "stage3"
                         else self.abi.lib.diagnostic((69696-49152)//8))
                self.assertGreater(spent, 1)
                for allowance in (spent-1, spent, spent+1):
                    controls = original[:-1]+[allowance]
                    cc.control_limits = controls
                    self.abi.lib.set_controls(*controls)
                    image = self.emit(source, path, allowance < spent)
                    if image:
                        self.link([image], True, 1)
                        self.link([image])
                cc.control_limits = None
                self.abi.lib.set_controls(*original)
        finally:
            cc.control_limits = None
            self.abi.lib.set_controls(*original)


if __name__ == "__main__":
    unittest.main(verbosity=2)
