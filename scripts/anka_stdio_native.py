"""TC145 diagnostics: real PP136/AnkaCC plus host execution of the guest C algorithms.

The host adapter is an explicit typed transport/file receipt test double. It is
not Rust/Fabric, a compiler fixed point, or guest acceptance.
"""
from __future__ import annotations
import ctypes
import os
import re
import subprocess
import tempfile
from pathlib import Path
from anka_preprocessing_native import Engine

ROOT=Path(__file__).resolve().parents[1]
HEADERS=('stdio.h','stddef.h','stdarg.h','errno.h','stdlib.h','inttypes.h','stdint.h',
         'anka/path.h','anka/stdio_internal.h','anka/locale_types.h')
LIBRARIES=('stdio.c','format.c','dirent.c','errno.c','locale.c')

def preprocess(engine,source):
    # Only explicit repository headers; never host includes for AnkaCC.
    names=set(HEADERS)|{'limits.h','dirent.h','locale.h','langinfo.h','anka/file.h','anka/directory.h'}
    members=[(n,(ROOT/'userspace/include'/n).read_bytes()) for n in sorted(names)]
    bindings=[]
    for name,data in [('/main.c',source)]+members:
        for m in re.finditer(rb'^\s*#\s*include\s*<([^>]+)>',data,re.M):
            target=m[1].decode()
            if target not in names:raise ValueError('unauthorized stdio header '+target)
            edge=(name,60,target,target)
            if edge not in bindings:bindings.append(edge)
    result=engine.run(source,members,bindings=bindings)
    if result.status:raise ValueError(('preprocess',result.status,result.member,result.offset))
    return result.output

class Arg(ctypes.Structure):
    _fields_=[('kind',ctypes.c_uint64),('value',ctypes.c_uint64),('pointer',ctypes.c_void_p)]

