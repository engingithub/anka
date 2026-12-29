"""TC166 native diagnostics using the real preprocessor, compilers and linker."""
import ast
import json
import os
from pathlib import Path
import re
import struct

import test_anka110_main_entry as entry
from anka_preprocessing_native import Engine
from anka_regex_audit import Compilers, ROOT, limits, sha
from anka_uchar_native import pp_run
from test_anka110_c32_runtime import require, compile_pair
from test_anka110_c32case_runtime import link, signature
from test_anka110_goto_runtime import reject, frames


def cases():
    src = (ROOT/'src/anka64/userspace_rebuild/wide_constants_tests.rs').read_text()
    body = src.split('const CASES:', 1)[1].split('\n];', 1)[0]
    rows = re.findall(r'\("([^"]+)", (\w+), &\[\s*(.*?)\s*\]\),', body, re.S)
    require(len(rows) == len(set(row[0] for row in rows)) == 18, 'guest inventory')
    for label, outcome, text in rows:
        modules = ast.literal_eval('['+text+']')
        require(modules and all(isinstance(s, bytes) and s.endswith(b'\n') for s in modules), label)
        yield label, outcome, modules


def check_site(ld, objects, count):
    # Each selected caller has one TC144 call site. Find the complete
    # length-delimited manifest inside the protected metadata section.
    image = objects[0]
    meta, length = struct.unpack_from('<2Q', image, 56)
    end = meta + length
    start, = [p for p in range(meta, end-71, 8)
              if struct.unpack_from('<4Q', image, p) == (144,1,end-p,1)]
    require(entry.word(image, start+56) == 1, 'single call site')
    site = start + 72 + entry.word(image, start+48)*16
    require(entry.word(image, site+8) == 0 and entry.word(image, site+112) == count,
            'TC144 argument list')
    slot = struct.unpack_from('<q', image, site+120)[0]
    require((slot == -1 if count == 1 else slot >= 0), ('packet', slot))
    arg = site+128+96*(count-1)
    require(struct.unpack_from('<12Q', image, arg) == (1,)+(0,)*11, 'plain signed TDInt')
    for at, value, label in [(site+120, 0 if count == 1 else -1, 'packet presence'),
                             (arg, 10, 'argument signedness')]:
        altered = bytearray(image)
        struct.pack_into('<q', altered, at, value)
        link(ld, [bytes(altered), *objects[1:]], label, 9)


def guest_sources(pp, cc, ld):
    evidence = []
    for label, outcome, sources in cases():
        objects = []
        for data in sources:
            r = pp_run(pp, data) if b'#include' in data else pp.run(data)
            require(not r.status and r.output and r.locations, (label, 'ankapp', r.status))
            if outcome == 'CompileReject':
                reject(cc, r.output, label, {'duplicate case': {36},
                                           'no pointer authority': {9}}.get(label, {30}))
                continue
            image, rows = compile_pair(cc, r.output, label)
            require(list(frames(image)), label)
            objects.append(image)
            evidence.append(dict(label=label, input=sha(data), effective=sha(r.output), paths=rows))
        if objects:
            link(ld, objects, label, 5 if outcome == 'LinkReject' else 0)
            if label == 'signed direct call':
                signature(objects[0], 'adjust', 2)
                signature(objects[1], 'adjust', 1)
                check_site(ld, objects, 1)
            if label == 'ninth argument':
                check_site(ld, objects, 9)
    if os.getenv('TC166_OUTPUT_DIR'):
        (Path(os.environ['TC166_OUTPUT_DIR'])/'modules.json').write_text(json.dumps(evidence,indent=2))


def program(token):
    return b'int main(){return '+token+b';}\n'


def scalars(pp, cc):
    pairs = [(br'\0',0), (br'\x0',0), (br'\400',256), (br'\777',511),
             (br'\u0024',36), (br'\u0040',64), (br'\u0060',96), (br'\u00A0',160),
             (br'\xD8000',0xd8000), (br'\U0010FFFF',0x10ffff), (b'"',34)]
    pairs += [(bytes([92,k]), v) for k,v in zip(b"'\"?\\abfnrtv", [39,34,63,92,7,8,12,10,13,9,11])]
    pairs += [(chr(n).encode(), n) for n in
              (42, 127, 128, 2047, 2048, 0xd7ff, 0xe000, 0xffff, 65536, 0x1f980, 0x10ffff)]
    for body,value in pairs:
        token = b"L'"+body+b"'"
        decimal = str(value).encode()
        result = pp.run(b'#if '+token+b' == '+decimal+b'\n'+program(token)+b'#else\n#error wrong\n#endif\n')
        require(not result.status and token in result.output, ('#if', body, result.status))
        wide, _ = compile_pair(cc, result.output, repr(token))
        reference, _ = compile_pair(cc, program(decimal), 'signed reference')
        require(wide == reference, ('code or metadata changed', body))
    for body in (b'', b'ab', br'\x', br'\xG', br'\1234', br'\8', br'\u0000', br'\u0041',
                 br'\u123', br'\U000000A00', br'\xD800', br'\uDFFF', br'\x110000',
                 br'\x100000041', br'\UFFFFFFFF', br'\q', b'\x80', b'\xc0\x80', b'\xc2',
                 b'\xe0\x9f\x80', b'\xed\xa0\x80', b'\xed\xbf\xbf', b'\xf0\x8f\xbf\xbf',
                 b'\xf4\x90\x80\x80', b'\xf5\x80\x80\x80'):
        token = b"L'"+body+b"'"
        reject(cc, program(token), repr(token), {30})
        r = pp.run(b'#if '+token+b'\nint ok;\n#endif\n')
        require(r.status and not r.output, ('invalid #if accepted',token))
    for data in (b"L'", b"L'A", b"L'\x00'", b"L'\r'", b"L'\n'", b"L'\\"):
        reject(cc,b'int main(){return '+data,repr(data),{30})
    reject(cc, program(br"'\400'"), 'ordinary octal still byte-limited', {30})
    require(pp.run(b"#if '\\400'\nint ok;\n#endif\n").status, 'ordinary #if ceiling')


