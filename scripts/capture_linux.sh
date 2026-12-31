#!/usr/bin/env bash
# Use only a dedicated test X display, never a personal desktop.
set -euo pipefail
export DISPLAY=:99
mkdir -p results/media
Xvfb :99 -screen 0 1280x720x24 -nolisten tcp >results/media/xvfb.log 2>&1 &
xpid=$!
capture_pid=
cleanup() {
  if [[ -n "$capture_pid" ]]; then kill -INT "$capture_pid" 2>/dev/null || true; wait "$capture_pid" || true; fi
  kill "$xpid" 2>/dev/null || true
}
trap cleanup EXIT
for i in {1..30}; do if xdpyinfo >/dev/null 2>&1; then break; fi; sleep 1; done
xdpyinfo >/dev/null
glxinfo -B >results/media/renderer.txt
ffmpeg -nostdin -hide_banner -loglevel warning -f x11grab -video_size 1280x720 -framerate 20 -i :99.0 -c:v libx264 -preset ultrafast -pix_fmt yuv420p -y results/media/gameplay.mp4 >results/media/capture.log 2>&1 &
capture_pid=$!
python -m gameprobe.native --exe "${1:-/usr/games/supertuxkart}" --output results/rendered --rendered &
gamepid=$!
for i in {1..12}; do
  sleep 5
  if ! kill -0 "$gamepid" 2>/dev/null; then break; fi
  ffmpeg -nostdin -hide_banner -loglevel error -f x11grab -video_size 1280x720 -i :99.0 -frames:v 1 -y "results/media/frame-$i.png" || true
done
wait "$gamepid"