class Native:
    def __init__(self, *, termination=False, scanning=False):
        self.temp=tempfile.TemporaryDirectory(prefix='anka-tc145-')
        # Header guards apply to the single diagnostic TU. Remove duplicate
        # declarations, keeping struct/typedef definitions once.
        engine=Engine()
        try:
            units=('stdio.c','format.c','exit.c') if termination else ('stdio.c','format.c')
            if scanning: units+=('sscanf.c',)
            source=preprocess(engine,b'\n'.join((ROOT/'userspace/lib'/n).read_bytes()
                              for n in units)).decode()
        finally:engine.close()
        names=set(re.findall(r'\b(?:int|long|size_t|ssize_t|void|FILE|char|struct\s+\w+)\s*\**\s*(\w+)\s*\(',source))
        # The native host prefix includes host stdint.h; keep target aliases
        # distinct even where the host happens to have the same representation.
        from anka_integer_header import ROWS, names as integer_names
        names.update(alias for row in ROWS for alias in integer_names(row[0])[:2])
        names.update(('ssize_t','wchar_t','mbstate_t','stdin','stdout','stderr','malloc','free','syscall','anka_file_io','anka_file_ref',
                      'anka_stdio_io','anka_stdio_ref','anka_byte_pair','__anka_errno_location','__anka_locale_profile','anka_path_open'))
        source=re.sub(r'\b__anka_va_start\s*\(\s*(\w+)\s*,[^)]*\)',r'\1=0',source)
        source=re.sub(r'\b__anka_va_end\s*\([^)]*\)',r'(void)0',source)
        source=re.sub(r'\b[A-Za-z_]\w*\b',lambda m:'tc_'+m[0] if m[0] in names else m[0],source)
        source=re.sub(r'\bunsigned\s+int\b','uint64_t',source)
        source=re.sub(r'\bint\b','int64_t',source)
        prefix=(ROOT/'scripts/stdio-native-prefix.c').read_text()
        suffix=(ROOT/'scripts/stdio-native-suffix.c').read_text()
        if scanning:
            suffix+='''
int64_t native_scan(const char *s,const char *fmt,struct native_arg *args,uint64_t count){
    struct native_args ap={args,count};
    return tc_scan_run(s,fmt,&ap);
}
'''
        if termination:
            prefix += (ROOT/'scripts/fixtures/exit/trap.c').read_text()
            suffix=suffix.replace('return op==28', 'if(op==0)return terminal_trap(field,a,b);return op==28')
            suffix=suffix.replace('if(op==5){', 'if(op==5){write_attempts++;')
        file=Path(self.temp.name)/'native.c';file.write_text(prefix+'\n'+source+'\n'+suffix)
        out=file.with_suffix('.so')
        subprocess.run(['cc','-std=c11','-O1','-fno-builtin','-fPIC','-shared',str(file),'-o',str(out)],check=True)
        self.lib=ctypes.CDLL(str(out))
        self.lib.native_format.argtypes=[ctypes.c_void_p,ctypes.c_uint64,ctypes.c_void_p,ctypes.POINTER(Arg),ctypes.c_uint64,ctypes.c_int64]
        self.lib.native_format.restype=ctypes.c_int64
        self.lib.native_reset.argtypes=[ctypes.POINTER(ctypes.c_uint64)]
        self.lib.native_register.argtypes=[ctypes.c_void_p,ctypes.c_uint64,ctypes.c_int]
        self.lib.native_limit.argtypes=[ctypes.c_int,ctypes.c_uint64]
        self.lib.native_used.restype=ctypes.c_uint64
        self.lib.native_handle.restype=ctypes.c_void_p
        self.lib.native_open.restype=ctypes.c_void_p
        self.lib.native_open.argtypes=[ctypes.c_char_p]
        self.lib.native_seed.argtypes=[ctypes.c_void_p,ctypes.c_uint64]
        self.lib.native_file_size.restype=ctypes.c_uint64
        self.lib.native_file_byte.argtypes=[ctypes.c_uint64];self.lib.native_file_byte.restype=ctypes.c_int64
        self.lib.native_close_fault.argtypes=[ctypes.c_int]
        self.lib.native_standard.argtypes=[ctypes.c_int];self.lib.native_standard.restype=ctypes.c_void_p
        self.lib.tc_anka_stdio_bind.argtypes=[ctypes.c_int64,ctypes.c_void_p];self.lib.tc_anka_stdio_bind.restype=ctypes.c_int64
        self.lib.tc_fwrite.argtypes=[ctypes.c_void_p,ctypes.c_uint64,ctypes.c_uint64,ctypes.c_void_p];self.lib.tc_fwrite.restype=ctypes.c_uint64
        self.lib.tc_fread.argtypes=self.lib.tc_fwrite.argtypes;self.lib.tc_fread.restype=ctypes.c_uint64
        for n in ('fclose','fflush','ferror','feof','fgetc','ftrylockfile'):
            getattr(self.lib,'tc_'+n).argtypes=[ctypes.c_void_p];getattr(self.lib,'tc_'+n).restype=ctypes.c_int64
        self.lib.tc_fseek.argtypes=[ctypes.c_void_p,ctypes.c_int64,ctypes.c_int64];self.lib.tc_fseek.restype=ctypes.c_int64
        self.lib.tc_ftell.argtypes=[ctypes.c_void_p];self.lib.tc_ftell.restype=ctypes.c_int64
        self.lib.tc_setvbuf.argtypes=[ctypes.c_void_p,ctypes.c_void_p,ctypes.c_int64,ctypes.c_uint64];self.lib.tc_setvbuf.restype=ctypes.c_int64
        self.lib.tc_ungetc.argtypes=[ctypes.c_int64,ctypes.c_void_p];self.lib.tc_ungetc.restype=ctypes.c_int64
        self.lib.tc_fgets.argtypes=[ctypes.c_void_p,ctypes.c_int64,ctypes.c_void_p];self.lib.tc_fgets.restype=ctypes.c_void_p
        self.lib.tc_fputs.argtypes=[ctypes.c_void_p,ctypes.c_void_p];self.lib.tc_fputs.restype=ctypes.c_int64
        self.reset()
    def reset(self):
        path=Path(os.environ.get('ANKA_STDIO_CONFIG',str(ROOT/'config/stdio.conf')))
        p=dict(l.split('=',1) for l in path.read_text().splitlines() if l and not l.startswith('#'))
        names=('streams','buffer','format','output','args','fields','work','retained','locks','pushback','leases','transfer','instances')
        self.keepalive=[]
        self.lib.native_reset((ctypes.c_uint64*len(names))(*(int(p[n]) for n in names)))
    def register(self,b,writable=True):
        self.keepalive.append(b)
        self.lib.native_register(ctypes.addressof(b),ctypes.sizeof(b),int(writable));return ctypes.addressof(b)
    def format(self,fmt,args=(),capacity=128,utf8=False):
        f=ctypes.create_string_buffer(fmt);out=ctypes.create_string_buffer(max(capacity,1));self.register(f,False);self.register(out)
        a=(Arg*len(args))(*args)
        result=self.lib.native_format(out if capacity else None,capacity,f,a,len(args),int(utf8))
        return result,out.raw
    def close(self):self.temp.cleanup()
