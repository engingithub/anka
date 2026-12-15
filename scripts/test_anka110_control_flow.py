#!/usr/bin/env python3
"""TC138 actual two-compiler diagnostics; protected runtime runs on the laptop."""
import unittest
import struct
from pathlib import Path
import test_anka110_strings_compiler as support
from test_anka110_short_circuit import execute, ArithmeticFault, signed, BRANCH_BITS

def check_protected_control(image):
 """Check frame-local branches and return structure, including unreachable code."""
 code,metadata=support.sections(image)
 frames,_=support.manifest(code,metadata)
 backward=0;forward=0
 for ordinal,(entry,end,_) in enumerate(frames):
  previous=None
  for pc in range(entry,end,4):
   word=struct.unpack_from('<I',code,pc)[0];opcode=word>>26
   if pc==entry and word!=((44<<26)|ordinal):
    raise AssertionError(('frame entry',ordinal,entry,hex(word)))
   if opcode==48:
    target=pc+signed(word,BRANCH_BITS)*4
    if not entry<target<end:
     raise AssertionError(('branch outside frame',ordinal,entry,end,pc,hex(word),target))
    backward+=target<pc;forward+=target>pc
   if opcode==56 and previous!=46:
    raise AssertionError(('RET without PUNFRAME',ordinal,entry,end,pc,previous))
   if opcode!=63:previous=opcode
  if previous!=56:
   raise AssertionError(('frame without terminal RET',ordinal,entry,end,previous))
 return {'frames':len(frames),'backward':backward,'forward':forward,'invalid_frame_exits':0}

def activations_before_first_read(image):
 """Trace straight-line fixture entry, not protected execution or memory safety.

 Follow its unconditional scope-entry jumps and constant syscall arguments.
 Return the slots explicitly activated before its first PREAD/PLOAD. This
 distinguishes a tracked block-local rejection fixture from a bare frame read.
 """
 code,metadata=support.sections(image)
 frames,_=support.manifest(code,metadata)
 pc,end,_=frames[0];regs=[None]*16;active=set();seen=set()
 while pc not in seen and pc<end:
  seen.add(pc)
  word=struct.unpack_from('<I',code,pc)[0]
  op=word>>26;rd=(word>>22)&15;rs=(word>>18)&15
  if op in (40,42):return active
  if op==22:regs[rd]=signed(word,18)
  elif op==10:regs[rd]=regs[rs]
  elif op==48:
   if rd!=15:raise AssertionError(('conditional before fixture read',pc))
   pc+=signed(word,BRANCH_BITS)*4
   if not frames[0][0]<pc<end:raise AssertionError(('fixture branch',pc))
   continue
  elif op==57:
   if regs[0]!=33:raise AssertionError(('unexpected syscall before read',pc,regs[:4]))
   if regs[1]==4:
    if regs[2] is None:raise AssertionError(('unknown activation slot',pc))
    active.add(regs[2])
   regs=[None]*16
  elif op not in (44,63):regs[rd]=None
  pc+=4
 raise AssertionError('fixture did not reach a protected read')

