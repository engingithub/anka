"""TC213. PP136 application mode. Never apply this to startup or libraries."""
from pathlib import Path

STARTUP = 'userspace/startup/arguments.c'
PREDEFINE = b'#define main anka_application_main\n'


def startup_source():
    return (Path(__file__).resolve().parents[1]/STARTUP).read_bytes()
