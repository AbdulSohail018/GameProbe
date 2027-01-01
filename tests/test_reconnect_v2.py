from gameprobe.reconnect import peer_sequence
def test_ordered_peer_lifecycle():
    first='STKHost: 127.0.0.1:1234 has just connected. There are now 1 peers.'
    removal='STKHost: 127.0.0.1:1234 has just disconnected. There are now 0 peers.'
    second='STKHost: 127.0.0.1:5678 has just connected. There are now 1 peers.'
    assert peer_sequence('\n'.join([first,removal,second]))
    assert not peer_sequence('\n'.join([first,second,removal]))
