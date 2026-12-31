"""Compare matched repeated benchmark runs without mixing hardware."""
import math
from statistics import median

KEYS = ('game_version_family','scenario','hardware','driver','resolution','preset','capture_method')

def compare(baseline, candidate, limit=.10):
    if not 0 < limit < 1:
        raise ValueError('Invalid regression budget')
    for key in KEYS:
        if not baseline.get(key) or baseline.get(key) != candidate.get(key):
            raise ValueError(f'Unmatched benchmark metadata: {key}')
    a, b = baseline['fps_runs'], candidate['fps_runs']
    if min(len(a),len(b)) < 3:
        return {'status':'INCONCLUSIVE','reason':'Require three runs per build'}
    if any(not math.isfinite(x) or x <= 0 for x in [*a,*b]):
        raise ValueError('Invalid FPS measurements')
    old, new = median(a), median(b)
    change = (new-old)/old
    return {'status':'FAIL' if change < -limit else 'PASS',
            'baseline_median':old, 'candidate_median':new, 'change_fraction':change,
            'baseline_range':[min(a),max(a)], 'candidate_range':[min(b),max(b)]}
