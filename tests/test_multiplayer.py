from gameprobe.multiplayer import verdict, ACCEPTED, FINISHED

def test_connected_only():
    assert verdict(ACCEPTED)['status']=='INCONCLUSIVE'

def test_complete():
    assert verdict(ACCEPTED+'\n'+FINISHED)['status']=='PASS'

def test_unconfirmed():
    assert verdict('server started')['status']=='INCONCLUSIVE'
