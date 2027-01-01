"""Independent server smoke adapters. No external server is contacted."""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import socket
import subprocess
import time
from .reconnect import stop

def openarena_args(port):
    return ['+set','dedicated','1','+set','net_ip','127.0.0.1',
            '+set','net_port',str(port),'+set','sv_master1','',
            '+set','sv_master2','', '+set','sv_master3','', '+map','oa_dm1']

def luanti_args(root,port):
    config=root/'server.conf'
    config.write_text('bind_address = 127.0.0.1\nserver_announce = false\ncreative_mode = true\n')
    return ['--config',str(config),'--logfile',str(root/'engine.log'),'--world',str(root/'world'),'--gameid','minetest','--port',str(port)]

def quake_query(port):
    with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as s:
        s.settimeout(.5)
        s.sendto(b'\xff\xff\xff\xffgetinfo gameprobe\n',('127.0.0.1',port))
        try:
            data,addr=s.recvfrom(8192)
            return addr[0]=='127.0.0.1' and data.startswith(b'\xff\xff\xff\xffinfoResponse') and b'gameprobe' in data
        except socket.timeout:return False

def run(game,root,exe=None,seconds=30):
    if game not in ('openarena','luanti') or not 5<=seconds<=120: raise ValueError('Unsupported adapter or duration')
    root=Path(root).resolve();root.mkdir(parents=True,exist_ok=False)
    port=27969 if game=='openarena' else 30009
    exe=exe or (shutil.which('openarena-server') if game=='openarena' else shutil.which('luantiserver') or shutil.which('minetestserver'))
    result={'game':game,'scenario':'Private server startup','status':'BLOCKED','reason':'Executable missing'}
    p=None
    try:
        if not exe:return result
        home=root/'home';home.mkdir()
        env={**os.environ,'HOME':str(home),'XDG_CONFIG_HOME':str(home/'config'),
             'XDG_DATA_HOME':str(home/'data')}
        args=openarena_args(port) if game=='openarena' else luanti_args(root,port)
        log=root/'server.log'
        with log.open('w') as f:
            p=subprocess.Popen([exe,*args],stdout=f,stderr=subprocess.STDOUT,env=env)
            deadline=time.monotonic()+seconds
            result.update(status='INCONCLUSIVE',reason='Readiness not observed')
            while time.monotonic()<deadline:
                if p.poll() is not None:
                    result.update(status='FAIL',reason='Server exited before readiness',exit_code=p.returncode);break
                if game=='openarena':
                    ready=quake_query(port)
                else:
                    ready=bool(re.search(r'Server for gameid="minetest" listening on 127\.0\.0\.1:'+str(port),log.read_text(errors='replace')))
                if ready:
                    result.update(status='PASS',reason='Loopback protocol response' if game=='openarena' else 'Native server listening log matched')
                    break
                time.sleep(.5)
        return result
    except OSError as e:
        result.update(status='BLOCKED',reason=str(e));return result
    finally:
        if p:stop(p)
        (root/'result.json').write_text(json.dumps(result,indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('game',choices=['openarena','luanti'])
    p.add_argument('--output',required=True);p.add_argument('--exe');a=p.parse_args()
    r=run(a.game,a.output,a.exe);print(r);raise SystemExit(0 if r['status']=='PASS' else 1)
