"""turnbench (2026-12-03): how well does Anka's body turn the angle it is asked for? No brain, no Gemini, no cost.
Run with the simulator running and Anka NOT running (the launcher tools/"Anka 3D - turnbench.command" does both arms):
    python ankasim/turnbench.py               (the turn as it is now)
    python ankasim/turnbench.py --turn-fit    (TURN_FIT)
It asks the body for turns of 10-90 degrees both ways, twice each (after 4 warm-up turns), and compares with the
simulator's truth. Writes test_logs/turnbench_<time>_<condition>.csv and adds a summary to test_logs/turnbench_summary.txt."""
import csv, math, os, sys, time
if "--no-living" not in sys.argv:
    sys.argv.append("--no-living")        # his body must not shuffle by itself between the test turns
HERE = os.path.dirname(os.path.abspath(__file__))
APP = os.path.dirname(HERE)
sys.path.insert(0, APP)
sys.path.insert(0, HERE)
import simbody as S

COND = ("turncorrect" if getattr(S, "TURN_CORRECT", False) else "turnfit") if S.TURN_FIT else "now"
S.MEMORY_FILE = os.path.join("/tmp", f"turnbench_memory_{os.getpid()}.json")   # never touches his room memory
WARMUP = [45, -45, 15, -15]
ANGLES = [10, -10, 15, -15, 20, -20, 30, -30, 45, -45, 60, -60, 90, -90] * 2


def wrap(d):
    return (d + 180.0) % 360.0 - 180.0


def heading(body):
    for _ in range(20):
        t = body.link.truth()
        if t and "heading" in t:
            return t["heading"]
        time.sleep(0.1)
    return None


def one(body, a):
    h0 = heading(body)
    text, ok = body.do(f"turn {'left' if a > 0 else 'right'} {abs(a)}")
    time.sleep(0.8)
    h1 = heading(body)
    real = wrap(h1 - h0) if h0 is not None and h1 is not None else float("nan")
    return real, getattr(body, "_last_turned", float("nan")), str(text)


body = S.SimBody(wait=8.0)
time.sleep(2.0)
print(f"turnbench – condition '{COND}' (TURN_FIT = {S.TURN_FIT})")
for a in WARMUP:
    real, own, text = one(body, a)
    print(f"  warm-up {a:+4d}° -> truth {real:+6.1f}°  ({text})")
rows = []
for a in ANGLES:
    real, own, text = one(body, a)
    err = real - a
    rows.append({"asked": a, "truth": round(real, 1), "own_sense": round(own, 1), "error": round(err, 1), "text": text})
    print(f"  asked {a:+4d}° -> truth {real:+6.1f}°  error {err:+6.1f}°  own sense {own:+6.1f}°")
stamp = time.strftime("%Y-%m-%d_%H%M")
logs = os.path.join(APP, "test_logs")
os.makedirs(logs, exist_ok=True)
with open(os.path.join(logs, f"turnbench_{stamp}_{COND}.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
lines = [f"turnbench {stamp} condition '{COND}' ({len(rows)} turns, warm-up {len(WARMUP)}):"]
for lo, hi in ((10, 20), (30, 45), (60, 90)):
    b = [r for r in rows if lo <= abs(r["asked"]) <= hi and not math.isnan(r["truth"])]
    if not b:
        continue
    errs = [abs(r["error"]) for r in b]
    within = sum(1 for r in b if abs(r["error"]) <= max(10.0, abs(r["asked"]) * 0.25))
    over = sum(r["error"] * math.copysign(1, r["asked"]) for r in b) / len(b)
    lines.append(f"  {lo:>2}-{hi:<2}°: mean |error| {sum(errs) / len(errs):5.1f}°, worst {max(errs):5.1f}°, "
                 f"mean over(+)/under(-) {over:+5.1f}°, within the body's own 'ok' limit {within}/{len(b)}")
fits = [r for r in rows if not math.isnan(r["truth"])]
lines.append(f"  all: mean |error| {sum(abs(r['error']) for r in fits) / len(fits):.1f}°; own sense vs truth mean "
             f"{sum(abs(r['own_sense'] - r['truth']) for r in fits) / len(fits):.1f}°")
if S.TURN_FIT and hasattr(body, "_carry_by_side"):
    c, g = body._carry_by_side, body._gain_by_side
    lines.append(f"  learned (v2, per side): carry left {math.degrees(c[1]):.1f}° / right {math.degrees(c[-1]):.1f}° after 'stop', "
                 f"pulse gain left {math.degrees(g[1]):.0f} / right {math.degrees(g[-1]):.0f}°/s")
left = [r["error"] for r in fits if r["asked"] > 0]
right = [-r["error"] for r in fits if r["asked"] < 0]
if left and right:
    lines.append(f"  mean over(+)/under(-): left {sum(left) / len(left):+.1f}°, right {sum(right) / len(right):+.1f}°")
if getattr(S, "TURN_CORRECT", False):
    lines.append(f"  correcting moves: {getattr(body, '_turn_corrections', 0)} (incl. warm-up)")
print("\n".join(lines))
with open(os.path.join(logs, "turnbench_summary.txt"), "a") as f:
    f.write("\n".join(lines) + "\n\n")
os._exit(0)
