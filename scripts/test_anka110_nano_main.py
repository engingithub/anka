"""TC198. Reproduce the two diagnostics, compile all of nano.c and preflight ABI2 growth."""
import json
import os
from pathlib import Path
import re
import sys

from anka_nano_catalog import sources
from anka_nano_command_port import port, main_port, main_limits
from anka_nano_target import header, load_profile, configuration_slots
from anka_preprocessing_native import Engine
from anka_regex_audit import Compilers, ROOT, dump, make_bundle, sha
from test_anka110_c32_runtime import compile_pair, require
from test_anka110_compiler_workspace_retry import WorkspaceRetry, service_counts
from test_anka110_goto_runtime import frames, reject
from test_anka110_main_entry import symbols, word


def inventory(files, profile):
    configure = files['configure.ac']
    provider = files['lib/regex.h']
    require(b'if test "$ac_use_included_regex" = "yes"; then\n\tnano_cv_flag_reg_enhanced="no"' in configure
            and b'nano_reg_extended="REG_EXTENDED"' in configure, 'nano configure changed')
    require(re.search(rb'^#define REG_EXTENDED\s+1$', provider, re.M)
            and b'REG_ENHANCED' not in provider, 'review bundled regex flags')
    decision = configuration_slots(files['config.h.in'].decode(), profile)['NANO_REG_EXTENDED']
    require(decision.startswith('TC198'), decision)
    sites = {f'{path}:{n}': line.strip() for path,data in files.items()
             if path.startswith('src/') and path.endswith(('.c','.h'))
             for n,line in enumerate(data.decode().splitlines(),1) if 'NANO_REG_EXTENDED' in line}
    require(len(sites)==5 and 'src/nano.c:2351' in sites, sites)
    return dict(sites=sites, decision=decision, provider=sha(provider), configure=sha(configure),
                archive=profile['archive_sha256'], config=sha(header(profile)))


def build(out, pp, cc):
    recipe, files = sources()
    recipe.update(include_directories=['src','lib'])
    profile = load_profile(ROOT/'config/nano-target.json')
    report = inventory(files, profile)
    config = header(profile)
    policy = Path(os.getenv('ANKA_NANO_SIGNALS_CONFIG',ROOT/'config/nano-signals.conf'))
    settings = [s for s in policy.read_text().splitlines() if s and not s.startswith('#')]
    require(len(settings)==1 and re.fullmatch(r'work_attempts=[1-9][0-9]*',settings[0]), 'signal policy')
    prior = port(files,int(settings[0].split('=')[1]))
    current = main_port(prior)
    name = 'src/nano.c'
    pre = ''.join('#define '+k+' '+v+'\n' for k,v in sorted(profile['predefines'].items())).encode()

    def expand(variant, cfg):
        members,edges,_ = make_bundle(variant,name,recipe,cfg)
        require(members['lib/regex.h']==files['lib/regex.h'], 'provider mismatch')
        r = pp.run(members.pop(name),members.items(),root=name,bindings=edges,predefines=pre)
        require(not r.status, (r.member,r.offset,r.status))
        return r.output

    macro = b'#define NANO_REG_EXTENDED REG_EXTENDED\n'
    require(config.count(macro)==1, 'macro selection')
    old = expand(prior,config.replace(macro,b''))
    reject(cc,old,'unconfigured regex flag',{9})
    eof = expand(prior,config)
    require(b'NANO_REG_EXTENDED' not in eof and
            re.search(rb'regcomp\(&quotereg, quotestr,\s*1\s*\)',eof), 'incorrect expansion')
    require(b'goto maybe_two;' in eof and b'while ( 1 )' in eof, 'loop evidence')
    rejected = cc.compile(eof)
    require(all(r['status']==4 and r['cursor']==len(eof) and not r['emitted']
                for r in rejected.values()), rejected)
    print('TC198 reproduced diagnostic 4 at EOF',len(eof))
    report['before_return'] = rejected
    reject(cc,b'int f(){while(1){}}\n','explicit loop',{4})
    reject(cc,b'int f(int n){label:if(n--)goto label;for(;;){}}\n','goto veto',{4})
    reject(cc,b'int f(int n){if(n)return 1;}\n','ordinary fallthrough',{4})
    data = expand(current,config)
    require(data==eof[:-2]+b'\treturn 0;\n}\n', 'unexpected change outside main epilogue')
    replay = pp.run(data)
    require(replay.status==0 and replay.output==data, 'guest effective-source replay changed')
    image, rows = compile_pair(cc,data,'TC198 nano.c')
    require(all(r['cursor']==len(data) for r in rows.values()),rows)
    syms = symbols(image)
    require(len(syms)==word(image,88),'duplicate symbols')
    main = syms['main']
    require([word(image,main+i) for i in (72,80,88,112,120,128,136)]==[1,1,1,1,2,1,2002],
            'expected exported int main(int,char **)')
    imports = sorted(k for k,v in syms.items() if word(image,v+72)==2 and word(image,v+80)!=3)
    require('regcomp' in imports and 'anka_terminal_service' in imports and
            word(image,syms['process_a_keystroke']+72)==1, 'required imports')
    layout = list(frames(image))
    require(any(start==112+word(image,main+96) and any(a>b for a,b in edges.items())
                for start,_,edges in layout), 'main loop missing')
    report.update(stock=sha(files[name]),previous_port=sha(prior[name]),port=sha(current[name]),
                  effective=sha(data),source_bytes=len(data),compiler=rows,imports=imports,
                  frames=len(layout),relocations=word(image,104),symbols=len(syms))
    # A page-aligned arena smaller than the finished object must fail closed.
    cap = cc.selected['compiler_output_bytes']
    try:
        cc.selected['compiler_output_bytes'] = (len(image)-1)//4096*4096
        short = cc.compile(data)
        require(short['stage3']['status']==8 and not cc.stage.lib.tc_sealed()
                and short['abi2']['reply'][4:6]==[1,3] and
                all(not r['emitted'] and not r['artifact_bytes'] for r in short.values()),short)
        report['short'] = short
    finally:
        cc.selected['compiler_output_bytes'] = cap
    # Reuse the service-directory test oracle with the same configured ABI2 adapter.
    oracle = WorkspaceRetry()
    oracle.abi,oracle.policy = cc.abi,cc.policy
    result, growth = oracle.complete(data,service_counts())
    require(result==image,'service directory changed object')
    report['service_attempts'] = growth
    print('TC198 frames',len(layout),'imports',len(imports),'workspace retries',len(growth)-1)
    out.mkdir()
    (out/'nano.i').write_bytes(data)
    (out/'nano.aom').write_bytes(image)
    dump(out/'receipt.json',report)
    (out/'inputs.sha256').write_text(''.join(f'{sha(p.read_bytes())}  {p.name}\n' for p in sorted(out.iterdir())))


if __name__=='__main__':
    pp = Engine()
    try:
        cc = Compilers(main_limits())
        try:
            require(cc.policy['application_output_bytes']==cc.selected['compiler_output_bytes'],
                    'align compiler and native audit output policies')
            build(Path(sys.argv[1]),pp,cc)
        finally:
            cc.close()
    finally:
        pp.close()
