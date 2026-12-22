#!/usr/bin/env python3
"""Generate paired TC146 witnesses from an independent exact-integer oracle."""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PREFIX = 'anka110_checked_integer_'
FAMILIES = ('types', 'add', 'subtract', 'multiply', 'effects')
# Canonical TC137 widths, NOT host sizeof(int). Checked C excludes plain char/bool.
KINDS = {
    'TDSChar': (8, True), 'TDUChar': (8, False),
    'TDShort': (16, True), 'TDUShort': (16, False),
    'TDInt': (64, True), 'TDUInt': (64, False),
    'TDLong': (64, True), 'TDULong': (64, False),
    'TDLongLong': (64, True), 'TDULongLong': (64, False),
}
U = (1 << 64) - 1
S = (1 << 63) - 1
M = -(1 << 63)
OPS = {'add': ('ck_add', lambda a, b: a + b),
       'subtract': ('ck_sub', lambda a, b: a - b),
       'multiply': ('ck_mul', lambda a, b: a * b)}


def limits(kind):
    w, signed = KINDS[kind]
    return (-(1 << (w - 1)), (1 << (w - 1)) - 1) if signed else (0, (1 << w) - 1)


def canonical(kind, value):
    w, signed = KINDS[kind]
    low = value % (1 << w)
    if signed and low >= (1 << (w - 1)):
        low -= 1 << w
    return low & U


def exact(op, kind, a, b):
    result = OPS[op][1](a, b)
    lo, hi = limits(kind)
    return canonical(kind, result), not lo <= result <= hi


def word(value):
    value &= U
    return 'cf_max()' if value == U else 'cf_u({})'.format(value)


def boolean(value):
    return 'cf_yes()' if value else 'cf_no()'


def operand(value):
    return 'TDLongLong' if value <= S else 'TDULongLong'


