#!/usr/bin/env bash
# Execute input sequences on a dedicated display. Screenshots are review evidence,
# not automatic proof that the expected behavior occurred.
set -euo pipefail
export DISPLAY=:98 LIBGL_ALWAYS_SOFTWARE=1 ALSOFT_DRIVERS=null
root="$(realpath "$1")"
mkdir -p "$root"/visual "$root"/profile
export HOME="$root/profile" XDG_CONFIG_HOME="$root/profile/config" XDG_DATA_HOME="$root/profile/data"
Xvfb :98 -screen 0 1280x720x24 -nolisten tcp >"$root/visual/xvfb.log" 2>&1 &
xp=$!
gp=''
cleanup(){ if [[ -n "$gp" ]]; then kill "$gp" 2>/dev/null || true; wait "$gp" 2>/dev/null || true; fi; kill "$xp" 2>/dev/null || true; }
trap cleanup EXIT
for i in {1..30}; do xdpyinfo >/dev/null 2>&1 && break; sleep 1; done
snap(){ ffmpeg -nostdin -hide_banner -loglevel error -f x11grab -video_size 1280x720 -i :98.0 -frames:v 1 -y "$root/visual/$1.png"; }
# Launch the normal menu first; record the displayed state without guessing its meaning.
supertuxkart --windowed --screensize=1280x720 --log=0 >"$root/visual/menu.log" 2>&1 &
gp=$!
sleep 18
snap FT-001-launch
xdotool key Escape
sleep 2
snap FT-020-exit-attempt
kill "$gp" 2>/dev/null || true; wait "$gp" 2>/dev/null || true; gp=''
# Native quick race with real human input rather than profile-controlled AI.
supertuxkart --track=lighthouse --kart=tux --numkarts=4 --race-now --windowed --screensize=1280x720 --log=0 >"$root/visual/race.log" 2>&1 &
gp=$!
sleep 25
snap FT-002-race-launch
xdotool keydown Up; sleep 6; snap FT-003-accelerate; xdotool keyup Up
xdotool keydown Down; sleep 3; snap FT-004-brake; xdotool keyup Down
xdotool keydown Up keydown Left; sleep 4; snap FT-005-left; xdotool keyup Left keyup Up
xdotool keydown Up keydown Right; sleep 4; snap FT-005-right; xdotool keyup Right keyup Up
xdotool key Escape; sleep 2; snap FT-012-pause
sleep 3; snap FT-012-paused-later
xdotool key Escape; sleep 3; snap FT-013-resume
printf '%s\n' 'Input sequences executed; inspect screenshot pairs, game state and logs before assigning functional verdicts.' >"$root/visual/README.txt"
