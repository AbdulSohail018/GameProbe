"""Generate a reviewable defect candidate from reproducible failed assertions."""
import argparse
import hashlib
import json
from pathlib import Path

def candidate(records,root):
    if len(records)<2:raise ValueError('At least two independent failed runs required')
    root=Path(root).resolve()
    keys=('case_id','build','environment_id','assertion')
    first=records[0]
    if any(not isinstance(first.get(k),str) or not first[k].strip() for k in keys):
        raise ValueError('Required reproducibility metadata missing')
    if any(any(r.get(k)!=first[k] for k in keys) or r.get('status')!='FAIL' for r in records):
        raise ValueError('Only matched, reproducible failed assertions qualify')
    ids=[r.get('run_id') for r in records]
    if any(not isinstance(x,str) or not x for x in ids) or len(set(ids))!=len(ids):
        raise ValueError('Independent run IDs required')
    files=[]
    for r in records:
        if not r.get('evidence') or not r.get('observed') or not r.get('steps'):
            raise ValueError('Each run requires evidence, observations and reproduction steps')
        for item in r['evidence']:
            p=(root/item).resolve()
            if not p.is_relative_to(root) or not p.is_file():raise ValueError('Missing or unsafe evidence path')
            files.append({'run_id':r['run_id'],'path':str(p.relative_to(root)),
                          'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
    fingerprint=hashlib.sha256(json.dumps({k:first[k] for k in keys},sort_keys=True).encode()).hexdigest()[:16]
    return {'fingerprint':fingerprint,'state':'REVIEW_REQUIRED','case':{k:first[k] for k in keys},
            'runs':ids,'observations':[r['observed'] for r in records],
            'steps':first['steps'],'evidence':files}

def issue_body(record):
    return ('<!-- gameprobe:'+record['fingerprint']+' -->\n'
            '## Reproducible assertion failure candidate\n\n'
            'Human review required before classifying as a product defect.\n\n'
            '```json\n'+json.dumps(record,indent=2)+'\n```\n')

def retest(defect,record):
    if record.get('case_id')!=defect['case']['case_id'] or record.get('assertion')!=defect['case']['assertion']:
        raise ValueError('Retest does not match assertion')
    if record.get('environment_id')!=defect['case']['environment_id'] or not record.get('evidence'):
        raise ValueError('Comparable environment and evidence required')
    return {**defect,'state':'RETEST_PASS_REVIEW_REQUIRED' if record['status']=='PASS' else 'RETEST_NOT_PASSED',
            'retest_run_id':record['run_id'],'retest_build':record.get('build')}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('records');p.add_argument('root');p.add_argument('output')
    a=p.parse_args();r=candidate(json.loads(Path(a.records).read_text()),a.root)
    Path(a.output).write_text(issue_body(r));print(r['fingerprint'])
