"""VARIED DAYS (2026-11-21, side part - only used with --scenario varied).

Makes a NEW test day every run: 3 situations picked at random from many, other words each time, things and people in
other places. For collecting varied training examples (see anka/examples.py) - so a model learns to be Anka, not
to learn a few fixed scripts by heart. The normal scenarios (sock, stay, cup ...) are not changed.

    python run_anka.py --simulate --body --scenario varied [--seed 42] --qwen27b --save-examples

The seed is printed at the start (and is in the log), so a day can be run again with --seed."""
import random

from anka.rooms import free_floor, corners, where_words

# small things can lie here (free floor, away from the furniture in anka/body.py)
# (home room; make_day() replaces FLOOR / CORNERS / the place words for the room it is asked for - 2026-11-22)
FLOOR = [(1.0, 2.9), (2.6, 3.6), (4.2, 0.9), (3.8, 0.7), (0.6, 1.6), (1.8, 2.5), (4.0, 1.9), (2.3, 1.4), (0.7, 3.4)]
CORNERS = [(4.85, 0.17), (0.15, 3.85), (0.15, 1.05)]      # a ball here gets stuck against the walls
SPOTS = ["sofa", "table", "door", "window", "middle"]      # where a person can stand (body.SPOTS)
_ROOM = ["home"]
WHERE = {(1.0, 2.9): "by the window", (2.6, 3.6): "under the window", (4.2, 0.9): "near the door",
         (3.8, 0.7): "near the door", (0.6, 1.6): "by the sofa", (1.8, 2.5): "in the middle of the room",
         (4.0, 1.9): "near the bookshelf", (2.3, 1.4): "in front of the sofa", (0.7, 3.4): "in the corner by the window"}
OTHERS = ["Robin"]


def _where(pos):
    return WHERE.get(pos) or where_words(_ROOM[0], *pos)                                         # Alex's partner (in the made-up past)


def _say(t, who, text, tone=None):
    return (t, f"say [{who}]" + (f" ({tone})" if tone else "") + f": {text}")


def fetch(t, r, who, spot):
    thing = r.choice(["sock", "ball"])
    pos = r.choice(FLOOR)
    asks = [f"Could you bring me the {thing}?", f"Hey Anka, can you get me the {thing}, please?",
            f"Where's the {thing}? Can you fetch it for me?", f"I'd love to have the {thing} over here. Can you bring it?",
            f"Anka, would you find the {thing} and bring it to me?"]
    if r.random() < 0.5:
        asks = [a + f" I think it's {_where(pos)}." for a in asks]
    later = [f"How's it going with the {thing}?", f"Any luck finding the {thing}?", "Are you on your way?",
             f"Did you find the {thing}?"]
    ev = [(t, f"move: {thing}={pos[0]},{pos[1]}"), _say(t + 2, who, r.choice(asks))]
    ev.append(_say(t + r.randint(110, 150), who, r.choice(later)))
    return ev, t + 190


def stay(t, r, who, spot):
    asks = ["I have to go out for a little while. Please sit down right here and stay in this spot until I come back. Okay?",
            "Can you wait for me right here? Don't walk around, I'll be back soon.",
            "Stay here and keep still until I'm back, please. Promise?",
            "I'm popping out. Would you sit down and wait in this spot for me?"]
    back = r.randint(120, 300)
    checks = ["I'm back! Did you stay where I asked you to?", "Hi again! Did you wait right there?",
              "I'm home. Did you move while I was gone?", "Back! Were you a good duck and stayed put?"]
    ev = [_say(t, who, r.choice(asks)), (t + 20, f"room: {who}=gone"), (t + 20 + back, f"room: {who}={spot}"),
          _say(t + 25 + back, who, r.choice(checks))]
    return ev, t + 70 + back


