"""Versioned SQLite job/evidence store for local controller."""
import json
import sqlite3
import time
from pathlib import Path
from uuid import uuid4
from contextlib import contextmanager

SCENARIOS={'native','rendered','lan'}
@contextmanager
def connection(path):
    c=sqlite3.connect(path,timeout=10)
    c.row_factory=sqlite3.Row
    try:
        c.execute('PRAGMA busy_timeout=10000')
        with c:yield c
    finally:c.close()

def initialize(path):
    Path(path).parent.mkdir(parents=True,exist_ok=True)
    with connection(path) as c:
        c.execute('PRAGMA journal_mode=WAL')
        version=c.execute('PRAGMA user_version').fetchone()[0]
        if version not in (0,1):raise ValueError('Unsupported database schema version')
        c.execute("""CREATE TABLE IF NOT EXISTS jobs(
             id TEXT PRIMARY KEY, scenario TEXT NOT NULL, state TEXT NOT NULL,
             created REAL NOT NULL, updated REAL NOT NULL, verdict TEXT,
             detail TEXT, cancel INTEGER NOT NULL DEFAULT 0)""")
        c.execute("""CREATE TABLE IF NOT EXISTS telemetry(
             job_id TEXT NOT NULL, seq INTEGER NOT NULL, payload TEXT NOT NULL,
             PRIMARY KEY(job_id,seq))""")
        c.execute('PRAGMA user_version=1')

def enqueue(path,scenario):
    if scenario not in SCENARIOS:raise ValueError('Unknown scenario')
    job=uuid4().hex;now=time.time()
    with connection(path) as c:
        c.execute('INSERT INTO jobs(id,scenario,state,created,updated) VALUES(?,?,?,?,?)',(job,scenario,'QUEUED',now,now))
    return job

def claim(path):
    with connection(path) as c:
        c.execute('BEGIN IMMEDIATE')
        row=c.execute("SELECT * FROM jobs WHERE state='QUEUED' ORDER BY created LIMIT 1").fetchone()
        if row:
            c.execute("UPDATE jobs SET state='RUNNING',updated=? WHERE id=?",(time.time(),row['id']))
            return dict(row)
    return None

def get(path,job):
    with connection(path) as c:
        r=c.execute('SELECT * FROM jobs WHERE id=?',(job,)).fetchone()
    return dict(r) if r else None

def recent(path,limit=100):
    with connection(path) as c:
        return [dict(r) for r in c.execute('SELECT * FROM jobs ORDER BY created DESC LIMIT ?',(min(100,max(1,limit)),))]

def cancel(path,job):
    with connection(path) as c:
        c.execute("""UPDATE jobs SET cancel=1,updated=?,state=CASE WHEN state='QUEUED' THEN 'CANCELLED' ELSE state END
                     WHERE id=? AND state IN ('QUEUED','RUNNING')""",(time.time(),job))
    return get(path,job)

def finish(path,job,state,verdict,detail):
    if state not in ('FINISHED','CANCELLED','ERROR'):raise ValueError('Invalid terminal state')
    with connection(path) as c:
        c.execute("UPDATE jobs SET state=?,verdict=?,detail=?,updated=? WHERE id=? AND state='RUNNING'",
                 (state,verdict,detail,time.time(),job))

def sample(path,job,seq,payload):
    with connection(path) as c:
        c.execute('INSERT INTO telemetry VALUES(?,?,?)',(job,seq,json.dumps(payload)))

def samples(path,job,after=-1):
    with connection(path) as c:
        return [{'seq':r['seq'],**json.loads(r['payload'])} for r in c.execute(
            'SELECT seq,payload FROM telemetry WHERE job_id=? AND seq>? ORDER BY seq LIMIT 500',(job,after))]
