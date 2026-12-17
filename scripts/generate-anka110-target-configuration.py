#!/usr/bin/env python3
"""Generate the TH141 Anka fact header with a bound receipt; no host configure."""
import argparse
import json
import os
from pathlib import Path
import tempfile
from anka_target_headers import generate
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--output',required=True,type=Path,help='new directory; existing results are never overwritten')
p.add_argument('--stage3-image',type=Path);p.add_argument('--abi2-image',type=Path)
p.add_argument('--diagnostic',action='store_true',help='explicit source diagnostics without guest compiler images')
p.add_argument('--dependency-headers',action='store_true',help='also render pinned package headers and report unresolved slots')
p.add_argument('--archives-dir',type=Path,default=Path(__file__).resolve().parents[1]/'third_party/distfiles')
p.add_argument('--require-complete',action='store_true',help='refuse an unresolved dependency header even in diagnostic mode')
a=p.parse_args()
images=None
if a.stage3_image or a.abi2_image:
    if not (a.stage3_image and a.abi2_image):p.error('supply both compiler images')
    images={'stage3':a.stage3_image.read_bytes(),'abi2':a.abi2_image.read_bytes()}
mode='diagnostic' if a.diagnostic else 'production'
if a.dependency_headers:
    from anka_dependency_headers import generate_dependency_headers
    from anka_target_headers import ROOT
    lock=json.loads((ROOT/'third_party/dependencies.lock.json').read_text())
    archives={k:a.archives_dir/pin['archive'] for k,pin in lock['archives'].items() if k in ('gettext','libiconv')}
    outputs,receipt=generate_dependency_headers(archives,compiler_images=images,mode=mode)
    if a.require_complete and not receipt['selected_headers_complete']:
        p.error('dependency headers incomplete; iconv.h requires the wide-character ABI (USE_MBSTATE_T)')
else:
    if a.require_complete:p.error('--require-complete requires --dependency-headers')
    output,receipt=generate(compiler_images=images,mode=mode)
    outputs={'anka-target.h':output}
a.output.parent.mkdir(parents=True,exist_ok=True)
if a.output.exists():p.error('output directory already exists')
# All semantic checks finish before publication. Rename a complete directory;
# a failed generation leaves the previous named candidate untouched.
with tempfile.TemporaryDirectory(prefix='.th141-',dir=a.output.parent) as temp:
    stage=Path(temp)/'candidate';stage.mkdir()
    for name,content in outputs.items():
        destination=stage/name;destination.parent.mkdir(parents=True,exist_ok=True)
        destination.write_bytes(content)
    (stage/'receipt.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n')
    os.rename(stage,a.output)
print('TH141 target facts'+(' and selected dependency headers' if a.dependency_headers else '')+
      ': '+str(a.output)+'; upstream library configurations remain incomplete.')
