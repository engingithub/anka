#!/usr/bin/env python3
"""Run the exact TC162 guest input corpus through PP136, both producers and ankald."""
import ast
import re
import unittest
import test_anka110_inline_functions_runtime as support


class Realloc(support.CompilerRuntime):
    guest = support.ROOT / 'src/anka64/userspace_rebuild/realloc_tests.rs'
    suite = 'TC162'

    def preprocess(self, source):
        header = (support.ROOT/'userspace/include/stdlib.h').read_bytes()
        return self.pp.run(source, [('/include/stdlib.h',header)], root='/bin/resize.c')

    def test_tc162_replay(self):
        src = self.guest.read_text().split('const CASES:',1)[1].split('\n];',1)[0]
        rows = re.findall(r'\("([^"]+)", (\w+), &\[\s*(.*?)\s*\]\),',src,re.S)
        self.assertEqual(len(rows),16)
        for label,expected,literals in rows:
            members = ast.literal_eval('[' + literals + ']')
            self.assertIn(expected, ('Exit','Fault','CompileReject','LinkReject'))
            with self.subTest(label=label):
                print('TC162 native',label,expected)
                paths = [[self.emit(m,path,expected=='CompileReject') for m in members]
                         for path in support.PROFILES]
                self.assertEqual(paths[0],paths[1],label)
                if expected=='CompileReject':
                    continue
                for reverse in range(1 + int(len(members)>1)):
                    results = [self.link(modules[::-1] if reverse else modules,expected=='LinkReject')
                               for modules in paths]
                    self.assertEqual(results[0],results[1],label)

    def test_arity_and_signature(self):
        for path in support.PROFILES:
            for fragment in [b'realloc(0)',b'realloc(0,1,2)',b'realloc(1>2,8)']:
                self.emit(b'int main(){void *q='+fragment+b';return 42;}\n',path,True)
            for decl in [b'void *realloc(void *,unsigned long,...);',
                         b'int realloc(void *,unsigned long);',
                         b'void *realloc(char *,unsigned long);']:
                self.emit(decl+b'int main(){return 42;}\n',path,True)


if __name__ == '__main__':
    unittest.main(verbosity=2)
