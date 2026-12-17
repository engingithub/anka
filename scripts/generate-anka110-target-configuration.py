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
a=p.parse_args()
images=None
if a.stage3_image or a.abi2_image:
    if not (a.stage3_image and a.abi2_image):p.error('supply both compiler images')
    images={'stage3':a.stage3_image.read_bytes(),'abi2':a.abi2_image.read_bytes()}
output,receipt=generate(compiler_images=images,mode='diagnostic' if a.diagnostic else 'production')
a.output.parent.mkdir(parents=True,exist_ok=True)
if a.output.exists():p.error('output directory already exists')
# All semantic checks finish before publication. Rename a complete directory;
# a failed generation leaves the previous named candidate untouched.
with tempfile.TemporaryDirectory(prefix='.th141-',dir=a.output.parent) as temp:
    stage=Path(temp)/'candidate';stage.mkdir()
    (stage/'anka-target.h').write_bytes(output)
    (stage/'receipt.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n')
    os.rename(stage,a.output)
print('TH141 target facts and receipt: '+str(a.output)+'; upstream library configurations remain incomplete.')
