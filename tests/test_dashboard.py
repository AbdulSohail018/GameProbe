import pytest
pytest.importorskip('streamlit')
from pathlib import Path
from streamlit.testing.v1 import AppTest

def test_empty_dashboard_starts(tmp_path,monkeypatch):
    dashboard=Path(__file__).resolve().parents[1]/'dashboard.py'
    monkeypatch.chdir(tmp_path)
    app=AppTest.from_file(str(dashboard),default_timeout=30).run()
    assert not app.exception
    assert any('GameProbe' in x.value for x in app.title)
    assert any('No recorded test runs' in x.value for x in app.info)
