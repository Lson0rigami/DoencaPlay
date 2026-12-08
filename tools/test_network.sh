#!/usr/bin/env bash
set -euo pipefail
# Intended for a disposable Linux CI runner with sudo and iproute2.
PYTHON="$(command -v python)"
ROOT="$(pwd)"
LOG="$(mktemp)"
HOST_PID=""
cleanup() {
  if [[ -n "$HOST_PID" ]]; then
    sudo ip netns pids dp-host | xargs -r sudo kill 2>/dev/null || true
    wait "$HOST_PID" 2>/dev/null || true
  fi
  sudo ip netns del dp-host 2>/dev/null || true
  sudo ip netns del dp-client 2>/dev/null || true
  rm -f "$LOG"
}
trap cleanup EXIT
sudo ip netns add dp-host
sudo ip netns add dp-client
sudo ip link add dp-h type veth peer name dp-c
sudo ip link set dp-h netns dp-host
sudo ip link set dp-c netns dp-client
sudo ip -n dp-host addr add 100.64.42.1/24 dev dp-h
sudo ip -n dp-client addr add 100.64.42.2/24 dev dp-c
sudo ip -n dp-host link set dp-h up
sudo ip -n dp-client link set dp-c up
sudo ip -n dp-host link set lo up
sudo ip -n dp-client link set lo up
sudo ip netns exec dp-host env PYTHONPATH="$ROOT" "$PYTHON" tools/network_probe.py host --output "$LOG" &
HOST_PID=$!
# Wait for the process to start without opening an unauthenticated connection.
for i in $(seq 1 50); do
  if sudo ip netns exec dp-host ss -lnt | grep -q ':48123'; then break; fi
  sleep .1
done
sudo ip netns exec dp-client env PYTHONPATH="$ROOT" "$PYTHON" tools/network_probe.py client
PYTHONPATH="$ROOT" "$PYTHON" tools/network_probe.py verify --output "$LOG"
