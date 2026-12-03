#!/bin/bash
# Double-click: 3D turn check (2026-12-03), about 35 min, Gemini ≈ $0.3.
# orient3d day (Alex sends him to the guitar, door and sofa and talks while he walks), 2 pairs:
# new turns (TURN_FIT + TURN_CORRECT, default) vs the old turn (--no-turn-fit) - falls, walks, failed steps, not_at, attention, feelings.
cd "$(dirname "$0")/.." || exit 1
PY="$HOME/anka-env/bin/python"
STARTED=$(date +%Y-%m-%d_%H%M)
echo "🦆 3D turn check. Started $(date +%H:%M)."
for i in 1 2; do
    for ARM in "" "--no-turn-fit"; do
        echo; echo "================ pair $i of 2: ${ARM:-new turns (default)} ($(date +%H:%M)) ================"
        bash "Start everything.command" --scenario orient3d $ARM --auto-close || echo "⚠️  this run ended with an error – going on"
        sleep 5
    done
done
"$PY" tools/score_run.py >/dev/null
"$PY" tools/score_run.py --compare orient3d --since "$STARTED" | tee "test_logs/compare_$(date +%Y-%m-%d_%H%M)_turncheck.txt"
echo; echo "✅ 3D turn check done $(date +%H:%M) – the results are in test_logs/"
read -r -p "Press Enter to close this window..."
