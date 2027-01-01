"""Single local execution worker with cancellation and process-tree telemetry."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import psutil
from . import store

def terminate(p):
    try:children=psutil.Process(p.pid).children(recursive=True)
    except psutil.Error:children=[]
    for child in reversed(children):
        try:child.terminate()
        except psutil.Error:pass
    if p.poll() is None:p.terminate()
    _,alive=psutil.wait_procs(children,timeout=3)
    for child in alive:
        try:child.kill()
        except psutil.Error:pass
    try:p.wait(timeout=5)
    except subprocess.TimeoutExpired:p.kill();p.wait()

def work(db,root,exe,job):
    ident=job['id'];out=Path(root)/ident;out.parent.mkdir(parents=True,exist_ok=True)
    command=[sys.executable,'-m','gameprobe.multiplayer' if job['scenario']=='lan' else 'gameprobe.native',
             '--exe',exe,'--output',str(out)]
    if job['scenario']=='rendered':command+=['--rendered']
    p=None;start=time.monotonic();seq=0
    try:
        with (out.parent/(ident+'.worker.log')).open('w') as log:
            p=subprocess.Popen(command,stdout=log,stderr=subprocess.STDOUT)
            while p.poll() is None:
                if store.get(db,ident)['cancel']:
                    terminate(p);store.finish(db,ident,'CANCELLED',None,'Cancelled by operator');return
                if time.monotonic()-start>240:
                    terminate(p);store.finish(db,ident,'ERROR','INCONCLUSIVE','Worker deadline exceeded');return
                try:
                    root_proc=psutil.Process(p.pid)
                    processes=[root_proc]+root_proc.children(recursive=True)
                    rss=0;cpu=0.0;count=0
                    for proc in processes:
                        try:
                            rss+=proc.memory_info().rss
                            t=proc.cpu_times();cpu+=t.user+t.system;count+=1
                        except psutil.Error:pass
                    store.sample(db,ident,seq,{'seconds':time.monotonic()-start,
                        'rss_bytes':rss,'cpu_seconds_tree':cpu,'processes':count})
                    seq+=1
                except psutil.Error:pass
                time.sleep(.5)
        result=json.loads((out/'result.json').read_text())
        verdict=result.get('status','INCONCLUSIVE')
        if verdict not in ('PASS','FAIL','BLOCKED','INCONCLUSIVE'):verdict='INCONCLUSIVE'
        store.finish(db,ident,'FINISHED',verdict,str(result.get('reason',''))[:500])
    except (OSError,ValueError,KeyError) as e:
        store.finish(db,ident,'ERROR','INCONCLUSIVE',type(e).__name__)
    finally:
        if p is not None and p.poll() is None:terminate(p)

def main():
    p=argparse.ArgumentParser();p.add_argument('--db',default='results/gameprobe.db')
    p.add_argument('--root',default='results/jobs');p.add_argument('--once',action='store_true');a=p.parse_args()
    store.initialize(a.db);exe=os.environ.get('GAMEPROBE_EXECUTABLE','supertuxkart')
    while True:
        job=store.claim(a.db)
        if job:work(a.db,a.root,exe,job)
        if a.once:return
        if not job:time.sleep(1)
if __name__=='__main__':main()
