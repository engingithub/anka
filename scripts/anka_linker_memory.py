"""Cheap linker geometry diagnostic. Rust placement remains authoritative."""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGE = 4096
CONTROL = 0x20000
U64_MAX = (1 << 64) - 1
FIELDS = ('ram_bytes', 'virtual_bytes', 'placement_base', 'placement_bytes', 'stack_bytes')


def checked(n):
    if n < 0 or n > U64_MAX:
        raise ValueError('linker geometry overflows u64')
    return n


def page(n):
    if n <= 0:
        raise ValueError('linker extents must be positive')
    return checked(n + PAGE - 1) & -PAGE


def validate(memory):
    for key in FIELDS:
        n = memory[key]
        if n <= 0 or n % PAGE or n > sys.maxsize:
            raise ValueError(key + ' must be positive page-aligned representable bytes')
    if memory['virtual_bytes'] <= CONTROL:
        raise ValueError('virtual_bytes must extend beyond the fixed linker control address')
    end = checked(memory['placement_base'] + memory['placement_bytes'] + memory['stack_bytes'] + PAGE)
    if end > memory['ram_bytes']:
        raise ValueError('ram_bytes cannot contain placement pool, stack and trap')


def parse(text):
    if len(text.encode('utf-8')) > 8192:
        raise ValueError('linker memory config exceeds 8192 bytes')
    names = {'version'} | {prefix + '_' + key for prefix in ('application', 'producer') for key in FIELDS}
    values = {}
    for line in text.splitlines():
        if not line or line.startswith('#'):
            continue
        if '=' not in line:
            raise ValueError('linker memory config: expected key=unsigned_decimal')
        key, value = line.split('=', 1)
        if key not in names or key in values:
            raise ValueError('linker memory config: unknown or duplicate key ' + key)
        if not value or not value.isascii() or not value.isdecimal():
            raise ValueError('linker memory config: unsigned decimal required for ' + key)
        values[key] = checked(int(value))
    if values.keys() != names or values['version'] != 1:
        raise ValueError('linker memory config requires all eleven keys and version=1')
    profiles = {prefix: {key: values[prefix + '_' + key] for key in FIELDS}
                for prefix in ('application', 'producer')}
    for memory in profiles.values():
        validate(memory)
    return profiles


def selected(*, large=False):
    default = 'linker-memory-large.conf' if large else 'linker-memory.conf'
    path = Path(os.environ.get('ANKA_LINKER_MEMORY_CONFIG', str(ROOT / 'config'/default)))
    with path.open('rb') as stream:
        return parse(stream.read(8193).decode('utf-8'))


def geometry(memory, tool, inputs, entry_length=4, publication_limit=None, label='producer'):
    validate(memory)
    if not inputs or not 1 <= entry_length <= 63:
        raise ValueError('linker requires input modules and a 1..63-byte entry name')
    control = checked(144 + len(inputs) * 16 + entry_length + 7) & -8
    scratch = checked(sum(inputs) * 3)
    placed = checked(sum(page(n) for n in [tool, control, scratch] + list(inputs)))
    publication = 0 if publication_limit is None else checked(page(min(scratch, publication_limit)) + 2 * PAGE)
    peak = checked(placed + publication)
    virtual_end = checked(CONTROL + placed + memory['stack_bytes'] + PAGE)
    if peak > memory['placement_bytes']:
        raise ValueError('ANKA_LINKER_MEMORY_CONFIG {}_placement_bytes: required={} available={} transport={} publication={} scratch={}'.format(
            label, peak, memory['placement_bytes'], placed, publication, scratch))
    if virtual_end > memory['virtual_bytes']:
        raise ValueError('ANKA_LINKER_MEMORY_CONFIG {}_virtual_bytes: required_end={} available={}'.format(
            label, virtual_end, memory['virtual_bytes']))
    return dict(control_bytes=control, scratch_bytes=scratch, placed_bytes=placed,
                publication_bytes=publication, placement_peak_bytes=peak, virtual_end=virtual_end,
                placement_headroom=memory['placement_bytes'] - peak,
                kernel_physical_end=memory['placement_base'] + memory['placement_bytes'] + memory['stack_bytes'] + PAGE)
