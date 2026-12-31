import pytest
cv2 = pytest.importorskip('cv2')
import numpy as np
from gameprobe.functional import match_state

def test_visual_match(tmp_path):
    rng = np.random.default_rng(123)
    target = rng.integers(0,256,(20,20),dtype=np.uint8)
    scene = rng.integers(0,256,(80,80),dtype=np.uint8)
    scene[10:30,15:35] = target
    a,b = tmp_path/'a.png',tmp_path/'b.png'
    cv2.imwrite(str(a),scene)
    cv2.imwrite(str(b),target)
    assert match_state(a,b)['status']=='PASS'
    assert match_state(a,b,region=(40,40,30,30))['status']=='FAIL'

def test_missing_template(tmp_path):
    assert match_state(tmp_path/'x',tmp_path/'y')['status']=='BLOCKED'
