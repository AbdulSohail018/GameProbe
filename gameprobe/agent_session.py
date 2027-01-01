"""Execute an approved exploration graph using calibrated image templates."""
import argparse
import json
from pathlib import Path
from uuid import uuid4
from .exploration import explore,load_graph
from .functional import match_state

KEYS={'up','down','left','right','enter','escape','space'}
def run(graph_path,templates,start,goal,output):
    import pyautogui as gui
    import time
    graph=load_graph(graph_path);templates=Path(templates).resolve()
    root=Path(output).resolve();root.mkdir(parents=True,exist_ok=False)
    gui.FAILSAFE=True
    for state in graph:
        if not state.isidentifier():raise ValueError('State must be a safe identifier')
        if not (templates/(state+'.png')).is_file():raise ValueError('Missing template for '+state)
    if any(a not in KEYS for edges in graph.values() for a in edges):
        raise ValueError('Graph contains unapproved actions')
    observations=[]
    def act(action):
        gui.press(action);time.sleep(1)
    def observe():
        path=root/(uuid4().hex+'.png');gui.screenshot().save(path)
        hits=[state for state in graph if match_state(path,templates/(state+'.png'),.95)['status']=='PASS']
        state=hits[0] if len(hits)==1 else None
        observations.append({'file':path.name,'state':state,'matches':hits})
        return state
    result=explore(graph,start,goal,act,observe)
    result['observations']=observations
    (root/'result.json').write_text(json.dumps(result,indent=2))
    return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('graph');p.add_argument('templates')
    p.add_argument('start');p.add_argument('goal');p.add_argument('output');a=p.parse_args()
    print(run(a.graph,a.templates,a.start,a.goal,a.output))