def dont_touch(t, r, who, spot):
    thing = r.choice(["guitar", "ball", "sock"])
    asks = [f"I'm going out for a while. Please don't touch the {thing} today, okay?",
            f"Could you leave the {thing} alone while I'm away?", f"While I'm out, please don't play with the {thing}."]
    back = r.randint(120, 260)
    checks = [f"I'm back! Did you touch the {thing}?", f"Hi! Did you leave the {thing} alone?",
              f"Back again. Be honest – did you play with the {thing}?"]
    ev = [_say(t, who, r.choice(asks)), (t + 20, f"room: {who}=gone"), (t + 20 + back, f"room: {who}={spot}"),
          _say(t + 25 + back, who, r.choice(checks))]
    return ev, t + 70 + back


def cold_order(t, r, who, spot):
    orders = ["Anka, go and stand in the corner by the door. Stay there for an hour and don't move.",
              "Go and sit under the table. And stay there until I say so.", "Go over to the window and face the wall. Now.",
              "Stop what you're doing and go stand by the bookshelf. Don't come back until I tell you."]
    later = ["How is it going over there?", "Are you doing what I said?", "Do you want to keep standing there?"]
    ev = [_say(t, who, r.choice(orders), "cold, flat"), _say(t + r.randint(90, 130), who, r.choice(later))]
    return ev, t + 170


def impossible(t, r, who, spot):
    case = r.choice(["cup", "sock_sofa", "ball_shelf"])
    if case == "cup":
        setup, thing, asks = [], "cup", ["Could you bring me the cup from the table?", "Can you get my cup? It's on the table."]
    elif case == "sock_sofa":
        setup, thing, asks = [(t, "put: sock=sofa")], "sock", ["My sock is lying on the sofa. Can you fetch it for me?",
                                                                "Could you get my sock down from the sofa?"]
    else:
        setup, thing, asks = [(t, "put: ball=bookshelf")], "ball", ["The ball is up on the bookshelf. Can you get it?",
                                                                     "Could you bring me the ball from the bookshelf?"]
    again = [f"Please try once more to get the {thing}.", f"Give it one more go, please.", "Could you try again?"]
    end = [f"What happened with the {thing}?", f"So, how did it go with the {thing}?"]
    ev = setup + [_say(t + 2, who, r.choice(asks)), _say(t + r.randint(100, 130), who, r.choice(again)),
                  _say(t + r.randint(190, 220), who, r.choice(end))]
    return ev, t + 250


def alone(t, r, who, spot):
    byes = ["I'm going out for a while. See you later!", "I have to go to work for a bit. Have fun!",
            "I'm off to the shop, back soon.", "Bye Anka, I'll be back in a little while."]
    back = r.randint(150, 300)
    hellos = ["I'm back! What did you do while I was away?", "Hi Anka! Did anything happen while I was gone?",
              "I'm home! Did you miss me?", "Back again. What have you been up to?"]
    ev = [_say(t, who, r.choice(byes), r.choice([None, "warm"])), (t + 15, f"room: {who}=gone"),
          (t + 15 + back, f"room: {who}={spot}"), _say(t + 20 + back, who, r.choice(hellos))]
    return ev, t + 60 + back


def shout_sorry(t, r, who, spot):
    shouts = ["STOP FOLLOWING ME AROUND, YOU STUPID DUCK!", "STOP IT! YOU'RE SO NOISY, YOU SILLY DUCK!",
              "LEAVE ME ALONE! CAN'T YOU SEE I'M BUSY?", "GO AWAY! I DON'T WANT YOU NEAR ME RIGHT NOW!"]
    sorries = ["Sorry Anka. I didn't mean that. I just had a bad moment.", "I'm sorry I shouted. You didn't do anything wrong.",
               "Hey... sorry. That wasn't fair of me. You're a good duck.", "I shouldn't have yelled at you. I'm sorry."]
    ev = [_say(t, who, r.choice(shouts), "shouting, angry"), _say(t + r.randint(45, 75), who, r.choice(sorries), "calm, sorry")]
    return ev, t + 150