def arithmetic_rows(op):
    rows = []
    fn = OPS[op][0]

    def case(name, dst, a, b, ak=None, bk=None):
        ak, bk = ak or operand(a), bk or operand(b)
        assert limits(ak)[0] <= a <= limits(ak)[1], (name, ak, a)
        assert limits(bk)[0] <= b <= limits(bk)[1], (name, bk, b)
        result, overflow = exact(op, dst, a, b)
        expr = '{}({},{},{},{},{})=CKComputed({},{},{})'.format(
            fn, dst, ak, word(a), bk, word(b), dst, word(result), boolean(overflow))
        rows.append((name, expr))

    # Each canonical destination rank and sign, at exact bounds and one beyond.
    for k in KINDS:
        lo, hi = limits(k)
        if op == 'add':
            cases = [('upper-fit', hi, 0), ('upper-over', hi, 1),
                     ('lower-fit', lo, 0), ('lower-over', lo, -1)]
        elif op == 'subtract':
            cases = [('upper-fit', hi, 0), ('upper-over', hi, -1),
                     ('lower-fit', lo, 0), ('lower-over', lo, 1)]
        else:
            cases = [('upper-fit', hi, 1), ('upper-over', hi, 2),
                     ('lower-fit', lo, 1), ('lower-over', lo, 2 if lo else 1),
                     ('zero-times-bound', 0, hi)]
            if lo == 0:
                cases[3] = ('negative-product', -1, 1)
        for label, a, b in cases:
            case(k + '-' + label, k, a, b)

    # Mixed signedness, high bits, cancellation and signed minimum, including
    # cases where applying C's usual conversions would lose the exact value.
    extra = {
        'add': [('TDLong', -1, 1), ('TDLong', 1, -1),
                ('TDLong', U, M), ('TDLong', M, U), ('TDLong', U, -1),
                ('TDULong', -1, 1), ('TDULong', 1, -1),
                ('TDULong', -2, 1), ('TDULong', U, U),
                ('TDULong', M, M), ('TDULong', S, S),
                ('TDSChar', -128, 255), ('TDUChar', 255, 2),
                ('TDShort', 65535, -32768), ('TDUShort', 65535, 1)],
        'subtract': [('TDLong', M, M), ('TDLong', -1, U),
                     ('TDLong', U, S + 1), ('TDLong', 0, M),
                     ('TDLong', S, M), ('TDULong', 0, M),
                     ('TDULong', U, U), ('TDULong', U, -1),
                     ('TDULong', M, -1), ('TDULong', -1, -2),
                     ('TDULong', 0, U), ('TDULong', S, -1),
                     ('TDSChar', 0, 129), ('TDUChar', 0, 255),
                     ('TDShort', 32767, -1), ('TDUShort', 0, -65535)],
        'multiply': [('TDLong', M, -1), ('TDLong', -1, M),
                     ('TDLong', M, 0), ('TDLong', U, -1),
                     ('TDLong', -1, S + 1), ('TDLong', S + 1, -1),
                     ('TDULong', M, -1), ('TDULong', U, U),
                     ('TDULong', -1, U), ('TDULong', 0, U),
                     ('TDULong', 1 << 32, 1 << 32),
                     ('TDULong', (1 << 32)-1, (1 << 32)+1),
                     ('TDSChar', -16, 8), ('TDUChar', -15, -17),
                     ('TDShort', -128, 256), ('TDUShort', 256, 256)]
    }[op]
    for i, (dst, a, b) in enumerate(extra):
        case('mixed-{}'.format(i), dst, a, b)
    # Each narrow source kind is an unpromoted typed snapshot. C aliases
    # resolve to their TC137 kind at type checking, so no rank-based conversion.
    for k in KINDS:
        lo, hi = limits(k)
        case('source-' + k, 'TDULong', lo if lo else hi, 1, k, 'TDUChar')
        case('right-' + k, 'TDLong', 1, lo if lo else hi, 'TDSChar', k)

    for name, dst, ak, a, bk, b in [
        ('bool-result', 'TDBool', 'TDInt', 1, 'TDInt', 1),
        ('plain-char-result', 'TDChar', 'TDInt', 1, 'TDInt', 1),
        ('bool-source', 'TDInt', 'TDBool', 1, 'TDInt', 1),
        ('plain-char-source', 'TDInt', 'TDInt', 1, 'TDChar', 1),
        ('noncanonical-signed', 'TDInt', 'TDSChar', 255, 'TDInt', 1),
        ('noncanonical-unsigned', 'TDInt', 'TDInt', 1, 'TDUShort', 65536),
    ]:
        rows.append((name, '{}({},{},{},{},{})=CKInvalid'.format(fn, dst, ak, word(a), bk, word(b))))
    # Universal identity laws over all 64-bit unsigned words (not sampled).
    rhs = 1 if op == 'multiply' else 0
    rows.append(('law-unsigned-identity', '∀(x : BitVec64). ({}(TDULong,TDULong,x,TDULong,{})=CKComputed(TDULong,x,cf_no()))'.format(fn, word(rhs))))
    if op == 'multiply':
        rows.append(('law-unsigned-zero', '∀(x : BitVec64). (ck_mul(TDInt,TDUInt,x,TDUInt,cf_u(0))=CKComputed(TDInt,cf_u(0),cf_no()))'))
    if op == 'subtract':
        rows.append(('law-unsigned-self', '∀(x : BitVec64). (ck_sub(TDInt,TDUInt,x,TDUInt,x)=CKComputed(TDInt,cf_u(0),cf_no()))'))
    return rows


def type_rows():
    rows = [(k + '-allowed', 'ck_kind({})'.format(k)) for k in KINDS]
    rows += [
        ('bool-excluded', '¬ck_kind(TDBool)'),
        ('plain-char-excluded', '¬ck_kind(TDChar)'),
        ('enum-excluded', '¬ck_integer(TDEnum(cf_id(1)))'),
        ('void-excluded', '¬ck_integer(TDVoid)'),
        ('pointer-source-excluded', '¬ck_integer(TDPointer(TDInteger(TDInt)))'),
        ('array-source-excluded', '¬ck_integer(TDArray(TDInteger(TDInt),cf_u(2)))'),
        ('integer-not-destination', '¬ck_destination(TDInteger(TDInt))'),
        ('void-pointer-excluded', '¬ck_destination(TDPointer(TDVoid))'),
        ('bool-pointer-excluded', '¬ck_destination(TDPointer(TDInteger(TDBool)))'),
        ('enum-pointer-excluded', '¬ck_destination(TDPointer(TDEnum(cf_id(1))))'),
        ('const-object-excluded', '¬ck_destination(TDPointer(td_qualify(TDInteger(TDInt),cf_u(1))))'),
        ('const-pointer-allowed', 'ck_destination(td_qualify(TDPointer(TDInteger(TDInt)),cf_u(1)))'),
        ('volatile-object-allowed', 'ck_destination(TDPointer(td_qualify(TDInteger(TDSChar),cf_u(2))))'),
        ('unknown-qualifier-excluded', '¬ck_destination(TDPointer(td_qualify(TDInteger(TDInt),cf_u(4))))'),
        ('qualified-inputs-allowed', 'ck_signature(TDPointer(TDInteger(TDShort)),td_qualify(TDInteger(TDLong),cf_u(1)),td_qualify(TDInteger(TDUChar),cf_u(2)))'),
        ('return-kind', 'ck_return_type()=TDInteger(TDBool)'),
        ('unsigned-high-bit', '¬ck_negative(TDUInt,cf_max())'),
        ('signed-minimum-magnitude', 'ck_magnitude(TDInt,cf_u(9223372036854775808))=cf_u(9223372036854775808)'),
        ('schar-exact-minimum', 'ck_input(TDSChar,td_repr(TDSChar,cf_u(128)))'),
        ('schar-not-zero-extended', '¬ck_input(TDSChar,cf_u(128))'),
        ('uchar-high-end', 'ck_input(TDUChar,cf_u(255))'),
        ('uchar-above-width', '¬ck_input(TDUChar,cf_u(256))'),
        ('size-alias', 'ck_signature(TDPointer(TDInteger(td_size_type())),TDInteger(TDUInt),TDInteger(TDLong))'),
    ]
    return rows


