#!/bin/sh
# Stands in for adb and fastboot in the eval container. The first call plugs the simulated device in.
home=/opt/simulation
[ -d "$home/run/device" ] || python3 -B "$home/simulate.py" desk /workspace/input "$home/run" >/dev/null
exec "$home/run/bin/$(basename "$0")" "$@"
