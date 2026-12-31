from gameprobe.capture import capture

def test_missing_presentmon(tmp_path):
    result=capture(str(tmp_path/'missing.exe'),'supertuxkart.exe',tmp_path/'out')
    assert result['status']=='BLOCKED'
    assert (tmp_path/'out'/'result.json').exists()
    assert not (tmp_path/'out'/'presentmon.csv').exists()
