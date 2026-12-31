"""TC196 compare both emitters and link the actual nano MO and provider."""
import json,os,re,shlex,subprocess
from pathlib import Path
import sys
from anka_nano_catalog import pack, sources
from anka_nano_target import header,load_profile
from anka_regex_audit import ROOT,Compilers,limits,sha
from anka_preprocessing_native import Engine
from test_anka110_gettext import preprocess,EntryChecks
from test_anka110_c32_runtime import compile_pair,require,link


def host(out,modules,probe):
    cc=shlex.split(os.environ.get('CC','cc'))
    raw=b'\n'.join([(ROOT/'scripts/fixtures/nano-catalog/host.c').read_bytes(),
          modules['gettext'],modules['errno'],modules['catalogs'],probe])
    code=subprocess.check_output(cc+['-E','-P','-nostdinc','-Iuserspace/include','-x','c','-'],
                                 input=raw,cwd=ROOT)
    code=re.sub(rb'\b(setlocale|nl_langinfo|main|libintl_\w+)\b',rb'tc_\1',code)
    code=re.sub(rb'\bint\b',b'long',code)
    code+=b'\nint main(void){return check_budget()?99:tc_main();}\n'
    exe=out.parent/'catalog-host'
    subprocess.run(cc+['-std=c11','-O1','-fno-builtin','-x','c','-','-o',str(exe)],
                   input=code,check=True)
    status=subprocess.run([str(exe)],timeout=20).returncode
    require(status==42,('host catalog',status))
    print('TC196 host catalog passed')


def build(out,pp,cc,ld):
    out.mkdir()
    source,receipt=pack(['tr'])
    (out/'catalogs.c').write_bytes(source)
    (out/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
    for languages in (['../tr'],['ar'],['tr','tr']):
        try:
            pack(languages)
        except (ValueError,AssertionError):
            continue
        raise AssertionError(languages)
    profile=load_profile(ROOT/'config/nano-target.json')
    config=header(profile)
    prefix=b''.join(line+b'\n' for line in config.splitlines()
                    if line.startswith((b'#define PACKAGE ',b'#define LOCALEDIR ')))
    require(prefix.count(b'#define')==2,'message config')
    probe=prefix+(ROOT/'scripts/fixtures/nano-catalog/probe.c').read_bytes()
    (out/'probe.c').write_bytes(probe)
    modules={'probe':b'#define TC196_DRIVER 1\n'+probe,'gettext':(ROOT/'userspace/lib/gettext.c').read_bytes(),
             'catalogs':source,'locale':(ROOT/'userspace/lib/locale.c').read_bytes(),
             'errno':(ROOT/'userspace/lib/errno.c').read_bytes()}
    host(out,modules,probe)
    images=[]
    for i,(name,raw) in enumerate(modules.items()):
        r=preprocess(pp,raw)
        require(r.status==0,(name,r.status,r.offset))
        image,_=compile_pair(cc,r.output,name)
        if name=='catalogs':
            require(sources()[1]['po/tr.gmo'] in image,'lost GNU MO bytes')
        (out/f'{i}.aom').write_bytes(image)
        images.append(image)
    link(ld,images,'nano catalog')
    for i in (1,2):
        status,_,_,bad=ld.link(images[:i]+images[i+1:],3)
        require(status==4 and not bad,('missing provider',i,status))
    (out/'reference.bin').write_bytes(ld.link(images,3)[3])
    (out/'order.txt').write_text(''.join(k+'\n' for k in modules))
    r=preprocess(pp,probe)
    require(not r.status,'guest consumer')
    guest,_=compile_pair(cc,r.output,'guest consumer')
    link(ld,[guest]+images[1:],'guest consumer')
    (out/'inputs.sha256').write_text(''.join(f'{sha(p.read_bytes())}  {p.name}\n' for p in sorted(out.iterdir())))


if __name__=='__main__':
    pp=Engine()
    try:
        cc=Compilers(limits())
        try:
            EntryChecks.setUpClass()
            try:
                build(Path(sys.argv[1]),pp,cc,EntryChecks('test_output_capacity_and_unresolved_import_fail_before_output'))
            finally:
                EntryChecks.doClassCleanups()
        finally:
            cc.close()
    finally:
        pp.close()
