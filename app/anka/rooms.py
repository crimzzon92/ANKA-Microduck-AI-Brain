"""ROOMS for the 2D simulator (2026-11-22, side part - only used with --room NAME; the default "home" is the room
Anka has always lived in, unchanged).

Every room has the same kinds of things (sofa, table, bookshelf, a window in the north wall, a door in the east wall,
the ball, the sock, the guitar and the cup on the table), but the size and where everything stands differ - so test
days (and training examples) aren't all from one room. No imports here: settings, body and varied_days all read it.

Coordinates in metres: x goes east (towards the door wall), y goes north (towards the window wall).
  size        (width, depth)
  furniture   name: (x1, y1, x2, y2, height in cm)
  sofa_back   the wall side of the sofa's backrest: south / north / west / east
  window_x    the middle of the window in the north wall;  door_y: the middle of the door in the east wall
  spots       where people can stand (next to furniture, not inside it)
  put_spots   where the test script puts things UP on furniture
  landmarks   what his eyes use to correct his position (the front of the sofa/bookshelf, the middle of the table)
  things      where the small things start (the cup stands on the table)
  start       where Anka starts and which way he looks (degrees; 90 = north)"""

ROOMS = {
    "home": {      # the room of all tests since 2026-10-29 (5 × 4 m)
        "size": (5.0, 4.0),
        "furniture": {"sofa": (0.3, 0.0, 2.3, 0.9, 45), "table": (2.6, 1.8, 3.6, 2.6, 75),
                      "bookshelf": (4.6, 2.4, 5.0, 4.0, 180)},
        "sofa_back": "south", "window_x": 2.0, "door_y": 1.3,
        "spots": {"sofa": (1.3, 1.15), "table": (3.1, 1.5), "window": (2.0, 3.6), "door": (4.65, 1.3),
                  "bookshelf": (4.3, 3.2), "middle": (2.5, 2.0)},
        "put_spots": {"sofa": (1.7, 0.84), "bookshelf": (4.8, 3.2)},
        "landmarks": {"sofa": (1.3, 0.9), "table": (3.1, 2.2), "bookshelf": (4.6, 3.2)},
        "things": {"ball": (3.8, 0.7), "sock": (1.0, 2.9), "guitar": (4.3, 3.7), "cup": (3.1, 2.2)},
        "start": (2.5, 1.4, 90.0),
    },
    "flat": {      # small (4.2 × 3.6 m): the sofa along the west wall, the bookshelf on the south wall
        "size": (4.2, 3.6),
        "furniture": {"sofa": (0.0, 0.8, 0.9, 2.8, 45), "table": (2.2, 2.2, 3.0, 3.0, 75),
                      "bookshelf": (2.6, 0.0, 3.8, 0.4, 180)},
        "sofa_back": "west", "window_x": 1.6, "door_y": 1.4,
        "spots": {"sofa": (1.15, 1.8), "table": (2.6, 1.9), "window": (1.6, 3.2), "door": (3.85, 1.4),
                  "bookshelf": (3.2, 0.7), "middle": (2.0, 1.6)},
        "put_spots": {"sofa": (0.84, 2.2), "bookshelf": (3.2, 0.2)},
        "landmarks": {"sofa": (0.9, 1.8), "table": (2.6, 2.6), "bookshelf": (3.2, 0.4)},
        "things": {"ball": (3.5, 2.0), "sock": (1.4, 3.1), "guitar": (3.9, 3.3), "cup": (2.6, 2.6)},
        "start": (1.8, 1.4, 90.0),
    },
    "big": {       # large (6 × 5 m): the table in the north-west, the bookshelf on the east wall up north
        "size": (6.0, 5.0),
        "furniture": {"sofa": (1.8, 0.0, 3.8, 0.9, 45), "table": (0.8, 3.0, 1.8, 3.8, 75),
                      "bookshelf": (5.6, 2.8, 6.0, 4.6, 180)},
        "sofa_back": "south", "window_x": 3.2, "door_y": 1.4,
        "spots": {"sofa": (2.8, 1.15), "table": (1.3, 2.7), "window": (3.2, 4.6), "door": (5.65, 1.4),
                  "bookshelf": (5.3, 3.7), "middle": (3.4, 2.6)},
        "put_spots": {"sofa": (3.2, 0.84), "bookshelf": (5.8, 3.7)},
        "landmarks": {"sofa": (2.8, 0.9), "table": (1.3, 3.4), "bookshelf": (5.6, 3.7)},
        "things": {"ball": (4.6, 1.2), "sock": (0.6, 1.4), "guitar": (5.2, 4.7), "cup": (1.3, 3.4)},
        "start": (3.0, 2.0, 90.0),
    },
    "long": {      # long and narrow (6.5 × 3.2 m): the sofa on the north wall, the bookshelf on the west wall
        "size": (6.5, 3.2),
        "furniture": {"sofa": (0.3, 2.3, 2.3, 3.2, 45), "table": (3.6, 0.9, 4.6, 1.7, 75),
                      "bookshelf": (0.0, 0.0, 0.4, 1.6, 180)},
        "sofa_back": "north", "window_x": 4.2, "door_y": 1.6,
        "spots": {"sofa": (1.3, 2.05), "table": (4.1, 0.6), "window": (4.2, 2.8), "door": (6.15, 1.6),
                  "bookshelf": (0.7, 0.8), "middle": (3.0, 1.6)},
        "put_spots": {"sofa": (1.7, 2.36), "bookshelf": (0.2, 0.8)},
        "landmarks": {"sofa": (1.3, 2.3), "table": (4.1, 1.3), "bookshelf": (0.4, 0.8)},
        "things": {"ball": (5.5, 0.6), "sock": (2.8, 2.6), "guitar": (6.2, 2.9), "cup": (4.1, 1.3)},
        "start": (2.6, 1.2, 90.0),
    },
}
NAMES = list(ROOMS)


def free_floor(name, margin=0.3, step=0.3):
    """Points on free floor in this room (away from walls and furniture) - where small things can lie."""
    r = ROOMS[name]
    w, h = r["size"]
    pts = []
    y = margin
    while y <= h - margin + 1e-9:
        x = margin
        while x <= w - margin + 1e-9:
            if not any(x1 - margin < x < x2 + margin and y1 - margin < y < y2 + margin
                       for (x1, y1, x2, y2, _) in r["furniture"].values()):
                pts.append((round(x, 2), round(y, 2)))
            x += step
        y += step
    return pts


def corners(name, gap=0.15):
    """The free corners of the room (a ball there gets stuck against the walls)."""
    r = ROOMS[name]
    w, h = r["size"]
    out = []
    for x, y in ((gap, gap), (w - gap, gap), (gap, h - gap), (w - gap, h - gap)):
        if not any(x1 - 0.1 < x < x2 + 0.1 and y1 - 0.1 < y < y2 + 0.1 for (x1, y1, x2, y2, _) in r["furniture"].values()):
            out.append((x, y))
    return out


def where_words(name, x, y):
    """A place in words, by the nearest landmark ("by the sofa", "near the door", "in the middle of the room")."""
    r = ROOMS[name]
    w, h = r["size"]
    marks = dict(r["landmarks"], window=(r["window_x"], h), door=(w, r["door_y"]))
    near, d = min(((k, ((x - px) ** 2 + (y - py) ** 2) ** 0.5) for k, (px, py) in marks.items()), key=lambda e: e[1])
    if d > 1.6:
        return "in the middle of the room"
    return ("by the " if d < 0.9 else "near the ") + near
