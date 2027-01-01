# GameProbe

**Automated game QA, performance benchmarking and regression analysis for independently developed PC games.**

[![Harness checks](https://github.com/AbdulSohail018/GameProbe/actions/workflows/tests.yml/badge.svg)](https://github.com/AbdulSohail018/GameProbe/actions/workflows/tests.yml) [![License](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

GameProbe is a standalone Python test harness, not a game. Its first target is [SuperTuxKart](https://supertuxkart.net/), an open-source 3D racing game. The goal is to reproduce a game QA engineer's workflow: define expected behavior, execute controlled tests, capture evidence, analyze performance and document regressions.

## Project status

The framework includes native race assertions, private LAN testing, media capture, a local interactive control center and physical GPU telemetry collection. See [native game evidence workflow](https://github.com/AbdulSohail018/GameProbe/actions/workflows/native-game.yml) for actual run evidence and the individual verdicts in its artifacts. Hosted rendering is software-based, not a physical GPU benchmark. Do not interpret native world-update statistics as displayed FPS.

## Verified real-game evidence

SuperTuxKart 1.4 was executed in GitHub Actions: headless and rendered AI profile completion passed. Two independent retests confirmed private LAN connection and race completion. The hosted renderer was llvmpipe, so a physical GPU benchmark is still blocked. [Detailed evidence report](docs/REAL_GAME_VALIDATION.md) · [Latest integrated run and media artifact](https://github.com/AbdulSohail018/GameProbe/actions/runs/53025258147).

The extended functional run executed a native one-lap race and recorded real keyboard interactions. [Reviewed case-by-case results](docs/FUNCTIONAL_EXECUTION.md) distinguish six verified passes, four inconclusive cases and ten not-yet-verified cases. [Extended execution and screenshots](https://github.com/AbdulSohail018/GameProbe/actions/runs/53208220836). The dedicated disconnect/reconnect test is separate from the already-passed full LAN race.

## Capabilities

| Area | Implementation | Boundary |
|---|---|---|
| Functional QA | 20 acceptance cases; keyboard/mouse steps and calibrated visual assertions | UI plans and image templates require local calibration |
| Process automation | Native launch, logs, timeouts, exit code, CPU/RSS sampling | Clean exit is not gameplay success |
| Performance | PresentMon legacy CSV import, FPS, slowest 1% FPS, p95/p99 and stutter | GPU counters require external capture |
| Stress | Repeated bounded scenarios, two-hour profile scenario | No endurance run claimed |
| Regression | Matched metadata, median FPS comparison, configurable budget | Minimum three runs per build |
| Reporting | Portable HTML evidence dashboard, defect template | No invented results |
| CI | Windows/Linux Python matrix, optional native game smoke | Hosted runners are not reference GPU hardware |

## Architecture

![GameProbe end-to-end architecture](docs/architecture.svg)

The UI, CLI and CI orchestrate native game execution, keyboard/mouse automation and isolated multiplayer. All process logs, visual assertions, native telemetry, frame traces and media flow into evidence analysis and reporting. The local dashboard and GitHub Actions artifacts present recorded verdicts; physical GPU capture requires a compatible workstation.

[Open architecture diagram](docs/architecture.svg)

## Interactive QA control center

### Recorded UI walkthrough

The following animation is a recording of the actual Streamlit dashboard populated with the three successful SuperTuxKart runs from [integrated native validation](https://github.com/AbdulSohail018/GameProbe/actions/runs/53025258147). It navigates the run history, execution controls, performance lab, media gallery and test plans.

[![GameProbe real dashboard walkthrough](https://raw.githubusercontent.com/AbdulSohail018/GameProbe/refs/heads/media/ui-demo/docs/media/dashboard.gif)](https://github.com/AbdulSohail018/GameProbe/blob/media/ui-demo/docs/media/dashboard.mp4)

**[Watch / download the full 1280 × 800 MP4](https://raw.githubusercontent.com/AbdulSohail018/GameProbe/refs/heads/media/ui-demo/docs/media/dashboard.mp4)** · [Recording workflow and original artifacts](https://github.com/AbdulSohail018/GameProbe/actions/runs/53208497999)

This UI walkthrough shows recorded software-rendered game evidence. It does not imply physical GPU benchmark completion.


```bash
python -m pip install -r requirements-ui.txt
streamlit run dashboard.py --server.address 127.0.0.1
```

Open http://localhost:8501. Five tabs provide run history, real test execution, performance analysis, screenshot/video gallery and test plans. No numbers appear until evidence exists.

- [Native evidence workflow and physical GPU capture guide](docs/EVIDENCE_WORKFLOW.md)
- [Native game workflow runs and downloadable evidence](https://github.com/AbdulSohail018/GameProbe/actions/workflows/native-game.yml)
- [UI smoke test](https://github.com/AbdulSohail018/GameProbe/actions/workflows/ui.yml)

## Quick start

Prerequisites: Python 3.11 or 3.12, Git, an official SuperTuxKart installation (target 1.5), and a desktop for rendered tests. Confirm options using your installed version's help before profile runs. Back up your settings or use a separate OS test profile.

```bash
git clone https://github.com/AbdulSohail018/GameProbe.git
cd GameProbe
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pytest -q
```

Optional UI dependencies: `python -m pip install -r requirements-gui.txt`.

### Execute the real game

```bash
python -m gameprobe --exe supertuxkart --scenario SMOKE-01
python -m gameprobe --exe supertuxkart --scenario AUTO-01
python -m gameprobe --exe supertuxkart --scenario PT-016
python -m gameprobe.suite --exe supertuxkart --scenario PT-001 --count 3
python -m gameprobe.reporting results report.html
```

On Windows use the full path to supertuxkart.exe in quotes. On Linux the distro executable may be /usr/games/supertuxkart. The report is a local HTML file. Each run creates a unique evidence directory. Exit codes: 0 PASS, 1 FAIL, 2 BLOCKED, 3 INCONCLUSIVE. Non-smoke process runs intentionally remain INCONCLUSIVE until gameplay or performance evidence is independently asserted.

### Functional testing

See [20 functional cases](docs/FUNCTIONAL_CASES.md). Capture a reference template from a known correct game state at your test resolution; place the game in the foreground and calibrate keys/coordinates. Only use automation in offline games or private authorized sessions. PyAutoGUI's corner fail-safe remains enabled.

```python
from gameprobe.desktop import execute_steps
plan = [
    {"action": "wait", "seconds": 2},
    {"action": "assert_image", "template": "templates/main_menu.png"},
]
print(execute_steps(plan, "results/menu-check"))
```

This example assumes you have already launched the game and captured the template. Add calibrated inputs and assertion steps for each case; a template match proves visual similarity, not physical correctness.

### Performance analysis

Capture a single process/swap chain with [PresentMon](https://github.com/GameTechDev/PresentMon), using a legacy CSV export with Application, ProcessID, SwapChainAddress and MsBetweenPresents fields. Keep VSync, graphics preset, resolution and hardware fixed.

```python
from gameprobe.performance import read_presentmon, assess
metrics = read_presentmon("capture.csv", "supertuxkart.exe", warmup_seconds=5)
print(metrics, assess(metrics))
```

Average FPS = 1000 / mean frame interval in milliseconds. Slowest 1% FPS = 1000 / mean of the slowest 1% of intervals. Percentiles use nearest rank. These are present intervals, not necessarily displayed frames. Default targets: 60 FPS, 45 slowest 1% FPS and p95 <= 25 ms. These are proposed budgets, not official game requirements.

Use gameprobe.regression.compare with two dictionaries containing game_version_family, scenario, hardware, driver, resolution, preset, capture_method and fps_runs. The default gate flags more than 10% median FPS loss; three repeated runs per build are required.

## Test plan and evidence

- [QA strategy and measurement protocol](docs/TEST_STRATEGY.md)
- [Functional acceptance cases](docs/FUNCTIONAL_CASES.md)
- [Performance and stability cases](docs/PERFORMANCE_CASES.md)
- [Defect reporting template](.github/ISSUE_TEMPLATE/game_defect.md)

Each execution produces result.json and, when launch succeeds, game.log. UI plans produce screenshots and functional.json. Record hardware and graphics settings with each benchmark. Do not publish private logs or captured personal information.

| Verdict | Meaning |
|---|---|
| PASS | A stated assertion is supported by evidence |
| FAIL | An assertion or performance budget is violated |
| BLOCKED | Prerequisite missing |
| INCONCLUSIVE | Insufficient evidence |
| NOT_RUN | Planned but not executed |

## Repository layout

```text
gameprobe/            Runner, scenarios, UI, metrics, regression, reporting
tests/                Harness tests with synthetic fixtures
docs/                 Test strategy and acceptance cases
.github/workflows/    Cross-platform automated checks and native smoke job
.github/ISSUE_TEMPLATE/ Reproducible defect report
```

## Engineering workflow

Feature branches contain focused conventional commits. Pull requests describe scope, validation and limitations. Merge commits preserve the history. See [pull requests](https://github.com/AbdulSohail018/GameProbe/pulls?q=is%3Apr) and [Actions](https://github.com/AbdulSohail018/GameProbe/actions). Contributions should include tests and explicit evidence status.

## Remaining hardware and extended validation milestones

1. Inspect native workflow evidence, then repeat on a reference workstation.
2. Capture UI templates and execute calibrated functional scenarios.
3. Collect at least three real rendered captures per preset on fixed hardware.
4. Execute soak and private network scenarios, and document observed defects only.
5. Publish reviewed gameplay artifacts and physical GPU benchmark reports; add another independent game adapter.

## License and attribution

GameProbe is MIT-licensed. SuperTuxKart and its assets are not bundled and retain their own licenses. GameProbe is an independent project, not affiliated with the game developers or PresentMon.
