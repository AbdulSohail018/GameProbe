# Performance and stability matrix

All game results initially NOT_RUN. Budgets are proposed portfolio targets, not developer requirements.

| ID | Scenario | Evidence / acceptance |
|---|---|---|
| PT-001 | 1080p replay | >=60 average present FPS |
| PT-002 | High preset replay | >=45 slowest 1% equivalent FPS |
| PT-003 | Frame pacing | p95 <=25 ms |
| PT-004 | Track load | Measure menu selection to countdown; <=15 s on reference machine |
| PT-005 | CPU pressure | CPU trace, identify main-thread stalls with external profiler |
| PT-006 | GPU pressure | GPU trace; no crashes or corruption |
| PT-007 | Memory | RSS time series; investigate sustained upward trend |
| PT-008 | Maximum supported racers | Confirm race progression and clean finish |
| PT-009 | Two-hour soak | No crashes/freezes; verify continued progress |
| PT-010 | Eight-hour soak | No unexplained progressive degradation |
| PT-011 | Resolution comparison | 720p vs 1080p vs 1440p on same hardware |
| PT-012 | Private multiplayer latency | Record RTT and observed behavior |
| PT-013 | Private network impairment | Record controlled loss and recovery |
| PT-014 | Version comparison | Investigate >10% median FPS regression |
| PT-015 | Repeated track loads | Observe RSS after equivalent idle checkpoints |
| PT-016 | Native replay benchmark | Save game-generated benchmark output |

The repeat runner supports process executions only; RSS growth across process restarts does not establish an in-process leak. Network and long-duration functional checks require a calibrated environment and independent progress observation. Capture GPU telemetry externally; CPU/RSS sampling is not GPU profiling.
