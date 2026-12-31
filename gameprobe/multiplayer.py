"""Private localhost STK server/client integration test."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import time

ACCEPTED = 'The server accepted the connection.'
FINISHED = 'Server notified that the race is finished.'

def verdict(log):
    connected=ACCEPTED in log
    finished=connected and FINISHED in log
    return {'status':'PASS' if finished else 'INCONCLUSIVE',
            'connection_status':'PASS' if connected else 'INCONCLUSIVE',
            'race_status':'PASS' if finished else 'INCONCLUSIVE',
            'reason':('Client accepted and server reported race completion' if finished else
                      'Connection accepted; race completion not observed' if connected else 'No confirmed client connection')}

def test_lan(exe, output, seconds=150):
    output=Path(output).resolve()
    output.mkdir(parents=True,exist_ok=False)
    children=[]
    result={'status':'BLOCKED','reason':'Game unavailable','scenario':'Private LAN AI race'}
    try:
        if not shutil.which(exe) and not Path(exe).is_file():
            return result
        for role,args in [
            ('server',['--lan-server=GameProbe','--port=27691','--max-players=8','--mode=0','--owner-less','--min-players=2','--no-graphics','--log=0','--logbuffer=1']),
            ('client',['--connect-now=127.0.0.1:27691','--network-ai=3','--auto-connect','--no-graphics','--log=0','--logbuffer=1'])]:
            home=output/role
            home.mkdir()
            env={**os.environ,'ALSOFT_DRIVERS':'null','HOME':str(home),'XDG_CONFIG_HOME':str(home/'config'),'XDG_DATA_HOME':str(home/'data')}
            with (output/(role+'.log')).open('w') as log:
                children.append(subprocess.Popen([exe,*args],env=env,stdout=log,stderr=subprocess.STDOUT))
            if role=='server':
                time.sleep(8)
                if children[0].poll() is not None:
                    result.update(status='FAIL',reason='LAN server exited during startup')
                    return result
        end=time.monotonic()+seconds
        while time.monotonic()<end:
            result.update(verdict((output/'client.log').read_text(errors='replace')))
            if result['status']=='PASS':
                break
            if any(p.poll() is not None for p in children):
                result.update(status='FAIL',reason='Server or client exited before race completion')
                break
            time.sleep(1)
        return result
    except OSError as e:
        result.update(status='BLOCKED',reason=str(e))
        return result
    finally:
        for p in reversed(children):
            if p.poll() is None:
                p.terminate()
                try: p.wait(timeout=5)
                except subprocess.TimeoutExpired: p.kill(); p.wait()
        client_log=output/'client.log'
        if client_log.exists():
            observed=verdict(client_log.read_text(errors='replace'))
            result['connection_status']=observed['connection_status']
            result['race_status']=observed['race_status']
            if result['status']=='INCONCLUSIVE':
                result.update(observed)
        (output/'result.json').write_text(json.dumps(result,indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--exe',default='supertuxkart')
    p.add_argument('--output',required=True)
    a=p.parse_args()
    r=test_lan(a.exe,a.output)
    print(r)
    raise SystemExit({'PASS':0,'FAIL':1,'BLOCKED':2,'INCONCLUSIVE':3}[r['status']])
