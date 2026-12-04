"""Folio's clockwork miner, whom a mine (scripts/mine.gd) winds up to break ore in the metal node's pit: a worker on
the clockwork frame (tools/folio/clockwork.py) in a blue smock and a leather apron, a cream kerchief at its neck, a
pale wooden head with a dark moustache under a brass helmet whose lamp glows, and an iron pick with steel points.

Clips, in place: Idle and Walk, its pick on its shoulder; Pick, a loop of swings from overhead whose point strikes the
ore before it at the mark `hit`; Gather, once, crouching to take up a lump from the ground before it in its left
mitten at `grab` and standing again with it at its side; Throw, once, lobbing the lump underarm from its left side,
letting it go at `throw`. The skeleton's extras give `strike`, where the pick's point strikes, `grab`, where the
left mitten takes the lump up, in Godot's metres from the figure's foot, and `speed`, the metres a second its Walk
goes at.

Each paint is a colour and its part's number for the lens. Points are metres in Blender's space: +X the figure's
left, -Y the way it faces, +Z up, its feet on the ground at z = 0 about its middle. Every point rides on one bone.
"""
import numpy as np
from .carpentry import Work, X, Y, Z, unit
from .folly import p, BRASS, IRON, WOOD
from .rigging import at
from . import clockwork as C
from .clockwork import V, ONE, SIDES, TOOL_KNOB, HANDLE, HANGS, EYE, GRIP, held, solve, keyed, swing

FPS = C.FPS
PICK, GATHER, THROW = 1.2, 1.0, 0.9            # seconds each takes
HIT, GRAB, LET_GO = 0.62, 0.46, 0.44           # when the point strikes in Pick, the lump is taken up, and let go
MARKS = {"Pick": {"hit": HIT}, "Gather": {"grab": GRAB}, "Throw": {"throw": LET_GO}}
LOOPS = ["Idle", "Walk", "Pick"]
CLIPS = {"Idle": round(C.IDLE * FPS), "Walk": round(C.WALK * FPS), "Pick": round(PICK * FPS),
         "Gather": round(GATHER * FPS), "Throw": round(THROW * FPS)}
SHEETS = {"Idle": 8, "Walk": 6, "Pick": 10, "Gather": 8, "Throw": 8}     # how many frames of each clip --shots shows

# paints: (sRGB colour, part)
SMOCK = (0.38, 0.47, 0.62), 4
APRON = (0.53, 0.38, 0.27), 6
KERCHIEF = (0.94, 0.90, 0.79), 2
FACE = (0.86, 0.72, 0.55), 12
MOUSTACHE = (0.27, 0.22, 0.20), 1
NOSE = (0.86, 0.52, 0.42), 8
HELMET = (0.82, 0.65, 0.31), 9
BRIM = (0.60, 0.46, 0.26), 5
LAMP = (1.0, 0.88, 0.58), 3
STEEL = (0.84, 0.86, 0.90), 0

EYE_AT = 0.415                                 # the pick's eye, up its handle from the knob
POINT = V(0.0, -0.168, 0.372)                  # the tip of its point, from the knob
GROUND = V(0.05, -0.25, 0.065)                 # where the left mitten takes the lump up, in the figure's frame


# ---------------------------------------------------------------- clips

def idle(t):
    return C.idle(t)


# the swing: (seconds, grip, handle, point) in the figure's frame, and the body's lean, bob and turn
SWING = [(0.00, V(-0.05, 0.03, 0.75), V(-0.10, 0.55, 0.83), V(0.0, -0.8, 0.6)),
         (0.30, V(-0.05, 0.05, 0.77), V(-0.08, 0.66, 0.75), V(0.0, -0.7, 0.7)),
         (0.50, V(-0.04, -0.12, 0.66), V(-0.04, -0.35, 0.94), V(0.0, -0.95, -0.3)),
         (HIT, V(-0.03, -0.22, 0.36), V(0.0, -0.92, -0.25), V(0.0, 0.26, -0.96)),
         (0.74, V(-0.03, -0.20, 0.37), V(0.0, -0.93, -0.20), V(0.0, 0.2, -0.98)),
         (0.88, V(-0.04, -0.17, 0.41), V(0.0, -0.80, 0.42), V(0.0, -0.3, -0.9)),
         (PICK, V(-0.05, 0.03, 0.75), V(-0.10, 0.55, 0.83), V(0.0, -0.8, 0.6))]
