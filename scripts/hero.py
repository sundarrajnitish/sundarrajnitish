"""Header: a busy pixel-art utopia at dawn, for the GitHub README. No text.

Drawn on a 300 x 110 pixel grid and scaled 4x with crisp edges. Everything moves:
hover cars in sky lanes, a monorail, a cargo ship, a jetpack bot, a delivery drone,
walking robots, a reusable rocket that launches and lands again, and a UFO that
keeps abducting the same robot dog and dropping it back on the promenade.

Plain loops (traffic, clouds, blinking lights) are CSS keyframes with steps() so
they move one grid pixel at a time. Choreographed bits (UFO, dog, rocket) are
sampled at 12 fps into discrete SMIL. Both run inside GitHub's <img>.
"""

import math
import random

from svgkit import doc, f

PX = 4
LW, LH = 300, 110
W, H = LW * PX, LH * PX
HORIZON = 96   # where the city meets the promenade
WALK = 106     # feet line for everything on the promenade
FPS = 12

INK = "#1B1F3A"
STEEL, STEEL_DK = "#D5DFF0", "#8391B5"
WHITE = "#F4F7FF"
CYAN = "#5FF5FF"
PINK = "#FF5FA2"
AMBER = "#FF9442"
GOLD = "#FFD166"
GREEN, GREEN_DK = "#4ADE80", "#1F9E6E"
VIOLET = "#A78BFA"
RED = "#FF5454"


# ---------------------------------------------------------------------------- primitives

def r(x, y, w, h, c, extra=""):
    return f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" fill="{c}"{extra}/>'


def sprite(rows, pal, x=0, y=0):
    """ASCII rows -> horizontal runs of rects. '.' is transparent."""
    out = []
    for j, row in enumerate(rows):
        i = 0
        while i < len(row):
            ch = row[i]
            if ch == ".":
                i += 1
                continue
            k = i
            while k < len(row) and row[k] == ch:
                k += 1
            out.append(r(x + i, y + j, k - i, 1, pal[ch]))
            i = k
    return "".join(out)


def mirror(rows):
    return [row[::-1] for row in rows]


def disc(cx, cy, rad, color_at, skip=lambda y: False):
    """Pixel disc as one rect per row. color_at(y) picks the row colour."""
    out = []
    for y in range(cy - rad, cy + rad + 1):
        if skip(y):
            continue
        half = int(math.sqrt(max(rad * rad - (y - cy) ** 2, 0)) + 0.5)
        if half:
            out.append(r(cx - half, y, 2 * half, 1, color_at(y)))
    return "".join(out)


def g(inner, cls="", style="", at=None):
    a = f' class="{cls}"' if cls else ""
    s = f' style="{style}"' if style else ""
    t = f' transform="translate({at[0]} {at[1]})"' if at else ""
    return f"<g{a}{s}{t}>{inner}</g>"


def frames(a, b, period, delay=0):
    """Two-frame sprite flip (walk cycles, rotors, blinking lights)."""
    d = f" {f(-delay)}s" if delay else ""
    return (g(a, "fa", f"animation-duration:{f(period)}s;animation-delay:{d.strip() or '0s'}")
            + g(b, "fb", f"animation-duration:{f(period)}s;animation-delay:{d.strip() or '0s'}"))


def drift(inner, x0, x1, y, dur, delay=0.0):
    """Endless one-direction crossing, one grid pixel per step."""
    dist = abs(x1 - x0)
    return g(g(inner, at=(0, y)), "",
             f"--a:{x0}px;--b:{x1}px;animation:drift {f(dur)}s steps({dist}) {f(-delay)}s infinite")


def bob(inner, amp, dur, delay=0.0):
    return g(inner, "", f"--h:{-amp}px;animation:bob {f(dur)}s steps(1) {f(-delay)}s infinite")


def blink(inner, dur, delay=0.0):
    return g(inner, "", f"animation:blink {f(dur)}s steps(1) {f(-delay)}s infinite")


# ---------------------------------------------------------------------------- choreography

def track(keys, ease=None):
    """keys: [(t, (x, y), easing)] -> t -> (x, y); easing shapes the segment into that key."""
    def at(t):
        for (t0, p0, _), (t1, p1, e) in zip(keys, keys[1:]):
            if t0 <= t <= t1:
                u = 0 if t1 == t0 else e((t - t0) / (t1 - t0))
                return p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u
        return keys[-1][1]
    return at


