"""Folio's pithead, which a mine (scripts/mine.gd) puts up on the metal node's rim, in the towers' livery
(tools/folio/folly.py): a clockwork crane on a stone plinth, its jib out over the pit, and an ore bin on the shelf
beside it that the crane swings its kibble round to, its heap growing as metal comes in.

The plinth is laid in courses with lighter quoins at its corners under a cap, a brass ring on top for the crane to
turn on. The crane is a dark timber post on a cross of timbers with knees, the jib through its head on a pair of
braces, iron ties from the post's top to both ends of the jib, a blue counterweight bound in brass under its short
end and a red pennant over all; the rope runs up the post's front from the drum, over a brass guide wheel and along
under the jib to the sheave at its tip. Pieces of their own, each about the point it turns or hangs from: the drum,
turning on its axle with the brass key that winds it; the sheave; the rope that hangs from the sheave, a metre of it
down from its top; the kibble, an iron-hooped tub of staves, about the pivots of its bail; the bail and its hook; and
a lump of ore of each kind about its middle. The bin is an open box of boards on corner posts, its heap in TIERS of
lumps, each its own piece.

Plinth and bin stand with z = 0 at the highest ground under them, reaching SUNK below. Each paint is a colour and its
part's number for the lens. Points are metres in Blender's space: +X its left, -Y the way it faces, toward the pit,
+Z up; the crane turns about the Z axis.
"""
import numpy as np
from .carpentry import Work, paint, unit, X, Y, Z
from .folly import STONE, QUOIN, PLINTH, TIMBER, WOOD, BRASS, IRON, ROOF, RED, CORD, p, course_parts
from .vein import KINDS, GLINTS, PARTS, hull

NOTHING = {}
V = lambda *a: np.array(a, dtype=np.float64)

HALF, TOP, SUNK = 0.42, 0.5, 0.6               # the plinth: half its width and its top; how far it reaches below z = 0
FOOTING, CAP = 0.47, 0.46                      # half the widths of its footing and its cap
COURSES = 3
POST, HEAD = 0.13, 2.0                         # the post's side and its top
JIB, JIB_SIZE = 1.62, (0.09, 0.11)             # the jib's middle height, and its width and depth
REACH, BACK = 1.85, 0.6                        # from the post's middle to where the rope hangs, and to the jib's short end
SHEAVE, GUIDE, ROPE = 0.065, 0.035, 0.008      # the sheave's and the guide wheel's radii at the rope, and the rope's
UNDER = JIB - JIB_SIZE[1] / 2.0 - ROPE - 0.001  # the rope's middle, under the jib
AXLE = V(0.0, -(REACH - SHEAVE), UNDER - SHEAVE)  # the sheave's axle
HANG = V(0.0, -REACH, AXLE[2])                 # where the rope leaves the sheave
DRUM, DRUM_R = V(0.0, -0.16, 0.9), 0.064       # the drum's axle, and the rope's radius on it
TUB = (-0.16, 0.125), (0.09, 0.15)             # the kibble's bottom and rim: (height, radius) from its pivots
HOOK = 0.29                                    # the top of the bail's hook over the pivots
LUMP = 0.055                                   # a lump's size
BIN, WALL, FLOOR = 0.4, 0.34, 0.05             # the bin: half its width at its posts' middles, its walls' and floor's tops
TIERS, TIER = 5, 0.07                          # the heap's tiers, and how much each raises it


def godot(q):
    """A point of Blender's space in Godot's: +Y up, +Z toward Blender's -Y."""
    return [float(q[0]), float(q[2]), float(-q[1])]


def _ordered(a, b):
    a, b = np.asarray(a, dtype=np.float64), np.asarray(b, dtype=np.float64)
    return np.minimum(a, b), np.maximum(a, b)


