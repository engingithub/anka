#!/usr/bin/env python3
"""Source-driven publication fixture diagnostics; not a Rust/Fabric execution test.

Read the actual test emitter's Asm64 operations and canonical opcode table.
Reject unsupported emitter syntax instead of substituting a reference image.
The existing diagnostic interpreter checks copy bytes and PC-relative layout;
Rust tests separately check minted return authority, grants and publication.
"""
from __future__ import annotations
import ast, re, struct, unittest
from pathlib import Path
from anka_compiler_policy import selected
from test_anka110_short_circuit import execute
ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/'src/anka64/compiler_adapter.rs'
MASK=(1<<64)-1

def build(payload, corrupt=None, status=0, policy=None):
    policy=selected() if policy is None else policy
    raw=SOURCE.read_text()
    raw=raw.split('fn producer(bytes: &[u8],',1)[1].split('\n    #[test]',1)[0]
    helper=raw.split('fn constant(',1)[1].split('let scratch =',1)[0]
    compact=re.sub(r'\s+','',helper)
    required='a.movi(r,0);a.movi(shift,8);forbyteinvalue.to_be_bytes(){a.shl(r,r,shift);a.addi(r,r,i32::from(byte));}'
    if required not in compact:raise ValueError('unsupported constant emitter; update diagnostic explicitly')
    text=raw.split('let mut asm = Asm64::new();',1)[1].split('let mut image =',1)[0]
    text=re.sub(r'//[^\n]*','',text)
    text=re.sub(r'if let Some\(\(address, value\)\) = corrupt \{(.*?)\}',
                lambda m:m[1] if corrupt is not None else '',text,flags=re.S)
    text=text.replace('if asm.to_bytes().len() % 8 != 0 { asm.nop(); }','align();')
    descriptors={n:(int(op,16),f) for n,op,f in re.findall(
        r'name:\s*"(\w+)",\s*opcode:\s*0x([0-9a-fA-F]+),\s*format:\s*Format::([RIBS])',
        (ROOT/'src/anka64/desc.rs').read_text())}
    values={f'R{i}':i for i in range(16)}
    values.update(LR=14,n=len(payload),scratch=(len(payload)+15)&~7,status=status)
    if corrupt is not None:values.update(address=corrupt[0],value=corrupt[1])
    values['SYS_SEAL']=int(re.search(r'pub const SYS_SEAL:\s*u64\s*=\s*(\d+)',(ROOT/'src/anka64/os.rs').read_text())[1])
    arrays={'asm':[],'patch':[]}
    def number(expr):
        expr=re.sub(r'\bas (?:u64|i32|usize)\b','',expr).strip()
        expr=expr.replace('bytes.len()','n').replace('super::super::os::SYS_SEAL','SYS_SEAL')
        expr=expr.replace('Cond::Eq','0').replace('Cond::Al','15')
        expr=expr.replace('i32::try_from(code_size).unwrap()','code_size')
        expr=expr.replace('asm.to_bytes().len()',str(len(arrays['asm'])*4)).replace('asm.here()',str(len(arrays['asm'])))
        def visit(n):
            if isinstance(n,ast.Constant) and type(n.value) is int:return n.value
            if isinstance(n,ast.Name):return values[n.id]
            if isinstance(n,ast.BinOp):
                a,b=visit(n.left),visit(n.right)
                if isinstance(n.op,ast.Add):return a+b
                if isinstance(n.op,ast.Sub):return a-b
                if isinstance(n.op,ast.Mult):return a*b
            raise ValueError('unsupported emitter expression '+expr)
        return visit(ast.parse(expr,mode='eval').body)
    def emit(target,name,args):
        name={'bcc':'b'}.get(name,name);opcode,fmt=descriptors[name]
        if name=='movi':args=[args[0],0,args[1]]
        elif name=='cmp':args=[0,*args]
        elif name=='mov':args=[*args,0]
        elif name=='call':args=[0,*args]
        if fmt=='R':word=(opcode<<26)|(args[0]<<22)|(args[1]<<18)|(args[2]<<14)
        elif fmt=='I':
            assert -(1<<17)<=args[2]<(1<<17)
            word=(opcode<<26)|(args[0]<<22)|(args[1]<<18)|(args[2]&((1<<18)-1))
        elif fmt=='B':
            assert -(1<<21)<=args[1]<(1<<21)
            word=(opcode<<26)|(args[0]<<22)|(args[1]&((1<<22)-1))
        else:word=(opcode<<26)|(args[0] if args else 0)
        arrays[target].append(word)
    for statement in text.split(';'):
        s=statement.strip()
        if not s:continue
        if s=='align()':
            if len(arrays['asm'])%2:emit('asm','nop',[])
            continue
        if s=='let mut patch = Asm64::new()':arrays['patch']=[];continue
        m=re.fullmatch(r'let (\w+) = (.*)',s,re.S)
        if m:values[m[1]]=number(m[2]);continue
        m=re.fullmatch(r'constant\(&mut asm, (R\d+), (.*)\)',s)
        if m:
            reg=number(m[1]);value=number(m[2]);emit('asm','movi',[reg,0]);emit('asm','movi',[12,8])
            for byte in value.to_bytes(8,'big'):emit('asm','shl',[reg,reg,12]);emit('asm','addi',[reg,reg,byte])
            continue
        m=re.fullmatch(r'(asm|patch)\.(\w+)\((.*)\)',s)
        if m:emit(m[1],m[2],[number(e) for e in m[3].split(',')] if m[3].strip() else []);continue
        m=re.fullmatch(r'asm.words_mut\(\)\[(\w+) as usize\] = patch.words_mut\(\)\[0\]',s)
        if m:arrays['asm'][values[m[1]]]=arrays['patch'][0];continue
        raise ValueError('unsupported emitter statement: '+s)
    code=b''.join(struct.pack('<I',w) for w in arrays['asm'])
    if values['scratch']+8>policy['application_output_bytes']:raise ValueError('application_output_bytes')
    if len(code)+len(payload)>policy['bootstrap_output_bytes']:raise ValueError('bootstrap_output_bytes')
    return code,code+payload


