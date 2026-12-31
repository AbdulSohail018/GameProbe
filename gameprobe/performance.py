"""Analyze real PresentMon frame interval exports (milliseconds)."""
import csv
import math
import statistics

def summarize(intervals):
    values = list(intervals)
    if not values or any(not math.isfinite(x) or x <= 0 for x in values):
        raise ValueError('Require finite, positive frame intervals')
    ordered = sorted(values)
    n = len(ordered)
    slow = ordered[-max(1, math.ceil(n * .01)):]
    return {'frames': n, 'fps': 1000 / statistics.mean(values),
            'one_percent_low_fps': 1000 / statistics.mean(slow),
            'p95_ms': ordered[math.ceil(n * .95)-1],
            'p99_ms': ordered[math.ceil(n * .99)-1],
            'stutter_fraction': sum(x > 50 for x in values)/n}

def read_presentmon(path, process, warmup_seconds=5, column='MsBetweenPresents'):
    """Require one swap chain; do not combine unrelated streams."""
    with open(path, newline='', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        required = {'Application', 'ProcessID', 'SwapChainAddress', column}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError('Unsupported CSV schema; export legacy PresentMon intervals')
        rows = [r for r in reader if r['Application'].lower() == process.lower()]
    if len({(r['ProcessID'], r['SwapChainAddress']) for r in rows}) != 1:
        raise ValueError('Require exactly one matching process and swap chain')
    elapsed = 0
    values = []
    for row in rows:
        if not row[column]:
            continue
        x = float(row[column])
        if not math.isfinite(x) or x <= 0:
            raise ValueError('Invalid frame interval')
        elapsed += x / 1000
        if elapsed >= warmup_seconds:
            values.append(x)
    return summarize(values)

def assess(metrics, target_fps=60, target_low=45, p95_limit=25):
    if metrics['frames'] < 100:
        return 'INCONCLUSIVE'
    return 'PASS' if (metrics['fps'] >= target_fps and
        metrics['one_percent_low_fps'] >= target_low and
        metrics['p95_ms'] <= p95_limit) else 'FAIL'