LEAN = [(0.0, -6.0), (0.30, -9.0), (0.50, 8.0), (HIT, 24.0), (0.74, 22.0), (0.88, 12.0), (PICK, -6.0)]
BOB = [(0.0, -0.008), (0.30, -0.004), (0.50, -0.02), (HIT, -0.045), (0.74, -0.04), (0.88, -0.025), (PICK, -0.008)]
TWIST = [(0.0, -10.0), (0.30, -12.0), (0.50, -4.0), (HIT, 4.0), (0.74, 4.0), (0.88, 0.0), (PICK, -10.0)]
PICKS = [(t, held(g, h, q)) for t, g, h, q in SWING]


def pick(t):
    return solve({"bob": keyed(t, BOB), "lean": keyed(t, LEAN), "twist": keyed(t, TWIST), "look": 6.0,
                  "nod": 10.0 + 10.0 * keyed(t, [(0.0, 0.0), (HIT, 1.0), (0.88, 0.6), (PICK, 0.0)]),
                  "key": -180.0 * t / PICK, "foot_l": (0.02, 0.06, 0.0), "foot_r": (0.02, -0.04, 0.0),
                  "tool": swing(t, PICKS)})


def _crouch(t, keys):
    """The body's bow, bob and nod as it crouches through `keys` of (seconds, share of the full crouch)."""
    k = keyed(t, keys)
    return {"bob": -0.012 - 0.115 * k, "lean": 56.0 * k, "nod": 4.0 + 20.0 * k, "look": 0.0,
            "foot_l": (0.015, 0.04 * k, 0.0), "foot_r": (0.015, -0.05 * k, 0.0)}


def gather(t):
    """Crouches, takes the lump up off the ground at GRAB, and stands again holding it by its side."""
    c = _crouch(t, [(0.0, 0.0), (0.38, 1.0), (0.54, 1.0), (0.92, 0.0), (GATHER, 0.0)])
    reach = keyed(t, [(0.0, 0.0), (0.16, 0.0), (0.42, 1.0), (0.54, 1.0), (0.86, 0.0), (GATHER, 0.0)])
    hangs = solve({**c, "tool": C.SHOULDERED, "hands": {"_l": ("body", HANGS), "_r": "low"}})
    side = at(hangs["body"], HANGS)
    left = side + (GROUND - side) * reach
    c.update({"key": -90.0 * t / GATHER, "tool": C.SHOULDERED, "hands": {"_l": left, "_r": "low"}})
    return solve(c)


# the lob: (seconds, the left mitten in the body's frame), and the body's turn and lean
LOB = [(0.0, HANGS), (0.24, V(0.21, 0.17, 0.36)), (0.36, V(0.18, -0.02, 0.27)), (LET_GO, V(0.13, -0.22, 0.44)),
       (0.56, V(0.11, -0.22, 0.60)), (0.72, V(0.17, -0.10, 0.42)), (THROW, HANGS)]