def plinth():
    """The stone plinth the crane turns on."""
    w = Work()
    w.box((-FOOTING, -FOOTING, -SUNK), (FOOTING, FOOTING, 0.08), p(PLINTH), NOTHING)
    rises = np.linspace(0.08, TOP - 0.06, COURSES + 1)
    for k, (z0, z1) in enumerate(zip(rises[:-1], rises[1:])):
        w.box((-HALF, -HALF, z0), (HALF, HALF, z1), course_parts(STONE, k), NOTHING)
        long, short = (0.2, 0.12) if k % 2 == 0 else (0.12, 0.2)
        for sx in (-1.0, 1.0):
            for sy in (-1.0, 1.0):
                lo, hi = _ordered((sx * (HALF + 0.008), sy * (HALF + 0.008), z0 + 0.004),
                                  (sx * (HALF - long), sy * (HALF - short), z1 - 0.004))
                w.box(lo, hi, p(QUOIN), NOTHING)
    w.box((-CAP, -CAP, TOP - 0.06), (CAP, CAP, TOP), p(PLINTH), NOTHING)
    w.lathe([(0.0, 0.21), (0.022, 0.21), (0.022, 0.17), (0.0, 0.17)], 24, V(0, 0, TOP), Z, p(BRASS), NOTHING,
            sharp=30.0, caps=(False, False))
    return w


def crane():
    """What turns on the plinth but the drum, the sheave and what hangs from it."""
    w = Work()
    foot = TOP + 0.022
    w.box((-0.3, -0.055, foot), (0.3, 0.055, foot + 0.07), p(TIMBER), NOTHING)
    w.box((-0.055, -0.3, foot), (0.055, 0.3, foot + 0.065), p(TIMBER), NOTHING)
    for way in (X, -X, Y, -Y):
        w.beam(way * 0.27 + Z * (foot + 0.065), way * POST / 2.0 + Z * (TOP + 0.28), (0.05, 0.05), p(TIMBER), NOTHING,
               face=np.cross(way, Z))
    w.box((-POST / 2, -POST / 2, foot + 0.065), (POST / 2, POST / 2, HEAD), p(TIMBER), NOTHING)
    w.box((-0.085, -0.085, HEAD), (0.085, 0.085, HEAD + 0.03), p(IRON), NOTHING)
    tip = -(REACH - SHEAVE) - 0.03
    w.box((-JIB_SIZE[0] / 2, tip, JIB - JIB_SIZE[1] / 2), (JIB_SIZE[0] / 2, BACK, JIB + JIB_SIZE[1] / 2), p(TIMBER),
          NOTHING)
    for x in (-0.06, 0.06):
        w.beam((x, -POST / 2, JIB - 0.62), (x, -0.78, JIB - JIB_SIZE[1] / 2), (0.028, 0.05), p(TIMBER), NOTHING, face=X)
    over = JIB + JIB_SIZE[1] / 2
    for end in ((0.0, tip + 0.05, over), (0.0, BACK - 0.05, over)):
        w.cord([(0.0, -0.03 if end[1] < 0 else 0.03, HEAD - 0.03), end], 0.007, 6, p(IRON), NOTHING)
    # the counterweight under the short end, bound in brass
    low = JIB - JIB_SIZE[1] / 2
    w.box((-0.11, BACK - 0.3, low - 0.22), (0.11, BACK - 0.04, low), p(ROOF), NOTHING)
    for y in (BACK - 0.26, BACK - 0.11):
        w.box((-0.116, y, low - 0.226), (0.116, y + 0.026, low), p(BRASS), NOTHING)
    # the pennant
    w.lathe([(0.0, 0.009), (0.34, 0.009), (0.36, 0.0)], 6, V(0, 0, HEAD + 0.03), Z, p(IRON), NOTHING)
    w.board([(0.0, HEAD + 0.36), (0.0, HEAD + 0.22), (0.27, HEAD + 0.3)], V(0, 0, 0), Y, Z, -0.004, 0.004, p(RED), NOTHING)
    # the drum's cheeks on the post's sides, and its bearings
    for s in (-1.0, 1.0):
        x = s * (POST / 2 + 0.006)
        w.board([(0.04, DRUM[2] - 0.07), (DRUM[1] - 0.02, DRUM[2] - 0.08), (DRUM[1] - 0.06, DRUM[2]),
                 (DRUM[1] - 0.02, DRUM[2] + 0.08), (0.04, DRUM[2] + 0.07)], V(x, 0, 0), Y, Z, -0.006, 0.006, p(TIMBER),
                NOTHING)
        w.lathe([(0.0, 0.0), (0.0, 0.024), (0.012, 0.024), (0.012, 0.0)], 8, V(s * (POST / 2 + 0.012), DRUM[1], DRUM[2]),
                X * s, p(IRON), NOTHING)
    # the sheave's cheeks at the jib's tip and its pin; the guide wheel's under the jib by the post
    for s in (-1.0, 1.0):
        x = s * 0.026
        w.board([(AXLE[1] - 0.045, low + 0.004), (AXLE[1] + 0.045, low + 0.004), (AXLE[1] + 0.045, AXLE[2]),
                 (AXLE[1] + 0.02, AXLE[2] - 0.035), (AXLE[1] - 0.02, AXLE[2] - 0.035), (AXLE[1] - 0.045, AXLE[2])],
                V(x, 0, 0), Y, Z, -0.004, 0.004, p(IRON), NOTHING)
    w.lathe([(-0.034, 0.0), (-0.034, 0.011), (0.034, 0.011), (0.034, 0.0)], 8, AXLE + V(0, 0, 0), X, p(BRASS), NOTHING)
    guide = V(0.0, DRUM[1] - DRUM_R - GUIDE, UNDER - GUIDE)
    for s in (-1.0, 1.0):
        w.board([(guide[1] - 0.03, low + 0.004), (guide[1] + 0.03, low + 0.004), (guide[1] + 0.03, guide[2]),
                 (guide[1] - 0.03, guide[2])], V(s * 0.02, 0, 0), Y, Z, -0.003, 0.003, p(IRON), NOTHING)
    w.lathe([(-0.014, 0.0), (-0.014, GUIDE - ROPE + 0.004), (-0.004, GUIDE - ROPE), (0.004, GUIDE - ROPE),
             (0.014, GUIDE - ROPE + 0.004), (0.014, 0.0)], 12, guide, X, p(BRASS), NOTHING, sharp=60.0)
    # the rope: up the post's front from the drum, over the guide wheel and along under the jib to the sheave's top
    up = DRUM[1] - DRUM_R
    path = [V(0.0, up, DRUM[2]), V(0.0, up, guide[2])]
    path += [guide + GUIDE * (np.cos(a) * Y + np.sin(a) * Z) for a in np.radians([20, 45, 70])]
    path += [V(0.0, guide[1], UNDER), V(0.0, AXLE[1], UNDER)]
    w.cord(path, ROPE, 6, p(CORD), NOTHING)
    return w


