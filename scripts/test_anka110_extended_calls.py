#!/usr/bin/env python3
"""TC144 Extended Calling Convention (5+ fixed arguments) tests."""
import unittest
import test_anka110_structures_compiler as structures

class ExtendedCalls(structures.Structures):
    def test_tc144_five_parameters_regexec_compiles_in_both_profiles(self):
        source = "int regexec(int a,int b,int c,int d,int e){return a+b+c+d+e;}int main(){return regexec(1,2,3,4,5);}\n"
        for profile in ('stage3', 'abi2'):
            status, module = self.compile(source, profile)
            self.assertEqual(status, 0, (profile, "regexec should compile"))
            self.assertEqual(self.c.entry.link([module], 3)[0], 0, (profile, "link"))

    def test_tc144_up_to_eight_parameters_compile_in_both_profiles(self):
        for n in range(1, 9):
            params = ",".join(f"int a{i}" for i in range(n))
            args = ",".join(str(i + 1) for i in range(n))
            body = "+".join(f"a{i}" for i in range(n))
            source = f"int func({params}){{return {body};}}int main(){{return func({args});}}\n"
            for profile in ('stage3', 'abi2'):
                status, module = self.compile(source, profile)
                self.assertEqual(status, 0, (profile, f"{n} parameters should compile"))
                self.assertEqual(self.c.entry.link([module], 3)[0], 0, (profile, f"{n} parameters link"))

    def test_tc144_nine_parameters_use_counted_tail(self):
        params = ",".join(f"int a{i}" for i in range(9))
        source = f"int func({params}){{return a0;}}int main(){{return 0;}}\n"
        for profile in ('stage3', 'abi2'):
            status, _ = self.compile(source, profile)
            self.assertEqual(status, 0, (profile, "selected policy permits nine parameters"))

    def test_tc144_arity_mismatch_rejected(self):
        source = "int func(int a,int b,int c,int d,int e){return a;}int main(){return func(1,2,3,4);}\n"
        for profile in ('stage3', 'abi2'):
            status, _ = self.compile(source, profile)
            self.assertNotEqual(status, 0, (profile, "arity mismatch must be rejected"))

    # ---- Lane accounting: a pointer takes an even register pair (R0..R7 = 8 lanes). ----
    def test_tc144_regexec_shape_three_pointers_two_scalars_fits_eight_lanes(self):
        source = ("int regexec(int *a,char *b,int *c,int d,int e){return d+e;}"
                  "int main(){int x=1;char s[4];return regexec(&x,s,&x,1,2);}\n")
        for profile in ('stage3', 'abi2'):
            status, module = self.compile(source, profile)
            self.assertEqual(status, 0, (profile, "2+2+2+1+1 = 8 lanes must compile"))
            self.assertEqual(self.c.entry.link([module], 3)[0], 0, (profile, "link"))

    def test_tc144_pointer_lanes_beyond_eight_use_packet(self):
        sources = [
            "int f(int *a,char *b,int *c,int d,int e,int g){return d;}int main(){return 0;}\n",  # 9 lanes
            "int f(int *a,int *b,int *c,int *d,int *e){return 0;}int main(){return 0;}\n",       # 10 lanes
        ]
        for profile in ('stage3', 'abi2'):
            for source in sources:
                status, _ = self.compile(source, profile)
                self.assertEqual(status, 0, (profile, source, "overflow packet permits more than eight lanes"))

    # ---- Cross-module signature identity for parameters 5..8 (AOM carries 4 type slots). ----
    def _link(self, caller_src, callee_src, caller_profile, callee_profile):
        caller = self.compile(caller_src, caller_profile)
        callee = self.compile(callee_src, callee_profile)
        self.assertEqual(caller[0], 0, caller_src)
        self.assertEqual(callee[0], 0, callee_src)
        return self.c.entry.link([caller[1], callee[1]], 3)[0]

    def test_tc144_cross_module_matching_five_to_eight_parameters_link(self):
        for n in range(5, 9):
            params = ",".join(f"int a{i}" for i in range(n))
            args = ",".join(str(i + 1) for i in range(n))
            caller = f"int f({params});int main(){{return f({args});}}\n"
            callee = f"int f({params}){{return a0;}}\n"
            for cp, ep in (('stage3', 'stage3'), ('abi2', 'abi2'), ('stage3', 'abi2'), ('abi2', 'stage3')):
                self.assertEqual(self._link(caller, callee, cp, ep), 0, (n, cp, ep))

    def test_tc144_cross_module_mismatched_parameter_5_to_8_type_rejected(self):
        # Parameters 1..4 match; exactly one later parameter differs in type.
        for n in range(5, 9):
            for bad in range(4, n):
                good = [f"int a{i}" for i in range(n)]
                other = list(good)
                other[bad] = f"char a{bad}"
                args = ",".join(str(i + 1) for i in range(n))
                caller = f"int f({','.join(good)});int main(){{return f({args});}}\n"
                callee = f"int f({','.join(other)}){{return 0;}}\n"
                for cp, ep in (('stage3', 'stage3'), ('abi2', 'abi2'), ('stage3', 'abi2'), ('abi2', 'stage3')):
                    self.assertNotEqual(self._link(caller, callee, cp, ep), 0,
                                        (f"argc={n} differing parameter index={bad}", cp, ep))

    def test_tc144_cross_module_scalar_vs_pointer_in_fifth_parameter_rejected(self):
        caller = "int f(int a,int b,int c,int d,int e);int main(){return f(1,2,3,4,5);}\n"
        callee = "int f(int a,int b,int c,int d,int *e){return 0;}\n"
        for cp, ep in (('stage3', 'stage3'), ('abi2', 'abi2'), ('stage3', 'abi2'), ('abi2', 'stage3')):
            self.assertNotEqual(self._link(caller, callee, cp, ep), 0, (cp, ep))

if __name__ == '__main__':
    unittest.main()
