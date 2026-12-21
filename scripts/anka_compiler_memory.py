"""Compiler-machine geometry diagnostic; Rust admission remains authoritative."""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGE = 4096
SOURCE_BASE = 0x7000
SOURCE_BYTES = 0x5000
WORKSPACE_BYTES = 0x6000
OUTPUT_BASE = 0x12000
LAUNCHER_BYTES = 0x2000
FIELDS = ('ram_bytes', 'virtual_bytes', 'placement_base', 'placement_bytes', 'supervisor_stack_bytes')


def checked(n):
    if not 0 <= n <= (1 << 64) - 1:
        raise ValueError('compiler geometry overflows u64')
    return n


def page(n):
    if n <= 0:
        raise ValueError('compiler extents must be positive')
    return checked(n + PAGE - 1) & -PAGE


def validate(memory):
    for key in FIELDS:
        n = memory[key]
        if n <= 0 or n % PAGE or n > sys.maxsize:
            raise ValueError(key + ' must be positive page-aligned representable bytes')
    if memory['virtual_bytes'] <= OUTPUT_BASE:
        raise ValueError('virtual_bytes must extend beyond the compiler ABI prefix')
    end = checked(memory['placement_base'] + memory['placement_bytes'] + memory['supervisor_stack_bytes'] + PAGE)
    if end > memory['ram_bytes']:
        raise ValueError('ram_bytes cannot contain placement pool, supervisor and trap')


def parse(text):
    if len(text.encode('utf-8')) > 8192:
        raise ValueError('compiler memory config exceeds 8192 bytes')
    names = {'version'} | {prefix + '_' + key for prefix in ('application', 'producer') for key in FIELDS}
    values = {}
    for line in text.splitlines():
        if not line or line.startswith('#'):
            continue
        if '=' not in line:
            raise ValueError('compiler memory config: expected key=unsigned_decimal')
        key, value = line.split('=', 1)
        if key not in names or key in values:
            raise ValueError('compiler memory config: unknown or duplicate key ' + key)
        if not value or not value.isascii() or not value.isdecimal():
            raise ValueError('compiler memory config: unsigned decimal required for ' + key)
        values[key] = checked(int(value))
    if values.keys() != names or values['version'] != 1:
        raise ValueError('compiler memory config requires all eleven keys and version=1')
    profiles = {prefix: {key: values[prefix + '_' + key] for key in FIELDS}
                for prefix in ('application', 'producer')}
    for memory in profiles.values():
        validate(memory)
    return profiles


def selected():
    path = Path(os.environ.get('ANKA_COMPILER_MEMORY_CONFIG', str(ROOT / 'config/compiler-memory.conf')))
    with path.open('rb') as stream:
        return parse(stream.read(8193).decode('utf-8'))


def call_displacement(launcher, code, entry):
    target = checked(code + entry)
    if min(launcher, code, entry) < 0 or checked(launcher) % 4 or target % 4:
        raise ValueError('unaligned compiler CALL')
    words = (target - launcher) // 4
    if not -(1 << 21) <= words < (1 << 21):
        raise ValueError('compiler CALL exceeds architectural signed OFF22')
    return words


def geometry(memory, compiler_bytes, source_payload, output_bytes, tables_bytes,
             child_stack, linked=True, bootstrap_seed=False, profile_bytes=0, entry=0, label='producer'):
    validate(memory)
    if output_bytes < 0x14000 or output_bytes % PAGE or child_stack <= 0 or child_stack % PAGE:
        raise ValueError('invalid output or child stack geometry')
    source = max(SOURCE_BYTES, page(checked(source_payload + 8)))
    objects = [LAUNCHER_BYTES, compiler_bytes, source, output_bytes, WORKSPACE_BYTES, tables_bytes]
    if profile_bytes:
        objects.append(profile_bytes)
    placed = checked(sum(page(n) for n in objects))
    if placed > memory['placement_bytes']:
        raise ValueError('ANKA_COMPILER_MEMORY_CONFIG {}_placement_bytes: required={} available={}'.format(label, placed, memory['placement_bytes']))
    kernel_bytes = checked(child_stack + PAGE + (0 if linked else memory['supervisor_stack_bytes'] + PAGE))
    kernel_end = checked(memory['placement_base'] + memory['placement_bytes'] + kernel_bytes)
    if kernel_end > memory['ram_bytes']:
        raise ValueError('ANKA_COMPILER_MEMORY_CONFIG {}_ram_bytes: required_end={} available={}'.format(label, kernel_end, memory['ram_bytes']))
    prefix = page(checked(OUTPUT_BASE + output_bytes))
    source_base = prefix if source > SOURCE_BYTES else SOURCE_BASE
    tables_base = checked(prefix + (source if source > SOURCE_BYTES else 0))
    suffix = checked(tables_base + page(tables_bytes))
    parent_end = checked(suffix + page(compiler_bytes) + memory['supervisor_stack_bytes'] + PAGE)
    seed_at_zero = bootstrap_seed and compiler_bytes <= SOURCE_BASE
    child_code = 0 if seed_at_zero else suffix
    launcher = checked(suffix + (0 if seed_at_zero else page(compiler_bytes)))
    child_stack_base = checked(launcher + LAUNCHER_BYTES)
    virtual_end = max(parent_end, checked(child_stack_base + child_stack + PAGE))
    if virtual_end > memory['virtual_bytes']:
        raise ValueError('ANKA_COMPILER_MEMORY_CONFIG {}_virtual_bytes: required_end={} available={}'.format(label, virtual_end, memory['virtual_bytes']))
    return dict(placed_bytes=placed, placement_headroom=memory['placement_bytes'] - placed,
                kernel_physical_end=kernel_end, ram_headroom=memory['ram_bytes'] - kernel_end,
                source_backing_bytes=source, source_base=source_base, tables_base=tables_base,
                compiler_base=child_code, launcher_base=launcher, child_stack_base=child_stack_base,
                virtual_end=virtual_end, virtual_headroom=memory['virtual_bytes'] - virtual_end,
                call_displacement_words=call_displacement(launcher, child_code, entry) if linked else None)