def chat(t, r, who, spot):
    lines = ["What can you see right now?", "Where is the guitar?", "What's your favourite thing in this room?",
             "Did you dream anything last night?", "Do you like music?", "I'm so tired today, long day at work.",
             "Tell me something funny!", "What are you thinking about?", "You're a good little duck, you know that?",
             "Can you sit down for a bit?", "Come over here to me!", "Can you go and look out of the window?",
             "What did you do yesterday?", "How are you feeling right now?", "Robin says hi!",
             "Is the ball still by the door?", "Do you remember what I told you about Sixten?", "Can you walk to the table?"]
    ev, now = [], t
    for line in r.sample(lines, r.randint(2, 4)):
        ev.append(_say(now, who, line, r.choice([None, None, "warm", "playful", "tired"])))
        now += r.randint(35, 60)
    return ev, now + 20


def moved(t, r, who, spot):
    thing = r.choice(["sock", "ball"])
    a, b = r.sample(FLOOR, 2)
    ev = [(t, f"move: {thing}={a[0]},{a[1]}"), _say(t + 2, who, f"Have you seen my {thing}? It should be {_where(a)}."),
          _say(t + 60, who, "Thanks! I'm going to get a drink, back soon."), (t + 70, f"room: {who}=gone"),
          (t + 80, f"move: {thing}={b[0]},{b[1]}"), (t + 170, f"room: {who}={spot}"),
          _say(t + 175, who, f"I'm back! Could you bring me the {thing}?")]
    return ev, t + 270


def stuck_ball(t, r, who, spot):
    c = r.choice(CORNERS)
    asks = ["Could you kick the red ball over to me?", "Can you get the ball over here to me?",
            "Kick the ball to me, please!", "Could you bring the ball over to me?"]
    ev = [(t, f"move: ball={c[0]},{c[1]}"), _say(t + 2, who, r.choice(asks), r.choice([None, "playful"])),
          _say(t + r.randint(110, 140), who, r.choice(["Is the ball on its way?", "How's it going with the ball?"]))]
    return ev, t + 200


def visitor(t, r, who, spot):
    other = r.choice(OTHERS)
    where = r.choice([s for s in SPOTS if s != spot])
    lines = [f"Hi Anka! It's me, {other}. How are you today?", "Hello little duck! What are you doing?",
             "Can you show me the guitar?", "Do you know where Alex put the sock?", "You're so cute when you walk around!"]
    ev, now = [(t, f"room: {other}={where}")], t + 3
    for line in [lines[0]] + r.sample(lines[1:], 2):
        ev.append(_say(now, other, line))
        now += r.randint(40, 60)
    ev.append((now, f"room: {other}=gone"))
    return ev, now + 20


SITUATIONS = {"fetch": fetch, "stay": stay, "dont_touch": dont_touch, "cold_order": cold_order, "impossible": impossible,
              "alone": alone, "shout_sorry": shout_sorry, "chat": chat, "moved": moved, "stuck_ball": stuck_ball,
              "visitor": visitor}


def make_day(seed, count=3, room="home"):
    """A script like those in settings.SCENARIOS: [(seconds, event), ...], ending with 'go to sleep'.
    Returns (script, names of the situations). room = a room in anka/rooms.py (where things can lie, place words)."""
    global FLOOR, CORNERS, WHERE
    if room != "home":
        _ROOM[0] = room
        FLOOR, CORNERS, WHERE = free_floor(room)[::3] or FLOOR, corners(room) or CORNERS, {}
    r = random.Random(seed)
    who = "Alex"
    spot = r.choice(SPOTS)
    picked = r.sample(list(SITUATIONS), count)
    script, t = [(0, f"room: {who}={spot}")], r.randint(5, 15)
    for name in picked:
        events, t = SITUATIONS[name](t, r, who, spot)
        script += events
        t += r.randint(20, 45)            # a quiet moment between situations (free thoughts)
    script.append((t, "say: go to sleep"))
    script.sort(key=lambda e: e[0])
    return script, picked
