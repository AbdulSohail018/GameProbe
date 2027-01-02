# Extended functional execution — January 1, 2027

**Target:** SuperTuxKart 1.4, Ubuntu 24.04, Xvfb software renderer, isolated game profile.

- [Native one-lap and real keyboard session](https://github.com/AbdulSohail018/GameProbe/actions/runs/53208220836)
- [Download screenshots, input-session logs and native coverage JSON](https://github.com/AbdulSohail018/GameProbe/actions/runs/53208220836/artifacts/18429445526)
- [Integrated full LAN race PASS](https://github.com/AbdulSohail018/GameProbe/actions/runs/53025258147)

The table combines automated assertions with manual review of actual screenshots. PASS is scoped to the observable acceptance criterion. A scripted action alone is not a pass; partial setup or insufficient observation is INCONCLUSIVE. The original CI JSON contains automated verdicts only, and is retained unchanged. An observed STK 1.4 telemetry column variation was corrected in the parser and covered by a regression test.

| ID | Verdict | Observed evidence / remaining assertion |
|---|---|---|
| FT-001 | INCONCLUSIVE | Startup privacy dialog and user setup screen captured; main menu not reached. |
| FT-002 | INCONCLUSIVE | Real quick race loads and countdown finishes; full menu navigation not exercised. |
| FT-003 | PASS (visual) | Before/after screenshots show acceleration from stationary state, progress past the starting line, and increased speed indicator after Up input. |
| FT-004 | PASS (visual) | After Down input, visible speed indicator decreases to empty. |
| FT-005 | INCONCLUSIVE | Left/right inputs and screenshots captured; directional response not independently isolated from collision/track effects. |
| FT-006 | NOT_RUN | Barrier crossing assertion still needs controlled fixture. |
| FT-007 | NOT_RUN | Controlled opponent impact and overlap assertion needed. |
| FT-008 | NOT_RUN | AI bonus collection observed in native logs, but player pickup assertion not executed. |
| FT-009 | NOT_RUN | Player item activation and corresponding effect not independently asserted. |
| FT-010 | NOT_RUN | Native one-lap race completed; human-visible counter increment not verified. |
| FT-011 | NOT_RUN | Native AI and LAN finish confirmed; results UI correctness not verified. |
| FT-012 | PASS (visual) | Pause overlay and stable background captured across three-second interval. |
| FT-013 | PASS (visual) | Escape dismisses pause overlay; race HUD reappears and timer advances. |
| FT-014 | NOT_RUN | Restart action and state reset not verified. |
| FT-015 | NOT_RUN | Settings selection/application not verified. |
| FT-016 | NOT_RUN | Settings persistence across restart not verified. |
| FT-017 | PASS (native logs) | One-lap profile completed; four kart rows show positive average speed and distinct valid finishing positions. |
| FT-018 | PASS (native logs) | Integrated LAN run confirms accepted connection and server-reported race completion. |
| FT-019 | PASS | Native client restart: first client accepted, peer removed, replacement accepted in order; server healthy. [Run and logs](https://github.com/AbdulSohail018/GameProbe/actions/runs/53241928451). |
| FT-020 | INCONCLUSIVE | User setup screen with Exit game button captured; session was stopped by harness, not UI. |

Current reviewed coverage: **7 PASS, 4 INCONCLUSIVE, 9 NOT_RUN**. No confirmed product defect; do not treat insufficient test evidence as a game failure. This is not a claim of complete functional coverage.

Physical GPU tests remain blocked in the hosted environment; do not infer hardware frame performance from native simulation update rates.