def drum():
    """The drum about its axle, the rope wound on it, the brass key that winds it on the axle's left end."""
    w = Work()
    w.lathe([(-0.09, 0.0), (-0.09, 0.012), (0.105, 0.012), (0.105, 0.0)], 8, V(0, 0, 0), X, p(IRON), NOTHING)
    w.lathe([(-0.056, 0.0), (-0.056, 0.085), (-0.046, 0.085), (-0.046, 0.0)], 16, V(0, 0, 0), X, p(IRON), NOTHING)
    w.lathe([(0.046, 0.0), (0.046, 0.085), (0.056, 0.085), (0.056, 0.0)], 16, V(0, 0, 0), X, p(IRON), NOTHING)
    coils = 7
    profile = [(-0.046, DRUM_R - 0.006)]
    for k in range(coils):
        x = -0.046 + 0.092 * (k + 0.5) / coils
        profile += [(x, DRUM_R + 0.002)]
    profile += [(0.046, DRUM_R - 0.006)]
    w.lathe(profile, 14, V(0, 0, 0), X, p(CORD), NOTHING, sharp=80.0, caps=(False, False))
    w.lathe([(0.0, 0.0), (0.0, 0.016), (0.05, 0.014), (0.06, 0.0)], 8, V(0.105, 0, 0), X, p(BRASS), NOTHING)
    bow = [((0.03 + 0.042 * abs(np.cos(a))) * np.cos(a), (0.03 + 0.042 * abs(np.cos(a))) * np.sin(a))
           for a in np.linspace(0.0, 2.0 * np.pi, 32, endpoint=False)]
    w.board(bow, V(0.15, 0, 0), Y, Z, 0.0, 0.016, p(BRASS), NOTHING)
    return w


