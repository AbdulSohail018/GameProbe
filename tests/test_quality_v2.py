import json
import pytest
from gameprobe.quality import gate
from gameprobe.casebook import record,catalog,summarize

def test_gate_missing(tmp_path):
    assert gate(tmp_path,['lan'])['status']=='FAIL'
def test_gate_explicit(tmp_path):
    p=tmp_path/'lan';p.mkdir()
    (p/'result.json').write_text(json.dumps({'status':'INCONCLUSIVE'}))
    assert gate(tmp_path,['lan'])['status']=='FAIL'
    (p/'result.json').write_text(json.dumps({'status':'PASS'}))
    assert gate(tmp_path,['lan'])['status']=='PASS'
def test_evidence_required(tmp_path):
    with pytest.raises(ValueError): record('FT-001','PASS','',[],tmp_path)
    with pytest.raises(ValueError): record('FT-001','PASS','observed',['../missing'],tmp_path)
def test_catalog_and_ledger(tmp_path):
    assert len(catalog())==20
    assert sum(len(x['variants']) for x in catalog())==40
    (tmp_path/'log').write_text('observed')
    r=record('FT-001','PASS','menu observed',['log'],tmp_path)
    assert len(r['evidence'][0]['sha256'])==64
    assert summarize([r])['NOT_RUN']==19
