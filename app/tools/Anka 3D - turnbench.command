#!/bin/bash
# Anka 3D - turnbench (2026-12-03) - double-click. No brain, no Gemini, no cost. About 6 minutes.
# Starts Pollen's simulator (no windows), then asks his body for turns of 10-90 degrees both ways - first the turn as it
# is now, then with TURN_FIT (--turn-fit) - and compares with the simulator's truth. Stops the simulator at the end.
# Results: test_logs/turnbench_<time>_now.csv, ..._turnfit.csv and test_logs/turnbench_summary.txt.
cd "$(dirname "$0")/.." || exit 1
PYTHON="$HOME/anka-env/bin/python"
POLLEN="$HOME/Pollen/microduck"
RL="$HOME/Pollen/microduck_rl"
POLICY="$HOME/.cache/duck-sim/policies/current/velstand.onnx"
SOCK="${DUCK_SIM_STATE:-$HOME/.cache/duck-sim}/duck-a.sock"
echo "🏠 Building Anka's room..."
"$PYTHON" ankasim/make_scene.py --rl "$RL" --robot allcollisions || { read -r -p "Press Enter..."; exit 1; }
echo "🦆 Starting the simulator..."
export DUCK_SIM_VIEWER=0
"$POLLEN/scripts/duck-sim" down >/dev/null 2>&1
export DUCK_SIM_SCENE="$(pwd)/ankasim/scene/anka_room.xml"
export DUCK_SIM_CAMERAS=a
"$POLLEN/scripts/duck-sim"
for i in $(seq 1 360); do [ -S "$SOCK" ] && break; sleep 0.5; done
[ -S "$SOCK" ] || { echo "❌ The simulator did not come up."; read -r -p "Press Enter..."; exit 1; }
sleep 1
OK=0
for i in $(seq 1 30); do
    if "$POLLEN/scripts/duck-sim" ctl policy load walk "$POLICY" 2>/dev/null; then OK=1; break; fi
    sleep 1
done
[ $OK -eq 1 ] || { echo "❌ Could not load the walking policy."; read -r -p "Press Enter..."; exit 1; }
sleep 2
echo; echo "================ the turn as it is now ================"
"$PYTHON" ankasim/turnbench.py --no-turn-fit   # (2026-12-03 15:00: TURN_FIT + TURN_CORRECT are default - this arm = the old turn)
sleep 3
echo; echo "================ with TURN_FIT ================"
"$PYTHON" ankasim/turnbench.py --no-turn-correct   # TURN_FIT v2 without the correction step
"$POLLEN/scripts/duck-sim" down >/dev/null 2>&1
echo; echo "✅ turnbench done $(date +%H:%M) – the results are in test_logs/"
read -r -p "Press Enter to close this window..."