def sheave():
    """The grooved sheave about its axle, its web quartered so that it shows turning."""
    w = Work()
    quarters = lambda k, turn: paint(IRON[0], IRON[1] if int(turn * 4) % 2 == 0 else (IRON[1] + 6) % 13)
    w.lathe([(-0.018, 0.0), (-0.018, SHEAVE + 0.01), (-0.006, SHEAVE + 0.01), (-0.004, SHEAVE - ROPE),
             (0.004, SHEAVE - ROPE), (0.006, SHEAVE + 0.01), (0.018, SHEAVE + 0.01), (0.018, 0.0)], 16, V(0, 0, 0), X,
            quarters, NOTHING, sharp=60.0)
    w.lathe([(-0.024, 0.0), (-0.024, 0.02), (0.024, 0.02), (0.024, 0.0)], 8, V(0, 0, 0), X, p(BRASS), NOTHING)
    return w


def rope():
    """A metre of rope hanging down from its top."""
    w = Work()
    w.lathe([(0.0, ROPE), (1.0, ROPE)], 6, V(0, 0, 0), -Z, p(CORD), NOTHING, caps=(False, False))
    return w


def _tub_radius(z):
    (z0, r0), (z1, r1) = TUB
    return r0 + (r1 - r0) * (z - z0) / (z1 - z0)


def kibble():
    """The tub about its bail's pivots: staves inside and out, two iron hoops, and lugs for the bail."""
    w = Work()
    (z0, r0), (z1, r1) = TUB
    staves = lambda k, turn: p(TIMBER) if k >= 3 else course_parts(WOOD, int(turn * 14))
    w.lathe([(z0, 0.0), (z0, r0), (z1, r1), (z1, r1 - 0.014), (z0 + 0.03, r0 - 0.011), (z0 + 0.03, 0.0)], 14, V(0, 0, 0),
            Z, staves, NOTHING, sharp=50.0)
    for z in (z0 + 0.03, z1 - 0.035):
        r = _tub_radius(z)
        w.ring([(-0.013, r - 0.002), (0.013, r - 0.002), (0.013, r + 0.005), (-0.013, r + 0.005)], 14, V(0, 0, z), Z,
               p(IRON), NOTHING)
    r = _tub_radius(0.0)
    for s in (-1.0, 1.0):
        lo, hi = _ordered((s * (r - 0.006), -0.024, -0.035), (s * (r + 0.016), 0.024, 0.035))
        w.box(lo, hi, p(IRON), NOTHING)
    return w


def bail():
    """The iron bail from pivot to pivot over the tub, and the ring at its top that the rope's hook takes."""
    w = Work()
    reach = _tub_radius(0.0) + 0.024
    w.cord([V(reach * np.cos(a), 0.0, 0.25 * np.sin(a)) for a in np.linspace(0.0, np.pi, 15)], 0.008, 6, p(IRON),
           NOTHING)
    for s in (-1.0, 1.0):
        w.lathe([(-0.008, 0.0), (-0.008, 0.016), (0.008, 0.016), (0.008, 0.0)], 8, V(s * reach, 0, 0), X, p(IRON),
                NOTHING)
    w.ring([(0.006 * np.cos(t), 0.02 + 0.006 * np.sin(t)) for t in np.linspace(0.0, 2.0 * np.pi, 6, endpoint=False)], 6,
           V(0.0, 0.0, 0.268), X, p(BRASS), NOTHING, steps=10)
    return w