def lin(u):
    return u


def ein(u):
    return u * u


def eout(u):
    return 1 - (1 - u) ** 2


def stepped(fn, cycle, attr="transform", kind="translate"):
    """Sample fn at FPS, snap to the grid, keep only the frames that change."""
    out, last = [], None
    for i in range(int(cycle * FPS) + 1):
        t = i / FPS
        v = fn(t)
        val = v if isinstance(v, str) else f"{round(v[0])} {round(v[1])}"
        if val != last:
            out.append((t, val))
            last = val
    times = ";".join(f"{t / cycle:.4f}" for t, _ in out)
    vals = ";".join(v for _, v in out)
    if kind == "opacity":
        return (f'<animate attributeName="opacity" dur="{f(cycle)}s" repeatCount="indefinite" calcMode="discrete" '
                f'keyTimes="{times}" values="{vals}"/>')
    return (f'<animateTransform attributeName="{attr}" type="{kind}" dur="{f(cycle)}s" repeatCount="indefinite" '
            f'calcMode="discrete" keyTimes="{times}" values="{vals}"/>')


def moving(fn, cycle, inner):
    x, y = fn(0)
    return f'<g transform="translate({round(x)} {round(y)})">{stepped(fn, cycle)}{inner}</g>'


def shown(spans, cycle, inner):
    """Visible only inside the (start, end) spans of the cycle."""
    on = lambda t: "1" if any(a <= t < b for a, b in spans) else "0"
    return f'<g opacity="{on(0)}">{stepped(on, cycle, kind="opacity")}{inner}</g>'


# ---------------------------------------------------------------------------- backdrop

SKY = ["#0B0B2B", "#15133F", "#251A58", "#3D2270", "#5E2A82", "#8C3889", "#C24D8A", "#EB6E86", "#FF9C7E"]


def sky():
    band = 96 / len(SKY)
    pats, out = [], []
    for i, c in enumerate(SKY):
        out.append(r(0, round(i * band), LW, round(band) + 1, c))
    for i in range(1, len(SKY)):
        a, b = SKY[i - 1], SKY[i]
        pats.append(f'<pattern id="d{i}" width="2" height="2" patternUnits="userSpaceOnUse">'
                    f'{r(0, 0, 2, 2, a)}{r(1, 0, 1, 1, b)}{r(0, 1, 1, 1, b)}</pattern>')
        out.append(r(0, round(i * band) - 2, LW, 2, f"url(#d{i})"))
    return "<defs>" + "".join(pats) + "</defs>" + "".join(out)


def stars(rng):
    out = []
    for n in range(46):
        x, y = rng.randrange(LW), rng.randrange(44)
        dot = r(x, y, 1, 1, "#FFFFFF" if n % 3 else "#BFD4FF")
        out.append(blink(dot, rng.choice([1.6, 2.2, 3.1]), rng.random() * 3) if n % 2 else dot)
    # A cross-shaped bright star or two.
    for x, y in ((214, 9), (34, 40)):
        out.append(blink(r(x, y - 1, 1, 3, WHITE) + r(x - 1, y, 3, 1, WHITE), 2.6, x % 3))
    return "".join(out)


