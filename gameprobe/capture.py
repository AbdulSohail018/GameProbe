"""Capture a real Windows game process with PresentMon 2.x console."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import shutil
import subprocess
from .gpu import sample_nvidia
from .performance import read_presentmon, assess

def capture(presentmon, process, output, seconds=60, warmup=5):
    output=Path(output).resolve()
    output.mkdir(parents=True,exist_ok=False)
    trace=output/'presentmon.csv'
    result={'scenario':'Physical workstation frame capture','status':'BLOCKED',
            'reason':'PresentMon requires Windows and an installed console executable'}
    try:
        if not 10 <= seconds <= 600 or not 0 <= warmup < seconds:
            raise ValueError('Invalid capture window')
        if os.name!='nt' or not (shutil.which(presentmon) or Path(presentmon).is_file()):
            return result
        command=[presentmon,'--process_name',process,'--v1_metrics','--timed',str(seconds),
                 '--terminate_after_timed','--no_console_stats','--output_file',str(trace)]
        with ThreadPoolExecutor(max_workers=1) as pool:
            gpu=pool.submit(sample_nvidia,output/'gpu.csv',seconds)
            with (output/'presentmon.log').open('w',encoding='utf-8') as log:
                p=subprocess.run(command,stdout=log,stderr=subprocess.STDOUT,timeout=seconds+30)
            result['gpu_capture']=gpu.result()
        if p.returncode!=0 or not trace.is_file():
            result.update(status='BLOCKED',reason='PresentMon failed or no trace; inspect capture log')
            return result
        metrics=read_presentmon(trace,process,warmup)
        result.update(status=assess(metrics),reason='Frame interval budget evaluation',metrics=metrics)
        return result
    except (OSError,ValueError,subprocess.SubprocessError) as e:
        result.update(status='INCONCLUSIVE',reason=str(e))
        return result
    finally:
        (output/'result.json').write_text(json.dumps(result,indent=2),encoding='utf-8')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--presentmon',required=True)
    p.add_argument('--process',default='supertuxkart.exe')
    p.add_argument('--output',required=True)
    p.add_argument('--seconds',type=int,default=60)
    a=p.parse_args()
    r=capture(a.presentmon,a.process,a.output,a.seconds)
    print(json.dumps(r,indent=2))
    raise SystemExit({'PASS':0,'FAIL':1,'BLOCKED':2,'INCONCLUSIVE':3}[r['status']])
