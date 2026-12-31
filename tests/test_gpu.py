import pytest
from gameprobe.gpu import sample_nvidia

def test_missing_gpu(tmp_path,monkeypatch):
    monkeypatch.setattr('gameprobe.gpu.shutil.which',lambda x:None)
    p=tmp_path/'gpu.csv'
    assert sample_nvidia(p,1)['status']=='BLOCKED'
    assert not p.exists()

def test_bounds(tmp_path):
    with pytest.raises(ValueError):
        sample_nvidia(tmp_path/'gpu.csv',0)
