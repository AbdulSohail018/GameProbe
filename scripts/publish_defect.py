"""Explicitly approved local issue publication; no automatic synthetic issues."""
import argparse
import json
import re
import subprocess
from pathlib import Path

def publish(repo,body,approved=False):
    if not approved:raise ValueError('Review and explicit approval required')
    if not re.fullmatch(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+',repo):raise ValueError('Invalid repository')
    content=Path(body).read_text()
    match=re.search(r'<!-- gameprobe:([a-f0-9]{16}) -->',content)
    if not match:raise ValueError('Missing candidate fingerprint')
    fingerprint=match[1]
    existing=json.loads(subprocess.check_output(['gh','issue','list','--repo',repo,'--state','all',
        '--search',fingerprint+' in:title','--json','number,title,url'],text=True))
    for issue in existing:
        if fingerprint in issue['title']:return {'status':'EXISTS','url':issue['url']}
    url=subprocess.check_output(['gh','issue','create','--repo',repo,
        '--title','[GameProbe candidate '+fingerprint+'] Reproducible assertion failure',
        '--body-file',str(body)],text=True).strip()
    return {'status':'CREATED','url':url}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('repo');p.add_argument('body')
    p.add_argument('--approve',action='store_true');a=p.parse_args()
    print(publish(a.repo,a.body,a.approve))
