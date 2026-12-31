"""Optional physical NVIDIA GPU telemetry, collected separately from frame traces."""
import csv
import math
import shutil
import subprocess
import time
from pathlib import Path

FIELDS = ('timestamp','index','name','driver_version','utilization.gpu','memory.used','temperature.gpu')
def sample_nvidia(output, seconds=60, interval=1.0):
    if not 1 <= seconds <= 3600 or not .25 <= interval <= 10:
        raise ValueError('Invalid capture duration or interval')
    tool=shutil.which('nvidia-smi')
    if not tool:
        return {'status':'BLOCKED','reason':'nvidia-smi not installed; use vendor telemetry on physical hardware'}
    output=Path(output)
    rows=[]
    start=time.monotonic()
    while time.monotonic()-start < seconds:
        try:
            proc=subprocess.run([tool,'--query-gpu='+','.join(FIELDS),'--format=csv,noheader,nounits'],
                capture_output=True,text=True,timeout=5,check=True)
            for row in csv.reader(proc.stdout.splitlines(),skipinitialspace=True):
                if len(row)!=len(FIELDS):
                    continue
                try:
                    gpu,mem,temp=map(float,row[4:7])
                except ValueError:
                    continue
                if all(math.isfinite(x) for x in (gpu,mem,temp)) and 0<=gpu<=100 and mem>=0:
                    rows.append([round(time.monotonic()-start,3),*row])
        except (OSError,subprocess.SubprocessError) as e:
            if not rows:
                return {'status':'BLOCKED','reason':str(e)}
            break
        time.sleep(interval)
    if not rows:
        return {'status':'BLOCKED','reason':'No valid GPU counters'}
    output.parent.mkdir(parents=True,exist_ok=True)
    with output.open('w',newline='',encoding='utf-8') as f:
        w=csv.writer(f); w.writerow(['elapsed_seconds',*FIELDS]); w.writerows(rows)
    return {'status':'CAPTURED','samples':len(rows),'path':str(output),
            'note':'Device-wide counters, not per-process attribution; correlate timestamps with game and PresentMon'}

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument('--output',required=True)
    p.add_argument('--seconds',type=int,default=60)
    a=p.parse_args()
    r=sample_nvidia(a.output,a.seconds)
    print(r)
    raise SystemExit(0 if r['status']=='CAPTURED' else 2)