CASES=[
 ('for','int main(){int s=0;for(int i=0;i<4;++i){if(i==2)continue;s+=i;}return s;}',4),
 ('omitted','int main(){int i=0;for(;;){if(++i==4)break;}return i;}',4),
 ('do','int main(){int i=0;do{++i;continue;}while(i<3);return i;}',3),
 ('do break','int main(){int i=0;do{++i;break;}while(++i);return i;}',1),
 ('while','int main(){int i=0;int s=0;while(i<4){i++;if(i==2)continue;s+=i;}return s;}',8),
 ('switch','int main(){int n=2;int s=0;switch(n){default:s=9;break;case 1:s=1;case 2:s+=40;case 3:s+=2;break;}return s;}',42),
 ('nested','int main(){int s=0;for(int i=0;i<4;i++){switch(i){case 1:continue;case 2:break;default:s+=i;}s+=10;}return s;}',33),
 ('nested switch','int main(){int s=0;switch(1){case 1:switch(2){case 2:s=40;break;}s+=2;break;default:s=9;}return s;}',42),
 ('conditional','int main(){int i=0;int a=0?++i:42;return a+i;}',42),
 ('dead fault','int main(){return 0?1/0:42;}',42),
 ('associativity','int main(){int a=0;int b=0;int c=0;a=b=c=42;return a;}',42),
 ('comma','int main(){int i=0;return (i=40,i+=2,i);}',42),
 ('conditional comma','int main(){int a=0;return 1?(a=40,a+2):7;}',42),
 ('conditional nested','int main(){return 1?0?7:42:8;}',42),
 ('postfix','int main(){int i=41;int old=i++;return old+i-41;}',42),
 ('prefix','int main(){int i=41;return ++i;}',42),
 ('decrement','int main(){int i=44;int a=--i;int b=i--;return i;}',42),
 ('all updates','int main(){unsigned a=42;a+=3;a-=1;a*=2;a/=4;a%=20;a<<=4;a>>=1;a|=32;a^=2;a&=42;return a;}',34),
 ('narrow','int main(){unsigned char a=255;a+=2;return a;}',1),
 ('scope','int main(){int i=42;for(int i=0;i<2;++i){}return i;}',42),
 ('case conversion','int main(){unsigned n=-1;switch(n){case -1:return 42;default:return 0;}}',42),
]
CASES += [
 ('both if arms return','int main(){int n=1;if(n){return 42;}else{return 0;}}',42),
 ('trailing return block','int main(){{return 42;}}',42),
 ('loop return and break','int main(){int n=1;while(1){if(n)return 42;else break;}return 0;}',42),
 ('prefix following binary','int main(){int i=40;return ++i+1;}',42),
 ('ICE conditional','enum E{A=1?42:1/0};int main(){switch(42){case (0?1/0:A):return 42;default:return 0;}}',42),
 ('for comma','int main(){int i=0;int j=0;for(i=0,j=40;i<2;i++,j++){}return j;}',42),
 ('sequenced updates','int main(){int i=1;return (i++,i++,i+39);}',42),
 ('short circuit updates','int main(){int i=0;int a=(++i)&&(++i);return i+40;}',42),
 ('conditional updates','int main(){int i=0;return i++?i++:i+41;}',42),
 ('switch under loop','int main(){int s=0;switch(2){for(int i=0;i<1;i++){case 2:s=42;break;}}return s;}',42),
 ('switch skipped declaration then store','int main(){int r=0;switch(2){int x=9;case 2:x=42;r=x;break;}return r;}',42),
 ('comma in subscript','int main(){int a[2];int i=0;a[(i=1,i)]=42;return a[1];}',42),
]
POINTERS=[
 'struct S{int a;};int main(){const struct S a={42};struct S b={7};struct S c=1?a:b;return c.a;}',
 'struct S{int a;};int main(){struct S a={40};struct S b={42};return (1?b:a).a;}',
 'int main(){int a[3]={1,2,42};int *p=a;p+=2;--p;p++;return *p;}',
 'struct S{int a;int b;int c;};int main(){struct S a[2]={{1,2,3},{40,41,42}};struct S *p=a;p++;return p->c;}',
 'int main(){int a=40;int b=42;int *p=0;p=1?&b:&a;return *p;}',
 'int main(){int a=42;const int *p=1?&a:0;return *p;}',
 'struct S{int a;};int main(){struct S a={40};struct S b={42};struct S c=1?b:a;return c.a;}',
 'int f(){return 2;}int main(){int a[1]={40};int i=0;a[i++] += f();return a[0];}',
]
REJECTED=[
 'int main(){break;return 0;}', 'int main(){continue;return 0;}',
 'int main(){case 1:return 0;}', 'int main(){switch(1){continue;}return 0;}',
 'int main(){switch(1){case 1:;case 1:;}return 0;}',
 'int main(){switch(1U){case -1:;case 18446744073709551615U:;}return 0;}',
 'int main(){switch(1){default:;default:;}return 0;}',
 'int main(){int n=1;switch(1){case n:;}return 0;}',
 'int main(){for(int i=0;i<1;++i){}return i;}',
 'int main(){const int a=1;a++;return a;}',
 'int main(){int a[2];a++;return 0;}',
 'int main(){int a=1;(a++)=3;return a;}',
 'int main(){int a=1;return 1?42:&a;}',
 'int main(){int a=1;return 0?missing:42;}',
 'int main(){void *p=0;p++;return 0;}',
]
REJECTED += [
 'int f(int a,int b){return a+b;}int main(){int i=1;return f(i++,i++);}',
 'int main(){int i=1;return i++ + i;}',
 'int main(){int i=1;return ++i + i++;}',
 'int main(){int i=1;i=i++;return i;}',
 'int main(){int i=1;i+=i++;return i;}',
 'int main(){return 1?42:missing;}',
]
class ControlFlow(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  support.StringCompilerChecks.setUpClass();cls.addClassCleanup(support.StringCompilerChecks.doClassCleanups)
  cls.c=support.StringCompilerChecks('test_decoding_exact_payload_and_one_terminator')
 def test_scalar_execution_and_both_module_paths(self):
  for label,source,want in CASES:
   with self.subTest(label=label):
    for profile in ('stage3','abi2'):
     error,image=self.c.compile(source,profile);self.assertEqual(error,0,(profile,source))
     check_protected_control(image)
     self.assertEqual(self.c.entry.link([image],3)[0],0,(profile,source))
    error,code=self.c.entry.compiler.compile(source);self.assertEqual(error,0,source)
    self.assertEqual(execute(code),want,source)
 def test_protected_values_compile_and_link(self):
  for source in POINTERS:
   for profile in ('stage3','abi2'):
    with self.subTest(source=source,profile=profile):
     error,image=self.c.compile(source,profile);self.assertEqual(error,0)
     check_protected_control(image)
     self.assertEqual(self.c.entry.link([image],3)[0],0)
 def test_invalid_control_and_operands_fail_closed(self):
  for source in REJECTED:
   for profile in ('stage3','abi2'):
    with self.subTest(source=source,profile=profile):
     error,image=self.c.compile(source,profile);self.assertNotEqual(error,0);self.assertEqual(image,b'')
 def test_complete_guest_probe_and_fault_sources(self):
  import ast,re
  from anka_preprocessing_native import Engine
  root=Path(__file__).resolve().parents[1]
  sources=[('complete control flow',(root/'userspace/bin/control_flow_probe.c').read_bytes())]
  raw=(root/'src/anka64/userspace_rebuild/control_flow_tests.rs').read_text()
  cases=raw.split('pub(crate) const CASES:',1)[1].split('\n];',1)[0]
  sources += [(label,ast.literal_eval('b'+source)) for label,source in
   re.findall(r'\("([^"]+)",b("(?:[^"\\]|\\.)*")',cases)]
  self.assertEqual(len(sources),len(re.findall(r'^\s+\("',cases,re.M)),
   'every Rust guest case must participate in the preprocessing preflight')
  policy=dict(line.split('=',1) for line in (root/'config/compiler-run.conf').read_text().splitlines()
   if line and not line.startswith('#'))
  engine=Engine();self.addCleanup(engine.close)
  for label,source in sources:
   with self.subTest(label=label):
    # These are exact source-bundle members, not direct-parser fragments.
    result=engine.run(source,root='main.c',bindings=(),capacity=int(policy['application_source_bytes'])-8)
    self.assertEqual(result.status,0,(label,result))
    self.assertTrue(source.endswith(b'\n'),label)
    denied=engine.run(source[:-1],root='main.c',bindings=(),capacity=int(policy['application_source_bytes'])-8)
    self.assertEqual((denied.status,denied.output),(9,b''),label)
    for profile in ('stage3','abi2'):
     with self.subTest(profile=profile):
      status,image=self.c.compile(result.output,profile);self.assertEqual(status,0)
      check_protected_control(image)
      self.assertEqual(self.c.entry.link([image],3)[0],0)
 def test_compiled_branches_remain_inside_their_functions(self):
  root=Path(__file__).resolve().parents[1]
  source=(root/'userspace/bin/control_flow_probe.c').read_text()
  for profile in ('stage3','abi2'):
   status,image=self.c.compile(source,profile);self.assertEqual(status,0)
   measured=check_protected_control(image)
   self.assertGreater(measured['backward'],0,profile);self.assertGreater(measured['forward'],0,profile)

 def test_p107_local_initialization_sources_preprocess_compile_and_link(self):
  import ast,re
  from anka_preprocessing_native import Engine
  root=Path(__file__).resolve().parents[1]
  sources=[(root/'userspace/bin/local_initialization_probe.c').read_bytes()]
  nulls=(root/'src/anka64/userspace_rebuild/short_circuit_tests.rs').read_text().split('let mut nulls=',1)[1]
  sources.append(ast.literal_eval(re.search(r'b"(?:[^"\\]|\\.)*"',nulls).group(0)))
  raw=(root/'src/anka64/userspace_rebuild.rs').read_text()
  raw=raw.split('assert_eq!(protected.run(Some(&authority)).unwrap().child_result,ProcessResult::Exited(10));',1)[1]
  raw=raw.split('for source in [',1)[1].split('] {',1)[0]
  faults=[ast.literal_eval('b'+source) for source in re.findall(r'b("(?:[^"\\]|\\.)*")',raw)]
  sources += faults
  self.assertGreater(len(sources),3)
  engine=Engine();self.addCleanup(engine.close)
  for source in sources:
   with self.subTest(source=source):
    result=engine.run(source,root='main.c',bindings=())
    self.assertEqual(result.status,0,result)
    for profile in ('stage3','abi2'):
     status,image=self.c.compile(result.output,profile);self.assertEqual(status,0,(profile,source))
     check_protected_control(image)
     self.assertEqual(self.c.entry.link([image],3)[0],0,(profile,source))
     if source in faults[:3]:
      self.assertIn(0,activations_before_first_read(image),(profile,source))
      # Removing the block must make this structural preflight refuse the
      # original mistaken scalar/pointer fixtures before a long guest run.
      self.assertTrue(source.startswith(b'int main(){{') and source.endswith(b';}}\n'))
      unscoped=source.replace(b'{{',b'{',1).replace(b'}}',b'}',1)
      status,mutant=self.c.compile(unscoped,profile);self.assertEqual(status,0)
      self.assertNotIn(0,activations_before_first_read(mutant),(profile,unscoped))

 def test_rust_bootstrap_probe_seals_output_and_propagates_refusal(self):
  import ast,ctypes,re
  root=Path(__file__).resolve().parents[1]
  raw=(root/'src/anka64/dev_compiler.rs').read_text()
  raw=raw.split('fn tc138_compiled_backward_branches_follow_the_real_isa()',1)[1]
  source=ast.literal_eval('b'+re.search(r'let source = b("(?:[^"\\]|\\.)*");',raw).group(1))
  compiler=self.c.entry.compiler;compiler.reset();compiler.lib.tc_put(68480,1)
  compiler.lib.tc_compile(source,len(source))
  self.assertEqual(compiler.lib.tc_get(49176),0)
  size=compiler.lib.tc_get(49224);buffer=ctypes.create_string_buffer(size)
  compiler.lib.tc_copy(buffer,size)
  status,entry,size,image=self.c.entry.link([buffer.raw]);self.assertEqual(status,0)
  for seal_status in (0,-1):
   calls=[]
   def seal(args,memory):
    calls.append(args)
    self.assertEqual(args,(5,73728,0,0))
    word=lambda at:sum(memory.get(at+i,0)<<(8*i) for i in range(8))
    self.assertEqual(word(73728),42);self.assertEqual(word(49224),8)
    return seal_status
   self.assertEqual(execute(image[:size],entry=entry,
    extra_spans=((73728,73736),(49224,49232)),syscall_handler=seal),seal_status)
   self.assertEqual(len(calls),1)

 def test_workspace_selection_crosses_old_one_mib_cap(self):
  lib=self.c.abi.lib
  try:
   lib.set_workspace_count(4096);lib.set_workspace_limit(2*1024*1024)
   status,image=self.c.compile('int main(){return 42;}','abi2')
   self.assertEqual(status,0);self.assertEqual(self.c.entry.link([image],3)[0],0)
   lib.set_workspace_limit(1024*1024)
   status,image=self.c.compile('int main(){return 42;}','abi2')
   self.assertNotEqual(status,0);self.assertEqual(image,b'')
  finally:
   lib.set_workspace_count(0);lib.set_workspace_limit(1024*1024)
 def test_selected_budgets_exact_boundary_and_refusal(self):
  keys=('control_depth','expression_depth','case_labels','control_fixups','control_work')
  raw=(Path(__file__).resolve().parents[1]/'config/compiler-run.conf').read_text()
  policy=dict(line.split('=',1) for line in raw.splitlines() if line and not line.startswith('#'))
  defaults=[int(policy[k]) for k in keys]
  source='int main(){int r=0;for(int i=0;i<3;i++){switch(i){case 0:r+=10;break;case 1:r+=20;break;default:r+=12;}}return r;}'
  compiler=self.c.entry.compiler
  try:
   self.assertEqual(self.c.compile(source,'stage3')[0],0)
   # Live depth uses its high-water mark; cases/fixups/work are cumulative.
   at=(69736,69744,69680,69688,69696)
   stage=[compiler.lib.tc_get(a) for a in at]
   self.assertEqual(self.c.compile(source,'abi2')[0],0)
   protected=[self.c.abi.lib.diagnostic((a-49152)//8) for a in at]
   for profile,used in [('stage3',stage),('abi2',protected)]:
    self.assertTrue(all(n>0 for n in used),(profile,used))
    for index,key in enumerate(keys):
     for value,accepted in [(used[index],True),(used[index]-1,False)]:
      selected=defaults.copy();selected[index]=value
      compiler.control_limits=selected;self.c.abi.lib.set_controls(*selected)
      status,image=self.c.compile(source,profile)
      self.assertEqual(status==0,accepted,(profile,key,selected,used,status))
      if not accepted:self.assertEqual(image,b'')
    compiler.control_limits=None;self.c.abi.lib.set_controls(*defaults)
  finally:
   compiler.control_limits=None;self.c.abi.lib.set_controls(*defaults)
if __name__=='__main__':unittest.main(verbosity=2)
