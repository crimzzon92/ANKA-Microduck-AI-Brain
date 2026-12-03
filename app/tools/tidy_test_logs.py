"""Tidies test_logs/ (2026-12-03): every log, thought trace, map, prompt dump and picture folder whose name holds a date
goes into test_logs/archive/<date>/. Nothing is deleted. scores.csv keeps every scored run, so comparisons still work.
Kept where they are: scores.csv, embed_cache.json, turnbench_summary.txt, training_data/, latest/, archive/.
    python tools/tidy_test_logs.py            (everything older than today)
    python tools/tidy_test_logs.py --all      (today's too)
    python tools/tidy_test_logs.py --dry      (only show what would move)"""
import datetime, os, re, shutil, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOGS = os.path.join(HERE, "test_logs")
KEEP = {"scores.csv", "embed_cache.json", "turnbench_summary.txt", "training_data", "latest", "archive"}
DATE = re.compile(r"(20\d\d-\d\d-\d\d)")
today = datetime.date.today().isoformat()
dry, everything = "--dry" in sys.argv, "--all" in sys.argv
moved = 0
for name in sorted(os.listdir(LOGS)):
    if name in KEEP or name.startswith("."):
        continue
    m = DATE.search(name)
    day = m.group(1) if m else "misc"
    if day == today and not everything:
        continue
    dest = os.path.join(LOGS, "archive", day)
    if dry:
        print(f"{name}  ->  archive/{day}/")
    else:
        os.makedirs(dest, exist_ok=True)
        target = os.path.join(dest, name)
        if os.path.exists(target):
            print(f"(already there, left in place: {name})")
            continue
        shutil.move(os.path.join(LOGS, name), target)
    moved += 1
print(f"{'would move' if dry else 'moved'} {moved} items into test_logs/archive/<date>/")
