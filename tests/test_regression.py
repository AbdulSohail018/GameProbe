import pytest
from gameprobe.regression import compare, KEYS

def fixture(values):
    return {**dict.fromkeys(KEYS,'fixed'), 'fps_runs':values}

def test_regression():
    assert compare(fixture([60,61,62]),fixture([40,41,42]))['status']=='FAIL'

def test_stable():
    assert compare(fixture([60,61,62]),fixture([60,61,62]))['status']=='PASS'

def test_insufficient():
    assert compare(fixture([60]),fixture([50]))['status']=='INCONCLUSIVE'

def test_mismatch():
    with pytest.raises(ValueError):
        compare(fixture([60]*3),{**fixture([60]*3),'hardware':'other'})
