# Advanced profiling
Use `python -m gameprobe.profiling --pid <PID> --seconds 60 --output results/thread-profile.json` while running a game. The sampler measures per-thread CPU time deltas and RSS. It does not measure stack attribution or prove a leak.

The existing Windows capture command uses PresentMon and optional NVIDIA device counters. The new frame analysis adds median, 0.1% low, dispersion and stutter rate. For useful 0.1% lows use long traces and report tail sample count. Diagnostic hints are hypotheses; validate with controlled experiments.

Physical GPU data is still not available on hosted llvmpipe runners. No hardware benchmark result is claimed.
