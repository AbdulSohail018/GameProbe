"""Measured per-thread CPU deltas and process RSS trend analysis."""
import argparse
import json
import math
import statistics
import time
from pathlib import Path
import psutil

def memory_trend(samples):
    if len(samples)<3:
        return {'status':'INCONCLUSIVE','reason':'Need at least three samples'}
    x=[float(s['seconds']) for s in samples]; y=[float(s['rss_bytes'])/1048576 for s in samples]
    if any(not math.isfinite(v) for v in x+y) or any(b<=a for a,b in zip(x,x[1:])) or min(y)<0:
        raise ValueError('Invalid sample sequence')
    xm,ym=statistics.mean(x),statistics.mean(y)
    slope=sum((a-xm)*(b-ym) for a,b in zip(x,y))/sum((a-xm)**2 for a in x)
    return {'status':'MEASURED','peak_rss_mib':max(y),'change_mib':y[-1]-y[0],
            'slope_mib_per_min':slope*60,'duration_seconds':x[-1]-x[0],
            'note':'RSS trend is not proof of a memory leak; repeat equivalent steady-state workloads.'}

def collect(pid,seconds=30,interval=1):
    if not 1<=seconds<=3600 or not .1<=interval<=10: raise ValueError('Invalid sample window')
    p=psutil.Process(pid); start=time.monotonic(); previous={}; last=None; samples=[]
    while time.monotonic()-start<seconds:
        try:
            now=time.monotonic()
            threads={t.id:t.user_time+t.system_time for t in p.threads()}
            hot=[{'tid':tid,'cpu_percent_one_core':100*(v-previous[tid])/(now-last)}
                 for tid,v in threads.items() if last is not None and tid in previous and v>=previous[tid]]
            samples.append({'seconds':now-start,'rss_bytes':p.memory_info().rss,
                 'thread_count':len(threads),'threads':sorted(hot,key=lambda x:-x['cpu_percent_one_core'])})
            previous,last=threads,now
        except (psutil.NoSuchProcess,psutil.AccessDenied): break
        time.sleep(interval)
    return {'pid':pid,'status':'MEASURED' if len(samples)>=3 else 'INCONCLUSIVE',
            'samples':samples,'memory':memory_trend(samples)}

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--pid',type=int,required=True);p.add_argument('--seconds',type=int,default=30)
    p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    result=collect(a.pid,a.seconds)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(result,indent=2))
    print(result['memory'])

if __name__=='__main__': main()
