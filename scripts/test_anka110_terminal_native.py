#!/usr/bin/env python3
"""Compile actual SA148 terminal C modules with PP136, both AnkaCCs and ankald.
No Rust; native emission/linking is not execution acceptance.
"""
import unittest
import os
import struct
from pathlib import Path
import test_anka110_signal_adapter_runtime as sa

class TerminalNative(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        sa.HEADERS=sa.HEADERS+('anka/terminal.h',)
        sa.SignalRuntime.setUpClass()
        cls.addClassCleanup(sa.SignalRuntime.doClassCleanups)
    def test_terminal_modules_byte_identical_and_link(self):
        native=sa.SignalRuntime('test_adapter_modules_and_link')
        modules=('userspace/lib/signal.c','userspace/lib/terminal.c',
                 'userspace/lib/errno.c','userspace/bin/terminal_adapter_probe.c')
        images=[native.images((sa.ROOT/n).read_bytes()) for n in modules]
        status,entry,code,linked=native.linker.link(images,3)
        self.assertEqual(status,0)
        self.assertTrue(linked)
        # Optional laptop acceptance fixture; exact bytes from either native
        # emitter (compared above), never an asserted guest compiler result.
        path=os.environ.get('ANKA_TERMINAL_NATIVE_FIXTURE')
        if path:
            self.assertLess(entry,code)
            self.assertLess((code+7)&~7,len(linked))
            target=Path(path);target.parent.mkdir(parents=True,exist_ok=True)
            target.write_bytes(struct.pack('<QQQQ',0x5341313438544552,len(linked),code,entry)+linked)
        print('SA148 terminal: four byte-identical AOMs and exact selected module link; no guest execution',flush=True)

if __name__=='__main__':unittest.main(verbosity=2)
