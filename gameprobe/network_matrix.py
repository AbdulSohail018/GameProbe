"""Private LAN matrix: distinct AI client peers and bounded lifecycle."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import time
from .reconnect import stop
from .multiplayer import ACCEPTED,FINISHED

def run(exe,output,peers=2,bots=2,seconds=180):
    if not 1<=peers<=4 or not 1<=bots<=3 or peers*bots>8 or not 10<=seconds<=600:
        raise ValueError('Unsupported private test size or duration')
    root=Path(output).resolve();root.mkdir(parents=True,exist_ok=False)
    procs=[];logs=[];result={'status':'INCONCLUSIVE','peers':peers,'bots_per_peer':bots}
    def launch(name,args):
        home=root/name;home.mkdir()
        env={**os.environ,'HOME':str(home),'XDG_CONFIG_HOME':str(home/'config'),
             'XDG_DATA_HOME':str(home/'data'),'ALSOFT_DRIVERS':'null'}
        log=root/(name+'.log')
        with log.open('w') as f:
            p=subprocess.Popen([exe,*args],stdout=f,stderr=subprocess.STDOUT,env=env)
        procs.append(p);return log
    try:
        server=launch('server',['--lan-server=GameProbeMatrix','--port=27693','--max-players=8',
            '--mode=0','--owner-less',f'--min-players={peers*bots}','--no-graphics','--log=0','--logbuffer=1'])
        time.sleep(8)
        if procs[0].poll() is not None: result.update(status='FAIL',reason='Server exited');return result
        for i in range(peers):
            logs.append(launch('client-'+str(i),['--connect-now=127.0.0.1:27693',
                f'--network-ai={bots}','--auto-connect','--no-graphics','--log=0','--logbuffer=1']))
        end=time.monotonic()+seconds
        while time.monotonic()<end:
            states=[p.read_text(errors='replace') for p in logs]
            result.update(connected=sum(ACCEPTED in x for x in states),
                completed=sum(ACCEPTED in x and FINISHED in x for x in states))
            if result['completed']==peers:
                result.update(status='PASS',reason='All independent clients accepted and completed a race');break
            if procs[0].poll() is not None:
                result.update(status='FAIL',reason='Server exited before completion');break
            time.sleep(1)
        return result
    except OSError as e:
        result.update(status='BLOCKED',reason=str(e));return result
    finally:
        for p in reversed(procs): stop(p)
        (root/'result.json').write_text(json.dumps(result,indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--exe',default='/usr/games/supertuxkart')
    p.add_argument('--output',required=True);p.add_argument('--peers',type=int,default=2)
    p.add_argument('--bots',type=int,default=2);a=p.parse_args()
    r=run(a.exe,a.output,a.peers,a.bots);print(r);raise SystemExit(0 if r['status']=='PASS' else 1)
