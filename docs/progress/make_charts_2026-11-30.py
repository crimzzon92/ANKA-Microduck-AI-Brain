"""Charts of the November report (2026-11-30): overview.png and late_november.png.
Run from anywhere: python docs/progress/make_charts_2026-11-30.py"""
import csv, os, datetime as dt
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data", "2026-11-30")
OUT = os.path.join(HERE, "2026-11-30")
C1, C2, C3 = "#2f6fb0", "#d9822b", "#3a9a5b"
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
                     "grid.color": "#e6e6e6", "axes.axisbelow": True, "figure.dpi": 140})
P = lambda d: dt.datetime.strptime(d[:10], "%Y-%m-%d")


def rows(name):
    with open(os.path.join(DATA, name), newline="") as f:
        return list(csv.DictReader(f))


def spread(r, h0=8, step=6):
    """several points on one day: spread them over that day"""
    seen, xs = {}, []
    for x in r:
        n = seen.get(x["date"], 0)
        seen[x["date"]] = n + 1
        xs.append(P(x["date"]) + dt.timedelta(hours=h0 + step * n))
    return xs


ab = rows("abilities.csv")
start, end = dt.datetime(2026, 10, 25), dt.datetime(2026, 12, 1)
days = [start + dt.timedelta(days=i) for i in range((end - start).days + 1)]
areas = [("brain", "thinking & feeling", C1), ("memory", "memory & learning", C3), ("body", "body, senses & attention", C2)]
counts = {a: [sum(1 for r in ab if r["area"] == a and P(r["date"]) <= d) for d in days] for a, _, _ in areas}
total = [sum(v) for v in zip(*counts.values())]

fig = plt.figure(figsize=(11, 7.4))
gs = fig.add_gridspec(2, 3, height_ratios=[1.55, 1], hspace=0.42, wspace=0.28)
ax = fig.add_subplot(gs[0, :])
ax.stackplot(days, [counts[a] for a, _, _ in areas], labels=[l for _, l, _ in areas], colors=[c for _, _, c in areas],
             alpha=0.85, step="post")
ax.set_xlim(start, end)
ax.set_ylim(0, max(total) * 1.42)
ax.set_ylabel("things he can do")
marks = [("2026-10-28", "brain starts", 12, 0), ("2026-10-29", "2D body", 34, 0), ("2026-11-02", "3D simulator", 12, 0),
         ("2026-11-08", "feelings linger,\nsurprise", 40, -14), ("2026-11-10", "living body,\non GitHub", 14, 4),
         ("2026-11-11", "first kick", 46, 8), ("2026-11-18", "memory & lessons\n(v0.3.0)", 40, -26),
         ("2026-11-20", "keeps\npromises", 14, 10), ("2026-11-25", "his own personality\n(bias fixes)", 46, -48),
         ("2026-11-27", "own words\nfor the day", 16, -8), ("2026-11-28", "attention:\nturns to voices", 30, -14)]
for d, label, lift, side in marks:
    x = P(d)
    y = total[(x - start).days]
    ax.annotate(label, (x, y), xytext=(side, lift), textcoords="offset points", ha="center", fontsize=8,
                arrowprops=dict(arrowstyle="-", color="#999", lw=0.8))
ax.text(end, total[-1], f"  {total[-1]}", va="center", fontsize=11, fontweight="bold")
ax.legend(loc="upper left", fontsize=8, frameon=False)
ax.xaxis.set_major_locator(mdates.DayLocator(bymonthday=[1, 8, 15, 22]))
ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %-d"))
ax.set_title("Anka's development so far – what he can do, and how well (all in simulation)", loc="left", fontsize=12)
ax.text(1.0, -0.13, "next: the real Microduck, expected around March 2027 →", transform=ax.transAxes, ha="right",
        fontsize=8, color="#666")


def small(pos, xs, ys, title, ylim, fmt, xlim, ticks, note=None, color=C1, marker_x=None, marker_text=None):
    a = fig.add_subplot(gs[1, pos])
    a.plot(xs, ys, "-o", color=color, ms=4)
    a.set_xlim(*xlim)
    a.set_ylim(*ylim)
    a.xaxis.set_major_locator(mdates.DayLocator(bymonthday=ticks))
    a.xaxis.set_major_formatter(mdates.DateFormatter("%b %-d"))
    a.tick_params(labelsize=8)
    a.set_title(title, loc="left", fontsize=9)
    a.annotate(fmt(ys[0]), (xs[0], ys[0]), xytext=(2, 7), textcoords="offset points", ha="left", fontsize=8)
    a.annotate(fmt(ys[-1]), (xs[-1], ys[-1]), xytext=(4, 6), textcoords="offset points", fontsize=8, fontweight="bold")
    if marker_x:
        a.axvline(marker_x, color="#999", ls="--", lw=1)
        a.text(marker_x, ylim[1] * 0.92, marker_text, fontsize=7, color="#666", ha="right")
    if note:
        a.text(0.02, 0.92 if note.startswith("he ") else 0.04, note, transform=a.transAxes, fontsize=7, color="#666")
    return a


