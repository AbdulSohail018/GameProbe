# Multi-game adapters
SuperTuxKart retains the existing race/functional adapter. OpenArena verifies an actual local Quake-style UDP info response. Luanti (Minetest on Ubuntu 24.04) verifies a native server listening log with an installed Minetest Game. These are server smoke checks, not player gameplay or frame-rate benchmarks.

Install the corresponding packages and run `python -m gameprobe.adapters openarena --output results/oa` or `python -m gameprobe.adapters luanti --output results/luanti`. Both bind loopback, use temporary profiles, and terminate the process after a bounded readiness check. Do not point this suite at external servers.

CLI references: https://manpages.ubuntu.com/manpages/jammy/man6/openarena-server.6.html and https://wiki.minetest.org/index.php?title=Command_line.
