"""Run locally: streamlit run dashboard.py --server.address 127.0.0.1"""
import json
from pathlib import Path
from uuid import uuid4
import tempfile
import pandas as pd
import streamlit as st
from gameprobe.runner import run
from gameprobe.scenarios import SCENARIOS
from gameprobe.native import profile
from gameprobe.multiplayer import test_lan
from gameprobe.performance import read_presentmon, assess
from gameprobe.regression import compare

ROOT=Path('results').resolve()
ROOT.mkdir(exist_ok=True)
st.set_page_config(page_title='GameProbe | QA control center',page_icon='🎮',layout='wide')
st.markdown("""<style>
[data-testid="stMetric"]{background:#18263a;padding:18px;border:1px solid #2e4057;border-radius:12px;color:#f2f6ff}
[data-testid="stMetricLabel"],[data-testid="stMetricValue"]{color:#f2f6ff}
.block-container{padding-top:2rem}
</style>""",unsafe_allow_html=True)
st.title('GameProbe / QA Control Center')
st.caption('Independent game QA • SuperTuxKart • Evidence-first validation')
st.sidebar.header('Test workstation')
exe=st.sidebar.text_input('Game executable','supertuxkart')
st.sidebar.caption('Local execution only. Use an isolated test profile and offline/private sessions.')
records=[]
for p in ROOT.rglob('result.json'):
    try:
        r=json.loads(p.read_text(encoding='utf-8'))
        if not isinstance(r,dict): continue
        records.append((p,r))
    except (OSError,ValueError): continue
records.sort(key=lambda v:v[0].stat().st_mtime,reverse=True)
cols=st.columns(5)
for c,status in zip(cols,['PASS','FAIL','BLOCKED','INCONCLUSIVE','TOTAL']):
    c.metric(status,len(records) if status=='TOTAL' else sum(r.get('status')==status for _,r in records))
if not records:
    st.info('No recorded test runs. Execute a test or extract CI evidence into results/. No sample metrics are fabricated.')
overview,execute,perf,media,plan=st.tabs(['Run history','Execute tests','Performance lab','Evidence gallery','Test plans'])
with overview:
    if records:
        table=[{'Run':str(p.parent.relative_to(ROOT)),'Scenario':r.get('scenario'),'Verdict':r.get('status'),'Duration (s)':r.get('duration_seconds'),'Reason':r.get('reason')} for p,r in records]
        st.dataframe(pd.DataFrame(table),use_container_width=True,hide_index=True)
        pick=st.selectbox('Inspect run',range(len(records)),format_func=lambda i:table[i]['Run'])
        path,r=records[pick]
        samples=r.get('samples',[])
        if samples:
            df=pd.DataFrame(samples).set_index('seconds')
            st.subheader('CPU utilization (%)')
            st.line_chart(df['cpu_percent'])
            st.subheader('Resident memory (MiB)')
            st.line_chart(df['rss_bytes']/1024**2)
        st.json({k:v for k,v in r.items() if k!='samples'})
        log=path.parent/'game.log'
        if log.is_file():
            st.download_button('Download game log',log.read_bytes(),'game.log')
with execute:
    scenario=st.selectbox('Scenario',['Native AI race','Private LAN AI race',*SCENARIOS])
    rendered=st.checkbox('Render native AI race',value=False)
    allowed=st.checkbox('I am running this locally with permission, offline or in an isolated private LAN.')
    if st.button('Execute test',type='primary',disabled=not allowed):
        target=ROOT/('ui-'+uuid4().hex[:12])
        with st.spinner('Executing real game process. Keep the session open.'):
            if scenario=='Native AI race': r=profile(exe,target,rendered)
            elif scenario=='Private LAN AI race': r=test_lan(exe,target)
            else: r=run(exe,SCENARIOS[scenario],target)
        st.session_state['last_run']=r
        st.rerun()
    if 'last_run' in st.session_state:
        r=st.session_state['last_run']
        st.write(r['status'],r['reason'])
with perf:
    st.subheader('Measured frame pacing')
    st.caption('PresentMon legacy CSV; one process and swap chain. Present intervals are not displayed frame guarantees.')
    trace=st.file_uploader('Upload actual PresentMon CSV',type=['csv'])
    process=st.text_input('Application name','supertuxkart.exe')
    warmup=st.number_input('Warm-up seconds',min_value=0.0,value=5.0)
    if trace is not None:
        try:
            with tempfile.TemporaryDirectory() as d:
                p=Path(d)/'capture.csv'; p.write_bytes(trace.getvalue())
                m=read_presentmon(p,process,warmup)
            c=st.columns(4)
            for a,k,label in zip(c,['fps','one_percent_low_fps','p95_ms','p99_ms'],['Average FPS','1% low FPS','P95 ms','P99 ms']):
                a.metric(label,round(m[k],2))
            st.write('Proposed budget verdict:',assess(m))
            st.json(m)
            st.download_button('Export calculated metrics',json.dumps(m,indent=2),'frame-metrics.json')
        except (ValueError,KeyError,OSError) as e: st.error(str(e))
    st.subheader('Physical GPU telemetry')
    gpu=st.file_uploader('Upload captured NVIDIA counters',type=['csv'],key='gpu')
    if gpu is not None:
        try:
            df=pd.read_csv(gpu)
            for idx,g in df.groupby('index'):
                st.write('Device:',g['name'].iloc[0],'driver:',g['driver_version'].iloc[0])
                st.line_chart(g.set_index('elapsed_seconds')['utilization.gpu'])
            st.caption('Device-wide utilization; not proof of per-game GPU attribution.')
        except (KeyError,ValueError) as e: st.error(str(e))
    st.subheader('Regression gate')
    base=st.file_uploader('Baseline benchmark JSON',type=['json'],key='base')
    cand=st.file_uploader('Candidate benchmark JSON',type=['json'],key='candidate')
    if base and cand:
        try: st.json(compare(json.load(base),json.load(cand)))
        except (ValueError,KeyError,TypeError) as e: st.error(str(e))
with media:
    files=[p for p in ROOT.rglob('*') if p.is_file() and p.suffix.lower() in ('.png','.mp4')]
    if not files: st.info('No real gameplay evidence available yet. Import the native-game-evidence artifact or capture locally.')
    for p in sorted(files):
        st.caption(str(p.relative_to(ROOT)))
        if p.suffix.lower()=='.png': st.image(str(p),width=640)
        else: st.video(str(p))
with plan:
    for doc in ['FUNCTIONAL_CASES.md','PERFORMANCE_CASES.md','TEST_STRATEGY.md']:
        with st.expander(doc):
            st.markdown((Path(__file__).parent/'docs'/doc).read_text(encoding='utf-8'))
