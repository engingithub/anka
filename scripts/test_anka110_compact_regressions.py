#!/usr/bin/env python3
"""Replay the actual small Rust linker fixtures through native guest C.

This is diagnostic evidence, not execution of Rust or the Anka CPU. Fixture
instructions, metadata, signatures and hostile word mutations are read from
the Rust source so a copied fixture cannot silently diverge.
"""
from __future__ import annotations
import ast
import operator
import re
import struct
import unittest
import test_anka110_main_entry as entry_checks
from test_anka110_main_entry import ROOT, word


def expression(text, names=None):
    text = re.sub(r'\b(\d+)u64\b', r'\1', text).replace('u64::MAX', str((1 << 64) - 1))
    ops = {ast.Add: operator.add, ast.Sub: operator.sub, ast.LShift: operator.lshift,
           ast.BitOr: operator.or_}

    def read(node):
        if isinstance(node, ast.Constant) and type(node.value) is int:
            return node.value
        if isinstance(node, ast.Name) and names and node.id in names:
            return names[node.id]
        if isinstance(node, (ast.List, ast.Tuple)):
            return [read(item) for item in node.elts]
        if isinstance(node, ast.BinOp) and type(node.op) in ops:
            return ops[type(node.op)](read(node.left), read(node.right))
        raise ValueError('unsupported fixture expression: ' + text)
    return read(ast.parse(text, mode='eval').body)


def function(source, name):
    found = re.search(r'\bfn ' + name + r'\([^\n]*\).*?\n}', source, re.S)
    if not found:
        raise ValueError('missing fixture function ' + name)
    return re.sub(r'//[^\n]*', '', found.group())


def module(code, metadata, symbols, relocations):
    rodata = (112 + len(code) + 7) & ~7
    syms = rodata + len(metadata)
    relocs = syms + len(symbols) * 160
    data = bytearray(b'ANKAOM1\0')
    data.extend(struct.pack('<13Q', 4, 112, relocs + len(relocations) * 48, 112,
                            len(code), 4, rodata, len(metadata), 8, syms,
                            len(symbols), relocs, len(relocations)))
    data.extend(code)
    data.extend(bytes(rodata - len(data)))
    data.extend(metadata)
    for name, binding, value, params in symbols:
        data.extend(struct.pack('<Q64s11Q', len(name), name.encode(), binding, 1,
                                1 if binding == 1 else 0, value, 0, 1, len(params),
                                *(list(params) + [0] * (4 - len(params)))))
    for offset, symbol in relocations:
        data.extend(struct.pack('<6Q', 1, offset, 4, 1, symbol, 0))
    return data


def protected_fixtures(source):
    body = function(source, 'protected_test_modules')
    opcodes = dict((name, int(value, 16)) for name, value in re.findall(
        r'name:\s*"(\w+)",\s*opcode:\s*(0x[0-9A-Fa-f]+)', (ROOT / 'src/anka64/desc.rs').read_text()))
    inputs = []
    for label in ('caller', 'callee'):
        part = body[body.index('let mut ' + label):]
        words = []
        for instruction, arguments in re.findall(label + r'\.(\w+)\(([^()]*)\);', part):
            args = [int(a.strip()) for a in arguments.split(',') if a.strip()]
            encoded = opcodes[instruction] << 26
            if instruction == 'plocal':
                encoded |= (args[0] << 22) | args[1]
            elif args:
                encoded |= args[0]
            words.append(encoded)
        metadata = expression(re.search(r'let metadata: Vec<u8> = (\[.*?\])\s*\.iter', part, re.S).group(1))
        call = re.search(r'protected_test_aom\(&' + label + r'\.to_bytes\(\), &metadata,\s*&(\[.*?\]), &(\[.*?\])\);', part, re.S)
        symbols = ast.literal_eval(call.group(1).replace('&', ''))
        relocations = ast.literal_eval(call.group(2))
        inputs.append(module(struct.pack('<' + 'I' * len(words), *words),
                             struct.pack('<' + 'Q' * len(metadata), *metadata), symbols, relocations))
    return inputs


class CompactRegressionChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        entry_checks.EntryChecks.setUpClass()
        cls.addClassCleanup(entry_checks.EntryChecks.doClassCleanups)
        cls.linker = entry_checks.EntryChecks()
        cls.source = (ROOT / 'src/anka64/ankald_tests.rs').read_text()

    def link(self, inputs):
        return self.linker.link([bytes(data) for data in inputs], 3)

    def test_exact_rust_fixtures_link_with_current_static_trailer(self):
        inputs = protected_fixtures(self.source)
        status, entry, size, image = self.link(inputs)
        self.assertEqual((status, entry, size, len(image)), (0, 0, 112, 360))
        self.assertEqual(image[12:16], inputs[0][124:128])
        # A real arithmetic neighbor is legal and remains byte-exact.
        adjacent = inputs[0].copy()
        struct.pack_into('<I', adjacent, 124, (22 << 26) | (4 << 22) | 42)
        status, _, _, linked = self.link([adjacent, inputs[1]])
        self.assertEqual(status, 0)
        self.assertEqual(linked[12:16], adjacent[124:128])

    def test_every_rust_hostile_linker_case_including_cases_after_first_failure(self):
        caller, callee = protected_fixtures(self.source)
        reloc, rodata = word(caller, 96), word(caller, 56)
        body = function(self.source, 'p108_protected_link_guest_rejects_bad_frame_and_relocation_slots')
        mutations = expression(re.search(r'for \(offset, value\) in (\[.*?\])\s*\{', body, re.S).group(1),
                               {'reloc': reloc, 'rodata': rodata})
        self.assertEqual(len(mutations), 8)
        for offset, value in mutations:
            with self.subTest(offset=offset, value=value):
                bad = caller.copy()
                struct.pack_into('<Q', bad, offset, value)
                self.assertEqual(self.link([bad, callee])[0], 9)
        duplicate = caller.copy()
        duplicate.extend(caller[reloc:reloc + 48])
        struct.pack_into('<Q', duplicate, 24, len(duplicate))
        struct.pack_into('<Q', duplicate, 104, 2)
        self.assertEqual(self.link([duplicate, callee])[0], 9)
        missing = caller[:reloc]
        struct.pack_into('<Q', missing, 24, len(missing))
        struct.pack_into('<Q', missing, 104, 0)
        self.assertEqual(self.link([missing, callee])[0], 9)
        large_tag = caller.copy()
        struct.pack_into('<Q', large_tag, word(caller, 80) + 112, 1 << 62)
        self.assertEqual(self.link([large_tag, callee])[0], 2)


if __name__ == '__main__':
    unittest.main(verbosity=2)