def planet():
    body = disc(250, 22, 11, lambda y: ["#7DD3FC", "#60A5FA", "#818CF8"][min((y - 11) // 8, 2)])
    bands = r(240, 19, 20, 1, "#A5F3FC") + r(242, 26, 17, 1, "#6366F1")
    ring = "".join(r(234 + i * 2, 25 - i // 3, 2, 1, "#FDE68A") for i in range(17))
    moon = disc(272, 9, 3, lambda y: "#E2E8F0") + r(271, 8, 1, 1, "#94A3B8")
    return body + bands + ring + blink(moon, 6, 0)


def sun():
    cols = ["#FFF1A8", "#FFE27A", "#FFD166", "#FFB86B", "#FF9C7E", "#FF7F95", "#FF6FA8"]
    color = lambda y: cols[min(max((y - 58) // 6, 0), len(cols) - 1)]
    halo = g(disc(150, 82, 30, lambda y: "#FFB38A"), "", "opacity:.18;animation:pulse 4s steps(4) infinite")
    return halo + disc(150, 82, 24, color, skip=lambda y: y > 80 and y % 4 in (0, 1))


def cloud(w, c, hi):
    h = max(3, w // 5)
    out = [r(2, 2, w - 4, h - 2, c), r(0, h - 1, w, 2, c), r(w // 4, 0, w // 3, 2, c),
           r(w // 4 + 1, 0, w // 3 - 2, 1, hi), r(w // 2, 1, w // 4, 1, c)]
    return "".join(out)


def clouds():
    out = []
    for x, y, w, dur in ((0, 30, 26, 70), (90, 18, 18, 90), (180, 36, 30, 80), (250, 24, 16, 100)):
        out.append(g(drift(cloud(w, "#F9A8D4", "#FFE4F1"), -40, 340, y, dur, (x + 40) / 380 * dur)))
    return "".join(out)


def far_city(rng):
    out, x = [], 0
    while x < LW:
        w = rng.randrange(5, 12)
        top = rng.randrange(58, 80)
        out.append(r(x, top, w, HORIZON - top, "#5B2C7E"))
        if rng.random() < .35:
            out.append(r(x + w // 2, top - 5, 1, 5, "#5B2C7E"))
        for wy in range(top + 3, HORIZON - 2, 4):
            for wx in range(x + 1, x + w - 1, 3):
                if rng.random() < .3:
                    win = r(wx, wy, 1, 1, "#FFB38A")
                    out.append(blink(win, rng.choice([3, 4.5, 6]), rng.random() * 5) if rng.random() < .3 else win)
        x += w + rng.randrange(0, 3)
    return "".join(out)


# ---------------------------------------------------------------------------- the city

def tower(x, w, top, kind, rng):
    body, shade = WHITE, "#AFC0E6"
    out = [r(x, top, w, HORIZON - top, body), r(x + w - 2, top, 2, HORIZON - top, shade),
           r(x, top, 1, HORIZON - top, "#FFFFFF")]
    for wy in range(top + 4, HORIZON - 3, 3):
        for wx in range(x + 2, x + w - 3, 3):
            c = CYAN if rng.random() < .55 else "#3A4A8C"
            win = r(wx, wy, 2, 1, c)
            out.append(blink(win, rng.choice([2.5, 4, 5.5]), rng.random() * 5) if rng.random() < .12 else win)
    if kind == "garden":
        out.append(r(x, top - 1, w, 1, GREEN_DK))
        for tx in range(x + 1, x + w - 1, 4):
            out.append(r(tx, top - 3, 2, 2, GREEN) + r(tx + 1, top - 4, 1, 1, GREEN))
    elif kind == "spire":
        mid = x + w // 2
        out.append(r(mid - 1, top - 3, 3, 3, STEEL) + r(mid, top - 12, 1, 9, STEEL))
        out.append(blink(r(mid, top - 13, 1, 1, RED), 1.4, x % 2))
    elif kind == "round":
        out.append(r(x + 1, top - 1, w - 2, 1, body) + r(x + 3, top - 2, w - 6, 1, body))
        out.append(r(x + 2, top + 2, w - 4, 1, PINK))
    return "".join(out)


def needle():
    x = 118
    out = [r(x, 34, 3, HORIZON - 34, STEEL), r(x + 2, 34, 1, HORIZON - 34, STEEL_DK),
           r(x - 6, 32, 15, 2, WHITE), r(x - 7, 34, 17, 2, STEEL), r(x - 5, 36, 13, 1, STEEL_DK),
           r(x - 4, 33, 11, 1, CYAN), r(x + 1, 22, 1, 10, STEEL)]
    # Rotating beacon: the light hops across the deck.
    beacon = "".join(g(r(x - 6 + i * 3, 34, 2, 1, GOLD), "", f"animation:blink 1.5s steps(1) {f(-i * .3)}s infinite")
                     for i in range(5))
    return "".join(out) + beacon + blink(r(x + 1, 21, 1, 1, RED), 1, 0)


def dome():
    out = []
    cx, cy, rad = 219, HORIZON, 15
    for y in range(cy - rad, cy):
        half = int(math.sqrt(rad * rad - (y - cy) ** 2) + .5)
        out.append(r(cx - half, y, 2 * half, 1, "#7FD8FF" if y % 3 else "#A7E9FF"))
    out.append(r(cx - 9, cy - 12, 3, 1, WHITE) + r(cx - 11, cy - 10, 2, 1, WHITE))
    # Trees inside the dome.
    for tx in (cx - 8, cx - 2, cx + 5):
        out.append(r(tx, cy - 7, 4, 4, GREEN_DK) + r(tx + 1, cy - 8, 2, 1, GREEN_DK) + r(tx + 1, cy - 3, 1, 3, "#7C4A2A"))
    return "".join(out)


ROOF_BOT_A = ["..e..", ".sss.", ".sks.", "ssss.", ".ss..", ".s.s."]
ROOF_BOT_B = ["..e..", ".sss.", ".skss", ".ssss", ".ss..", ".s.s."]
ROOF_BOT_PAL = {"e": CYAN, "s": STEEL, "k": INK}


def waving_bot(x, y):
    a = sprite(ROOF_BOT_A, ROOF_BOT_PAL) + r(-1, 2, 1, 1, STEEL) + r(-2, 1, 1, 1, STEEL)
    b = sprite(ROOF_BOT_B, ROOF_BOT_PAL) + r(-1, 3, 1, 1, STEEL) + r(-2, 4, 1, 1, STEEL)
    return g(frames(a, b, .7), at=(x, y))


def city(rng):
    out = []
    for x, w, top, kind in ((6, 14, 52, "garden"), (24, 10, 62, "spire"), (38, 16, 48, "round"),
                            (58, 12, 60, "garden"), (76, 18, 40, "spire"), (99, 12, 64, "garden"),
                            (134, 10, 80, "plain"), (162, 12, 76, "garden"), (180, 16, 50, "spire"),
                            (236, 14, 58, "garden")):
        out.append(tower(x, w, top, kind, rng))
    out.append(needle() + dome())
    out.append(waving_bot(44, 40))
    return "".join(out)


def monorail():
    y = 72
    out = [r(0, y, LW, 2, "#DCE6F8"), r(0, y + 2, LW, 1, STEEL_DK)]
    for px in range(14, LW, 46):
        out.append(r(px, y + 3, 3, HORIZON - y - 3, "#C3CEEA") + r(px + 2, y + 3, 1, HORIZON - y - 3, STEEL_DK))
    car = []
    for i in range(3):
        cx = i * 15
        car.append(r(cx, 0, 14, 5, WHITE) + r(cx, 4, 14, 1, STEEL_DK) + r(cx + 1, 1, 12, 2, "#3A4A8C"))
        for wx in range(cx + 2, cx + 12, 3):
            car.append(r(wx, 1, 2, 2, CYAN))
        car.append(r(cx, 3, 14, 1, PINK))
    car.append(r(45, 1, 2, 4, WHITE) + r(47, 2, 1, 3, WHITE) + r(47, 3, 1, 1, GOLD))
    out.append(drift("".join(car), -60, 320, y - 5, 9))
    return "".join(out)


def launch_pad():
    out = [r(262, HORIZON - 2, 22, 2, "#9AA4BA"), r(262, HORIZON - 3, 22, 1, STEEL)]
    tx = 281
    out.append(r(tx, 56, 2, HORIZON - 59, STEEL_DK))
    for yy in range(58, HORIZON - 3, 4):
        out.append(r(tx - 1, yy, 4, 1, STEEL))
    out.append(blink(r(tx, 55, 2, 1, RED), 1.2, 0))
    return "".join(out)


# ---------------------------------------------------------------------------- traffic in the sky

def hover_car(color):
    rows = ["..ccc...", ".bbbbbbh", "tbbbbbb.", "..g..g.."]
    return rows, {"c": CYAN, "b": color, "h": GOLD, "t": RED, "g": "#9AF6FF"}


def traffic():
    out = []
    lanes = [(30, +1, 11, [PINK, GOLD, WHITE]), (40, -1, 14, [VIOLET, CYAN, AMBER]),
             (52, +1, 8, [AMBER, WHITE]), (62, -1, 12, [PINK, GREEN])]
    for y, d, dur, colours in lanes:
        for n, c in enumerate(colours):
            rows, pal = hover_car(c)
            art = sprite(rows if d > 0 else mirror(rows), pal)
            x0, x1 = (-12, 312) if d > 0 else (312, -12)
            out.append(drift(art, x0, x1, y, dur, dur * n / len(colours)))
    return "".join(out)


def cargo_ship():
    s = [r(0, 3, 30, 4, STEEL), r(0, 6, 30, 1, STEEL_DK), r(30, 4, 3, 2, STEEL), r(26, 2, 4, 1, CYAN),
         r(5, 0, 7, 3, STEEL_DK), r(8, 4, 4, 2, PINK), r(13, 4, 4, 2, AMBER), r(18, 4, 4, 2, GREEN)]
    glow = frames(r(-3, 4, 3, 2, CYAN) + r(-5, 4, 2, 1, "#9AF6FF"), r(-2, 4, 2, 2, CYAN), .3)
    lights = blink(r(2, 7, 1, 1, RED) + r(28, 7, 1, 1, GREEN), 1.2)
    return drift("".join(s) + glow + lights, -40, 340, 8, 34, 10)


def jetpack_bot():
    rows = ["..ss..", ".seks.", "..ss..", "pssssp", ".ssss.", ".s..s."]
    body = sprite(rows, {"s": STEEL, "e": CYAN, "k": INK, "p": AMBER})
    flame = frames(r(0, 6, 1, 2, GOLD) + r(5, 6, 1, 2, GOLD) + r(0, 8, 1, 1, AMBER) + r(5, 8, 1, 1, AMBER),
                   r(0, 6, 1, 1, GOLD) + r(5, 6, 1, 1, GOLD), .2)
    return drift(bob(body + flame, 3, 1.2), 312, -12, 18, 16, 4)


def drone():
    a = r(0, 0, 3, 1, INK) + r(6, 0, 3, 1, INK)
    b = r(1, 0, 1, 1, INK) + r(7, 0, 1, 1, INK)
    body = sprite(["..k...k..", ".sssssss.", ".sesssss.", "....k....", "...ooo...", "...oko...", "...ooo..."],
                  {"k": INK, "s": STEEL, "e": CYAN, "o": AMBER})
    return drift(bob(frames(a, b, .12) + g(body, at=(0, 1)), 2, 2, .6), -12, 312, 80, 19, 3)


def shooting_star():
    trail = "".join(r(-i, -i // 3, 1, 1, WHITE if i < 2 else "#BFD4FF") for i in range(6))
    return g(trail, "", "animation:shoot 9s steps(30) -2s infinite;opacity:0")


def floating_island():
    rock = sprite(["gggggggggggggg", "dddddddddddddd", ".dddddddddddd.", "..dddddddddd..", "....dddddd....",
                   "......dd......"], {"g": GREEN, "d": "#6B4B8A"})
    house = r(4, -6, 6, 6, WHITE) + r(5, -8, 4, 2, "#7FD8FF") + r(6, -4, 2, 2, CYAN) + r(11, -4, 2, 4, GREEN_DK)
    fall = frames(r(12, 2, 1, 10, "#9AF6FF") + r(12, 5, 1, 2, WHITE), r(12, 2, 1, 10, "#9AF6FF") + r(12, 8, 1, 2, WHITE), .4)
    return g(bob(rock + house + fall, 2, 3), at=(150, 24))


# ---------------------------------------------------------------------------- the promenade

def promenade(rng):
    out = [r(0, HORIZON, LW, 1, GREEN), r(0, HORIZON + 1, LW, 1, GREEN_DK), r(0, HORIZON + 2, LW, LH - HORIZON - 2, "#2A2350")]
    for x in range(0, LW, 12):
        out.append(r(x, 101, 6, 1, "#3A3170") + r(x + 6, 107, 6, 1, "#3A3170"))
    for x in (4, 30, 70, 96, 140, 176, 246):
        out.append(r(x + 2, HORIZON - 3, 1, 3, "#7C4A2A") + disc(x + 3, HORIZON - 6, 3, lambda y: GREEN_DK)
                   + r(x + 1, HORIZON - 8, 2, 1, GREEN))
    # Street lamps with a soft flicker.
    for x in (52, 124, 196):
        out.append(r(x, 99, 1, 7, STEEL_DK) + blink(r(x - 1, 98, 3, 1, GOLD), 5, x % 4))
    return "".join(out)


WALKER = [".....a.....", ".....k.....", "..kkkkkkk..", "..ksssssk..", "..kseeesk..", "..ksssssk..",
          "...kkkkk...", ".ddsssssdd.", ".d.sooos.d.", ".s.sssss.s.", "...sdsds..."]
WALKER_PAL = {"a": PINK, "k": INK, "s": STEEL, "e": CYAN, "d": STEEL_DK, "o": AMBER}


def walker():
    a = sprite(WALKER + ["..s.....s..", ".kk.....kk."], WALKER_PAL)
    b = sprite(WALKER + ["....s.s....", "...kk.kk..."], WALKER_PAL)
    return drift(bob(frames(a, b, .5), 1, .5), -14, 314, WALK - 13, 30, 6)


def wheel_bot():
    body = sprite([".kkkk.", "keeeek", "kssssk", "kpsspk", "kssssk", ".kkkk.", "k.kk.k"],
                  {"k": INK, "e": CYAN, "s": WHITE, "p": PINK})
    heart = g(sprite([".p.p.", "ppppp", ".ppp.", "..p.."], {"p": PINK}, 0, -7), "", "animation:heart 3s steps(1) infinite")
    return drift(bob(body, 1, .3) + heart, 314, -10, WALK - 7, 22, 8)


DOG = ["........k...", "........sss.", "........sesk", ".kssssssss..", "..ssssssss..", "..dooddood.."]
DOG_PAL = {"k": INK, "s": STEEL, "e": CYAN, "d": STEEL_DK, "o": AMBER}


def dog_art():
    a = sprite(["k..........."] + DOG + ["..k.k..k.k.."], DOG_PAL)
    b = sprite([".k.........."] + DOG + ["...k.k..k.k."], DOG_PAL)
    return frames(a, b, .3)


UFO_CYCLE = 14.0
DOG_X, DOG_Y = 196, WALK - 8


def ufo_scene():
    hover = (DOG_X - 2, 50)
    ufo_path = track([(0, (-20, 14), lin), (3, hover, eout), (8.8, hover, lin),
                      (9.2, (hover[0] + 1, hover[1] - 1), lin), (11, (330, -8), ein), (14, (330, -8), lin)])
    dog_path = track([(0, (DOG_X, DOG_Y), lin), (4.4, (DOG_X, DOG_Y), lin), (7, (DOG_X, hover[1] + 9), eout),
                      (7.6, (DOG_X, hover[1] + 9), lin), (8.3, (DOG_X, DOG_Y), ein),
                      (8.5, (DOG_X, DOG_Y - 2), eout), (8.7, (DOG_X, DOG_Y), ein), (14, (DOG_X, DOG_Y), lin)])
    a = [".....ccccc.....", "....cwccccc....", "k" + "s" * 13 + "k", "dsysysysysysysd", "." + "d" * 13 + ".", "...kk.....kk..."]
    b = a[:3] + ["dysysysysysysyd"] + a[4:]
    pal = {"c": "#9AF6FF", "w": WHITE, "s": STEEL, "y": GOLD, "d": STEEL_DK, "k": INK}
    ufo = frames(sprite(a, pal), sprite(b, pal), .4)
    top, bottom = hover[1] + 6, WALK
    beam_rows = []
    for y in range(top, bottom):
        spread = 4 + (y - top) * 7 // (bottom - top)
        beam_rows.append(r(hover[0] + 7 - spread, y, 2 * spread + 1, 1, "#9AF6FF" if y % 3 else "#E0FDFF"))
    beam = shown([(3.8, 7.6)], UFO_CYCLE, f'<g opacity=".38">{"".join(beam_rows)}</g>')
    shadow = r(DOG_X - 1, WALK, 14, 1, "#1A1538")
    # Little alarm marks above the dog while it is airborne.
    alarm = shown([(4.6, 8.3)], UFO_CYCLE, frames(r(5, -5, 1, 3, GOLD) + r(5, -1, 1, 1, GOLD),
                                                   r(4, -4, 1, 2, GOLD) + r(8, -4, 1, 2, GOLD), .25))
    return shadow + beam + moving(dog_path, UFO_CYCLE, dog_art() + alarm) + moving(ufo_path, UFO_CYCLE, ufo)


ROCKET_CYCLE = 13.0


def rocket_scene():
    rows = ["...r...", "..rrr..", "..www..", ".wwwww.", ".wwcww.", ".wwwww.", ".ppppp.", ".wwwww.",
            ".wwwww.", ".wwwww.", ".wwwww.", ".wwwww.", ".wwwww.", ".ppppp.", ".wwwww.", "rwwwwwr",
            "rwwwwwr", "r.ggg.r"]
    body = sprite(rows, {"r": PINK, "w": WHITE, "c": CYAN, "p": "#3A4A8C", "g": STEEL_DK})
    flame = frames(sprite([".hhh.", ".yhy.", "yyyyy", ".ooo.", "..o..", ".o.o."], {"h": WHITE, "y": GOLD, "o": AMBER}, 1, 18),
                   sprite([".hhh.", ".yyy.", ".yyy.", "..o..", ".o...", "...o."], {"h": WHITE, "y": GOLD, "o": AMBER}, 1, 18), .16)
    flame = shown([(4.4, 8.4), (9.6, 12.4)], ROCKET_CYCLE, flame)
    base = (266, HORIZON - 21)
    bx, by = base

    def path(t):
        if t < 4:
            return base
        if t < 5:
            return (bx + (1 if int(t * 16) % 2 else -1) * (t > 4.4), by)
        if t < 8.2:
            return (bx, by - 140 * ein((t - 5) / 3.2))
        if t < 9.6:
            return (bx, by - 140)
        if t < 12.6:
            return (bx, by - 140 * (1 - eout((t - 9.6) / 3)))
        return base

    puffs = []
    for n, (dx, rad, a0) in enumerate(((-4, 3, 4.5), (12, 3, 4.7), (0, 4, 5.0), (8, 4, 5.2), (-8, 2, 5.5), (16, 2, 5.6))):
        puffs.append(shown([(a0, a0 + 2.4), (12.0 + n * .08, 12.9)], ROCKET_CYCLE,
                           disc(bx + 3 + dx, HORIZON - 2 - rad // 2, rad, lambda y: "#E9D5FF" if y % 2 else "#F5F3FF")))
    legs = shown([(11.2, 13.0), (0, 4.4)], ROCKET_CYCLE, r(-1, 17, 1, 2, STEEL_DK) + r(7, 17, 1, 2, STEEL_DK))
    return moving(path, ROCKET_CYCLE, body + flame + legs) + "".join(puffs)


# ---------------------------------------------------------------------------- assembly

CSS = """
svg{background:#0B0B2B}
.fb{opacity:0}
.fa{animation:fa 1s steps(1) infinite}
.fb{animation:fb 1s steps(1) infinite}
@keyframes fa{0%{opacity:1}50%{opacity:0}}
@keyframes fb{0%{opacity:0}50%{opacity:1}}
@keyframes drift{from{transform:translateX(var(--a))}to{transform:translateX(var(--b))}}
@keyframes bob{0%{transform:translateY(0)}50%{transform:translateY(var(--h))}}
@keyframes blink{0%{opacity:1}70%{opacity:.15}}
@keyframes pulse{0%{opacity:.14}50%{opacity:.26}}
@keyframes heart{0%{opacity:0}60%{opacity:1;transform:translateY(0)}80%{opacity:1;transform:translateY(-2px)}100%{opacity:0}}
@keyframes shoot{0%{opacity:0;transform:translate(60px,2px)}6%{opacity:1}30%{opacity:1;transform:translate(150px,32px)}31%,100%{opacity:0}}
@media(prefers-reduced-motion:reduce){*{animation:none!important}.fb{opacity:0}}
"""


def build():
    rng = random.Random(2077)
    scene = "".join([
        sky(), stars(rng), planet(), shooting_star(), sun(), clouds(), cargo_ship(), floating_island(),
        far_city(rng), city(rng), launch_pad(), traffic(), monorail(), jetpack_bot(), rocket_scene(),
        promenade(rng), drone(), walker(), wheel_bot(), ufo_scene(),
    ])
    body = f'<g transform="scale({PX})" shape-rendering="crispEdges">{scene}</g>'
    return doc(W, H, "Nitish — portfolio", CSS, body,
               "Pixel-art animation of a utopian city at dawn: hover cars stream through sky lanes, a monorail "
               "glides past white garden towers, a reusable rocket launches and lands, robots stroll the promenade, "
               "and a UFO keeps abducting a robot dog and dropping it back.")
