"""Deterministic state-graph exploration for calibrated offline scenarios.

The planner is deliberately separate from UI actions and verdicts. A model may
suggest a plan, but only allowed edges and independent observations are used.
"""
from collections import deque
import json
from pathlib import Path

def plan(graph,start,goal,max_steps=12):
    if not 1<=max_steps<=50:raise ValueError('Invalid exploration budget')
    if start not in graph or goal not in graph:raise ValueError('Unknown state')
    queue=deque([(start,[])]);seen={start}
    while queue:
        state,path=queue.popleft()
        if state==goal:return path
        if len(path)>=max_steps:continue
        for action,target in sorted(graph[state].items()):
            if target not in graph:raise ValueError('Unknown edge target')
            if target not in seen:
                seen.add(target);queue.append((target,path+[{'state':state,'action':action,'expected':target}]))
    return None

def explore(graph,start,goal,act,observe,max_steps=12):
    steps=plan(graph,start,goal,max_steps)
    if steps is None:return {'status':'INCONCLUSIVE','reason':'No allowed route','trace':[]}
    trace=[]
    if observe()!=start:return {'status':'INCONCLUSIVE','reason':'Initial state not recognized','trace':trace}
    for step in steps:
        act(step['action'])
        actual=observe()
        trace.append({**step,'observed':actual})
        if actual!=step['expected']:
            return {'status':'INCONCLUSIVE','reason':'Unexpected state; independent review required','trace':trace}
    return {'status':'PASS','reason':'Goal reached through independently observed states','trace':trace}

def load_graph(path):
    value=json.loads(Path(path).read_text())
    if not isinstance(value,dict) or any(not isinstance(x,dict) for x in value.values()):
        raise ValueError('Expected state-to-action graph')
    return value
