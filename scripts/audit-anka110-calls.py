#!/usr/bin/env python3
"""Compile current call probes through both native C producers; no Rust or VM run."""
import argparse
import hashlib
import json
from pathlib import Path
import test_anka110_strings_compiler as support

ROOT = Path(__file__).resolve().parents[1]

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT / 'target/calls-audit/native.json')
    args = parser.parse_args()
    cases = json.loads((ROOT / 'docs/CALLS_SOURCE_CASES.json').read_text())
    support.StringCompilerChecks.setUpClass()
    compiler = support.StringCompilerChecks('test_decoding_exact_payload_and_one_terminator')
    results = []
    try:
        for case in cases['cases']:
            item = dict(case)
            item['source_sha256'] = hashlib.sha256(case['source'].encode()).hexdigest()
            item['results'] = {}
            for profile in ('stage3', 'abi2'):
                status, image = compiler.compile(case['source'], profile)
                linked = compiler.entry.link([image], 3)[0] if status == 0 else None
                item['results'][profile] = {'compiler_status': status,
                    'aom_bytes': len(image), 'linker_status': linked}
            results.append(item)
            print(case['name'] + ': ' + json.dumps(item['results']), flush=True)
    finally:
        support.StringCompilerChecks.doClassCleanups()
    sources = ['userspace/system/compiler/' + n for n in
               ('ankacc2_stage3.c', 'ankacc2_abi2.c', 'ankald.c')]
    sources += ['config/compiler-run.conf', 'config/structures.conf',
                'scripts/test_anka110_strings_compiler.py', 'scripts/test_anka110_main_entry.py',
                'scripts/test_anka110_subscript.py', 'docs/CALLS_SOURCE_CASES.json']
    document = {'task': 'TC144', 'evidence': 'native compiler/linker diagnostics only',
                'sources': {n: hashlib.sha256((ROOT / n).read_bytes()).hexdigest() for n in sources},
                'cases': results}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(document, indent=2) + '\n')

if __name__ == '__main__':
    main()
