"""Folio's clockwork lumberjack, whom a lumberyard (scripts/lumberyard.gd) winds up to fell its trees: a worker on the
clockwork frame (tools/folio/clockwork.py) in a red-checked shirt, with a pale wooden head, a ginger beard under a blue
knitted cap, and a felling axe with a steel bit.

Clips, in place: Idle, its axe on its shoulder; Walk, likewise; Chop, a loop of swings from over its right shoulder
whose bit strikes at the mark `hit`, a trunk standing to its front left. The skeleton's extras give `strike`, where
the bit strikes, and `edge`, the way it cuts, in Godot's metres from the figure's foot, and `speed`, the metres a
second its Walk goes at.

Each paint is a colour and its part's number for the lens. Points are metres in Blender's space: +X the figure's
left, -Y the way it faces, +Z up, its feet on the ground at z = 0 about its middle. Every point rides on one bone.
"""
import numpy as np
from .carpentry import Work, Y, unit
from .folly import p, BRASS, IRON, WOOD
from .rigging import at
from . import clockwork as C
from .clockwork import V, ONE, SIDES, TOOL_KNOB, HANDLE, EYE, held, solve, keyed, swing

FPS = C.FPS
CHOP = 1.0                                     # seconds a loop of Chop takes
HIT = 0.58                                     # when the bit strikes in Chop
MARKS = {"Chop": {"hit": HIT}}
LOOPS = ["Idle", "Walk", "Chop"]
CLIPS = {"Idle": round(C.IDLE * FPS), "Walk": round(C.WALK * FPS), "Chop": round(CHOP * FPS)}
SHEETS = {"Idle": 8, "Walk": 6, "Chop": 10}    # how many frames of each clip --shots shows

# paints: (sRGB colour, part)
SHIRT = (0.72, 0.29, 0.24), 4
CHECK = (0.40, 0.15, 0.16), 7
CAP = (0.30, 0.40, 0.64), 6
BAND = (0.22, 0.30, 0.52), 5
BOBBLE = (0.94, 0.90, 0.79), 2
FACE = (0.86, 0.72, 0.55), 12
BEARD = (0.68, 0.38, 0.20), 1
NOSE = (0.86, 0.52, 0.42), 8
STEEL = (0.84, 0.86, 0.90), 0

BIT = V(0.0, -0.107, 0.41)                     # the middle of the bit's edge, from the knob


# the swing: (seconds, grip, handle, bit) in the figure's frame, and the body's turn, lean and bob
SWING = [(0.00, V(-0.06, -0.02, 0.66), V(-0.35, 0.50, 0.79), V(-0.2, -0.6, 0.77)),
         (0.40, V(-0.07, 0.01, 0.68), V(-0.40, 0.66, 0.64), V(-0.3, -0.5, 0.80)),
         (0.52, V(-0.06, -0.17, 0.60), V(0.05, -0.30, 0.95), V(0.1, -0.95, -0.3)),
         (HIT, V(-0.02, -0.20, 0.38), V(0.85, -0.45, -0.20), V(0.0, -1.0, 0.0)),
         (0.66, V(-0.03, -0.19, 0.385), V(0.84, -0.47, -0.18), V(0.0, -1.0, 0.0)),
         (0.80, V(-0.04, -0.12, 0.47), V(0.70, -0.40, 0.20), V(0.0, -1.0, 0.2)),
         (CHOP, V(-0.06, -0.02, 0.66), V(-0.35, 0.50, 0.79), V(-0.2, -0.6, 0.77))]
TWIST = [(0.0, -32.0), (0.40, -40.0), (0.52, -14.0), (HIT, 18.0), (0.66, 18.0), (0.80, 4.0), (CHOP, -32.0)]
LEAN = [(0.0, -4.0), (0.40, -8.0), (0.52, 6.0), (HIT, 16.0), (0.66, 15.0), (0.80, 6.0), (CHOP, -4.0)]
BOB = [(0.0, -0.012), (0.40, -0.008), (0.52, -0.014), (HIT, -0.035), (0.66, -0.033), (0.80, -0.02), (CHOP, -0.012)]
AXES = [(t, held(g, h, b)) for t, g, h, b in SWING]


def idle(t):
    return C.idle(t)


def chop(t):
    return solve({"bob": keyed(t, BOB), "twist": keyed(t, TWIST), "lean": keyed(t, LEAN), "look": 22.0, "nod": 14.0,
                  "key": -180.0 * t / CHOP, "foot_l": (0.03, 0.05, 0.0), "foot_r": (0.02, -0.05, 0.0),
                  "tool": swing(t, AXES)})


