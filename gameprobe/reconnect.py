"""Validate client restart and ordered peer lifecycle on a private STK server."""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import time

ACCEPTED='The server accepted the connection.'
PEER_EVENT=re.compile(r'STKHost: (127\.0\.0\.1:\d+) has just (connected|disconnected)\. There are now (\d+) peers\.')

def stop(proc):
    if proc.poll() is None:
        proc.terminate()
        try: proc.wait(timeout=8)
        except subprocess.TimeoutExpired: proc.kill(); proc.wait()

def log_texts(path):
    """Keep each native log stream independent: duplicate streams cannot create a sequence."""
    path=Path(path)
    candidates=[path,*sorted((path.parent/path.stem/'config'/'supertuxkart').glob('*/stdout.log'))]
    result=[]
    for candidate in candidates:
        try: result.append(candidate.read_text(errors='replace'))
        except FileNotFoundError: pass
    return result

def wait_for(path, predicate, seconds, proc):
    deadline=time.monotonic()+seconds
    while True:
        if any(predicate(log) for log in log_texts(path)): return True
        if proc.poll() is not None or time.monotonic()>=deadline: return False
        time.sleep(.5)

def peer_sequence(log):
    """Require the original loopback peer to be removed before the next joins."""
    events=PEER_EVENT.findall(log)
    for i,(peer,kind,count) in enumerate(events):
        if kind!='connected' or count!='1': continue
        for j in range(i+1,len(events)):
            if events[j]==(peer,'disconnected','0'):
                return any(k=='connected' and n=='1' for _,k,n in events[j+1:])
    return False

def reconcile(first_logs, second_logs, server_logs, first_stopped, server_healthy):
    """Evaluate complete logs after process cleanup, not buffered live snapshots."""
    first=any(ACCEPTED in log for log in first_logs)
    second=any(ACCEPTED in log for log in second_logs)
    sequence=any(peer_sequence(log) for log in server_logs)
    passed=first and second and sequence and first_stopped and server_healthy
    return {'first_connection':first,'disconnect':sequence,'reconnect':second,
            'server_peer_sequence':sequence,'first_client_stopped':first_stopped,
            'server_healthy_before_cleanup':server_healthy,
            'status':'PASS' if passed else 'INCONCLUSIVE',
            'reason':('Independent client logs confirm acceptance; server log confirms ordered peer removal and reconnection'
                      if passed else 'Required client lifecycle evidence missing or server unhealthy')}

def reconnect(exe, output):
    output=Path(output).resolve()
    output.mkdir(parents=True,exist_ok=False)
    procs=[]
    report={'case':'FT-019','scenario':'Private LAN client restart','status':'INCONCLUSIVE'}
    first=second=server=None
    first_stopped=False
    def launch(role,args):
        home=output/role
        home.mkdir()
        env={**os.environ,'HOME':str(home),'XDG_CONFIG_HOME':str(home/'config'),
             'XDG_DATA_HOME':str(home/'data'),'ALSOFT_DRIVERS':'null'}
        log=output/(role+'.log')
        with log.open('w') as f:
            p=subprocess.Popen([exe,*args],stdout=f,stderr=subprocess.STDOUT,env=env)
        procs.append(p)
        return p,log
    try:
        server,slog=launch('server',['--lan-server=GameProbeReconnect','--port=27692','--max-players=8',
           '--mode=0','--owner-less','--min-players=2','--no-graphics','--log=0','--logbuffer=1'])
        time.sleep(8)
        if server.poll() is not None:
            report.update(status='FAIL',reason='Server failed to start')
        else:
            args=['--connect-now=127.0.0.1:27692','--network-ai=3','--auto-connect','--no-graphics','--log=0','--logbuffer=1']
            first,flog=launch('first',args)
            report['first_connection_live']=wait_for(flog,lambda log: ACCEPTED in log,35,first)
            stop(first)
            first_stopped=first.poll() is not None
            if any(ACCEPTED in log for log in log_texts(flog)) and first_stopped:
                report['disconnect_seen_live']=wait_for(slog,lambda log: any(
                    kind=='disconnected' and count=='0' for _,kind,count in PEER_EVENT.findall(log)),70,server)
                if server.poll() is None:
                    second,slog2=launch('second',args)
                    report['reconnect_seen_live']=wait_for(slog2,lambda log: ACCEPTED in log,35,second)
    except OSError as e:
        report.update(status='BLOCKED',reason=str(e))
    finally:
        server_healthy=server is not None and server.poll() is None
        for p in reversed(procs): stop(p)
        if report['status']=='INCONCLUSIVE':
            report.update(reconcile(log_texts(output/'first.log'),log_texts(output/'second.log'),
                log_texts(output/'server.log'),first_stopped,server_healthy))
        (output/'result.json').write_text(json.dumps(report,indent=2))
    return report

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--exe',default='/usr/games/supertuxkart')
    p.add_argument('--output',required=True)
    a=p.parse_args()
    r=reconnect(a.exe,a.output)
    print(json.dumps(r))
    raise SystemExit({'PASS':0,'FAIL':1,'BLOCKED':2,'INCONCLUSIVE':3}[r['status']])
