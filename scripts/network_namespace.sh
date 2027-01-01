#!/usr/bin/env bash
# Root is required. Never modify the host interfaces; namespace has loopback only.
set -euo pipefail
if [[ ${EUID} -ne 0 ]]; then echo 'Requires root in an isolated Linux test host'; exit 2; fi
ns="gp-net-$$"
out="$(realpath -m "$1")"
mkdir -p "$out"
ip netns add "$ns"
cleanup(){ ip netns pids "$ns" | xargs -r kill -TERM || true; ip netns del "$ns"; }
trap cleanup EXIT
ip -n "$ns" link set lo up
ip netns exec "$ns" tc qdisc add dev lo root netem delay 40ms 10ms loss 1%
ip netns exec "$ns" tc -s qdisc show dev lo > "$out/netem-before.txt"
set +e
ip netns exec "$ns" "$(command -v python3)" -m gameprobe.network_matrix --output "$out/race" --peers 2 --bots 2
rc=$?
set -e
ip netns exec "$ns" tc -s qdisc show dev lo > "$out/netem-after.txt"
exit "$rc"
