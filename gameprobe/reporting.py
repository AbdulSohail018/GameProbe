"""Generate a portable HTML evidence dashboard without a web server."""
import html
import json
from pathlib import Path
from statistics import mean

def render(root, output):
    rows=[]
    for path in sorted(Path(root).rglob('result.json')):
        data=json.loads(path.read_text(encoding='utf-8'))
        samples=data.get('samples',[])
        cpu=round(mean(s['cpu_percent'] for s in samples),1) if samples else None
        peak=round(max(s['rss_bytes'] for s in samples)/1024**2,1) if samples else None
        rows.append([path.parent.name,data.get('scenario'),data.get('status'),data.get('duration_seconds'),cpu,peak,data.get('reason')])
    counts={s:sum(r[2]==s for r in rows) for s in ['PASS','FAIL','BLOCKED','INCONCLUSIVE']}
    def cell(x):
        return '<td>'+html.escape('—' if x is None else str(x))+'</td>'
    body=''.join('<tr>'+''.join(map(cell,r))+'</tr>' for r in rows)
    summary=''.join('<div><small>'+s+'</small><strong>'+str(n)+'</strong></div>' for s,n in counts.items())
    page='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>GameProbe evidence dashboard</title><style>
    body{font:16px system-ui;background:#101827;color:#edf2fa;margin:3vw}h1{font-size:2rem}section{display:flex;gap:1rem;flex-wrap:wrap}section div{background:#1c293c;padding:1rem;min-width:120px;border-radius:8px}strong{display:block;font-size:2rem}table{border-collapse:collapse;width:100%;margin-top:2rem}th,td{text-align:left;padding:.8rem;border-bottom:1px solid #39465a}small,p{color:#b5c3d6}.scroll{overflow:auto}</style><h1>GameProbe / Evidence dashboard</h1><p>Recorded process executions only. A clean exit is not proof of gameplay correctness. CPU is process percent (may exceed 100%); RSS is peak sampled MiB.</p><section>'''+summary+'</section><div class="scroll"><table><thead><tr>'+''.join('<th>'+x+'</th>' for x in ['Run','Scenario','Verdict','Seconds','Mean CPU %','Peak RSS MiB','Reason'])+'</tr></thead><tbody>'+body+'</tbody></table></div>'+('' if rows else '<p>No execution evidence found.</p>')+'</html>'
    Path(output).write_text(page,encoding='utf-8')
    return counts

if __name__ == '__main__':
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument('root')
    p.add_argument('output')
    a=p.parse_args()
    print(render(a.root,a.output))
