"""Evidence ledger for original acceptance cases and additional variants."""
import hashlib
import json
from pathlib import Path
from .coverage import CASES

VARIANTS={
    'FT-001':['fresh-profile','returning-profile'],
    'FT-002':['lighthouse','farm'],
    'FT-003':['standing-start','rolling-start'],
    'FT-004':['straight','after-acceleration'],
    'FT-005':['left','right'],
    'FT-006':['low-speed','high-speed'],
    'FT-007':['rear-contact','side-contact'],
    'FT-008':['stationary-pickup','moving-pickup'],
    'FT-009':['targeted-item','self-effect-item'],
    'FT-010':['first-lap','final-lap'],
    'FT-011':['winner','nonwinner'],
    'FT-012':['countdown-complete','mid-race'],
    'FT-013':['short-pause','long-pause'],
    'FT-014':['early-race','late-race'],
    'FT-015':['low-preset','high-preset'],
    'FT-016':['resolution','audio-volume'],
    'FT-017':['four-karts','eight-karts'],
    'FT-018':['single-peer','multiple-peers'],
    'FT-019':['client-restart','temporary-link-loss'],
    'FT-020':['main-menu','settings-return']
}
VERDICTS={'PASS','FAIL','INCONCLUSIVE','BLOCKED','NOT_RUN'}
def catalog():
    return [{'id':k,'title':v,'variants':[k+'-'+str(i+1) for i in range(len(VARIANTS[k]))],
             'variant_names':VARIANTS[k]} for k,v in CASES.items()]

def record(case_id,status,observed,evidence,root):
    if case_id not in CASES or status not in VERDICTS:
        raise ValueError('Unknown case or verdict')
    if status in {'PASS','FAIL'} and (not observed.strip() or not evidence):
        raise ValueError('Observed behavior and evidence are required')
    root=Path(root).resolve()
    refs=[]
    for item in evidence:
        p=(root/item).resolve()
        if not p.is_relative_to(root) or not p.is_file():
            raise ValueError('Evidence must be an existing file inside the run root')
        refs.append({'path':str(p.relative_to(root)),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
    return {'case_id':case_id,'status':status,'observed':observed,'evidence':refs}

def summarize(records):
    latest={r['case_id']:r for r in records}
    return {s:sum(latest.get(k,{}).get('status','NOT_RUN')==s for k in CASES) for s in sorted(VERDICTS)}

def write_catalog(path):
    Path(path).write_text(json.dumps(catalog(),indent=2))
