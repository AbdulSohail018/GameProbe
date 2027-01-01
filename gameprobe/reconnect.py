"""Validate disconnect and reconnection against a real private STK server."""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import time

def stop(proc):
    if proc.poll() is None:
        proc.terminate()
        try: proc.wait(timeout=8)
        except subprocess.TimeoutExpired: proc.kill(); proc.wait()

def wait_for(path, marker, seconds, proc):
    end=time.monotonic()+seconds
    while time.monotonic()<end:
        if marker in path.read_text(errors='replace'):
            return True
        if proc.poll() is not None:
            return marker in path.read_text(errors='replace')
        time.sleep(.5)
    return marker in path.read_text(errors='replace')

def peer_sequence(log):
    """Require first peer removal followed by a new loopback connection."""
    events=re.findall(r'STKHost: (127\.0\.0\.1:\d+) has just (connected|disconnected)\. There are now (\d+) peers\.',log)
    for i,(peer,kind,count) in enumerate(events):
        if kind!='connected':continue
        for j in range(i+1,len(events)):
            if events[j]==(peer,'disconnected','0'):
                return any(k=='connected' and n=='1' for _,k,n in events[j+1:])
    return False

def reconnect(exe, output):
    output=Path(output).resolve()
    output.mkdir(parents=True,exist_ok=False)
    procs=[]
    report={'case':'FT-019','status':'INCONCLUSIVE','first_connection':False,'disconnect':False,'reconnect':False}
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
            report.update(status='FAIL',reason='Server failed to start'); return report
        args=['--connect-now=127.0.0.1:27692','--network-ai=3','--auto-connect','--no-graphics','--log=0','--logbuffer=1']
        first,flog=launch('first',args)
        report['first_connection']=wait_for(flog,'The server accepted the connection.',35,first)
        if report['first_connection']:
            stop(first)
            report['disconnect']=wait_for(slog,'has just disconnected. There are now 0 peers.',70,server)
            second,slog2=launch('second',args)
            report['reconnect']=wait_for(slog2,'The server accepted the connection.',35,second)
        report['server_peer_sequence']=peer_sequence(slog.read_text(errors='replace'))
        report['status']='PASS' if report['server_peer_sequence'] and all(report[k] for k in ('first_connection','disconnect','reconnect')) else 'INCONCLUSIVE'
        report['reason']='Server accepted original and restarted client, and observed peer removal' if report['status']=='PASS' else 'Required log markers missing'
    except OSError as e:
        report.update(status='BLOCKED',reason=str(e))
    finally:
        for p in reversed(procs): stop(p)
        (output/'result.json').write_text(json.dumps(report,indent=2))
    return report

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--exe',default='/usr/games/supertuxkart')
    p.add_argument('--output',required=True)
    a=p.parse_args()
    r=reconnect(a.exe,a.output)
    print(json.dumps(r))
    raise SystemExit(0 if r['status']=='PASS' else 3)
