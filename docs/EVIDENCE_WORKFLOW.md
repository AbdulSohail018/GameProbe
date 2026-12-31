# Native gameplay evidence and control center

## Launch
Install UI dependencies, then run:
```bash
python -m pip install -r requirements-ui.txt
streamlit run dashboard.py --server.address 127.0.0.1
```
Open http://localhost:8501. The dashboard is a local desktop test controller; do not expose it publicly. Enter the installed game executable and select a test. Each run writes evidence under results/. The history shows verdicts, process CPU/RSS, and raw logs; the performance lab imports actual trace data; the gallery plays captured media.

## Hosted native tests
The Native game evidence workflow installs the distro game, runs a seeded 30-second AI profile, runs a rendered profile on isolated Xvfb and collects screenshots plus H.264 MP4, then attempts a private LAN AI race. Read individual verdicts in artifact JSON: a successful workflow upload does not imply all tests passed. Download native-game-evidence from the Actions run and extract its contents into results/. Video records the isolated display, including loading screens; inspect media before publishing. Hosted rendering is software (renderer.txt), not a physical GPU benchmark.

## Real GPU run on your workstation
1. Record game version, GPU/driver, resolution, graphics preset, refresh, power settings and capture method. Close other GPU workloads.
2. Start PresentMon capture using its supported CLI or UI for the installed version; filter the game process, select legacy CSV export, and use one swap chain.
3. On NVIDIA hardware, in a second terminal run:
```bash
python -m gameprobe.gpu --output results/gpu.csv --seconds 90
```
4. Run a native replay benchmark (STK 1.5) or deterministic rendered race with the same settings. Keep recording and benchmarking separate; capture overhead affects metrics.
5. Import both CSVs into Performance lab. Repeat at least three times. GPU CSV is device-wide, not per-process attribution. AMD/Intel require their vendor tools; no GPU data is manufactured if unavailable.

For a combined timed capture with the PresentMon 2.x console, launch the game and enter a repeatable rendered scene first, then run (use the full path to the downloaded console executable):
```powershell
python -m gameprobe.capture --presentmon "C:\Tools\PresentMon.exe" --process supertuxkart.exe --output results/gpu-run-01 --seconds 60
```
This creates raw frame CSV, optional NVIDIA telemetry, capture log and a budget verdict. Use a unique output directory for each repetition. Record GPU identity and verify hardware acceleration separately; a frame CSV alone cannot prove physical GPU rendering.

## Multiplayer
The LAN test starts a local server and a separate AI client, each with an isolated profile on Linux. It looks for game-native connection acceptance and race completion messages. It stops both processes when finished or timed out. Do not run on public servers; reserve UDP port 27691 on an isolated test host. This test does not validate reconnect, network impairment or player fairness.

Sources: [STK CLI](https://manpages.debian.org/bookworm/supertuxkart/supertuxkart.6.en.html), [STK networking](https://github.com/supertuxkart/stk-code/blob/master/NETWORKING.md), [PresentMon](https://github.com/GameTechDev/PresentMon).
