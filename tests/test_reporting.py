import json
from gameprobe.reporting import render

def test_empty(tmp_path):
    out=tmp_path/'report.html'
    assert sum(render(tmp_path,out).values()) == 0
    assert 'No execution evidence found' in out.read_text()

def test_report_escapes_untrusted_logs(tmp_path):
    (tmp_path/'result.json').write_text(json.dumps({'scenario':'<script>','status':'BLOCKED','reason':'missing'}))
    out=tmp_path/'report.html'
    assert render(tmp_path,out)['BLOCKED']==1
    assert '&lt;script&gt;' in out.read_text()
