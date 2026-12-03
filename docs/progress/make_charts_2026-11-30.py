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
gs = fig.add_gridspec(3, 3, height_ratios=[1.55, 1.1, 1], hspace=0.45, wspace=0.28)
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
# ---- middle: how far he is toward a person (data/2026-11-30/human_areas.csv) ----
# 0 % = before he existed, 100 % = a person. Twelve areas of what a person has; each gets a level (0-100 %) from the
# day the matching ability was built, judged from what we measured where we could. The line is their average.
PURPLE = "#6a4fa3"
HA = rows("human_areas.csv")


def level(area, day):
    v = 0
    for step in area["steps"].split(";"):
        d, l = step.split(":")
        if P(d) <= day:
            v = int(l)
    return v


hd = [start + dt.timedelta(days=i) for i in range((end - start).days + 1)]
hv = [sum(level(x, d) for x in HA) / len(HA) for d in hd]
mid = gs[1, :].subgridspec(1, 2, width_ratios=[2.1, 1], wspace=0.55)
a = fig.add_subplot(mid[0])
a.step(hd, hv, where="post", color=PURPLE, lw=2)
a.fill_between(hd, hv, step="post", color=PURPLE, alpha=0.12)
a.set_xlim(start, end + dt.timedelta(days=5))
a.set_ylim(0, 105)
a.set_xticks([P("2026-11-01"), P("2026-11-08"), P("2026-11-15"), P("2026-11-22"), P("2026-12-01")])
a.xaxis.set_major_formatter(mdates.DateFormatter("%b %-d"))
a.tick_params(labelsize=8)
a.set_yticks([0, 50, 100])
a.set_yticklabels(["0%\nbefore he\nexisted", "50%\nhalf-way", "100%\na person"], fontsize=7)
a.axhline(100, color=PURPLE, lw=1, ls="--")
CEILING = 60   # rough: above this you need things nobody has solved yet (lifelong memory, learning without forgetting, a body in any real place)
a.axhline(CEILING, color="#b23b3b", lw=1.3, ls="--")
a.text(start + dt.timedelta(days=1), CEILING - 3, "today's ceiling ≈ 60%: above it you need things nobody has solved\n"
       "yet – lifelong memory, learning without forgetting, a body in any real place", fontsize=6.8, color="#b23b3b", va="top")
a.set_title("How far he has come toward a person – a rough estimate over twelve areas", loc="left", fontsize=9)
hint(a, "higher is better\n100% = like a person")
say(a, P("2026-10-26"), 0, "Oct 26: 0% –\nnot built yet", PURPLE, dx=-2, dy=8, ha="left")
say(a, P("2026-11-15"), hv[(P("2026-11-15") - start).days], f"{hv[(P('2026-11-15') - start).days]:.0f}%", PURPLE, dy=8)
say(a, end, hv[-1], f"{hv[-1]:.0f}% = about half-way\nto today's ceiling", PURPLE, dx=4, dy=-4, ha="left", bold=True)
a.text(0.01, 0.70, "Each area (right) starts at 0 and gets a level when the matching\n"
       "ability is built, judged against research on how people work and on\n"
       "what we measured. The line is the average. Rough – a way to see the\n"
       "distance left, not a test score. Sources in the report.",
       transform=a.transAxes, fontsize=7, color="#555")
b = fig.add_subplot(mid[1])
names = [x["area"] for x in HA]
vals = [level(x, end) for x in HA]
cols = [PURPLE if "measured" in x["basis"] else "#b9a8d9" for x in HA]
b.barh(range(len(HA)), vals, color=cols, height=0.62)
b.barh(range(len(HA)), [100 - v for v in vals], left=vals, color="#f0f0f0", height=0.62, zorder=0)
b.set_yticks(range(len(HA)))
b.set_yticklabels(names, fontsize=6.8)
b.invert_yaxis()
b.set_xlim(0, 118)
b.set_xticks([0, 50, 100])
b.set_xticklabels(["0%", "50%", "100%"], fontsize=7)
b.grid(axis="y", visible=False)
for i, v in enumerate(vals):
    b.text(v + 2, i, f"{v}%", va="center", fontsize=7)
b.set_title("…the twelve areas, end of November", loc="left", fontsize=9)
b.axvline(CEILING, color="#b23b3b", lw=1, ls="--")
b.text(CEILING + 1, -0.7, "today's ceiling", fontsize=6.5, color="#b23b3b", va="bottom")
b.text(0.0, -0.2, "dark = partly measured · light = judged", transform=b.transAxes, fontsize=6.8, color="#555")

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
