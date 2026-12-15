#!/usr/bin/env python3
"""TC134 live compiler-frame diagnostics. Native calls are not Fabric acceptance."""
import ctypes
import os
from pathlib import Path
import shlex
import subprocess
import sys
import unittest

import test_anka110_short_circuit as logic
from test_anka110_subscript import AbiCompiler


class CompilerRegistryChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        logic.NativeLogic.setUpClass()
        cls.addClassCleanup(logic.NativeLogic.doClassCleanups)
        stage = logic.NativeLogic('test_recursive_parser_frame_stays_small')
        cls.frames = stage.producer_frames()
        cls.compiler = AbiCompiler()
        cls.addClassCleanup(cls.compiler.close)
        # Weigh the actual native parser's live calls using the actual protected
        # producer manifest. Ignore native-only adapters (shifts, memory, etc.).
        rows = ',\n'.join('{(void*)%s,%d}' %
                         ('abi_main' if name == 'main' else name, count)
                         for name, count in cls.frames.items())
        hooks = r'''
#define NI __attribute__((no_instrument_function))
static struct {void *fn;word locals;} frame_weights[] = { FRAME_WEIGHTS };
static word live_locals, peak_locals, live_frames, peak_frames;
NI void __cyg_profile_func_enter(void *fn,void *site){
    (void)site;
    for(unsigned i=0;i<sizeof(frame_weights)/sizeof(frame_weights[0]);i++){
        if(frame_weights[i].fn==fn){
            live_locals+=frame_weights[i].locals;live_frames++;
            if(live_locals>peak_locals){peak_locals=live_locals;peak_frames=live_frames;}
            return;
        }
    }
}
NI void __cyg_profile_func_exit(void *fn,void *site){
    (void)site;
    for(unsigned i=0;i<sizeof(frame_weights)/sizeof(frame_weights[0]);i++){
        if(frame_weights[i].fn==fn){
            assert(live_frames>0 && live_locals>=frame_weights[i].locals);
            live_locals-=frame_weights[i].locals;live_frames--;return;
        }
    }
}
NI void trace_reset(void){assert(live_locals==0 && live_frames==0);peak_locals=0;peak_frames=0;}
NI word trace_value(word field){
    if(field==0)return live_locals;if(field==1)return live_frames;
    if(field==2)return peak_locals;return peak_frames;
}
'''.replace('FRAME_WEIGHTS', rows)
        path = Path(cls.compiler.temp.name)
        (path / 'trace.c').write_text((path / 'abi.c').read_text() + hooks)
        flags = ['-Wl,-Bsymbolic'] if sys.platform.startswith('linux') else []
        result = subprocess.run(shlex.split(os.environ.get('CC', 'cc')) +
                                ['-std=c99', '-O0', '-fwrapv', '-shared', '-fPIC',
                                 '-finstrument-functions', *flags, str(path / 'trace.c'),
                                 '-o', str(path / 'trace.so')], capture_output=True, text=True)
        if result.returncode:
            raise AssertionError(result.stderr[-8000:])
        cls.compiler.lib = ctypes.CDLL(str(path / 'trace.so'))
        cls.compiler.configure_library()
        w = ctypes.c_int64
        for name, args, result in [
            ('compile', [ctypes.c_char_p, w, w], w), ('length', [], w),
            ('copy', [ctypes.c_void_p, w], None), ('trace_reset', [], None),
            ('trace_value', [w], w),
        ]:
            fn = getattr(cls.compiler.lib, name)
            fn.argtypes, fn.restype = args, result

    def traced_compile(self, source):
        self.compiler.lib.trace_reset()
        status, image = self.compiler.compile(source)
        self.assertEqual(status, 0, source)
        self.assertEqual(self.compiler.lib.trace_value(0), 0, 'all compiler locals returned')
        self.assertEqual(self.compiler.lib.trace_value(1), 0, 'all compiler calls returned')
        peak = self.compiler.lib.trace_value(2)
        self.assertGreater(peak, self.frames['main'])
        return image, peak

    def test_nested_tc122_expression_completes_and_repeated_calls_release_locals(self):
        peaks = []
        for expression in ('0&&*p', '1||*p', '1||(0&&*p)', '0&&(1||*p)',
                           '1&&*p', '0||*p', '0&*p', '1|*p'):
            source = 'int main(){char b[1];char *p=b+1;return syscall(0,' + expression + ',0,0);}'
            first = self.traced_compile(source)
            self.assertEqual(self.traced_compile(source), first)
            peaks.append(first[1])
        self.assertGreater(peaks[2], peaks[0], 'nested source keeps additional parser frames live')
        print(f'TC134 native producer locals: flat={peaks[0]}, nested={peaks[2]}; '
              'five ABI region identities are additional; repeated calls return to zero', flush=True)

    def test_complete_string_probe_uses_the_same_live_call_measurement(self):
        root = Path(__file__).resolve().parents[1]
        library = (root / 'userspace/lib/string.c').read_text()
        probe = (root / 'userspace/bin/string_probe.c').read_text()
        probe = '\n'.join(line for line in probe.splitlines() if not line.startswith('#include'))
        first = self.traced_compile(library + '\n' + probe)
        self.assertEqual(self.traced_compile(library + '\n' + probe), first)
        print(f'TC134 native producer locals for complete string probe: {first[1]}', flush=True)

    def test_complete_control_flow_probe_fits_selected_live_local_policy(self):
        root=Path(__file__).resolve().parents[1]
        source=(root/'userspace/bin/control_flow_probe.c').read_text()
        first=self.traced_compile(source)
        self.assertEqual(self.traced_compile(source),first)
        selected=Path(os.environ.get('ANKA_STRUCTURES_CONFIG',str(root/'config/structures.conf')))
        policy=dict(line.split('=',1) for line in selected.read_text().splitlines() if line and not line.startswith('#'))
        self.assertLessEqual(first[1]+5,int(policy.get('compiler_live_locals','16384')))
        print(f'TC138 native producer locals for complete control-flow probe: {first[1]} + 5 ABI identities',flush=True)


if __name__ == '__main__':
    unittest.main(verbosity=2)