def throw(t):
    """Swings the lump back from its side and lobs it underarm, letting it go at LET_GO."""
    left = keyed(t, LOB)
    return solve({"bob": keyed(t, [(0.0, -0.012), (0.24, -0.035), (LET_GO, -0.008), (THROW, -0.012)]),
                  "lean": keyed(t, [(0.0, 0.0), (0.24, 12.0), (LET_GO, -6.0), (0.6, 0.0), (THROW, 0.0)]),
                  "twist": keyed(t, [(0.0, 0.0), (0.24, 22.0), (LET_GO, -14.0), (0.6, -8.0), (THROW, 0.0)]),
                  "nod": keyed(t, [(0.0, 4.0), (0.24, 10.0), (LET_GO, -8.0), (THROW, 4.0)]),
                  "key": -90.0 * t / THROW, "foot_l": (0.015, 0.03, 0.0), "foot_r": (0.012, -0.03, 0.0),
                  "tool": C.SHOULDERED, "hands": {"_l": ("body", left), "_r": "low"}})


POSES = {"Idle": idle, "Walk": C.walk, "Pick": pick, "Gather": gather, "Throw": throw}


def godot(q):
    return [float(q[0]), float(q[2]), float(-q[1])]


def extras():
    """What scripts/miner.gd reads off the skeleton: where the point strikes, where the lump is taken up, its pace."""
    tool = pick(HIT)["tool"]
    hand = gather(GRAB)["hand_l"]
    return {"strike": godot(at(tool, TOOL_KNOB + POINT)), "grab": godot(at(hand, C.WRIST["_l"] - V(0, 0, GRIP))),
            "speed": 2.0 * C.STRIDE / C.WALK}


def misses():
    return C.misses(POSES, CLIPS)


# ---------------------------------------------------------------- pieces