POSES = {"Idle": idle, "Walk": C.walk, "Chop": chop}


def strike():
    """Where the middle of the bit's edge is as it strikes, and the way it cuts, level."""
    axe = chop(HIT)["tool"]
    way = axe[:3, :3] @ -Y
    return at(axe, TOOL_KNOB + BIT), unit(way * V(1, 1, 0))


def godot(q):
    return [float(q[0]), float(q[2]), float(-q[1])]


def extras():
    """What scripts/lumberjack.gd reads off the skeleton: where the bit strikes, the way it cuts, and its pace."""
    edge_at, edge = strike()
    return {"strike": godot(edge_at), "edge": godot(edge), "speed": 2.0 * C.STRIDE / C.WALK}


def misses():
    return C.misses(POSES, CLIPS)


# ---------------------------------------------------------------- pieces

def head(w, lod, hold):
    """Its pale wooden head with a ginger beard and moustache, under a blue knitted cap with a cream bobble."""
    sides = [16, 12, 8][lod]
    w.ball(V(0, 0, 0.70), 0.092, sides, p(FACE), hold)
    w.ball(V(0, -0.038, 0.648), 0.075, sides, p(BEARD), hold, squash=0.75)
    w.ball(V(0, -0.094, 0.688), 0.019, max(6, sides // 2), p(NOSE), hold)
    if lod < 2:
        for x in (-0.033, 0.033):
            w.ball(V(x, -0.083, 0.714), 0.011, 6, p(EYE), hold)
    if lod == 0:
        for x in (-0.023, 0.023):
            w.ball(V(x, -0.097, 0.675), 0.017, 8, p(BEARD), hold, squash=0.8)
    w.lathe([(0.0, 0.097), (0.036, 0.097)], sides, V(0, 0, 0.712), C.Z, p(BAND), hold, caps=(False, False))
    w.lathe([(0.0, 0.094), (0.03, 0.090), (0.07, 0.072), (0.105, 0.040), (0.122, 0.0)], sides, V(0, 0, 0.745), C.Z, p(CAP),
            hold, sharp=60.0)
    w.ball(V(0, 0, 0.877), 0.028, max(6, sides // 2), p(BOBBLE), hold)


def axe(w, lod, hold):
    """The felling axe standing on its knob: a turned handle, an iron head with a steel bit, a brass collar."""
    sides = [8, 6, 5][lod]
    o = TOOL_KNOB
    w.lathe([(0.0, 0.0), (0.0, 0.017), (0.022, 0.017), (0.032, 0.013), (HANDLE - 0.03, 0.012), (HANDLE, 0.013),
             (HANDLE, 0.0)], sides, o, C.Z, p(WOOD), hold, sharp=30.0)
    head = [(-0.035, 0.375), (0.02, 0.382), (0.07, 0.356), (0.09, 0.34), (0.09, 0.48), (0.07, 0.466), (0.02, 0.442),
            (-0.035, 0.448)]
    w.board(head, o, -Y, C.Z, -0.012, 0.012, p(IRON), hold)
    w.board([(0.088, 0.338), (0.109, 0.33), (0.109, 0.49), (0.088, 0.482)], o, -Y, C.Z, -0.0125, 0.0125, p(STEEL), hold)
    if lod < 2:
        w.lathe([(0.0, 0.0), (0.0, 0.017), (0.014, 0.017), (0.014, 0.0)], sides, o + V(0, 0, 0.356), C.Z, p(BRASS), hold)


def build(lod):
    sides = [16, 12, 8][lod]
    checked = lambda k, turn: p(SHIRT) if k < 1 or k > 8 or (k + int(turn * sides / 2)) % 2 == 0 else p(CHECK)
    w = Work()
    C.body(w, lod, ONE("body"), checked)
    head(w, lod, ONE("head"))
    C.key(w, lod, ONE("key"))
    for s, _ in SIDES:
        C.arm(w, lod, s, SHIRT)
        C.leg(w, lod, s)
    axe(w, lod, ONE("tool"))
    return w


def shadow():
    """What casts its shadow: its body, head and cap, its legs, and the axe's handle and head."""
    w = C.shadow([(0.0, 0.0), (0.0, 0.095), (0.2, 0.08), (0.27, 0.0)], SHIRT, FACE, WOOD)
    w.box(TOOL_KNOB + V(-0.012, -0.1, 0.34), TOOL_KNOB + V(0.012, 0.03, 0.48), p(IRON), ONE("tool"))
    return w
