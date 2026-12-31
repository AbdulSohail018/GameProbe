from gameprobe.native import verify_profile

def test_completion():
    assert verify_profile('Number of frames: 3600 time 30.0, Average FPS: 120.0',0)['status']=='PASS'

def test_exit_not_enough():
    assert verify_profile('started',0)['status']=='INCONCLUSIVE'

def test_crash():
    assert verify_profile('Number of frames: 3600 time 30.0, Average FPS: 120.0',1)['status']=='FAIL'

def test_invalid():
    assert verify_profile('Number of frames: 0 time 0.0, Average FPS: 0.0',0)['status']=='FAIL'
