import pytest
from gameprobe.defects import candidate,retest,issue_body

def records(tmp_path):
    (tmp_path/'log').write_text('failure evidence fixture')
    return [{'case_id':'FT-001','build':'a','environment_id':'e','assertion':'menu visible',
             'status':'FAIL','run_id':str(i),'observed':'not visible','steps':['launch'],'evidence':['log']} for i in range(2)]
def test_reproduction(tmp_path):
    r=candidate(records(tmp_path),tmp_path)
    assert r['state']=='REVIEW_REQUIRED' and len(r['evidence'])==2
    assert r['fingerprint'] in issue_body(r)
def test_reject_pass(tmp_path):
    rs=records(tmp_path);rs[1]['status']='PASS'
    with pytest.raises(ValueError):candidate(rs,tmp_path)
def test_retest(tmp_path):
    rs=records(tmp_path);d=candidate(rs,tmp_path)
    assert retest(d,{**rs[0],'status':'PASS','build':'b'})['state']=='RETEST_PASS_REVIEW_REQUIRED'
