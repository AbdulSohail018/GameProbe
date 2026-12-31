"""Conservative verification of STK's completed native profiling race."""
import json
import math
import re
from pathlib import Path
from .runner import run
from .scenarios import Scenario

PROFILE = re.compile(r'Number of frames:\s*(\d+)\s+time\s+([\d.]+),\s*Average FPS:\s*([\d.]+)')
def verify_profile(log, exit_code):
    if exit_code != 0:
        return {'status':'FAIL','reason':'Native game process did not exit successfully'}
    match = PROFILE.search(log)
    if not match:
        return {'status':'INCONCLUSIVE','reason':'No native race completion statistics'}
    frames, elapsed, rate = int(match[1]), float(match[2]), float(match[3])
    if not (frames > 0 and elapsed > 0 and rate > 0 and math.isfinite(rate)):
        return {'status':'FAIL','reason':'Invalid native profile statistics'}
    return {'status':'PASS','reason':'Native AI race reached profile completion and emitted positive statistics',
            'profile_updates':frames,'profile_wall_seconds':elapsed,'native_reported_rate':rate,
            'metric_warning':'Native profile counts world updates; not a validated displayed-frame or GPU metric'}

def profile(exe, output, rendered=False):
    args = ('--track=lighthouse','--numkarts=4','--seed=42','--race-now','--profile-time=30','--log=0')
    args += ('--windowed','--screensize=1280x720') if rendered else ('--no-graphics',)
    output=Path(output)
    record=run(exe,Scenario('Native 30-second AI race',args,180),output)
    if record['status'] not in ('BLOCKED','FAIL'):
        record.update(verify_profile((output/'game.log').read_text(errors='replace'),record['exit_code']))
        (output/'result.json').write_text(json.dumps(record,indent=2),encoding='utf-8')
    return record

if __name__ == '__main__':
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument('--exe',default='supertuxkart')
    p.add_argument('--output',required=True)
    p.add_argument('--rendered',action='store_true')
    a=p.parse_args()
    r=profile(a.exe,a.output,a.rendered)
    print(json.dumps({k:v for k,v in r.items() if k!='samples'},indent=2))
    raise SystemExit({'PASS':0,'FAIL':1,'BLOCKED':2,'INCONCLUSIVE':3}[r['status']])
