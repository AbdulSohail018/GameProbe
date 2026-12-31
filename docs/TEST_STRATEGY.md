# Test strategy

Target: official SuperTuxKart 1.5, independently developed and not bundled. Use an isolated local profile, offline races or a private server. Do not automate public multiplayer.

## Test layers
- Harness unit tests: synthetic fixtures and process outcomes; never evidence of game correctness.
- Native game smoke: execute --version and verify output.
- AI profile runs: collect process CPU/RSS and console logs; clean exit alone is INCONCLUSIVE for gameplay.
- Manual functional cases: execute steps, capture screenshot/video/log, record observed behavior.
- Performance: native replay benchmark and imported PresentMon trace; compare same hardware, settings, game build, scenario and capture method.

## Verdicts
PASS: explicit assertion supported by evidence. FAIL: assertion or agreed budget violated. BLOCKED: prerequisite missing. INCONCLUSIVE: evidence cannot establish outcome. NOT_RUN: planned only.

## Benchmark protocol
Record OS, CPU, GPU/driver, RAM, display refresh, VSync, resolution, graphics preset, game version and capture window. Warm up, then collect at least three repeated runs per setting. Use a fixed seed or native replay. Keep thermal/power settings stable. Report median and dispersion, not only best run. Separate headless simulation from rendered tests.

## Release criteria (proposed, not official game requirements)
Average present FPS >= 60, slowest 1% mean equivalent FPS >= 45, p95 interval <= 25 ms on reference hardware. Investigate >10% average FPS regression. Any crash or critical functional failure blocks release. Missing evidence must not become a pass.

## Sources
- https://github.com/supertuxkart/stk-code/blob/master/src/main.cpp
- https://blog.supertuxkart.net/2024/07/
- https://github.com/GameTechDev/PresentMon
