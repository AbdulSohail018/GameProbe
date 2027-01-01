"""Local-only API. Read-only unless an operator token is explicitly set."""
import asyncio
import hmac
import os
from pathlib import Path
from fastapi import FastAPI,HTTPException,Header,WebSocket,WebSocketDisconnect
from pydantic import BaseModel
from . import store

def create_app(db=None,token=None):
    db=db or os.environ.get('GAMEPROBE_DB','results/gameprobe.db')
    token=token if token is not None else os.environ.get('GAMEPROBE_TOKEN')
    store.initialize(db)
    app=FastAPI(title='GameProbe local control API')
    def authorize(value):
        if not token or not value or not hmac.compare_digest(value,token):
            raise HTTPException(403,'Local write operations require operator token')
    class Request(BaseModel):
        scenario:str
    @app.get('/api/health')
    def health():return {'status':'ok','write_enabled':bool(token)}
    @app.get('/api/jobs')
    def jobs():return store.recent(db)
    @app.get('/api/jobs/{job}')
    def detail(job:str):
        r=store.get(db,job)
        if not r:raise HTTPException(404,'Unknown job')
        return r
    @app.post('/api/jobs',status_code=201)
    def submit(body:Request,x_gameprobe_token:str|None=Header(None)):
        authorize(x_gameprobe_token)
        try:return {'id':store.enqueue(db,body.scenario)}
        except ValueError:raise HTTPException(422,'Unknown scenario')
    @app.post('/api/jobs/{job}/cancel')
    def cancel(job:str,x_gameprobe_token:str|None=Header(None)):
        authorize(x_gameprobe_token)
        r=store.cancel(db,job)
        if not r:raise HTTPException(404,'Unknown job')
        return r
    @app.get('/api/jobs/{job}/telemetry')
    def telemetry(job:str,after:int=-1):
        if not store.get(db,job):raise HTTPException(404,'Unknown job')
        return store.samples(db,job,after)
    @app.websocket('/ws/jobs/{job}')
    async def stream(ws:WebSocket,job:str):
        # Restrict browser WebSocket origins to the local frontend.
        origin=ws.headers.get('origin','')
        if origin not in ('http://localhost:5173','http://127.0.0.1:5173','http://localhost:8000','http://127.0.0.1:8000'):
            await ws.close(code=1008);return
        await ws.accept();seq=-1
        try:
            while True:
                r=store.get(db,job)
                if not r:await ws.close(code=1008);return
                data=store.samples(db,job,seq)
                if data:seq=data[-1]['seq']
                await ws.send_json({'job':r,'samples':data})
                if r['state'] in ('FINISHED','CANCELLED','ERROR') and len(data)<500:
                    await ws.close();return
                await asyncio.sleep(1)
        except WebSocketDisconnect:return
    return app
app=create_app()
