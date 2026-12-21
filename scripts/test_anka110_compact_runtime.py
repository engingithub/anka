#!/usr/bin/env python3
"""TC143 actual native producers and linker; guest and fixed-point gates are separate."""
import ctypes, struct, unittest
import test_anka110_strings_compiler as strings
from test_anka110_strings_compiler import sections, manifest
from test_anka110_short_circuit import execute, MASK
from test_anka110_main_entry import word, ROOT

class CompactRuntime(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        strings.StringCompilerChecks.setUpClass();cls.addClassCleanup(strings.StringCompilerChecks.doClassCleanups)
        cls.c=strings.StringCompilerChecks()
    def module(self,source,profile):
        error,data=self.c.compile(source,profile);self.assertEqual(error,0,(profile,source));return data
    def test_no_padding_nops_and_exact_four_byte_code_in_both_producers(self):
        source='int other(){return 1;}int main(){return other()+41;}'
        for profile in ('stage3','abi2'):
            data=self.module(source,profile);code,meta=sections(data)
            self.assertEqual(word(data,8),6);self.assertEqual(word(data,48),4)
            self.assertTrue(code);self.assertEqual(len(code)%4,0)
            self.assertNotIn(63,[w[0]>>26 for w in struct.iter_unpack('<I',code)])
            self.assertEqual(word(data,56),(112+len(code)+7)&~7)
            self.assertEqual(data[112+len(code):word(data,56)],bytes((-len(code))%8))
            manifest(code,meta);self.assertEqual(self.c.entry.link([data],3)[0],0)
    def test_forward_call_to_four_mod_eight_definition(self):
        source='short f(short x);int main(){int x=1;return f(65535);}short f(short x){return x;}'
        for profile in ('stage3','abi2'):
            data=self.module(source,profile);code,meta=sections(data);frames,_=manifest(code,meta)
            target=frames[0][0];self.assertEqual(target%8,4)
            calls=[(pc,w[0]) for pc,w in zip(range(0,len(code),4),struct.iter_unpack('<I',code)) if w[0]>>26==50]
            self.assertEqual(len(calls),1);pc,insn=calls[0];delta=insn&((1<<22)-1)
            if delta&(1<<21):delta-=1<<22
            self.assertEqual(pc+4*delta,target)
            self.assertEqual(self.c.entry.link([data],3)[0],0)
    def test_last_four_byte_slot_and_patch_preserve_neighbor(self):
        c=self.c.entry.compiler;lib=c.lib
        for name,argc in [('q35',1),('qipatch',2),('q36',2),('abi_q35',2),('abi_qipatch',3),('abi_q36',3)]:
            f=getattr(lib,name);f.restype=ctypes.c_int64
            f.argtypes=([ctypes.c_void_p] if name.startswith('abi_') else [])+[ctypes.c_int64]*(argc-name.startswith('abi_'))
        for abi in (False,True):
            c.reset();lib.tc_put(49224,124);lib.tc_put(68456,128);lib.tc_put(68472,128)
            lib.tc_put(73728+120,0x1122334455667788);lib.tc_put(73728+128,0x123456789ABCDEF)
            emit=lambda value:lib.abi_q35(None,value) if abi else lib.q35(value)
            patch=lambda at,value:lib.abi_qipatch(None,at,value) if abi else lib.qipatch(at,value)
            emit(0x5900002A);self.assertEqual(lib.tc_get(49176),0);self.assertEqual(lib.tc_get(49224),128)
            self.assertEqual(lib.tc_get(73728+120)&MASK,0x5900002A55667788)
            self.assertEqual(patch(124,0x5800002A),1)
            before=[lib.tc_get(73728+i) for i in (120,128)]
            self.assertEqual(patch(128,0),0);self.assertNotEqual(lib.tc_get(49176),0)
            self.assertEqual([lib.tc_get(73728+i) for i in (120,128)],before)
    def test_old_versions_and_eight_byte_relocations_are_refused(self):
        for profile in ('stage3','abi2'):
            caller=self.module('int f();int main(){return f();}',profile)
            callee=self.module('int f(){return 42;}',profile)
            self.assertEqual(self.c.entry.link([caller,callee],3)[0],0)
            for at,value in [(8,1),(8,2),(8,3),(8,4),(48,8),(word(caller,96)+16,8),(word(caller,56)+8,5)]:
                changed=bytearray(caller);struct.pack_into('<Q',changed,at,value)
                status,_,_,out=self.c.entry.link([bytes(changed),callee],3)
                self.assertNotEqual(status,0,(profile,at,value));self.assertEqual(out,b'')
    def test_call_patches_use_all_22_bits_and_refuse_the_next_word(self):
        c=self.c.entry.compiler;lib=c.lib
        for abi in (False,True):
            function=lib.abi_q36 if abi else lib.q36
            function.restype=ctypes.c_int64
            function.argtypes=([ctypes.c_void_p] if abi else [])+[ctypes.c_int64]*2
            for delta in ((1<<21)-1,1<<21,-(1<<21),-(1<<21)-1):
                c.reset();site=112 if delta>=0 else 112-4*delta;target=site+4*delta
                end=(site+4+7)&~7
                for at in (49224,68456,68472):lib.tc_put(at,end)
                lib.ankastore32(73728+site,50<<26)
                result=function(None,site,target) if abi else function(site,target)
                good=-(1<<21)<=delta<(1<<21)
                self.assertEqual(result,1 if good else 0,(abi,delta))
                self.assertEqual(lib.tc_get(49176)==0,good)
                if good:
                    encoded=(lib.tc_get((73728+site)&~7)>>(8*((73728+site)&7)))&0xffffffff
                    self.assertEqual(encoded,(50<<26)|(delta&0x3fffff))
    def test_odd_module_boundaries_rebase_calls_and_protected_literals(self):
        for profile in ('stage3','abi2'):
            modules=[self.module(s,profile) for s in ['char *f();int main(){return f()[0]-23;}','char *f(){return "A";}']]
            for ordered in (modules,modules[::-1]):
                status,entry,size,image=self.c.entry.link(ordered,3);self.assertEqual(status,0)
                frames,literals=manifest(image[:size],image[(size+7)&~7:])
                self.assertEqual([x[1] for x in literals],[b'A\0'])
                self.assertIn(entry,[f[0] for f in frames])
                self.assertEqual(image[size:(size+7)&~7],bytes((-size)%8))
    def test_bootstrap_intrinsics_never_enter_protected_c(self):
        for profile in ('stage3','abi2'):
            for src in ['int main(){return ankaload32(0);}','int main(){return ankastore32(0,42);}']:
                error,data=self.c.compile(src,profile);self.assertNotEqual(error,0);self.assertEqual(data,b'')
    def test_selected_large_profile_refuses_then_accepts_identical_bytes(self):
        # Independent of the output buffer's physical capacity: the selected
        # profile must reach the real C linker as its admission ceiling.
        from test_anka110_main_entry import RUN_POLICY
        data=self.module('int main(){return 42;}','abi2')
        before=RUN_POLICY['large_application_output_bytes']
        try:
            RUN_POLICY['large_application_output_bytes']=8
            status,_,_,image=self.c.entry.link([data],3,capacity=4096)
            self.assertNotEqual(status,0);self.assertEqual(image,b'')
            RUN_POLICY['large_application_output_bytes']=4096
            self.assertEqual(self.c.entry.link([data],3,capacity=4096)[0],0)
        finally:RUN_POLICY['large_application_output_bytes']=before
    def test_isa_ret_contract_matches_the_instruction_table(self):
        theory=(ROOT/'theories/anka110_compact_metadata_core.kleis').read_text()
        self.assertIn('rw=bvshl(ce_u(56),ce_u(26))',theory.replace(' ',''))
        isa=(ROOT/'src/anka64/desc.rs').read_text()
        self.assertRegex(isa,r'name:\s*"ret",\s*opcode:\s*0x38')
if __name__=='__main__':unittest.main(verbosity=2)
