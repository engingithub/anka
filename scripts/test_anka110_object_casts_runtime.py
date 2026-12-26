#!/usr/bin/env python3
"""TC160 native producer and linker checks. Guest execution checks permissions."""
import unittest
import test_anka110_inline_functions_runtime as support
from test_anka110_static_storage import static_manifest


class ObjectCasts(support.CompilerRuntime):
    guest = support.ROOT / "src/anka64/userspace_rebuild/object_casts_tests.rs"
    suite = "TC160"

    def test_guest_inputs(self):
        self.check_guest_members()

    def test_static_displacements(self):
        src = (b"int a[2];char *p=(char *)(a+1);char *q=(char *)a+1;"
               b"char *r=((char *)(a+1))+1;char *s=(char *)(void *)(a+1);"
               b"int main(){return 42;}\n")
        for path in support.PROFILES:
            image = self.emit(src, path)
            status, _, size, linked = self.entry.link([image], 3)
            self.assertEqual(status, 0)
            objects, _ = static_manifest(linked[(size+7)&~7:])
            self.assertEqual([o["relocations"] for o in objects], [[]] +
                             [[(0, 0, pos, 0, 16)] for pos in (8, 1, 9, 8)])

    def test_invalid_initializers(self):
        for path in support.PROFILES:
            for expr in (b"(char *)(a+3)", b"(char *)a+17", b"(char *)42", b"a"):
                self.emit(b"int a[2];char *p="+expr+b";int main(){return 0;}\n", path, True)


if __name__ == "__main__":
    unittest.main()
