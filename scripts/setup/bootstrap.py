"""Load only Rust-embedded code; no checkout imports or user module paths."""
import sys
import types

duplex = len(sys.argv)>1 and sys.argv[1]=='--private-setup-pipe-v1'
if duplex: del sys.argv[1]
if len(sys.argv) != 11:
    raise SystemExit(1)
for name, source in zip(('preflight', 'hosted', 'login', 'issuance', 'credential', 'enrollment', 'enrollment_common', 'handoff', 'holder_login', 'enrollment_pipe'), sys.argv[1:]):
    module = types.ModuleType(name)
    module.__file__ = '<embedded-' + name + '>'
    sys.modules[name] = module
    exec(compile(bytes.fromhex(source), module.__file__, 'exec'), module.__dict__)
raise SystemExit(sys.modules['enrollment_pipe' if duplex else 'hosted'].main())
