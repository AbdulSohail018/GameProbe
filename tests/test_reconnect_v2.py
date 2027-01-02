from gameprobe.reconnect import ACCEPTED, peer_sequence, reconcile, log_texts

FIRST='STKHost: 127.0.0.1:1234 has just connected. There are now 1 peers.'
REMOVAL='STKHost: 127.0.0.1:1234 has just disconnected. There are now 0 peers.'
SECOND='STKHost: 127.0.0.1:5678 has just connected. There are now 1 peers.'
COMPLETE='\n'.join([FIRST,REMOVAL,SECOND])

def test_ordered_peer_lifecycle():
    assert peer_sequence(COMPLETE)
    assert not peer_sequence('\n'.join([FIRST,SECOND,REMOVAL]))
    assert not peer_sequence('\n'.join([FIRST,REMOVAL]))

def test_final_log_recovers_buffered_disconnect():
    r=reconcile([ACCEPTED],[ACCEPTED],[FIRST,COMPLETE],True,True)
    assert r['status']=='PASS'
    assert r['disconnect'] and r['server_peer_sequence']

def test_independent_streams_must_not_fabricate_sequence():
    assert reconcile([ACCEPTED],[ACCEPTED],[FIRST,REMOVAL,SECOND],True,True)['status']=='INCONCLUSIVE'

def test_missing_client_acceptance():
    assert reconcile([ACCEPTED],[],[COMPLETE],True,True)['status']=='INCONCLUSIVE'

def test_crashed_server_and_running_original_client_not_passed():
    assert reconcile([ACCEPTED],[ACCEPTED],[COMPLETE],True,False)['status']=='INCONCLUSIVE'
    assert reconcile([ACCEPTED],[ACCEPTED],[COMPLETE],False,True)['status']=='INCONCLUSIVE'

def test_native_log_path(tmp_path):
    native=tmp_path/'server'/'config'/'supertuxkart'/'config-0.10'/'stdout.log'
    native.parent.mkdir(parents=True)
    native.write_text(COMPLETE)
    assert log_texts(tmp_path/'server.log')==[COMPLETE]
