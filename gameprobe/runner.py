"""Execute real game processes with bounded runtime and evidence capture."""
import json
import platform
import shutil
import subprocess
import time
from pathlib import Path
import psutil

def run(executable, scenario, output):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    command = [str(executable), *scenario.args]
    result = {'scenario': scenario.title, 'command': command,
              'platform': platform.platform(), 'status': 'BLOCKED',
              'reason': '', 'samples': [], 'exit_code': None}
    start = time.monotonic()
    proc = None
    try:
        if not shutil.which(str(executable)) and not Path(executable).is_file():
            raise FileNotFoundError(str(executable))
        with (output / 'game.log').open('w', encoding='utf-8') as log:
            proc = subprocess.Popen(command, stdout=log, stderr=subprocess.STDOUT)
            monitor = psutil.Process(proc.pid)
            monitor.cpu_percent(None)
            while proc.poll() is None:
                if time.monotonic() - start >= scenario.timeout:
                    result.update(status='FAIL', reason='Process exceeded timeout')
                    break
                try:
                    result['samples'].append({'seconds': round(time.monotonic()-start, 3),
                        'cpu_percent': monitor.cpu_percent(None),
                        'rss_bytes': monitor.memory_info().rss})
                except psutil.Error:
                    pass
                time.sleep(0.25)
            else:
                result['exit_code'] = proc.returncode
                result.update(status='FAIL' if proc.returncode else 'INCONCLUSIVE',
                              reason='Nonzero exit' if proc.returncode else 'Clean exit; gameplay requires independent assertions')
        if scenario.args == ('--version',) and result['exit_code'] == 0:
            log_text = (output / 'game.log').read_text(encoding='utf-8', errors='replace')
            if 'supertuxkart' in log_text.lower():
                result.update(status='PASS', reason='SuperTuxKart version output observed')
    except OSError as exc:
        result.update(status='BLOCKED', reason=str(exc))
    finally:
        if proc is not None and proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()
        result['duration_seconds'] = round(time.monotonic()-start, 3)
        (output / 'result.json').write_text(json.dumps(result, indent=2), encoding='utf-8')
    return result
