"""Repeat a bounded offline scenario and retain each execution."""
import argparse
from pathlib import Path
from uuid import uuid4
from .runner import run
from .scenarios import SCENARIOS

def repeat(executable, scenario, count, root):
    if not 1 <= count <= 20:
        raise ValueError('Repeat count must be 1–20')
    root = Path(root)
    batch = root / ('batch-' + uuid4().hex[:12])
    results = []
    for i in range(count):
        record = run(executable, scenario, batch / f'run-{i+1:02}')
        results.append(record)
        if record['status'] in ('BLOCKED','FAIL'):
            break
    return results

if __name__ == '__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--exe',default='supertuxkart')
    p.add_argument('--scenario',choices=SCENARIOS,required=True)
    p.add_argument('--count',type=int,default=3)
    p.add_argument('--output',default='results')
    a=p.parse_args()
    records=repeat(a.exe,SCENARIOS[a.scenario],a.count,a.output)
    print([r['status'] for r in records])
    raise SystemExit(1 if any(r['status']=='FAIL' for r in records) else 2 if any(r['status']=='BLOCKED' for r in records) else 3 if any(r['status']=='INCONCLUSIVE' for r in records) else 0)
