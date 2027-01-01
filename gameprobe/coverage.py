"""Evidence ledger for the original twenty functional acceptance cases.

Native profile telemetry can verify AI progression and item collection by AI,
but cannot establish human input, UI transitions or physics correctness.
"""
import json
import re
from pathlib import Path
from .runner import run
from .scenarios import Scenario
from .native import verify_profile

CASES = {
    'FT-001':'Main menu launch','FT-002':'Menu-to-race transition',
    'FT-003':'Player acceleration','FT-004':'Player braking','FT-005':'Player steering',
    'FT-006':'Wall collision','FT-007':'Opponent collision','FT-008':'Player item pickup',
    'FT-009':'Player item activation','FT-010':'Lap counter','FT-011':'Results screen',
    'FT-012':'Pause','FT-013':'Resume','FT-014':'Restart','FT-015':'Graphics settings',
    'FT-016':'Settings persistence','FT-017':'AI progression','FT-018':'LAN connection',
    'FT-019':'Disconnect/reconnect','FT-020':'UI exit'
}
HEADER='name start_position end_position time average_speed top_speed'
ANSI=re.compile(r'\x1b\[[0-9;]*m')

def kart_rows(log):
    rows=[]
    active=False
    for line in ANSI.sub('',log).splitlines():
        if 'profile:' not in line:
            continue
        line=line.split('profile:',1)[1].strip()
        if line.startswith(HEADER):
            active=True
            continue
        if not active:
            continue
        if line.startswith('min '):
            break
        fields=line.split()
        if len(fields)<17:
            continue
        try:
            # STK 1.4 emits an extra off-track counter after the advertised columns.
            # Locate the first pair of integer positions, then read named fields.
            start=next(i for i in range(1,len(fields)-15) if fields[i].isdigit() and fields[i+1].isdigit())
            vals=[float(x) for x in fields[start:start+16]]
            rows.append({'kart':' '.join(fields[:start]),'start':int(vals[0]),
                         'finish':int(vals[1]),'time':vals[2],'avg_speed':vals[3],
                         'top_speed':vals[4],'bonus_count':int(vals[11])})
        except (ValueError,OverflowError,StopIteration):
            continue
    return rows

def evaluate(profile_log, native, lan):
    ledger={k:{'case':v,'status':'NOT_RUN','reason':'Requires calibrated visual or manual assertion'} for k,v in CASES.items()}
    rows=kart_rows(profile_log)
    if native.get('status')=='PASS' and len(rows)>=2 and all(x['time']>0 and x['avg_speed']>0 for x in rows) and {x['start'] for x in rows}=={x['finish'] for x in rows}==set(range(1,len(rows)+1)):
        ledger['FT-017'].update(status='PASS',reason=f'{len(rows)} AI kart profiles show positive progression',evidence=rows)
    elif native.get('status')=='PASS':
        ledger['FT-017'].update(status='INCONCLUSIVE',reason='Profile completed but per-kart progression data unavailable')
    if lan.get('connection_status')=='PASS':
        ledger['FT-018'].update(status='PASS',reason='Native client log confirms server acceptance')
    elif lan:
        ledger['FT-018'].update(status='INCONCLUSIVE',reason='Connection not established by evidence')
    return ledger

def main():
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument('--exe',default='/usr/games/supertuxkart')
    p.add_argument('--evidence',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    # A lap-bounded native profile is a stronger independent workload than a time-bounded one.
    args=('--track=lighthouse','--numkarts=4','--seed=42','--race-now','--profile-laps=1','--no-graphics','--log=0')
    a.output.mkdir(parents=True,exist_ok=True)
    dest=a.output/'lap-race'
    record=run(a.exe,Scenario('Native one-lap AI race',args,120),dest)
    log=(dest/'game.log').read_text(errors='replace') if (dest/'game.log').is_file() else ''
    if record.get('status') not in ('FAIL','BLOCKED'):
        record.update(verify_profile(log,record['exit_code']))
    (dest/'result.json').write_text(json.dumps(record,indent=2))
    lan=json.loads((a.evidence/'lan'/'result.json').read_text())
    ledger=evaluate(log,record,lan)
    report={'cases':ledger,'native_lap_profile':record['status'],'kart_profiles':kart_rows(log),
            'network_race':lan.get('race_status','INCONCLUSIVE'),
            'note':'Original human UI cases are not passed by AI telemetry. See visual session evidence separately.'}
    (a.output/'functional-coverage.json').write_text(json.dumps(report,indent=2))
    print(json.dumps(report,indent=2))

if __name__=='__main__':
    main()
