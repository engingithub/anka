"""Load only Rust-embedded code; no checkout imports or user module paths."""
import sys
import types

if len(sys.argv) != 10:
    raise SystemExit(1)
for name, source in zip(('preflight', 'hosted', 'login', 'issuance', 'credential', 'enrollment', 'enrollment_common', 'handoff', 'holder_login'), sys.argv[1:]):
    module = types.ModuleType(name)
    module.__file__ = '<embedded-' + name + '>'
    sys.modules[name] = module
    exec(compile(bytes.fromhex(source), module.__file__, 'exec'), module.__dict__)
raise SystemExit(sys.modules['hosted'].main())
