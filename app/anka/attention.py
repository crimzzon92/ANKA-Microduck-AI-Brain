"""Attention - layer 0b of Anka's brain (2026-11-28, the author: "treat this as its own part of his behaviour").

The part of him that keeps track of WHO is talking and WHERE they are, so that he can:
  1. orient: his head turns toward a voice at once (a reflex - the bodies do the moving: body.py / ankasim/simbody.py),
     and in the 3D body a walk or turn that is going on stops (like the depth sensor stopping him);
  2. remember where a voice came from in his OWN frame (his step counting / sense of direction), so the direction
     stays right after he turns - "Alex's voice: about 120° to your left, behind you";
  3. turn to the one who talks when HE chooses to ("turn to Alex" - the brain decides, sometimes, not every time);
  4. keep listening while his body does what he said he would do (a reply's ACT runs in the background - main.py),
     so someone talking can stop him mid-walk, and afterwards he can go on ("walk to the guitar" plans again from where
     he stands).

Everything here is facts (writing rules: our text neutral). Nothing tells him what to do.
Real duck: hearing a direction needs at least two microphones (HEAR_DIRECTION). With one, only "you heard Alex" is known.
Switch: ORIENT (--orient) turns the whole part on; --no-listen-walk keeps a reply's ACT in the old place (deaf while it runs).
"""
import math
import threading
import time

from settings import HEAR_DIRECTION, ORIENT

MEMORY_S = 180          # a voice direction is kept this long (it gets less exact as he walks and the person moves)

_lock = threading.Lock()
_voices = {}            # name -> {"t": when, "bearing": direction in his own frame (deg, + = left), "rel": as heard}


def _wrap(a):
    return (a + 180.0) % 360.0 - 180.0


def heard(name, rel_deg, own_heading_deg):
    """A voice from rel_deg (+ = left of his beak), heard while he believed he faced own_heading_deg (his own frame)."""
    if not (ORIENT and HEAR_DIRECTION) or not name or rel_deg is None or own_heading_deg is None:
        return
    with _lock:
        _voices[name] = {"t": time.time(), "bearing": (own_heading_deg + rel_deg) % 360.0, "rel": rel_deg}


def voice_rel(name, own_heading_deg):
    """Where that voice came from, seen from where he faces NOW (deg, + = left), or None if not heard lately."""
    with _lock:
        v = _voices.get(name)
    if not v or own_heading_deg is None or time.time() - v["t"] > MEMORY_S:
        return None
    return _wrap(v["bearing"] - own_heading_deg)


def last_voice():
    """The name of the voice heard most recently (for 'turn to the voice' / 'turn to you'), or None."""
    with _lock:
        live = [(v["t"], n) for n, v in _voices.items() if time.time() - v["t"] <= MEMORY_S]
    return max(live)[1] if live else None


def _side(rel):
    a = abs(rel)
    if a < 15:
        return "straight ahead of you"
    side = "left" if rel > 0 else "right"
    if a <= 110:
        return f"about {a:.0f}° to your {side}"
    return f"about {a:.0f}° to your {side} – behind you"


def _ago(s):
    if s < 10:
        return "just now"
    if s < 90:
        return f"{int(s)} seconds ago"
    return f"{int(round(s / 60))} minutes ago"


def voice_words(own_heading_deg):
    """The fact line for his body text: where he last heard each voice, seen from where he faces now."""
    if not (ORIENT and HEAR_DIRECTION) or own_heading_deg is None:
        return None
    with _lock:
        items = sorted(_voices.items(), key=lambda kv: -kv[1]["t"])
    parts = []
    for name, v in items:
        age = time.time() - v["t"]
        if age > MEMORY_S:
            continue
        parts.append(f"{name} – {_ago(age)}, from {_side(_wrap(v['bearing'] - own_heading_deg))}")
    if not parts:
        return None
    return ("[Where you last heard voices (by your own sense of direction – people may have moved since): "
            + "; ".join(parts) + ".]")


def forget():
    with _lock:
        _voices.clear()