def scale(a):
    """feelings are numbers he sets himself: 0 = not at all, 0.5 = normal, 1 = as strong as it gets"""
    a.set_yticks([0, 0.25, 0.5, 0.75, 1])
    a.set_yticklabels(["0 not at all", "0.25", "0.5 normal", "0.75", "1 very"], fontsize=7)


# the small charts: personality, memory, repeats - every 2D day alone or fetching the sock with the default settings
# (median per test day; runs where the reserve brain took over are left out). Data: personality_memory.csv
pm = rows("personality_memory.csv")
xs = [P(r["date"]) for r in pm]
win = (dt.datetime(2026, 11, 2), end)
cheap = (P("2026-11-15"), P("2026-11-22"))
a = small(0, xs, [float(r["playfulness"]) for r in pm], "Personality: how playful he is (0–1)", (0, 1.05),
          lambda x: f"{x:.2f}", win, [5, 15, 25])
a.axvspan(*cheap, color="#eee", zorder=0)
scale(a)
a.text(cheap[0] + (cheap[1] - cheap[0]) / 2, 0.06, "cheaper\nday brain", ha="center", fontsize=7, color="#666")
small(1, xs, [float(r["memory_variety"]) for r in pm], "Memory: share of different memories", (0, 0.5),
      lambda x: f"{x:.2f}", win, [5, 15, 25], color=C3, note="the same memory comes up less often")
fa = rows("feelings_alone.csv")
fx = [P(r["date"]) for r in fa]
a = small(2, fx, [float(r["loneliness"]) for r in fa], "Feelings on a day alone (0–1)", (0, 1.05),
          lambda x: f"{x:.2f}", win, [5, 15, 25], color=C2)
a.plot(fx, [float(r["happiness"]) for r in fa], "-o", color=C1, ms=4)
scale(a)
a.text(fx[0], 0.88, "lonely", fontsize=8, color=C2)
a.text(fx[0], 0.45, "happy", fontsize=8, color=C1)
a.annotate(f'{float(fa[-1]["happiness"]):.2f}', (fx[-1], float(fa[-1]["happiness"])), xytext=(4, -10),
           textcoords="offset points", fontsize=8, fontweight="bold", color=C1)
fig.text(0.125, 0.0, "Small charts: median per test day, default settings, 2D days alone or fetching the sock (feelings: days alone only).\n"
         "Playful, lonely and happy are feelings he sets himself in every thought, from 0 (not at all) through 0.5 (normal) to 1 (as strong as it gets).\n"
         "Different memories: 0.33 means a third of the memories he was shown were different ones (1 would mean never the same twice).",
         fontsize=7, color="#666")

os.makedirs(OUT, exist_ok=True)
fig.savefig(os.path.join(OUT, "overview.png"), facecolor="white", bbox_inches="tight")
print("written", os.path.join(OUT, "overview.png"), "total abilities", total[-1])

# ---------------- late_november.png ----------------
import csv, os, textwrap
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__))
C1, MUTED = "#2f6fb0", "#b8b8b8"
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
                     "grid.color": "#e6e6e6", "axes.axisbelow": True, "figure.dpi": 140})
r = list(csv.DictReader(open(os.path.join(HERE, "data", "2026-11-30", "ab_late_november.csv"))))
fig, axes = plt.subplots(1, len(r), figsize=(11, 3.4))
for ax, x in zip(axes, r):
    vals = [float(x["before"]), float(x["after"])]
    ax.bar([0, 1], vals, color=[MUTED, C1], width=0.6)
    for i, v in enumerate(vals):
        ax.text(i, v + max(vals) * 0.03, f"{v:g}", ha="center", fontsize=9, fontweight="bold" if i else None)
    ax.set_xticks([0, 1])
    ax.set_xticklabels(["\n".join(textwrap.wrap(x["before_label"], 12)), "\n".join(textwrap.wrap(x["after_label"], 12))], fontsize=8)
    ax.set_ylim(0, max(vals) * 1.25)
    ax.grid(axis="x", visible=False)
    ax.tick_params(axis="y", labelsize=8)
    ax.set_title("\n".join(textwrap.wrap(x["measure"], 30)), loc="left", fontsize=9)
    ax.text(0.98, 0.95, x["better"], transform=ax.transAxes, ha="right", fontsize=7, color="#666")
fig.suptitle("Late November – four changes, each tested against the version before (2–8 runs per side)", x=0.01, ha="left", fontsize=11)
fig.tight_layout()
os.makedirs(os.path.join(HERE, "2026-11-30"), exist_ok=True)
fig.savefig(os.path.join(HERE, "2026-11-30", "late_november.png"), facecolor="white", bbox_inches="tight")
print("ok")