def tokens(pp, cc):
    for prefix, use in ((b'', b"L'*'"), (b'', b"L\\\n'*'"),
                        (b'#define W(x) L ## x\n', b"W('*')"),
                        (b"#define STAR L'*'\n", b'STAR')):
        data = prefix+program(use)
        r = pp.run(data)
        require(not r.status and b"L'*'" in r.output, ('wide token', data, r.status))
        at = r.output.index(b"L'*'")
        require(any(a<=at and at+4<=b and off==data.index(use,len(prefix))
                    and line==1+prefix.count(b'\n') for a,b,_,off,line,*_ in r.locations),
                ('lost origin', data, r.locations))
        compile_pair(cc, r.output, 'mapped wide constant')
    for data in (b"#define PREFIX() L\nPREFIX()'*'\n", b"L/**/'*'\n", b"L '*'\n"):
        r = pp.run(data)
        require(not r.status and re.search(rb"L\s+'\*'",r.output), ('token fusion',data,r.output))
    r = pp.run(b"int myL=42;\n")
    require(not r.status and b'myL' in r.output, 'longer identifier')


def limits_check(pp, cc):
    token = b"L'\\x"+b'0'*70000+b"2a'"
    data = program(token)
    r = pp.run(data, selected={'token_bytes':len(token)})
    require(not r.status and token in r.output and r.work>1, ('long run',r.status))
    for selection in ({'token_bytes':len(token)-1}, {'work_steps':r.work-1}):
        short = pp.run(data, selected=selection)
        require(short.status and not short.output, ('partial PP output',selection))
    exact = pp.run(data, selected={'work_steps':r.work})
    require(not exact.status and exact.output == r.output, 'exact PP budget')
    image, rows = compile_pair(cc, r.output, 'long hexadecimal')
    require(image == compile_pair(cc, program(b'42'), 'no literal pool')[0], 'long run output')
    work = rows['stage3']['resources']['control_work_steps']
    require(work == rows['abi2']['resources']['control_work_steps'] and work >= len(token), rows)
    original = cc.controls[:]
    try:
        # Deny a byte inside the digit run, independently of work after it.
        # Every consumed digit must remain charged and the cursor must stop.
        cc.controls = original[:]
        cc.controls[4] = len(token)//2
        cc.abi.lib.set_controls(*cc.controls)
        denied = cc.compile(r.output)
        first = r.output.index(token)
        left, right = denied['stage3'], denied['abi2']
        require(first+4 < left['cursor'] == right['cursor'] < first+len(token) and
                all(row['status'] == 34 and not row['emitted'] and not row['artifact_bytes']
                    and row['resources']['control_work_steps'] == cc.controls[4]
                    for row in denied.values()) and not cc.stage.lib.tc_sealed(), denied)
        for selected in (work-1, work):
            cc.controls = original[:]
            cc.controls[4] = selected
            cc.abi.lib.set_controls(*cc.controls)
            if selected < work:
                reject(cc, r.output, 'one step short', {34})
            else:
                require(compile_pair(cc,r.output,'exact work')[0] == image, 'exact work output')
    finally:
        cc.controls = original
        cc.abi.lib.set_controls(*original)
    print('TC166 long token bytes',len(token),'PP work',r.work,'compiler work',work)


if __name__ == '__main__':
    pp = Engine()
    try:
        cc = Compilers(limits())
        try:
            entry.EntryChecks.setUpClass()
            ld = entry.EntryChecks('test_output_capacity_and_unresolved_import_fail_before_output')
            guest_sources(pp, cc, ld)
            tokens(pp, cc)
            scalars(pp, cc)
            limits_check(pp, cc)
            print('TC166 native diagnostics passed')
        finally:
            entry.EntryChecks.doClassCleanups()
            cc.close()
    finally:
        pp.close()
