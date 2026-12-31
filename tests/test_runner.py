import sys
from gameprobe.runner import run
from gameprobe.scenarios import Scenario, SCENARIOS

def test_missing_binary(tmp_path):
    result = run(tmp_path/'missing', SCENARIOS['SMOKE-01'], tmp_path/'out')
    assert result['status'] == 'BLOCKED'
    assert (tmp_path/'out'/'result.json').exists()

def test_clean_exit_is_not_gameplay_pass(tmp_path):
    result = run(sys.executable, Scenario('fixture', ('-c','print("ok")'), 5), tmp_path/'out')
    assert result['status'] == 'INCONCLUSIVE'
    assert result['exit_code'] == 0

def test_nonzero_exit(tmp_path):
    result = run(sys.executable, Scenario('fixture', ('-c','raise SystemExit(7)'), 5), tmp_path/'out')
    assert result['status'] == 'FAIL'
    assert result['exit_code'] == 7

def test_timeout(tmp_path):
    result = run(sys.executable, Scenario('fixture', ('-c','import time; time.sleep(30)'), 1), tmp_path/'out')
    assert result['status'] == 'FAIL'
    assert 'timeout' in result['reason'].lower()