def run_model(payload,base=8,corrupt=None,status=0):
    code,image=build(payload,corrupt,status)
    # A diagnostic trap supplies initial memory. The fixture still performs
    # every copy/store/seal/return instruction from the source-derived image.
    init=struct.pack('<II',(22<<26)|99,57<<26)
    assert base>=len(init) and base%4==0
    program=bytes(base-len(init))+init+image
    source=0x400000;output=73728;observed={}
    assert base+len(image)<=49152 or base>output+len(payload)+32, 'diagnostic regions overlap'
    def trap(reg,mem):
        def put(at,n):
            for i,b in enumerate(n.to_bytes(8,'little')):mem[at+i]=b
        def get(at):return sum(mem.get(at+i,0)<<(8*i) for i in range(8))
        if reg[0]==99:
            for i,b in enumerate(payload):mem[base+len(code)+i]=b
            put(68488,source);put(source,13)
            mem[output-1]=171;mem[output+len(payload)]=205
            return 0
        assert reg[0]==5,reg
        observed.update(data=bytes(mem.get(output+i,0) for i in range(len(payload))),
            before=mem[output-1],after=mem[output+len(payload)],
            cursor=get(49152),length=get(49224),scratch=get(68456),
            scratch_value=get(output+((len(payload)+15)&~7)))
        return 0
    budget=min(selected()['compile_dispatches'],9*len(payload)+512)
    result=execute(program,limit=budget,entry=base-8,
        extra_spans=((base+len(code),base+len(image)),(49152,output+len(payload)+32),(source,source+16)),syscall_handler=trap)
    return result,observed


class PublicationFixture(unittest.TestCase):
    def test_all_six_images_fit_selected_budgets_without_payload_expansion(self):
        import json
        manifest=json.loads((ROOT/'src/anka64/userspace_rebuild/stdio_fixtures/manifest.json').read_text())
        lengths=set()
        for row in manifest['units']:
            payload=(ROOT/'src/anka64/userspace_rebuild/stdio_fixtures'/(row['unit']+'.aom')).read_bytes()
            code,image=build(payload);lengths.add(len(code))
            self.assertEqual(image[len(code):],payload)
            print('TC145 fixture geometry: unit={} payload={} code={} image={} image_limit={} output_limit={}'.format(
                row['unit'],len(payload),len(code),len(image),selected()['bootstrap_output_bytes'],selected()['application_output_bytes']))
        self.assertEqual(len(lengths),1)
    def test_nonword_tail_zero_bytes_and_relocation(self):
        data=b'\x00\xff\x11\x80\x2a\x00\x63\xfe\x07'
        for base in (8,4096):
            result,got=run_model(data,base)
            self.assertEqual(result,0);self.assertEqual(got['data'],data)
            self.assertEqual((got['before'],got['after']),(171,205))
            self.assertEqual((got['cursor'],got['length'],got['scratch_value']),(13,len(data),99))
    def test_largest_actual_module_exact_bytes(self):
        paths=list((ROOT/'src/anka64/userspace_rebuild/stdio_fixtures').glob('*.aom'))
        data=max(paths,key=lambda p:p.stat().st_size).read_bytes()
        result,got=run_model(data,base=0x200000)
        self.assertEqual(result,0);self.assertEqual(got['data'],data)
        self.assertEqual((got['before'],got['after']),(171,205))
        self.assertEqual(got['scratch_value'],99)
    def test_corrupt_control_and_status_remain_observable(self):
        result,got=run_model(b'payload!',corrupt=(49152,0),status=7)
        self.assertEqual(result,7);self.assertEqual(got['cursor'],0)
        self.assertEqual(got['data'],b'payload!')
    def test_selected_small_limits_refuse_without_clamping(self):
        data=b'payload!';policy=selected();code,image=build(data,policy=policy)
        for key,value in [('application_output_bytes',((len(data)+15)&~7)+7),('bootstrap_output_bytes',len(image)-1)]:
            with self.assertRaisesRegex(ValueError,key):build(data,policy={**policy,key:value})
        enlarged={**policy,'application_output_bytes':policy['application_output_bytes']*2,'bootstrap_output_bytes':policy['bootstrap_output_bytes']*2}
        self.assertEqual(build(data,policy=enlarged),(code,image))

if __name__=='__main__':unittest.main(verbosity=2)
