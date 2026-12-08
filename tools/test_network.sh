#!/usr/bin/env bash
set -euo pipefail
# Intended for a disposable Linux CI runner with sudo and iproute2.
PYTHON="$(command -v python)"
ROOT="$(pwd)"
LOG="$(mktemp)"
HOST_PID=""
cleanup() {
  if [[ -n "$HOST_PID" ]]; then
    sudo ip netns pids lp-host | xargs -r sudo kill 2>/dev/null || true
    wait "$HOST_PID" 2>/dev/null || true
  fi
  sudo ip netns del lp-host 2>/dev/null || true
  sudo ip netns del lp-client 2>/dev/null || true
  rm -f "$LOG"
}
trap cleanup EXIT
sudo ip netns add lp-host
sudo ip netns add lp-client
sudo ip link add lp-h type veth peer name lp-c
sudo ip link set lp-h netns lp-host
sudo ip link set lp-c netns lp-client
sudo ip -n lp-host addr add 100.64.42.1/24 dev lp-h
sudo ip -n lp-client addr add 100.64.42.2/24 dev lp-c
sudo ip -n lp-host link set lp-h up
sudo ip -n lp-client link set lp-c up
sudo ip -n lp-host link set lo up
sudo ip -n lp-client link set lo up
sudo ip netns exec lp-host env PYTHONPATH="$ROOT" "$PYTHON" tools/network_probe.py host --output "$LOG" &
HOST_PID=$!
# Wait for the process to start without opening an unauthenticated connection.
for i in $(seq 1 50); do
  if sudo ip netns exec lp-host ss -lnt | grep -q ':48123'; then break; fi
  sleep .1
done
sudo ip netns exec lp-client env PYTHONPATH="$ROOT" "$PYTHON" tools/network_probe.py client
PYTHONPATH="$ROOT" "$PYTHON" tools/network_probe.py verify --output "$LOG"
