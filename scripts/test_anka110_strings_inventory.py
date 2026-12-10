#!/usr/bin/env python3
"""Inventory scanner regressions; these do not compile nano or prove strings."""
import importlib.util
from pathlib import Path
import tempfile
import unittest

spec = importlib.util.spec_from_file_location('inventory', Path(__file__).with_name('inventory-anka110-strings.py'))
scan = importlib.util.module_from_spec(spec)
spec.loader.exec_module(scan)


class InventoryChecks(unittest.TestCase):
    def test_comments_quotes_and_directives_are_not_calls(self):
        source = '''// strlen(fake)
/* memcpy(fake) */
#define LENGTH(s) strlen(s)
char *text = "strcpy(fake)";
int f(){char c='(';return strlen("a\\\"b") + strcmp("x", "y");}
'''
        self.assertEqual([(n,k,line) for n,k,line,_ in scan.sites(source)],
                         [('strlen','call',5),('strcmp','call',5)])

    def test_definitions_and_declarations_are_separate(self):
        source = 'int strlen(char *s);\nint strlen(char *s){return 0;}\nint f(){return strlen("a");}'
        self.assertEqual([(n,k) for n,k,_,_ in scan.sites(source)],
                         [('strlen','declaration'),('strlen','definition'),('strlen','call')])

    def test_all_conditional_branches_and_nested_calls_are_kept(self):
        source = 'int f(){\n#ifdef X\nmemcpy(a,b,strlen(b));\n#else\nmemmove(a,b,4);\n#endif\n}'
        self.assertEqual([(n,k,line) for n,k,line,_ in scan.sites(source)],
                         [('memcpy','call',3),('strlen','call',3),('memmove','call',5)])

    def test_multiline_directive_and_escaped_quote(self):
        source = '#define X \\\n strlen(fake)\nint f(){return strcmp("\\\"strlen(x)", "z");}'
        self.assertEqual([(n,k) for n,k,_,_ in scan.sites(source)], [('strcmp','call')])

    def test_malformed_input_is_refused(self):
        for source in ['/* missing', '"missing', 'int f(){strlen(']:
            with self.subTest(source=source), self.assertRaises(ValueError):
                list(scan.sites(source))

    def test_inventory_is_deterministic_and_pins_source_bytes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);(root/'src').mkdir()
            path=root/'src/x.c';path.write_text('int f(){return strlen("a");}')
            first=scan.inventory(root)
            self.assertEqual(first,scan.inventory(root))
            path.write_text('int f(){return strlen("b");}')
            second=scan.inventory(root)
            self.assertEqual(first['functions'],second['functions'])
            self.assertNotEqual(first['source_tree_sha256'],second['source_tree_sha256'])


if __name__ == '__main__':
    unittest.main(verbosity=2)
