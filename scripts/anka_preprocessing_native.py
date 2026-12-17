"""Run the unchanged guest PP136 engine with native word-memory transport.

This adapter is diagnostic evidence, never a host preprocessing fallback. The
same source is separately compiled by CC_B and executed inside Anka on a laptop.
"""
import ctypes
from dataclasses import dataclass, field
import os
from pathlib import Path
import re
import shlex
import struct
import subprocess
import tempfile
from typing import Optional

from test_anka110_bootstrap_tables import native_memory
from test_anka110_short_circuit import native_shifts

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'userspace/system/compiler/ankapp.c'
MANIFEST = 0x100000
OFFSETS = {'source_bytes':80, 'token_bytes':88, 'macro_count':96,
           'parameter_count':104, 'include_depth':112, 'conditional_depth':120,
           'expansion_depth':128, 'work_steps':136, 'name_bytes':168,
           'member_count':176, 'logical_name_bytes':184, 'location_records':192}


def policy(overrides=None):
    values = {}
    config=Path(os.environ.get('ANKA_PREPROCESSING_CONFIG', ROOT/'config/preprocessing.conf'))
    expected=set(re.findall(r'^(\w+)=', (ROOT/'config/preprocessing.conf').read_text(),re.M))
    for line in config.read_text().splitlines():
        line = line.split('#', 1)[0].strip()
        if line:
            key, value = line.split('=')
            if key in values or key not in expected or not (value.isascii() and value.isdecimal()):
                raise ValueError('duplicate preprocessing policy key: '+key)
            values[key] = int(value)
    for key in values:
        env = 'ANKA_PP_'+key.upper()
        if env in os.environ:
            if not (os.environ[env].isascii() and os.environ[env].isdecimal()):raise ValueError(env+' must be decimal')
            values[key] = int(os.environ[env])
    if set(values)!=expected:raise ValueError('all preprocessing policy keys are required')
    for key, value in (overrides or {}).items():
        if key not in values:
            raise ValueError('unknown preprocessing policy key: '+key)
        values[key] = value
    for key, value in values.items():
        if type(value) is not int or not 0 < value <= (1<<63)-1:
            raise ValueError(key+' must be a positive signed-64-bit policy value')
    p=values
    if (p['workspace_bytes']<512 or p['workspace_bytes']%8 or p['stack_bytes']%4096 or p['virtual_bytes']%4096
        or any(p[k]>p['virtual_bytes'] for k in ('workspace_bytes','output_bytes','stack_bytes'))
        or p['logical_name_bytes']>p['virtual_bytes'] or p['location_records']>((1<<63)-1)//64
        or p['location_records']*64>p['virtual_bytes']
        or p['source_bytes']>((1<<63)-9)//8 or p['macro_count']>(p['workspace_bytes']-512)//16
        or p['conditional_depth']>p['workspace_bytes']//32 or p['member_count']>p['workspace_bytes']//32
        or p['parameter_count']>p['workspace_bytes']//16-1
        or p['trace_slice']>((1<<64)-1)//4096 or p['call_depth']>((1<<64)-1)//4096):
        raise ValueError('preprocessing policy cannot reserve selected geometry')
    return values


@dataclass
class Result:
    status: int
    output: bytes
    member: Optional[str]
    offset: int
    work: int
    workspace_peak: int
    partial_bytes: int
    presumed_line: int = 0
    presumed_name: Optional[str] = None
    locations: tuple = field(default=(), repr=False)
    logical_names: bytes = field(default=b'', repr=False)


class Engine:
    def __init__(self):
        self.temp = tempfile.TemporaryDirectory(prefix='anka-pp136-')
        source = SOURCE.read_text()
        prototypes = '\n'.join(m[0].rsplit('{',1)[0]+';'
                               for m in re.finditer(r'int \w+\([^;{}]*\)\s*\{',source))
        source = native_memory(native_shifts(source))
        source = re.sub(r'\b(\d+)\b', r'\1LL', source)
        prototypes = re.sub(r'\bint\b', 'word', prototypes)
        names = set(re.findall(r'word (\w+)\s*\(', prototypes))
        code = prototypes+'\n'+source
        code = re.sub(r'\b('+'|'.join(sorted(names))+r')\b',r'pp_\1',code)
        code = code.replace(';', ';\n').replace('}', '}\n')
        pre = r'''
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <assert.h>
typedef int64_t word;
static unsigned char *memory;
static word memory_size;
static word *cell(word a){assert(a>=1048576 && a<=memory_size-8 && a%8==0);return (word *)(memory+a);}
#define M(a) (*cell(a))
word tc_shr(word a,word b){return (word)((uint64_t)a>>(b&63));}
word tc_shl(word a,word b){return (word)((uint64_t)a<<(b&63));}
int reset(word n){free(memory);memory=calloc(1,n);memory_size=n;return memory!=NULL;}
void put(word a,word v){M(a)=v;}
word get(word a){return M(a);}
void load(word a,const char *p,word n){assert(a>=1048576 && n>=0 && n<=memory_size-a);memcpy(memory+a,p,n);}
void copy(word a,char *p,word n){assert(a>=1048576 && n>=0 && n<=memory_size-a);memcpy(p,memory+a,n);}
'''
        path=Path(self.temp.name)
        (path/'engine.c').write_text(pre+code)
        command=shlex.split(os.environ.get('CC','cc'))
        result=subprocess.run(command+['-std=c99','-O2','-fwrapv','-shared','-fPIC',
                                      str(path/'engine.c'),'-o',str(path/'engine.so')],
                              capture_output=True,text=True)
        if result.returncode:
            raise RuntimeError(result.stderr[-9000:])
        self.lib=ctypes.CDLL(str(path/'engine.so'))
        word=ctypes.c_int64
        for name,args,ret in [('reset',[word],ctypes.c_int),('put',[word,word],None),
                              ('get',[word],word),('load',[word,ctypes.c_char_p,word],None),
                              ('copy',[word,ctypes.c_void_p,word],None),('pp_main',[],word)]:
            f=getattr(self.lib,name);f.argtypes=args;f.restype=ret

    def close(self):
        self.temp.cleanup()

    def run(self, source, members=(), *, root='/main.c', bindings=None,
            predefines=None, selected=None, capacity=None):
        cfg=policy(selected)
        items={root:source}
        for name,data in members:
            if name in items:raise ValueError('duplicate source member: '+name)
            items[name]=data
        if predefines is not None:
            if '@predefines' in items:
                raise ValueError('predefines member name collision')
            items['@predefines']=predefines
        names=sorted(items)
        if len(names)>cfg['member_count'] or sum(map(len,items.values()))>cfg['source_bytes']:
            raise ValueError('source bundle exceeds selected preprocessing policy')
        for name in names:
            if not name or len(name.encode())>cfg['name_bytes'] or any(ord(c)<33 or ord(c)>126 or c=='"' for c in name):
                raise ValueError('invalid source member name')
        index={n:i for i,n in enumerate(names)}
        if bindings is None:
            if len(names)*len(names)>cfg['binding_count']:
                raise ValueError('use explicit bindings within selected member/binding policy')
            bindings=[(a,34,b,b) for a in names for b in names]
        if len(bindings)>cfg['binding_count']:raise ValueError('header binding count exceeds selected policy')
        seen=set()
        for requester,delimiter,spelling,target in bindings:
            if requester not in items or target not in items or delimiter not in (34,60):
                raise ValueError('invalid header binding')
            key=(requester,delimiter,spelling)
            if (key in seen or not spelling or len(spelling.encode())>cfg['name_bytes']
                or any(ord(c) in (0,10,13,delimiter) or (delimiter==60 and c=='>') for c in spelling)):
                raise ValueError('duplicate or invalid header binding')
            seen.add(key)
        outcap=cfg['output_bytes'] if capacity is None else capacity
        if not 0<outcap<=cfg['output_bytes']:
            raise ValueError('output capacity exceeds selected policy')
        data=bytearray(256+len(names)*32+len(bindings)*40)
        def blob(value):
            address=MANIFEST+len(data)
            data.extend(value)
            data.extend(b'\0'*((-len(data))%8))
            return address
        def word(at,value):
            struct.pack_into('<Q',data,at,value)
        word(0,len(names));word(8,MANIFEST+256)
        word(16,blob(root.encode()));word(24,len(root.encode()))
        for i,name in enumerate(names):
            base=256+i*32
            word(base,blob(items[name] or b'\0'));word(base+8,len(items[name]))
            word(base+16,blob(name.encode()));word(base+24,len(name.encode()))
        base=256+len(names)*32
        word(144,MANIFEST+base);word(152,len(bindings))
        for i,(requester,delimiter,spelling,target) in enumerate(bindings):
            at=base+i*40
            for offset,value in [(0,index[requester]),(8,delimiter),
                                 (16,blob(spelling.encode())),(24,len(spelling.encode())),
                                 (32,index[target])]:word(at+offset,value)
        word(72,141)
        for key,offset in OFFSETS.items():word(offset,cfg[key])
        word(160,0 if predefines is None else index['@predefines']+1)
        output=MANIFEST+len(data)
        workspace=(output+outcap+7)&~7
        records=(workspace+cfg['workspace_bytes']+7)&~7
        labels=records+cfg['location_records']*64
        result=(labels+cfg['logical_name_bytes']+7)&~7
        word(200,records);word(208,labels)
        size=result+96
        if size>cfg['virtual_bytes']:
            raise ValueError('transport exceeds selected virtual bytes')
        for offset,value in [(32,output),(40,outcap),(48,workspace),(56,cfg['workspace_bytes']),(64,result)]:word(offset,value)
        if not self.lib.reset(size):raise MemoryError(size)
        self.lib.load(MANIFEST,bytes(data),len(data))
        exit_code=self.lib.pp_main()
        status,used,member,offset,work,peak=[self.lib.get(result+8*i) for i in range(6)]
        if exit_code!=status or not 0<=used<=outcap:
            raise AssertionError('invalid preprocessor result geometry')
        output_bytes=b''
        locations=();logical_names=b''
        if status==0:
            buf=ctypes.create_string_buffer(used)
            self.lib.copy(output,buf,used);output_bytes=buf.raw
            count=self.lib.get(result+48);names_used=self.lib.get(result+56)
            if not (0<=count<=cfg['location_records'] and 0<=names_used<=cfg['logical_name_bytes']):
                raise AssertionError('invalid logical map geometry')
            buf=ctypes.create_string_buffer(names_used);self.lib.copy(labels,buf,names_used);logical_names=buf.raw
            locations=tuple(tuple(self.lib.get(records+i*64+j*8) for j in range(8)) for i in range(count))
            end=0
            for start,stop,m,offset0,physical,line,name_at,name_len in locations:
                if not (start==end<stop<=used and 0<=m<len(names) and 0<=offset0<=len(items[names[m]])
                        and physical>0 and line>0 and 0<=name_at<=names_used and 0<=name_len<=names_used-name_at):
                    raise AssertionError('invalid logical map record')
                end=stop
            if end!=used:raise AssertionError('incomplete logical map')
        physical_line,logical_line,name_at,name_len=[self.lib.get(result+64+8*i) for i in range(4)]
        logical_name=None
        if status and logical_line>0:
            if not (0<=name_at<=cfg['logical_name_bytes'] and 0<=name_len<=cfg['logical_name_bytes']-name_at):
                raise AssertionError('invalid diagnostic name geometry')
            buf=ctypes.create_string_buffer(name_len);self.lib.copy(labels+name_at,buf,name_len)
            logical_name=buf.raw.decode('utf-8','backslashreplace')
        return Result(status,output_bytes,names[member] if 0<=member<len(names) else None,
                      offset,work,peak,used,logical_line,logical_name,locations,logical_names)
