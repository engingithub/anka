# Embedded by the Rust supervisor. Each source is a separate bounded argv item;
# no mutable checkout helper or credential is imported through this bootstrap.
BOOTSTRAP = r'''
import os, sys, types
names=('common','client','enrollment','readiness','preflight','verifier','integration')
if len(sys.argv)!=9 or sys.argv[1] not in ('run','observe'):raise SystemExit(2)
sources={name:bytes.fromhex(value).decode('utf-8') for name,value in zip(names,sys.argv[2:])}
modules={}
for name in names:
    m=types.ModuleType(name);m.__file__='/embedded/'+name+'.py'
    sys.modules[name]=m;modules[name]=m;exec(compile(sources[name],m.__file__,'exec'),m.__dict__)
v=modules['verifier']
v.module=lambda path,name:modules[path.stem]
entry='BOOTSTRAP='+repr(BOOTSTRAP)+'\nexec(BOOTSTRAP)'
modules['integration'].OBSERVER=[sys.executable,'-I','-B','-c',entry,'observe',*sys.argv[2:]]
if sys.argv[1]=='observe':raise SystemExit(v.worker())
raise SystemExit(modules['integration'].main())
'''
exec(BOOTSTRAP)
