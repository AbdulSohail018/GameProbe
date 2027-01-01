from gameprobe.exploration import plan,explore
G={'menu':{'enter':'race','down':'settings'},'settings':{'escape':'menu'},'race':{}}
def test_shortest_route():
    assert plan(G,'settings','race')==[{'state':'settings','action':'escape','expected':'menu'},{'state':'menu','action':'enter','expected':'race'}]
def test_observation_gate():
    values=iter(['menu','unknown'])
    r=explore(G,'menu','race',lambda _:None,lambda:next(values))
    assert r['status']=='INCONCLUSIVE'
def test_reproducible_trace():
    values=iter(['menu','race'])
    r=explore(G,'menu','race',lambda _:None,lambda:next(values))
    assert r['status']=='PASS' and r['trace'][0]['observed']=='race'