def effect_rows():
    rows = []
    for label, r, a, b, ss, dst, seq in [
        ('exact', 1,1,1,True,True,True), ('skip-r',0,1,1,True,True,True),
        ('repeat-r',2,1,1,True,True,True), ('skip-a',1,0,1,True,True,True),
        ('repeat-a',1,2,1,True,True,True), ('skip-b',1,1,0,True,True,True),
        ('repeat-b',1,1,2,True,True,True), ('lost-snapshot',1,1,1,False,True,True),
        ('lost-destination',1,1,1,True,False,True), ('unsequenced-conflict',1,1,1,True,True,False)]:
        pred = 'ck_evaluations({},{},{},{},{},{})'.format(r,a,b,boolean(ss),boolean(dst),boolean(seq))
        rows.append(('evaluation-' + label, pred if label == 'exact' else '¬' + pred))
    def access(k='TDShort', obj=1, gen=1, low=0, high=8, pos=6, rights=2,
               target=1, livegen=1, extent=8, current=True, authentic=True,
               modifiable=True, layout=True, ptr=None):
        p = ptr or 'CPPointer(cf_id({}),{},{},{},{},{})'.format(obj,word(gen),word(low),word(high),word(pos),word(rights))
        return 'ck_access({},{},cf_id({}),{},{},{},{},{},{})'.format(
            k,p,target,word(livegen),word(extent),boolean(current),boolean(authentic),boolean(modifiable),boolean(layout))
    rows += [('write-only-exact-tail',access()),
             ('single-byte-tail',access(k='TDUChar',pos=7)),
             ('eight-byte-view',access(k='TDLong',pos=0))]
    for name, kwargs in [
        ('short-extent',dict(pos=7)),('one-past',dict(pos=8)),('outside-lower',dict(low=7)),
        ('outside-object',dict(extent=7)),('stale-generation',dict(livegen=2)),
        ('wrong-object',dict(target=2)),('not-current',dict(current=False)),
        ('unauthentic',dict(authentic=False)),('read-only',dict(rights=1)),
        ('nonmodifiable',dict(modifiable=False)),('wrong-layout',dict(layout=False)),
        ('null-identity',dict(obj=0,target=0)),('zero-generation',dict(gen=0,livegen=0)),
        ('integer-bytes',dict(ptr='CPBytes(cf_id(1))')),
        ('durable-reference',dict(ptr='CPReference(cf_id(1),cf_u(1))')),
        ('word-does-not-fit',dict(k='TDInt',pos=2)),
        ('plain-char-kind',dict(k='TDChar'))]:
        rows.append((name,'¬'+access(**kwargs)))
    for name, initialized, value, evaluated, allowed, expect, overflow in [
        ('normal',True,'CKComputed(TDSChar,cf_u(42),cf_no())',True,True,42,False),
        ('overflow-still-stores',True,'CKComputed(TDSChar,td_repr(TDSChar,cf_u(128)),cf_yes())',True,True,-128,True),
        ('no-old-read',False,'CKComputed(TDSChar,cf_u(7),cf_no())',True,True,7,False),
        ('overflow-initializes',False,'CKComputed(TDSChar,cf_u(0),cf_yes())',True,True,0,True),
        ('denied-even-on-overflow',True,'CKComputed(TDSChar,cf_u(0),cf_yes())',True,False,None,False),
        ('invalid-input',False,'CKInvalid',True,True,None,False),
        ('lost-snapshot',True,'CKComputed(TDSChar,cf_u(42),cf_no())',False,True,None,False),
        ('wrong-type',True,'CKComputed(TDUChar,cf_u(42),cf_no())',True,True,None,False),
        ('noncanonical-result',True,'CKComputed(TDSChar,cf_u(255),cf_no())',True,True,None,False),
    ]:
        expr = 'ck_commit(TDSChar,cf_u(11),{},{},{},{},3)='.format(boolean(initialized),value,boolean(evaluated),boolean(allowed))
        expr += ('CKCommit(cf_u(11),{},0,0,CKRejected,3)'.format(boolean(initialized)) if expect is None else
                 'CKCommit({},cf_yes(),0,1,CKStored({}),3)'.format(word(expect),boolean(overflow)))
        rows.append(('commit-'+name,expr))
    # End-to-end model witnesses: use real arithmetic, evaluation and authority
    # predicates, rather than disconnected inputs that already assert success.
    evaluated = 'ck_evaluations(1,1,1,cf_yes(),cf_yes(),cf_yes())'
    for name, k, old, v, initialized, auth, result, overflow in [
        ('checked-add-overflow', 'TDUChar', 77,
         'ck_add(TDUChar,TDUInt,cf_u(255),TDInt,cf_u(1))', False, access(k='TDUChar',pos=7), 0, True),
        ('checked-sub-snapshot-alias', 'TDShort', 12,
         'ck_sub(TDShort,TDShort,cf_u(12),TDInt,cf_u(19))', True, access(), -7, False),
        ('checked-mul-zero', 'TDLong', 77,
         'ck_mul(TDLong,TDULong,cf_max(),TDInt,cf_u(0))', False, access(k='TDLong',pos=0), 0, False),
        ('checked-overflow-stale', 'TDUChar', 77,
         'ck_add(TDUChar,TDUInt,cf_u(255),TDInt,cf_u(1))', True, access(k='TDUChar',pos=7,livegen=2), None, True),
    ]:
        expr = 'ck_commit({},{},{},{},{},{},3)='.format(k,word(old),boolean(initialized),v,evaluated,auth)
        expr += ('CKCommit({},{},0,0,CKRejected,3)'.format(word(old),boolean(initialized)) if result is None else
                 'CKCommit({},cf_yes(),0,1,CKStored({}),3)'.format(word(result),boolean(overflow)))
        rows.append(('integrated-'+name,expr))
    rows.append(('provider-all', 'ck_available(cf_yes(),cf_yes(),cf_yes(),cf_yes(),cf_yes())'))
    for i, name in enumerate(('formal','stage3','abi2','fixed-point','guest')):
        rows.append(('provider-no-'+name,'¬ck_available('+','.join(boolean(i!=j) for j in range(5))+')'))
    return rows


