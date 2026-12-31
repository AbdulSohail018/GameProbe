import pytest
from gameprobe.suite import repeat
from gameprobe.scenarios import SCENARIOS

def test_count_limit(tmp_path):
    with pytest.raises(ValueError):
        repeat('x',SCENARIOS['SMOKE-01'],0,tmp_path)

def test_blocked_stops_suite(tmp_path):
    records=repeat(tmp_path/'missing',SCENARIOS['SMOKE-01'],3,tmp_path)
    assert len(records)==1
    assert records[0]['status']=='BLOCKED'
