# React local control center
Use three terminals from repository root:

1. Install `python -m pip install -r requirements-service.txt`. Set GAMEPROBE_TOKEN to a locally generated secret and run `python -m uvicorn gameprobe.api:app --host 127.0.0.1 --port 8000`.
2. Set GAMEPROBE_EXECUTABLE to your installed SuperTuxKart executable and run `python -m gameprobe.worker`.
3. Run `cd web && npm install && npm run dev`, then open http://127.0.0.1:5173.

The worker uses a persistent SQLite queue, bounded subprocess execution and cancellation. The API defaults to read-only without a token. Keep both services loopback-only. The frontend uses a WebSocket for actual process-tree RSS samples and local job status. The public frontend does not contain the worker or API and can only show historical evidence.

Known production limitations: single host, no distributed recovery/leases after worker crashes, no remote authentication or multi-tenant isolation, no dependency lockfile yet, no hardware scheduler. Do not expose the local API to the Internet. The existing Streamlit interface remains supported.
