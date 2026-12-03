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

fig = plt.figure(figsize=(11, 10.2))
gs = fig.add_gridspec(3, 3, height_ratios=[1.55, 0.95, 1], hspace=0.42, wspace=0.28)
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


def word(x):
    """what a feeling number means in plain words (0 = not at all, 0.5 = normal, 1 = as strong as it gets)"""
    return ("not at all" if x < 0.15 else "a little" if x < 0.4 else "somewhat" if x < 0.6
            else "quite" if x < 0.85 else "very")


def scale(a):
    a.set_yticks([0, 0.5, 1])
    a.set_yticklabels(["0\nnot at all", "0.5\nnormal", "1\nvery"], fontsize=7)


def hint(a, text):
    a.text(0.99, 0.99, text, transform=a.transAxes, ha="right", va="top", fontsize=7, color="#333",
           bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="#ccc", lw=0.6))


def aim(a, lo, hi, text, color):
    """the aim: a soft band, labelled at its right end"""
    a.axhspan(lo, hi, color=color, alpha=0.10, zorder=0, lw=0)


def say(a, x, y, text, color, dx=0, dy=8, ha="center", bold=False):
    a.annotate(text, (x, y), xytext=(dx, dy), textcoords="offset points", ha=ha, fontsize=7.5, color=color,
               fontweight="bold" if bold else None,
               bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none", alpha=0.85))


def line(pos, xs, ys, title, ylim, xlim, color):
    a = fig.add_subplot(gs[2, pos] if pos is not None else gs[1, :])
    a.plot(xs, ys, "-o", color=color, ms=4)
    a.set_xlim(*xlim)
    a.set_ylim(*ylim)
    a.set_xticks([dt.datetime(2026, 11, d) for d in (5, 15, 25)])
    a.xaxis.set_major_formatter(mdates.DateFormatter("%b %-d"))
    a.tick_params(labelsize=8)
    a.set_title(title, loc="left", fontsize=9)
    return a


# the small charts: personality, memory, feelings - 2D days alone or fetching the sock with the default settings
# (median per test day; runs where the reserve brain took over are left out). Data: personality_memory.csv, feelings_alone.csv
pm = rows("personality_memory.csv")
xs = [P(r["date"]) for r in pm]
win = (dt.datetime(2026, 11, 2), dt.datetime(2026, 12, 13))
cheap = (P("2026-11-15"), P("2026-11-22"))

play = [float(r["playfulness"]) for r in pm]
a = line(0, xs, play, "Personality: how playful he is", (0, 1.12), win, C1)
scale(a)
a.axvspan(*cheap, color="#eee", zorder=0)
a.text(cheap[0] + (cheap[1] - cheap[0]) / 2, 0.98, "cheaper\nday brain", ha="center", va="top", fontsize=7, color="#666")
hint(a, "higher is better\naim: 0.7 or more (band)")
aim(a, 0.7, 1.0, "", C1)
lo = play.index(min(play))
say(a, xs[1], play[1], f"{play[1]:.2f} =\n{word(play[1])} playful", C1, dx=-4, dy=-30, ha="left")
say(a, xs[lo], play[lo], f"{play[lo]:.2f} = {word(play[lo])}", C1, dx=0, dy=-16)
say(a, xs[-1], play[-1], f"{play[-1]:.2f} =\n{word(play[-1])}", C1, dx=6, dy=-8, ha="left", bold=True)

mem = [float(r["memory_variety"]) for r in pm]
a = line(1, xs, mem, "Memory: how varied his memories are", (0, 0.5), win, C3)
a.set_yticks([0, 0.25, 0.5])
hint(a, "higher is better\naim: 0.4 or more (band)")
aim(a, 0.4, 0.55, "", C3)
a.set_ylim(0, 0.55)
say(a, xs[0], mem[0], f"{mem[0]:.2f} = only 1 in 6\nis a different one", C3, dx=-4, dy=-30, ha="left")
say(a, xs[-1], mem[-1], f"{mem[-1]:.2f} =\n1 in 3", C3, dx=6, dy=-8, ha="left", bold=True)

fa = rows("feelings_alone.csv")
fx = [P(r["date"]) for r in fa]
lon = [float(r["loneliness"]) for r in fa]
hap = [float(r["happiness"]) for r in fa]
a = line(2, fx, lon, "Feelings on a day alone", (0, 1.12), win, C2)
a.plot(fx, hap, "-o", color=C1, ms=4)
scale(a)
hint(a, "aim: calm when alone –\nboth in the grey band")
aim(a, 0.35, 0.65, "", "#555")
hi, low = lon.index(max(lon)), hap.index(min(hap))
say(a, fx[hi], lon[hi], f"lonely {lon[hi]:.2f} = {word(lon[hi])}", C2, dx=-6, dy=4, ha="right")
say(a, fx[low], hap[low], f"happy {hap[low]:.2f} = {word(hap[low])}", C1, dy=-16)
say(a, fx[-1], lon[-1], f"lonely {lon[-1]:.2f}\n= {word(lon[-1])}", C2, dx=6, dy=4, ha="left", bold=True)
say(a, fx[-1], hap[-1], f"happy {hap[-1]:.2f}\n= {word(hap[-1])}", C1, dx=6, dy=-24, ha="left", bold=True)
# ---- middle: how human-like he is, a rough estimate (data/2026-11-30/human_like.csv, made from scores.csv) ----
# Six things we can measure, each scored 0-100 % by how close it is to how a person usually is (100 % = inside the
# human range, falling off outside it), then averaged per week. Ranges: see the README of the report.
hl = rows("human_like.csv")
PURPLE = "#6a4fa3"
hx = [P(r["week"]) + dt.timedelta(days=3) for r in hl]
hy = [int(r["human_like_pct"]) for r in hl]
mid = gs[1, :].subgridspec(1, 2, width_ratios=[2.1, 1], wspace=0.42)
a = fig.add_subplot(mid[0])
a.plot(hx, hy, "-o", color=PURPLE, ms=6, lw=2)
a.set_xlim(dt.datetime(2026, 11, 1), dt.datetime(2026, 12, 3))
a.set_ylim(0, 112)
a.set_xticks([P(r["week"]) + dt.timedelta(days=3) for r in hl])
a.set_xticklabels([f"week of\n{P(r['week']).strftime('%b %-d')}" for r in hl], fontsize=7.5)
a.set_yticks([0, 50, 100])
a.set_yticklabels(["0%\nnot like\na person", "50%", "100%\nlike a\nperson"], fontsize=7)
a.axhspan(90, 112, color=PURPLE, alpha=0.10, zorder=0, lw=0)
a.set_title("How human-like he is – a rough estimate from six things we measure", loc="left", fontsize=9)
hint(a, "higher is better\naim: 90% or more (band)")
for x, y in zip(hx, hy):
    say(a, x, y, f"{y}%", PURPLE, dy=-17, bold=(x == hx[-1]))
a.text(0.01, 0.04, "Each of the six (right) gets 100 % when it is inside the range a person is usually in, and less the further\n"
       "outside it is; the six are averaged. Not measured yet: honesty about his own slips, long stretches alone, his\n"
       "personality over many days – so read this as \"roughly where he is\", not a test score.",
       transform=a.transAxes, fontsize=7, color="#555")
b = fig.add_subplot(mid[1])
areas = [("feelings_linger", "feelings linger\nand fade"), ("new_thoughts", "new thoughts,\nnot repeats"),
         ("alone_rhythm", "rests and acts\nalone"), ("calm_alone", "calm alone"),
         ("learns_from_failure", "learns from\nwhat failed"), ("uses_his_past", "uses his past")]
last = hl[-1]
vals = [int(last[k]) for k, _ in areas]
cols = [PURPLE if v >= 90 else "#b9a8d9" if v >= 60 else "#d9822b" for v in vals]
b.barh(range(len(areas)), vals, color=cols, height=0.6)
b.set_yticks(range(len(areas)))
b.set_yticklabels([l for _, l in areas], fontsize=7)
b.invert_yaxis()
b.set_xlim(0, 125)
b.set_xticks([0, 50, 100])
b.set_xticklabels(["0%", "50%", "100%"], fontsize=7)
b.grid(axis="y", visible=False)
for i, v in enumerate(vals):
    b.text(v + 2, i, f"{v}%", va="center", fontsize=7.5, fontweight="bold" if v < 60 else None)
b.set_title(f"…the six, week of {P(last['week']).strftime('%b %-d')}", loc="left", fontsize=9)

fig.text(0.125, 0.06, "Bottom charts: median per test day, default settings, 2D days alone or fetching the sock (feelings: days alone only). "
         "Feelings are numbers he sets himself in every thought.", fontsize=7, color="#666")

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
