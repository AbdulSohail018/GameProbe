"""Summarize actual runner JSON; never substitute missing samples."""
import argparse
import json
from pathlib import Path
from statistics import mean
def summarize(root):
    results=[]
    for path in sorted(Path(root).rglob('result.json')):
        r=json.loads(path.read_text());s=r.get('samples',[])
        cpu=[x['cpu_percent'] for x in s if 'cpu_percent' in x]
        rss=[x['rss_bytes'] for x in s if 'rss_bytes' in x]
        results.append({'run':str(path.parent.relative_to(root)),'status':r.get('status'),
          'duration_seconds':r.get('duration_seconds'),'samples':len(s),
          'mean_cpu_percent':round(mean(cpu),2) if cpu else None,
          'peak_rss_mib':round(max(rss)/1048576,2) if rss else None})
    return results
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('root',type=Path);a=p.parse_args()
    print(json.dumps(summarize(a.root),indent=2))