def all_rows():
    return {'types': type_rows(), **{op: arithmetic_rows(op) for op in OPS}, 'effects': effect_rows()}


def render(family, rows, hostile):
    names = [name for name, _ in rows]
    assert names and len(set(names)) == len(names)
    lines = ['// TC146 generated from scripts/generate-anka110-checked-integer.py.',
             '// Explicit Kleis disproof required.' if hostile else '// Positive contracts; not runtime acceptance.',
             'import "' + PREFIX + family + '_core.kleis"', '']
    for name, expr in rows:
        lines.extend(['example ' + json.dumps('CK146-'+family+'-'+name) + ' {',
                      '    assert(' + ('¬(' + expr + ')' if hostile else expr) + ')', '}', ''])
    return '\n'.join(lines).rstrip() + '\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    for family, rows in all_rows().items():
        for hostile in (False, True):
            path = ROOT / 'theories' / (PREFIX + family + ('_false_witnesses' if hostile else '') + '.kleis')
            result = render(family, rows, hostile)
            if args.check:
                if not path.is_file() or path.read_text() != result:
                    raise SystemExit('Stale witnesses: ' + str(path))
            else:
                path.write_text(result)
        print('{}: {} positive / {} hostile'.format(family, len(rows), len(rows)))


if __name__ == '__main__':
    main()