def head(w, lod, hold):
    """Its pale wooden head with a dark moustache, under a brass helmet with a brim, a lamp glowing on its front."""
    sides = [16, 12, 8][lod]
    w.ball(V(0, 0, 0.70), 0.092, sides, p(FACE), hold)
    w.ball(V(0, -0.094, 0.688), 0.019, max(6, sides // 2), p(NOSE), hold)
    if lod < 2:
        for x in (-0.033, 0.033):
            w.ball(V(x, -0.083, 0.714), 0.011, 6, p(EYE), hold)
        for x in (-0.027, 0.027):
            w.ball(V(x, -0.088, 0.664), 0.024, 8, p(MOUSTACHE), hold, squash=0.62)
    else:
        w.ball(V(0, -0.084, 0.664), 0.04, 6, p(MOUSTACHE), hold, squash=0.5)
    w.lathe([(0.0, 0.128), (0.011, 0.128), (0.011, 0.1), (0.0, 0.1)], sides, V(0, 0, 0.735), Z, p(BRIM), hold,
            sharp=30.0)
    w.lathe([(0.0, 0.0), (0.0, 0.1), (0.035, 0.098), (0.066, 0.085), (0.09, 0.058), (0.104, 0.024), (0.108, 0.0)], sides,
            V(0, 0, 0.746), Z, p(HELMET), hold, sharp=60.0)
    if lod == 0:
        w.board([(-0.07, 0.0), (0.07, 0.0), (0.06, 0.02), (0.0, 0.03), (-0.06, 0.02)], V(0, 0, 0.838), Y, Z,
                -0.006, 0.006, p(BRIM), hold)
    n = [10, 8, 6][lod]
    o = V(0, -0.098, 0.782)
    w.lathe([(0.0, 0.0), (0.0, 0.026), (0.03, 0.026), (0.03, 0.0)], n, o, -Y, p(IRON), hold)
    w.lathe([(0.0, 0.029), (0.012, 0.029), (0.012, 0.0)], n, o + V(0, -0.03, 0), -Y, p(BRASS), hold, caps=(False, True))
    w.lathe([(0.0, 0.0), (0.0, 0.021), (0.004, 0.0)], n, o + V(0, -0.033, 0), -Y, p(LAMP, glow=True), hold)


def apron(w, lod, hold):
    """A leather apron hanging from the belt over its front, round the barrel and flaring a little."""
    steps = [8, 6, 4][lod]
    top, bottom = (0.142, 0.30), (0.158, 0.17)
    ways = [np.radians(a) for a in np.linspace(-62.0, 62.0, steps + 1)]
    ring = lambda r, z, a: V(np.sin(a) * r, -np.cos(a) * r, z)
    for a0, a1 in zip(ways, ways[1:]):
        quad = [ring(*top, a0), ring(*top, a1), ring(*bottom, a1), ring(*bottom, a0)]
        out = ring(1.0, 0.0, 0.5 * (a0 + a1))
        w.flat(quad, p(APRON), hold, Z, out)
        w.flat(quad[::-1], p(APRON), hold, Z, -out)


def kerchief(w, lod, hold):
    sides = [16, 12, 8][lod]
    w.lathe([(0.0, 0.088), (0.012, 0.082), (0.024, 0.064)], sides, V(0, 0, 0.594), Z, p(KERCHIEF), hold,
            caps=(False, False))
    if lod < 2:
        w.ball(V(0.0, -0.084, 0.596), 0.02, 6, p(KERCHIEF), hold, squash=0.8)


def pick_head(w, lod, hold):
    """The pick standing on its knob: a turned handle, an iron head with a point to the front and a chisel behind,
    curving down a little, steel at both ends, and a brass collar."""
    sides = [8, 6, 5][lod]
    o = TOOL_KNOB
    w.lathe([(0.0, 0.0), (0.0, 0.017), (0.022, 0.017), (0.032, 0.013), (HANDLE - 0.03, 0.012), (HANDLE, 0.014),
             (HANDLE, 0.0)], sides, o, Z, p(WOOD), hold, sharp=30.0)
    eye = o + Z * EYE_AT
    w.box(eye + V(-0.02, -0.026, -0.024), eye + V(0.02, 0.026, 0.024), p(IRON), hold)
    bend = o + V(0.0, -0.09, 0.402)
    w.tapered(eye + V(0, -0.026, 0), bend, (0.034, 0.036), (0.026, 0.026), p(IRON), hold, face=Z, ends=(False, False))
    w.tapered(bend, o + POINT + V(0, 0.03, 0.006), (0.026, 0.026), (0.012, 0.012), p(IRON), hold, face=Z, ends=(False, False))
    w.tapered(o + POINT + V(0, 0.03, 0.006), o + POINT, (0.012, 0.012), (0.002, 0.002), p(STEEL), hold, face=Z,
              ends=(False, True))
    back = o + V(0.0, 0.08, 0.404)
    w.tapered(eye + V(0, 0.026, 0), back, (0.034, 0.036), (0.034, 0.024), p(IRON), hold, face=Z, ends=(False, False))
    w.tapered(back, o + V(0.0, 0.15, 0.384), (0.034, 0.024), (0.04, 0.006), p(STEEL), hold, face=Z, ends=(False, True))
    if lod < 2:
        w.lathe([(0.0, 0.0), (0.0, 0.017), (0.014, 0.017), (0.014, 0.0)], sides, o + V(0, 0, 0.372), Z, p(BRASS), hold)


def build(lod):
    w = Work()
    C.body(w, lod, ONE("body"), p(SMOCK))
    kerchief(w, lod, ONE("body"))
    apron(w, lod, ONE("hips"))
    head(w, lod, ONE("head"))
    C.key(w, lod, ONE("key"))
    for s, _ in SIDES:
        C.arm(w, lod, s, SMOCK)
        C.leg(w, lod, s)
    pick_head(w, lod, ONE("tool"))
    return w


def shadow():
    """What casts its shadow: its body, its head under the helmet's brim, its legs, and the pick's handle and head."""
    w = C.shadow([(0.0, 0.0), (0.0, 0.095), (0.13, 0.1), (0.14, 0.128), (0.24, 0.0)], SMOCK, HELMET, WOOD)
    w.box(TOOL_KNOB + V(-0.014, -0.16, 0.37), TOOL_KNOB + V(0.014, 0.15, 0.43), p(IRON), ONE("tool"))
    return w
