import pytest
from gameprobe.network_matrix import run
def test_bounds(tmp_path):
    with pytest.raises(ValueError): run('missing',tmp_path/'x',peers=9)
def test_missing_game(tmp_path):
    r=run(str(tmp_path/'missing'),tmp_path/'x')
    assert r['status']=='BLOCKED'
    assert (tmp_path/'x'/'result.json').exists()
