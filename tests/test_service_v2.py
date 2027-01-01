import pytest
from gameprobe import store
def test_atomic_queue(tmp_path):
    db=tmp_path/'test.db';store.initialize(db)
    job=store.enqueue(db,'native')
    assert store.claim(db)['id']==job
    assert store.claim(db) is None
    store.sample(db,job,0,{'rss_bytes':42})
    assert store.samples(db,job)[0]['rss_bytes']==42
    store.finish(db,job,'FINISHED','PASS','fixture')
    assert store.get(db,job)['verdict']=='PASS'
def test_cancel_and_allowlist(tmp_path):
    db=tmp_path/'test.db';store.initialize(db)
    with pytest.raises(ValueError):store.enqueue(db,'shell')
    job=store.enqueue(db,'lan');store.cancel(db,job)
    assert store.claim(db) is None
def test_api_permissions(tmp_path):
    pytest.importorskip('fastapi');pytest.importorskip('httpx')
    from fastapi.testclient import TestClient
    from gameprobe.api import create_app
    c=TestClient(create_app(tmp_path/'api.db','secret'))
    assert c.post('/api/jobs',json={'scenario':'native'}).status_code==403
    h={'X-GameProbe-Token':'secret'}
    assert c.post('/api/jobs',json={'scenario':'shell'},headers=h).status_code==422
    assert c.post('/api/jobs',json={'scenario':'native'},headers=h).status_code==201
