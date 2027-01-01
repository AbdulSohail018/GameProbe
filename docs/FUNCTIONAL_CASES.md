# Functional test matrix

[Latest reviewed execution results](FUNCTIONAL_EXECUTION.md) — see individual PASS / INCONCLUSIVE / NOT_RUN verdicts and links to captured evidence.

Run on an isolated local game profile using SuperTuxKart. Default status for every case is NOT_RUN until recorded. For each case retain video or screenshots, observed behavior, game version, OS, steps and verdict. Cases involving a network require a private server.

| ID | Preconditions | Steps | Expected |
|---|---|---|---|
| FT-001 | Game installed | Launch; wait for menu | Main menu visible; no crash |
| FT-002 | Main menu | Select single race; choose track and kart; start | Track loads and countdown completes |
| FT-003 | Race started | Hold accelerate for two seconds | Kart moves forward |
| FT-004 | Kart moving | Hold brake | Speed decreases |
| FT-005 | Kart moving | Steer left then right | Heading changes in respective directions |
| FT-006 | Kart beside wall | Drive into barrier | Kart does not cross barrier |
| FT-007 | Opponent nearby | Contact opponent at low speed | Collision response without persistent overlap |
| FT-008 | Item box ahead | Drive through item box | Item indicator appears |
| FT-009 | Item collected | Activate item | Item consumed and expected effect visible |
| FT-010 | Near finish line | Cross after completing lap | Lap increments once |
| FT-011 | Final lap | Finish race | Results display correct race outcome |
| FT-012 | Offline race | Pause | Simulation stops |
| FT-013 | Paused | Resume | Simulation continues |
| FT-014 | Race underway | Restart | Lap and race timer reset |
| FT-015 | Main menu | Change graphics preset and apply | Selected preset active |
| FT-016 | Settings saved | Close and reopen | Settings persist |
| FT-017 | Race with AI | Observe opponents | AI progresses around track |
| FT-018 | Private server | Connect client | Session joined |
| FT-019 | Private server | Interrupt then restore connection | Clear disconnect/reconnect behavior |
| FT-020 | Main menu | Exit through UI | Process closes cleanly |

Functional cases beyond the native smoke test require calibrated image templates or human observation. A screenshot match alone is insufficient to prove physics correctness.