def lump(w, at, size, kind, part, rng, points=12):
    """A lump of ore about `at`, `size` across, faceted and glinting as the vein's ores."""
    look = KINDS[kind]
    ways = rng.normal(size=(points, 3))
    ways /= np.linalg.norm(ways, axis=1)[:, None]
    pts = ways * np.array([size, size * 0.85, size * 0.75]) * rng.uniform(0.85, 1.05, (points, 1))
    c, s = np.cos(rng.uniform(0, 2 * np.pi)), np.sin(rng.uniform(0, 2 * np.pi))
    pts = pts @ np.array([[c, s, 0.0], [-s, c, 0.0], [0.0, 0.0, 1.0]]) + np.asarray(at)
    for f in hull(pts):
        corners = [pts[f[0]], pts[f[1]], pts[f[2]]]
        n = unit(np.cross(corners[1] - corners[0], corners[2] - corners[0]))
        glints = look["glint"] is not None and rng.uniform() < GLINTS
        colour = look["glint"] if glints else look["body"][rng.integers(len(look["body"]))]
        w.flat(corners, paint(colour, part), NOTHING, u=np.cross(n, Z) if abs(n[2]) < 0.95 else None, outward=n)


def loose(kind):
    """One lump of `kind` about its middle, as a miner carries it."""
    w = Work()
    lump(w, V(0, 0, 0), LUMP, kind, 9 if kind == "tan" else 2, np.random.default_rng(41 if kind == "tan" else 42))
    return w


def bin_():
    """The ore bin without its heap: an open box of boards on four corner posts, on sills, with a boarded floor."""
    w = Work()
    post = 0.035
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            w.box((sx * BIN - post, sy * BIN - post, -SUNK), (sx * BIN + post, sy * BIN + post, WALL + 0.05), p(TIMBER),
                  NOTHING)
            w.box((sx * BIN - post - 0.006, sy * BIN - post - 0.006, WALL + 0.05),
                  (sx * BIN + post + 0.006, sy * BIN + post + 0.006, WALL + 0.065), p(BRASS), NOTHING)
    inside = BIN - post
    rises = np.linspace(0.0, WALL, 4)
    for k, (z0, z1) in enumerate(zip(rises[:-1], rises[1:])):
        for way, across in ((Y, X), (-Y, X), (X, Y), (-X, Y)):
            lo, hi = _ordered(way * (BIN - 0.012) - across * inside + Z * (z0 + 0.003),
                              way * (BIN + 0.012) + across * inside + Z * (z1 - 0.003))
            w.box(lo, hi, course_parts(WOOD, k + (1 if abs(way[0]) > 0 else 0)), NOTHING)
    for way, across in ((Y, X), (-Y, X), (X, Y), (-X, Y)):
        lo, hi = _ordered(way * (BIN - 0.03) - across * inside + Z * -SUNK, way * (BIN + 0.03) + across * inside)
        w.box(lo, hi, p(TIMBER), NOTHING)
    boards = 5
    for k in range(boards):
        x0, x1 = -inside + 2 * inside * k / boards + 0.003, -inside + 2 * inside * (k + 1) / boards - 0.003
        w.box((x0, -inside, FLOOR - 0.024), (x1, inside, FLOOR), course_parts(WOOD, k + 1), NOTHING)
    return w


def tier(k):
    """The heap's k-th tier from the floor up, lumps of both kinds over a narrower round than the tier below."""
    w = Work()
    rng = np.random.default_rng(300 + k)
    half = (BIN - 0.07) * (1.0 - 0.17 * k)
    step = 0.085
    z = FLOOR + 0.04 + k * TIER
    rows = max(1, int(2.0 * half / step))
    for i in range(rows):
        for j in range(rows):
            at = V(-half + (i + 0.5 + 0.5 * (j % 2)) * 2.0 * half / (rows + 0.5), -half + (j + 0.5) * 2.0 * half / rows, z)
            at += V(rng.uniform(-0.015, 0.015), rng.uniform(-0.015, 0.015), rng.uniform(-0.012, 0.012))
            kind = "tan" if rng.uniform() < 0.5 else "grey"
            lump(w, at, rng.uniform(0.036, 0.05), kind, PARTS[(i + 2 * j) % len(PARTS)], rng, points=10)
    return w
