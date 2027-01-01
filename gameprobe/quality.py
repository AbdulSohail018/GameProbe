"""Strict release gates: missing evidence is never a successful test."""
import argparse
import json
from pathlib import Path

def gate(root, required):
    root=Path(root)
    checks={}
    for name in required:
        path=root/name/'result.json'
        try:
            data=json.loads(path.read_text())
            checks[name]=data.get('status','MISSING')
        except (OSError,ValueError,AttributeError):
            checks[name]='MISSING'
    return {'status':'PASS' if checks and all(v=='PASS' for v in checks.values()) else 'FAIL',
            'checks':checks}

def main():
    p=argparse.ArgumentParser()
    p.add_argument('root')
    p.add_argument('required',nargs='+')
    a=p.parse_args()
    result=gate(a.root,a.required)
    print(json.dumps(result,indent=2))
    return int(result['status']!='PASS')

if __name__=='__main__':
    raise SystemExit(main())
