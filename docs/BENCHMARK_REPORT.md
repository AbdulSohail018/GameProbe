# Measured game execution report

Source: [integrated SuperTuxKart native run 53025258147](https://github.com/AbdulSohail018/GameProbe/actions/runs/53025258147/artifacts/18354753282). These are measured process samples, not illustrative metrics.

| Scenario | Verdict | Process elapsed | Samples | Mean sampled CPU | Peak sampled RSS |
|---|---|---:|---:|---:|---:|
| Headless AI profile | PASS | 0.501 s | 2 | 31.95% | 42.25 MiB |
| Rendered AI profile, 720p | PASS | 73.439 s | 293 | 332.26% | 657.01 MiB |
| Private LAN race | PASS | Not collected | 0 | Not collected | Not collected |

Both profiles used lighthouse, four karts and seed 42. The configured 30 seconds are simulated game time, not wall time. The rendered profile used Mesa llvmpipe software rendering. Native reported update rates were 19796.701172 and 50.678146 respectively; neither is independently measured displayed FPS. CPU percentages may exceed 100% on multicore processes. Two headless samples are too sparse for reliable resource comparison. These single runs do not establish a hardware or build regression. No physical GPU measurement is claimed.

Reproduction: download the artifact and run the summary command below on its extracted directory:
```bash
python scripts/benchmark_report.py results
```

Additional evidence: [strict native gate passed](https://github.com/AbdulSohail018/GameProbe/actions/runs/53209654243), [OpenArena and Luanti smoke passed](https://github.com/AbdulSohail018/GameProbe/actions/runs/53210424922), [real-frame comparison](https://github.com/AbdulSohail018/GameProbe/actions/runs/53209940125). The visual comparison detected 42.94% changed pixels across two different gameplay times; this is sensitivity evidence, not a game regression.

## Private multiplayer reliability

[Verified native run](https://github.com/AbdulSohail018/GameProbe/actions/runs/53241928451) · [Raw evidence artifact](https://github.com/AbdulSohail018/GameProbe/actions/runs/53241928451/artifacts/18442168568).

| Scenario | Observed result |
|---|---|
| Concurrent independent clients | PASS — 2/2 connected and completed |
| Client restart (FT-019) | PASS — first acceptance, peer removal, replacement acceptance, healthy server |
| Isolated impaired network (40 ms delay, 10 ms jitter, 1% configured loss) | PASS — 2/2 connected and completed |
| Strict final gate | PASS |

These are scenario verdicts, not measurements of actual RTT or packet loss rate. The client restart case does not establish all forms of transient link recovery.
