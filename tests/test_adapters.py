import pytest
from gameprobe.adapters import run,openarena_args,luanti_args
def test_missing(tmp_path):
    assert run('openarena',tmp_path/'a',str(tmp_path/'missing'))['status']=='BLOCKED'
def test_private_args(tmp_path):
    assert '127.0.0.1' in openarena_args(27969)
    luanti_args(tmp_path,30009)
    assert 'server_announce = false' in (tmp_path/'server.conf').read_text()
def test_unknown(tmp_path):
    with pytest.raises(ValueError): run('unknown',tmp_path/'a')
