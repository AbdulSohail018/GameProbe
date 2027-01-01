"""Additional frame pacing statistics and conservative diagnostic hints."""
import math
import statistics
from .performance import summarize

def analyze(intervals):
    values=list(intervals)
    result=summarize(values)
    ordered=sorted(values); n=len(values)
    tail=ordered[-max(1,math.ceil(n*.001)):]
    result.update(p50_ms=statistics.median(values),point_one_percent_low_fps=1000/statistics.mean(tail),
        frame_stddev_ms=statistics.pstdev(values),
        slow_frames_per_minute=sum(x>50 for x in values)*60000/sum(values),
        point_one_percent_low_sample_count=len(tail))
    return result

def diagnose(metrics,gpu_utilization=None,memory=None):
    hints=[]
    if metrics.get('p95_ms',0)>25:
        hints.append({'hypothesis':'Frame pacing budget exceeded','check':'Inspect present timeline and CPU/GPU traces.'})
    if gpu_utilization is not None and 0<=gpu_utilization<=100 and gpu_utilization>=95 and metrics.get('fps',60)<60:
        hints.append({'hypothesis':'Possible GPU saturation','check':'Reduce render resolution and repeat matched runs.'})
    if memory and memory.get('duration_seconds',0)>=300 and memory.get('slope_mib_per_min',0)>5:
        hints.append({'hypothesis':'Sustained RSS growth','check':'Repeat steady state and inspect heap allocations; not a confirmed leak.'})
    return hints
