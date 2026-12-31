import pytest
from gameprobe.performance import summarize, assess, read_presentmon

def test_stable_frames():
    m = summarize([10.0]*100)
    assert m['fps'] == 100
    assert m['one_percent_low_fps'] == 100
    assert assess(m) == 'PASS'

def test_stutter():
    m = summarize([10.0]*99+[100.0])
    assert m['one_percent_low_fps'] == 10
    assert m['stutter_fraction'] == .01
    assert assess(m) == 'FAIL'

@pytest.mark.parametrize('values', [[], [0], [-1], [float('nan')]])
def test_invalid(values):
    with pytest.raises(ValueError):
        summarize(values)

def test_small_sample():
    assert assess(summarize([10])) == 'INCONCLUSIVE'

def test_csv(tmp_path):
    p = tmp_path/'trace.csv'
    p.write_text('Application,ProcessID,SwapChainAddress,MsBetweenPresents\n' +
                 'supertuxkart.exe,1,abc,10\n'*100)
    assert read_presentmon(p, 'supertuxkart.exe', 0)['frames'] == 100
