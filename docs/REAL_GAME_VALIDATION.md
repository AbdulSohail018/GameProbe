# Real game validation — SuperTuxKart 1.4

**Run:** December 31, 2026 • GitHub Actions Ubuntu 24.04 • [workflow 53024398062](https://github.com/AbdulSohail018/GameProbe/actions/runs/53024398062)

[Download original logs, screenshots, video and reports (artifact 18353338559)](https://github.com/AbdulSohail018/GameProbe/actions/runs/53024398062/artifacts/18353338559). GitHub retention is 30 days for this artifact; rerun Native game evidence to reproduce it.

| Assertion | Observed | Verdict |
|---|---|---|
| Seeded headless AI race | Game reached profile completion and emitted positive statistics | PASS |
| Rendered AI race | Game reached profile completion; screenshot shows racing HUD and karts | PASS |
| Private localhost multiplayer connection | Client log confirms server acceptance; server registered three AI player profiles | PASS (log review) |
| Multiplayer race completion | Initial run did not observe completion; server rejected client start-selection request | INCONCLUSIVE |
| Physical GPU benchmark | Mesa llvmpipe; GLX explicitly reported no acceleration | BLOCKED |

The initial machine-readable LAN result was INCONCLUSIVE and incorrectly omitted the connection confirmation, which was present in the flushed client log. A follow-up change enables ownerless selection and evaluates the final flushed log; the retest below confirms the full race passes.

## Retest — successful on two separate executions

The ownerless server and final-log parsing fix was validated in [retest 53025090197](https://github.com/AbdulSohail018/GameProbe/actions/runs/53025090197) and [integrated main run 53025258147](https://github.com/AbdulSohail018/GameProbe/actions/runs/53025258147). Both logs report headless PASS, rendered PASS and private LAN PASS (connection_status PASS, race_status PASS). The initial inconclusive result above is preserved as historical evidence, not current status.

[Download integrated run artifacts](https://github.com/AbdulSohail018/GameProbe/actions/runs/53025258147/artifacts/18354753282).

## Media

The original artifact contains 12 PNG captures and a 1280 × 720 H.264 recording (69.2 seconds, 47,067,227 bytes). Frame 5 was visually inspected and shows real SuperTuxKart race action. The recording includes setup and gameplay; recording duration is not the configured profile duration.

## Benchmark interpretation

The hosted renderer is Mesa llvmpipe (LLVM 20.1.2), not a dedicated physical GPU. No physical GPU frame-time, utilization, VRAM or hardware performance regression measurement is claimed. Native simulation update statistics are not equivalent to displayed FPS. See [physical workstation capture procedure](EVIDENCE_WORKFLOW.md) for PresentMon and optional NVIDIA capture. Run at least three matched repetitions for a comparative hardware benchmark.

## Reproduce

Run the Native game evidence workflow or use the local QA control center. Preserve the environment, renderer, raw game logs, result JSON and video. The source game is independent and its assets are not bundled in GameProbe.

The gameplay passes establish native seeded AI profile completion, not coverage of all 20 functional acceptance cases. Extended manual and template-calibrated assertions remain separate.
