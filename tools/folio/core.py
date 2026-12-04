"""Folio's clockwork core, the tower on the siege's hill top that the knight defends (scripts/clockwork_core.gd), in
the towers' livery (tools/folio/folly.py): a great clock whose works stand open to the weather. This is all of it
that stands still; tools/folio/core_works.py is all that moves.

From the ground up: a ragged court of flagstones; two steps of plinth; a stone storey on a battered foot, coursed,
with a pier of quoins at each corner and a lamp of elixir on an iron arm from each pier; a string course and a
boarded deck; the works, an open storey of four posts under arched braces, where four great wheels turn about the
glowing heart on an iron ring beam; a jettied clock storey, half-timbered, a blue dial in each face between two
bays, each a window over a brace; a slated skirt with a gablet and a glowing oculus over each dial, a slated spire,
and a brass finial for the armillary to turn on.

The stone storey's four faces: at the front a porch, a coursed doorcase under a slated hood, its arched door of
planks on strap hinges; on the left the bearers of a train of three wheels; on the right the case of the pendulum,
an arched recess between two piers where the weights hang; at the back the escutcheon of the great key, a gauge and
two copper pipes.

`lod` is the detail level, 0 the finest: the coarser levels keep every member the tower is known by and drop what no
longer shows at their distance. Each paint is a colour and its part's number for the lens, which inks a line
wherever two parts meet. Points are metres in Blender's space: +X the tower's left, -Y the way it faces, +Z up, the
ground at z = 0.
"""
import numpy as np
from .carpentry import Work, paint, unit, X, Y, Z, detail
from . import folly as F
from .folly import p, course_parts, on_face, face_box, face_beam, FACES

V = lambda *a: np.array(a, dtype=np.float64)
NOTHING = {}

# paints of its own: (sRGB colour, part)
FLAG = (0.76, 0.73, 0.66), 0
COPPER = (0.80, 0.52, 0.37), 5
DIAL = (0.24, 0.32, 0.55), 6
ASHLAR = (0.89, 0.86, 0.78), 4                 # dressed stone laid on the quoins' own: voussoirs and jambs

FLAGS = 0.7, 5, 3.62                           # a flag's side, how many lie each way of the middle, how far out a flag's middle may lie
STEPS = (2.45, 0.17), (2.25, 0.34)             # the plinth's steps: half width and top
COURT = FLAGS[2] + 0.7 * FLAGS[0]              # how far out the court's farthest corner lies
FLOOR = STEPS[-1][1]
TALUS = 2.02, 1.0                              # the battered foot: its half width on the plinth, and its top
WALL, BASE = 1.74, 2.85                        # the stone storey's face and its top
PIER = 1.86, 0.40, 0.56                        # a corner pier's face, and how far its quoins run back, short and long
BAND, DECK = 3.0, 3.05                         # the string course's top and the deck's
POST, POST_HALF = 1.42, 0.11                   # the works' posts
HEAD = 4.65, 4.85                              # their head beam
BEARER = 0.92                                  # the iron ring beam's middle, from the tower's: within the wheels
STOREY, PANEL = 1.80, 1.76                     # the clock storey's timbers' face, and its plaster's
SILL, PLATE = (4.85, 4.99), (6.53, 6.65)
DIAL_Z, DIAL_R = 5.76, 0.72                    # a dial's middle and its face's radius
STUD = 0.88, 0.98                              # the studs either side of a dial
EAVES, SKIRT, TIP = (2.04, 6.78), (1.16, 7.42), (0.09, 9.90)   # the roof: half width and height at the eaves, the spire's foot, its tip
GABLET = 0.58, 6.88, 7.68, 1.90                # a gablet: half width, foot, apex, face
CROWN = 8.80                                   # the brass crown round the spire
SPINDLE = 10.36                                # the finial's top, where the armillary turns
# the porch, the pendulum's case, the wheels' and the key's places, which core_works.py hangs its pieces on
PORCH = 0.95, 2.14, 2.42                       # half width, face, top of its courses
DOOR = 0.56, 1.50                              # the arch's radius and spring
CASE = 0.54, 0.70, 1.80, 2.06, 1.92            # half its recess, half its width, its back, its face, its arch's spring
CASE_SILL = 0.50
HEART = V(0.0, 0.0, 3.90), 0.40                # the heart's middle and radius
AXLE, WHEEL_D = 3.86, 1.10                     # the great wheels' axles' height, and their plane from the middle
PINION = 0.546, 0.651                          # a great wheel's pinion: across and up from the wheel's axle
PINION_SIDE = 1.0, 1.0, -1.0, -1.0             # which way across, in each face: opposite wheels share an axle, their pinions an arbor
TRAIN_D = WALL + 0.15                          # the outer train's plane
TRAIN = (-0.25, 1.55), (0.128, 2.262), (0.653, 2.216)   # its three axles, across the left face and up
KEY_Z = 1.55
PIVOT_Z, ESCAPE = 2.20, 0.19                   # the pendulum's pivot, and the escape wheel's arbor over it
SWING_D = CASE[2] + 0.12                       # the plane the pendulum swings in


def _arch(r, spring, a0=0.0, a1=np.pi, steps=12):
    return [(r * np.cos(a), spring + r * np.sin(a)) for a in np.linspace(a0, a1, steps + 1)]


def _courses(w, lo, hi, z0, z1, count, spec, first=0):
    """Stone in `count` level courses round the four faces, from half width `lo` at z0 to `hi` at z1, every other
    course another part."""
    for k in range(count):
        f0, f1 = k / count, (k + 1) / count
        h0, h1 = lo + (hi - lo) * f0, lo + (hi - lo) * f1
        a, b = z0 + (z1 - z0) * f0, z0 + (z1 - z0) * f1
        for out, way in FACES:
            w.flat([on_face(out, way, h0, -h0, a), on_face(out, way, h0, h0, a), on_face(out, way, h1, h1, b),
                    on_face(out, way, h1, -h1, b)], course_parts(spec, first + k), NOTHING, way, out)


def court(w, lod):
    """Flagstones about the plinth, their edge ragged."""
    if lod == 3:
        return
    side, each, far = FLAGS
    rng = np.random.default_rng(7)
    for i in range(-each, each):
        for j in range(-each, each):
            cx, cy = (i + 0.5) * side, (j + 0.5) * side
            tint = rng.uniform(-0.035, 0.035)
            if np.hypot(cx, cy) > far or max(abs(cx), abs(cy)) + 0.5 * side <= STEPS[0][0]:
                continue
            stone = paint(np.clip(np.array(FLAG[0]) + tint, 0.0, 1.0), (0, 6, 3, 9)[(i % 2) + 2 * (j % 2)])
            lo, hi = V(cx - 0.5 * side + 0.012, cy - 0.5 * side + 0.012, -0.15), V(cx + 0.5 * side - 0.012, cy + 0.5 * side - 0.012, 0.03)
            if lod < 2:
                w.box(lo, hi, stone, NOTHING, skip=((2, -1),))
            else:
                w.flat([(lo[0], lo[1], hi[2]), (hi[0], lo[1], hi[2]), (hi[0], hi[1], hi[2]), (lo[0], hi[1], hi[2])], stone, NOTHING, X, Z)


def base(w, lod):
    """The plinth's steps, the battered foot, the coursed walls, the corner piers and the string course."""
    below = -0.5
    for k, (half, top) in enumerate(STEPS):
        w.box((-half, -half, below), (half, half, top), course_parts(F.PLINTH, k), NOTHING, skip=((2, -1),))
        below = top - 0.02
    _courses(w, TALUS[0], WALL, FLOOR, TALUS[1], 2 if lod < 3 else 1, F.PLINTH, 1)
    _courses(w, WALL, WALL, TALUS[1], BASE, 6 if lod < 2 else 3 if lod < 3 else 1, F.STONE)
    face, short, long = PIER
    count = 8 if lod < 2 else 4 if lod < 3 else 1
    rises = np.linspace(FLOOR, BASE, count + 1)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            for k, (z0, z1) in enumerate(zip(rises[:-1], rises[1:])):
                a, b = (long, short) if (k + (sx * sy > 0)) % 2 else (short, long)
                x0, x1 = sorted((sx * (face - a), sx * face))
                y0, y1 = sorted((sy * (face - b), sy * face))
                gap = 0.005 if count > 1 else 0.0
                w.box((x0, y0, z0 + gap), (x1, y1, z1 - gap), course_parts(F.QUOIN, k), NOTHING, skip=((2, -1),) if k == 0 else ())
    w.box((-1.90, -1.90, BASE), (1.90, 1.90, BASE + 0.07), p(F.PLINTH), NOTHING, skip=((2, -1),) if lod > 1 else ())
    w.box((-1.97, -1.97, BASE + 0.07), (1.97, 1.97, BAND), p(F.QUOIN), NOTHING)
    if lod < 2:
        w.box((-1.93, -1.93, BASE + 0.035), (1.93, 1.93, BASE + 0.07), p(F.BRASS), NOTHING, skip=((2, -1), (2, 1)))
        # a table of corbels under the string course, broken by the porch's hood
        for k, (out, way) in enumerate(FACES):
            for u in np.linspace(-1.2, 1.2, 9):
                if k or abs(u) > 0.2:
                    face_box(w, out, way, u - 0.06, u + 0.06, BASE - 0.15, BASE, WALL - 0.01, WALL + 0.10, F.QUOIN, NOTHING, skip=((1, -1), (2, 1)))


def lamps(w, lod):
    """A lamp of elixir in a brass cage, hung from an iron arm on each pier."""
    if lod == 3:
        return
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            out = unit(V(sx, sy, 0.0))
            side = np.cross(Z, out)
            root = V(sx * PIER[0], sy * PIER[0], 2.46) - out * 0.02
            hang = root + out * 0.50
            w.beam(root, hang + out * 0.05, (0.045, 0.045), p(F.IRON), NOTHING, face=Z)
            if lod < 2:
                w.beam(root - Z * 0.36, root + out * 0.34 - Z * 0.03, (0.03, 0.03), p(F.IRON), NOTHING, face=side)
                w.block(root - Z * 0.18, (out, side, Z), (0.02, 0.07, 0.24), p(F.BRASS), NOTHING)
                w.cord([hang - Z * 0.02, hang - Z * 0.13], 0.008, 4, p(F.IRON), NOTHING)
            top = hang - Z * 0.13
            w.lathe([(0.0, 0.0), (0.05, 0.02), (0.11, 0.13), (0.125, 0.13), (0.125, 0.0)], 4, top, -Z, p(F.BRASS), NOTHING,
                    sharp=20.0, start=out)
            w.block(top - Z * 0.245, (out, side, Z), (0.072, 0.072, 0.12), p(F.ELIXIR, True), NOTHING, skip=((2, -1), (2, 1)))
            w.block(top - Z * 0.38, (out, side, Z), (0.095, 0.095, 0.015), p(F.BRASS), NOTHING)
            if lod < 2:
                for a in (-1.0, 1.0):
                    for b in (-1.0, 1.0):
                        corner = top + out * a * 0.08 + side * b * 0.08
                        w.beam(corner - Z * 0.125, corner - Z * 0.365, (0.02, 0.02), p(F.BRASS), NOTHING, face=out)
                w.lathe([(0.0, 0.03), (0.05, 0.012), (0.08, 0.0)], 4, top - Z * 0.395, -Z, p(F.BRASS), NOTHING, start=out)


def cog(w, o, ex, ey, radius, teeth, z0, z1, spec):
    """A cog's flat emblem, cut from one board about `o`."""
    outline = []
    for k in range(teeth):
        for f, r in ((-0.30, 0.78), (-0.16, 1.0), (0.16, 1.0), (0.30, 0.78)):
            a = 2.0 * np.pi * (k + f) / teeth
            outline.append((radius * r * np.sin(a), radius * r * np.cos(a)))
    w.board(outline, o, ex, ey, z0, z1, p(spec), NOTHING)


def porch(w, lod):
    """The doorcase at the front: coursed stone under a slated hood, an arched door of planks in a ring of voussoirs."""
    out, way = FACES[0]
    half, face, top = PORCH
    count = 7 if lod < 2 else 3 if lod < 3 else 1
    rises = np.linspace(FLOOR, top, count + 1)
    for k, (z0, z1) in enumerate(zip(rises[:-1], rises[1:])):
        face_box(w, out, way, -half, half, z0, z1, WALL - 0.02, face, course_parts(F.QUOIN, k + 1), NOTHING,
                 skip=((1, -1),) + (((2, -1),) if k else ()))
    r, spring = DOOR
    flat = on_face(out, way, face, 0.0, 0.0)
    planks = 6 if lod < 2 else 2 if lod < 3 else 1
    sides = 16 if lod == 0 else 10 if lod < 3 else 6
    rise = lambda u: spring + np.sqrt(max(r * r - u * u, 0.0))
    for k in range(planks):
        u0, u1 = -r + 2.0 * r * k / planks, -r + 2.0 * r * (k + 1) / planks
        crown = [(u, rise(u)) for u in np.linspace(u1, u0, max(2, sides // planks + 1))]
        w.board([(u0, FLOOR), (u1, FLOOR)] + crown, flat, way, Z, 0.0, 0.012, paint(F.DOOR[0], (8, 11)[k % 2]), NOTHING,
                back=False, sides=lod < 2)
    if lod < 3:
        stones = 9 if lod < 2 else 5
        for k in range(stones):
            a0, a1 = np.pi * k / stones + 0.01, np.pi * (k + 1) / stones - 0.01
            deep = 0.05 if k == stones // 2 else 0.035
            reach = 0.25 if k == stones // 2 else 0.20
            ring = _arch(r + 0.006, spring, a0, a1, 3) + _arch(r + reach, spring, a1, a0, 3)
            w.board(ring, flat, way, Z, 0.0, deep, paint(ASHLAR[0], (4, 12)[k % 2]), NOTHING, back=False)
        jambs = np.linspace(FLOOR, spring, 5)
        for k, (z0, z1) in enumerate(zip(jambs[:-1], jambs[1:])):
            wide = 0.22 if k % 2 == 0 else 0.15
            for s in (-1.0, 1.0):
                u0, u1 = sorted((s * (r + 0.006), s * (r + 0.006 + wide)))
                face_box(w, out, way, u0, u1, z0 + 0.004, z1 - 0.004, face, face + 0.035, paint(ASHLAR[0], (12, 4)[k % 2]), NOTHING,
                         skip=((1, -1),))
    if lod < 2:
        for s in (-1.0, 1.0):
            for z in (0.66, 1.32):
                u0, u1 = sorted((s * (r - 0.01), s * 0.12))
                face_box(w, out, way, u0, u1, z, z + 0.05, face + 0.012, face + 0.022, F.IRON, NOTHING, skip=((1, -1),))
            w.ring([(0.0, 0.05), (0.014, 0.05), (0.014, 0.068), (0.0, 0.068)], 10, on_face(out, way, face + 0.014, s * 0.09, 1.02), out,
                   p(F.BRASS), NOTHING)
        face_box(w, out, way, -0.012, 0.012, FLOOR, spring + r - 0.01, face + 0.012, face + 0.02, F.TIMBER, NOTHING, skip=((1, -1),))
    # a slit lit from within either side of the porch
    if lod < 3:
        for s in (-1.0, 1.0):
            face_box(w, out, way, s * 1.13 - 0.04, s * 1.13 + 0.04, 1.22, 1.92, WALL, WALL + 0.006, p(F.ELIXIR, True), NOTHING, skip=((1, -1),))
            if lod < 2:
                face_box(w, out, way, s * 1.13 - 0.10, s * 1.13 + 0.10, 1.92, 2.0, WALL, WALL + 0.03, ASHLAR, NOTHING, skip=((1, -1),))
                face_box(w, out, way, s * 1.13 - 0.085, s * 1.13 + 0.085, 1.16, 1.22, WALL, WALL + 0.04, ASHLAR, NOTHING, skip=((1, -1),))
    # the hood: a gable of dressed stone with a brass cog on it, under two slopes of slate
    eave, apex, over = top, top + 0.40, 0.11
    gable = [(-half, eave), (half, eave), (0.0, apex)]
    w.board(gable, on_face(out, way, 0.0, 0.0, 0.0), way, Z, WALL - 0.02, face + 0.03, paint(ASHLAR[0], 12), NOTHING, back=False)
    for s in (-1.0, 1.0):
        low, high = (s * (half + over), eave - over * 0.42), (0.0, apex + 0.03)
        w.flat([on_face(out, way, face + 0.12, *low), on_face(out, way, face + 0.12, *high), on_face(out, way, WALL - 0.02, *high),
                on_face(out, way, WALL - 0.02, *low)], p(F.ROOF), NOTHING, out, V(s * 0.42, 0.0, 1.0) @ np.array([way, out, Z]))
        if lod < 3:
            face_beam(w, out, way, (low[0], low[1] - 0.035), (high[0], high[1] - 0.035), face + 0.125, (0.07, 0.03), F.CAP, NOTHING)
    if lod < 2:
        cog(w, on_face(out, way, face + 0.03, 0.0, eave + 0.15), way, Z, 0.105, 8, 0.0, 0.016, F.BRASS)
        w.lathe([(0.0, 0.0), (0.0, 0.04), (0.022, 0.04), (0.022, 0.0)], 8, on_face(out, way, face + 0.046, 0.0, eave + 0.15), out, p(F.IRON),
                NOTHING)
        w.lathe([(0.0, 0.03), (0.05, 0.045), (0.09, 0.02), (0.15, 0.0)], 6, on_face(out, way, face + 0.06, 0.0, apex + 0.03), Z, p(F.BRASS),
                NOTHING)


def case(w, lod):
    """The pendulum's case on the right: an arched recess between two piers of dressed stone, on a sill, where the
    weights hang on their chains."""
    out, way = FACES[3]
    inner, half, back, face, spring = CASE
    flat = on_face(out, way, 0.0, 0.0, 0.0)
    sides = 14 if lod == 0 else 8 if lod < 3 else 4
    w.board([(-inner, CASE_SILL), (inner, CASE_SILL)] + _arch(inner, spring, steps=sides), flat, way, Z, back - 0.02, back, p(F.DARK), NOTHING,
            back=False, sides=False)
    count = 5 if lod < 2 else 1
    rises = np.linspace(CASE_SILL, spring, count + 1)
    for s in (-1.0, 1.0):
        u0, u1 = sorted((s * inner, s * half))
        for k, (z0, z1) in enumerate(zip(rises[:-1], rises[1:])):
            face_box(w, out, way, u0, u1, z0, z1, WALL - 0.02, face, paint(ASHLAR[0], (4, 12)[k % 2]), NOTHING, skip=((1, -1),))
    face_box(w, out, way, -half - 0.05, half + 0.05, FLOOR - 0.02, CASE_SILL, WALL - 0.02, face + 0.07, F.PLINTH, NOTHING, skip=((1, -1), (2, -1)))
    stones = 9 if lod < 2 else 5 if lod < 3 else 3
    for k in range(stones):
        a0, a1 = np.pi * k / stones, np.pi * (k + 1) / stones
        ring = _arch(inner, spring, a0, a1, 2) + _arch(half + (0.06 if k == stones // 2 else 0.0), spring, a1, a0, 2)
        w.board(ring, flat, way, Z, WALL - 0.02, face + (0.03 if k == stones // 2 else 0.0), paint(ASHLAR[0], (12, 4)[k % 2]), NOTHING, back=False)
    if lod < 3:
        # the weights on their chains, and the bracket the pendulum hangs from
        for s, low in ((-1.0, 1.52), (1.0, 1.16)):
            at = on_face(out, way, back + 0.10, s * 0.37, low)
            w.lathe([(0.0, 0.0), (0.0, 0.06), (0.02, 0.075), (0.26, 0.075), (0.28, 0.05), (0.28, 0.0)], detail(10, [1.0, 0.7, 0.5][lod]), at, Z,
                    p(F.IRON), NOTHING, sharp=30.0)
            if lod < 2:
                w.ring([(0.10, 0.076), (0.13, 0.076), (0.13, 0.082), (0.10, 0.082)], 10, at, Z, p(F.BRASS), NOTHING)
                w.cord([at + Z * 0.28, on_face(out, way, back + 0.10, s * 0.37, spring + 0.38)], 0.009, 4, p(F.CORD), NOTHING)
        # the cock: an iron plate behind the pendulum's pivot and the escape wheel, an arbor through each
        face_box(w, out, way, -0.07, 0.07, PIVOT_Z - 0.10, PIVOT_Z + ESCAPE + 0.24, back, back + 0.05, F.IRON, NOTHING, skip=((1, -1),))
        for z in (PIVOT_Z, PIVOT_Z + ESCAPE):
            w.lathe([(0.0, 0.02), (SWING_D - back + 0.05, 0.02), (SWING_D - back + 0.05, 0.035), (SWING_D - back + 0.075, 0.02),
                     (SWING_D - back + 0.075, 0.0)], 6, on_face(out, way, back + 0.05, 0.0, z), out,
                    lambda ring, turn: p(F.BRASS if ring > 0 else F.IRON), NOTHING, sharp=30.0, caps=(False, True))


def bearers(w, lod):
    """What carries the outer train on the left: an arbor through each wheel from a boss on the wall, and an iron
    bridge over them on two standoffs."""
    if lod == 3:
        return
    out, way = FACES[1]
    over = TRAIN_D + 0.075
    for k, (u, z) in enumerate(TRAIN):
        at = on_face(out, way, WALL, u, z)
        w.lathe([(0.0, 0.0), (0.0, 0.10), (0.03, 0.10), (0.05, 0.06), (0.05, 0.0)], detail(12, [1.0, 0.6, 0.5][lod]), at, out, p(F.QUOIN), NOTHING,
                sharp=30.0, caps=(False, True))
        w.lathe([(0.0, 0.028), (over - WALL + 0.045, 0.028), (over - WALL + 0.045, 0.0)], 6, at, out, p(F.IRON), NOTHING, caps=(False, True))
        if lod < 2:
            w.lathe([(0.0, 0.0), (0.0, 0.05), (0.02, 0.05), (0.035, 0.03), (0.035, 0.0)], 8, on_face(out, way, over + 0.02, u, z), out,
                    p(F.BRASS), NOTHING, sharp=30.0, caps=(False, True))
    if lod < 2:
        ends = (TRAIN[0][0] - 0.80, TRAIN[0][1] + 0.05), (TRAIN[2][0] + 0.48, TRAIN[2][1] - 0.05)
        path = [ends[0]] + list(TRAIN) + [ends[1]]
        for a, b in zip(path[:-1], path[1:]):
            face_beam(w, out, way, a, b, over + 0.02, (0.05, 0.02), F.IRON, NOTHING)
        for u, z in ends:
            w.lathe([(0.0, 0.035), (over - WALL, 0.035), (over - WALL + 0.03, 0.02), (over - WALL + 0.03, 0.0)], 6, on_face(out, way, WALL, u, z),
                    out, p(F.IRON), NOTHING, sharp=30.0, caps=(False, True))


def back(w, lod):
    """The back's fittings: the great key's escutcheon, a gauge over it, and two copper pipes up the wall."""
    if lod == 3:
        return
    out, way = FACES[2]
    n = [1.0, 0.6, 0.4][lod]
    at = on_face(out, way, WALL, 0.0, KEY_Z)
    w.lathe([(0.0, 0.30), (0.025, 0.30), (0.04, 0.27), (0.04, 0.0)], detail(20, n, 8), at, out, p(F.BRASS), NOTHING, sharp=30.0, caps=(False, True))
    w.lathe([(0.04, 0.11), (0.075, 0.11), (0.09, 0.075), (0.09, 0.0)], detail(12, n, 6), at, out, p(F.IRON), NOTHING, sharp=30.0, caps=(False, True))
    if lod < 2:
        for k in range(8):
            a = 2.0 * np.pi * (k + 0.5) / 8
            w.ball(on_face(out, way, WALL + 0.04, 0.215 * np.cos(a), KEY_Z + 0.215 * np.sin(a)), 0.02, 6, p(F.IRON), NOTHING)
        # the gauge: a cream face in a brass rim, its needle well up
        gauge = on_face(out, way, WALL, 0.0, 2.48)
        w.lathe([(0.0, 0.17), (0.05, 0.17), (0.06, 0.15), (0.045, 0.14), (0.045, 0.0)], 16, gauge, out, lambda k, turn: p(F.PLASTER if k > 2 else F.BRASS),
                NOTHING, sharp=30.0, caps=(False, True))
        face_beam(w, out, way, (-0.02, 2.46), (0.085, 2.57), WALL + 0.06, (0.018, 0.008), F.IRON, NOTHING)
        w.lathe([(0.0, 0.0), (0.0, 0.022), (0.014, 0.022), (0.014, 0.0)], 6, gauge + out * 0.045, out, p(F.IRON), NOTHING)
    for s in (-1.0, 1.0):
        d = WALL + 0.085
        path = [on_face(out, way, d, s * 1.02, FLOOR - 0.02), on_face(out, way, d, s * 1.02, 2.02), on_face(out, way, d, s * 0.98, 2.14),
                on_face(out, way, d, s * 0.62, 2.50), on_face(out, way, d, s * 0.58, 2.62), on_face(out, way, d, s * 0.58, BASE)]
        w.cord(path if lod < 2 else [path[0], path[1], path[4], path[5]], 0.05, detail(8, n, 5), p(COPPER), NOTHING, caps=(False, False))
        if lod < 2:
            for z in (0.62, 1.40, 2.74):
                u = s * (1.02 if z < 2.0 else 0.58)
                w.ring([(-0.03, 0.045), (0.03, 0.045), (0.03, 0.068), (-0.03, 0.068)], 8, on_face(out, way, d, u, z), Z, p(F.BRASS), NOTHING)
                face_box(w, out, way, u - 0.09, u + 0.09, z - 0.02, z + 0.02, WALL, d, F.IRON, NOTHING, skip=((1, -1),))
    if lod < 2:
        # a valve on the left pipe: a brass wheel on a stem
        hub = on_face(out, way, WALL + 0.085, 1.02, 1.02)
        w.lathe([(0.0, 0.02), (0.15, 0.02), (0.15, 0.0)], 6, hub, out, p(F.IRON), NOTHING, caps=(False, True))
        w.ring([(0.12, 0.085), (0.15, 0.085), (0.15, 0.11), (0.12, 0.11)], 12, hub, out, p(F.RED), NOTHING)
        for k in range(4):
            a = np.pi * k / 4
            way_ = way * np.cos(a) + Z * np.sin(a)
            w.beam(hub + out * 0.135 - way_ * 0.09, hub + out * 0.135 + way_ * 0.09, (0.018, 0.018), p(F.RED), NOTHING, face=out)


def frame(w, lod):
    """The works' storey: the boarded deck, four posts under arched braces and a head beam, a kerb between them, the
    iron ring beam the great wheels' axles ride on, the heart on its pedestal, and the hangers of the pinions."""
    boards = 12 if lod == 0 else 1
    for k in range(boards):
        x0, x1 = -1.86 + 3.72 * k / boards, -1.86 + 3.72 * (k + 1) / boards
        w.box((x0 + (0.004 if boards > 1 else 0.0), -1.86, BAND - 0.01), (x1 - (0.004 if boards > 1 else 0.0), 1.86, DECK), course_parts(F.FLOOR, k),
              NOTHING, skip=((2, -1),))
    d, h = POST, POST_HALF
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            w.box((sx * d - h, sy * d - h, DECK), (sx * d + h, sy * d + h, HEAD[0]), p(F.TIMBER), NOTHING, skip=((2, -1), (2, 1)))
            if lod < 2:
                w.box((sx * d - h - 0.025, sy * d - h - 0.025, DECK), (sx * d + h + 0.025, sy * d + h + 0.025, DECK + 0.14), p(F.IRON), NOTHING,
                      skip=((2, -1),))
                w.box((sx * d - h - 0.02, sy * d - h - 0.02, HEAD[0] - 0.10), (sx * d + h + 0.02, sy * d + h + 0.02, HEAD[0] - 0.04), p(F.BRASS),
                      NOTHING, skip=((2, -1), (2, 1)))
    inner = d - h
    for k, (out, way) in enumerate(FACES):
        span = d + h if k % 2 == 0 else d - h
        face_box(w, out, way, -span, span, HEAD[0], HEAD[1], d - h, d + h, F.TIMBER, NOTHING)
        if lod < 3:
            face_box(w, out, way, -inner, inner, DECK, DECK + 0.09, d - 0.05, d + 0.05, F.TIMBER, NOTHING, skip=((0, -1), (0, 1), (2, -1)))
            # the arched braces: a quarter round from each post to the beam
            steps = 4 if lod == 0 else 2 if lod == 1 else 1
            for s in (-1.0, 1.0):
                turn = np.linspace(0.0, 0.5 * np.pi, steps + 1)
                line = [(s * (inner + 0.03 - 0.62 * (1.0 - np.cos(a))), HEAD[0] - 0.62 + 0.62 * np.sin(a) + 0.03) for a in turn]
                for a, b in zip(line[:-1], line[1:]):
                    face_beam(w, out, way, a, b, d + 0.04, (0.09, 0.08), F.TIMBER, NOTHING)
        # the ring beam and the bearing of this face's wheel on it
        if lod < 3:
            face_box(w, out, way, -BEARER - 0.035, BEARER + 0.035, AXLE - 0.035, AXLE + 0.035, BEARER - 0.03, BEARER + 0.03, F.IRON, NOTHING)
            reach = WHEEL_D - BEARER
            w.lathe([(0.03, 0.085), (0.08, 0.085), (0.08, 0.035), (reach + 0.07, 0.035), (reach + 0.07, 0.0)], detail(10, [1.0, 0.6, 0.5][lod]),
                    on_face(out, way, BEARER, 0.0, AXLE), out, lambda ring, turn: p(F.BRASS if ring < 2 else F.IRON), NOTHING, sharp=30.0,
                    caps=(False, True))
        if lod < 2:
            # a stay from the ring beam's corner to the post, and the pinion's hanger, down from the ceiling
            w.beam(on_face(out, way, BEARER, BEARER, AXLE), on_face(out, way, inner, inner, AXLE), (0.05, 0.05), p(F.IRON), NOTHING, face=Z)
            u, z = PINION[0] * PINION_SIDE[k], AXLE + PINION[1]
            w.beam(on_face(out, way, BEARER + 0.01, u, HEAD[1]), on_face(out, way, BEARER + 0.01, u, z - 0.05), (0.05, 0.03), p(F.IRON), NOTHING,
                   face=out)
            w.lathe([(0.0, 0.022), (WHEEL_D - BEARER + 0.05, 0.022), (WHEEL_D - BEARER + 0.05, 0.0)], 6, on_face(out, way, BEARER + 0.01, u, z), out,
                    p(F.IRON), NOTHING)
    # the ceiling: the clock storey's floor on its joists
    w.box((-STOREY + 0.04, -STOREY + 0.04, HEAD[1] - 0.005), (STOREY - 0.04, STOREY - 0.04, HEAD[1] + 0.06), p(F.FLOOR), NOTHING, skip=((2, 1),))
    if lod < 2:
        for u in (-0.95, -0.475, 0.0, 0.475, 0.95):
            w.box((u - 0.05, -(d - h), HEAD[1] - 0.085), (u + 0.05, d - h, HEAD[1] - 0.005), p(F.TIMBER), NOTHING, skip=((2, 1),))
    # the heart, lit from within, on a turned pedestal
    centre, r = HEART
    n = [1.0, 0.7, 0.45, 0.3][lod]
    sides = detail(20, n, 6)
    rows = max(3, sides // 2)
    profile = [(-r * np.cos(np.pi * k / rows), r * np.sin(np.pi * k / rows)) for k in range(rows + 1)]
    w.lathe(profile, sides, centre, Z, p(F.ELIXIR, True), NOTHING, sharp=180.0)
    foot = centre[2] - r - 0.10
    stem = [(0.0, 0.0), (0.0, 0.26), (0.05, 0.26), (0.07, 0.20), (0.10, 0.09), (0.19, 0.06), (0.24, 0.10), (0.27, 0.06),
            (foot - DECK - 0.07, 0.07), (foot - DECK - 0.02, 0.16), (foot - DECK + 0.03, 0.20), (foot - DECK + 0.03, 0.0)]
    w.lathe(stem if lod < 2 else [(0.0, 0.0), (0.0, 0.24), (0.10, 0.08), (foot - DECK, 0.08), (foot - DECK + 0.03, 0.2), (foot - DECK + 0.03, 0.0)],
            detail(14, n, 6), V(0, 0, DECK), Z, p(F.BRASS), NOTHING, sharp=28.0)


def storey(w, lod):
    """The clock storey: jettied on brackets, half-timbered, a dial in each face between two bays."""
    half = STOREY
    w.box((-half, -half, SILL[0]), (half, half, SILL[1]), p(F.TIMBER), NOTHING, skip=((2, 1),))
    w.box((-half, -half, PLATE[0]), (half, half, PLATE[1]), p(F.TIMBER), NOTHING)
    post = 0.20
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            x0, x1 = sorted((sx * (half - post), sx * (half - 0.005)))
            y0, y1 = sorted((sy * (half - post), sy * (half - 0.005)))
            w.box((x0, y0, SILL[1]), (x1, y1, PLATE[0]), p(F.TIMBER), NOTHING, skip=((2, -1), (2, 1)))
    inner = half - post
    n = [1.0, 0.6, 0.4, 0.25][lod]
    for out, way in FACES:
        w.flat([on_face(out, way, PANEL, -inner, SILL[1]), on_face(out, way, PANEL, inner, SILL[1]), on_face(out, way, PANEL, inner, PLATE[0]),
                on_face(out, way, PANEL, -inner, PLATE[0])], p(F.PLASTER), NOTHING, way, out)
        proud = PANEL + 0.03
        if lod < 3:
            mid = 0.5 * (SILL[1] + PLATE[0]) + 0.06
            for s in (-1.0, 1.0):
                u0, u1 = sorted((s * STUD[0], s * STUD[1]))
                face_box(w, out, way, u0, u1, SILL[1], PLATE[0], PANEL - 0.01, proud, F.TIMBER, NOTHING, skip=((1, -1), (2, -1), (2, 1)))
                b0, b1 = sorted((s * STUD[1], s * inner))
                face_box(w, out, way, b0, b1, mid - 0.04, mid + 0.04, PANEL - 0.01, proud - 0.004, F.TIMBER, NOTHING, skip=((0, -1), (0, 1), (1, -1)))
                if lod < 2:
                    # each bay: a window over the rail and a brace under it
                    face_beam(w, out, way, (s * (inner - 0.03), SILL[1] + 0.03), (s * (STUD[1] + 0.03), mid - 0.07), proud - 0.008, (0.085, 0.03),
                              F.TIMBER, NOTHING)
                    wu0, wu1 = sorted((s * (STUD[1] + 0.13), s * (inner - 0.13)))
                    wz0, wz1 = mid + 0.16, PLATE[0] - 0.13
                    face_box(w, out, way, wu0, wu1, wz0, wz1, PANEL, PANEL + 0.006, F.DARK, NOTHING, skip=((1, -1),))
                    face_box(w, out, way, wu0 - 0.04, wu1 + 0.04, wz0 - 0.045, wz0, PANEL - 0.01, proud + 0.012, F.TIMBER, NOTHING, skip=((1, -1),))
                    face_box(w, out, way, wu0 - 0.03, wu1 + 0.03, wz1, wz1 + 0.035, PANEL - 0.01, proud, F.TIMBER, NOTHING, skip=((1, -1),))
                    for edge in (wu0 - 0.03, wu1):
                        face_box(w, out, way, edge, edge + 0.03, wz0, wz1, PANEL - 0.01, proud, F.TIMBER, NOTHING, skip=((1, -1), (2, -1), (2, 1)))
                    if lod < 1:
                        face_box(w, out, way, 0.5 * (wu0 + wu1) - 0.01, 0.5 * (wu0 + wu1) + 0.01, wz0, wz1, PANEL, PANEL + 0.016, F.TIMBER, NOTHING,
                                 skip=((1, -1), (2, -1), (2, 1)))
                        face_box(w, out, way, wu0, wu1, 0.5 * (wz0 + wz1) - 0.01, 0.5 * (wz0 + wz1) + 0.01, PANEL, PANEL + 0.014, F.TIMBER, NOTHING,
                                 skip=((0, -1), (0, 1), (1, -1)))
        dial(w, lod, out, way)
        # the jetty's brackets and joist ends
        if lod < 3:
            for s in (-1.0, 1.0):
                o = way * s * POST
                curve = [(POST + POST_HALF, HEAD[0] - 0.42)] + [(POST + POST_HALF + 0.27 * (1.0 - np.cos(a)), HEAD[0] - 0.42 + 0.62 * np.sin(a))
                                                               for a in np.linspace(0.25, 0.5 * np.pi, 3 if lod < 2 else 1)]
                w.board(curve + [(POST + POST_HALF, HEAD[1])], o, out, Z, -0.055, 0.055, p(F.TIMBER), NOTHING)
        if lod < 2:
            for u in (-0.95, -0.475, 0.0, 0.475, 0.95):
                face_box(w, out, way, u - 0.05, u + 0.05, HEAD[1] - 0.12, HEAD[1], POST + POST_HALF - 0.02, half - 0.02, F.TIMBER, NOTHING,
                         skip=((1, -1), (2, 1)))
    w.box((-inner, -inner, PLATE[1] - 0.01), (inner, inner, PLATE[1]), p(F.TIMBER), NOTHING, skip=((2, -1),))


NUMERALS = {"I": (0.34, [((0.17, 0.0), (0.17, 1.0))]), "V": (0.72, [((0.06, 1.0), (0.36, 0.0)), ((0.66, 1.0), (0.36, 0.0))]),
            "X": (0.72, [((0.06, 0.0), (0.66, 1.0)), ((0.06, 1.0), (0.66, 0.0))])}


def dial(w, lod, out, way):
    """A dial's still part: a blue face in a brass bezel, an inner brass ring, a bar at each hour, longer at the
    quarters, and the quarters' numerals."""
    n = [1.0, 0.65, 0.4, 0.25][lod]
    sides = detail(40, n, 10)
    centre = on_face(out, way, PANEL, 0.0, DIAL_Z)
    r = DIAL_R
    shade = lambda k, turn: p(DIAL if k >= 4 else F.BRASS)
    w.lathe([(0.0, r + 0.10), (0.06, r + 0.10), (0.085, r + 0.065), (0.085, r + 0.02), (0.05, r), (0.05, 0.0)], sides, centre, out, shade, NOTHING,
            sharp=25.0, caps=(False, True))
    if lod < 2:
        w.ring([(0.05, 0.47), (0.058, 0.47), (0.058, 0.49), (0.05, 0.49)], detail(32, n, 10), centre, out, p(F.BRASS), NOTHING)
    if lod < 3:
        for k in range(12):
            if lod == 2 and k % 3:
                continue
            a = 2.0 * np.pi * k / 12
            r0, wide = (0.50, 0.05) if k % 3 == 0 else (0.56, 0.032)
            face_beam(w, out, way, (r0 * np.sin(a), DIAL_Z + r0 * np.cos(a)), (0.68 * np.sin(a), DIAL_Z + 0.68 * np.cos(a)), PANEL + 0.062,
                      (wide, 0.012), F.BRASS, NOTHING)
    if lod < 1:
        tall = 0.12
        for text, (cu, cz) in (("XII", (0.0, 0.345)), ("III", (0.355, 0.0)), ("VI", (0.0, -0.345)), ("IX", (-0.355, 0.0))):
            wide = sum(NUMERALS[c][0] for c in text) * tall
            u = cu - 0.5 * wide
            for c in text:
                span, strokes = NUMERALS[c]
                for a, b in strokes:
                    face_beam(w, out, way, (u + a[0] * tall, DIAL_Z + cz + (a[1] - 0.5) * tall), (u + b[0] * tall, DIAL_Z + cz + (b[1] - 0.5) * tall),
                              PANEL + 0.058, (0.02, 0.008), F.PLASTER, NOTHING)
                u += span * tall


def _slates(w, lod, out, way, lo, hi, courses, first=0):
    """One face of a pyramid of slate from (half width, height) `lo` to `hi`, in `courses`; at the finest level each
    course is cut into slates, breaking joint with the course below, each slate a part of its own among its
    neighbours."""
    rng = np.random.default_rng(int(1000 * lo[1]) + int(10 * (out @ V(1, 2, 0))) + 50)
    for k in range(courses):
        f0, f1 = k / courses, (k + 1) / courses
        h0, h1 = lo[0] + (hi[0] - lo[0]) * f0, lo[0] + (hi[0] - lo[0]) * f1
        z0, z1 = lo[1] + (hi[1] - lo[1]) * f0, lo[1] + (hi[1] - lo[1]) * f1
        across = max(1, int(round(2.0 * h0 / 0.36))) if lod == 0 else 1
        cuts = [0.0] + [(i + (0.5 if (first + k) % 2 else 0.0)) / across for i in range(1 if (first + k) % 2 == 0 else 0, across)] + [1.0]
        for i, (c0, c1) in enumerate(zip(cuts[:-1], cuts[1:])):
            tint = rng.uniform(-0.025, 0.025)
            part = ((4, 5), (11, 12))[(first + k) % 2][i % 2] if lod == 0 else (4, 5)[(first + k) % 2]
            slate = paint(np.clip(np.array(F.ROOF[0]) + tint * (lod == 0), 0.0, 1.0), part)
            w.flat([on_face(out, way, h0, h0 * (2.0 * c0 - 1.0), z0), on_face(out, way, h0, h0 * (2.0 * c1 - 1.0), z0),
                    on_face(out, way, h1, h1 * (2.0 * c1 - 1.0), z1), on_face(out, way, h1, h1 * (2.0 * c0 - 1.0), z1)], slate, NOTHING, way,
                   out + Z)


def roof(w, lod):
    """The cornice, the slated skirt with a gablet over each dial, the spire, and the finial."""
    n = [1.0, 0.6, 0.4, 0.25][lod]
    w.box((-1.90, -1.90, PLATE[1]), (1.90, 1.90, EAVES[1] - 0.06), p(F.CAP), NOTHING, skip=((2, -1),) if lod > 1 else ())
    w.box((-EAVES[0], -EAVES[0], EAVES[1] - 0.06), (EAVES[0], EAVES[0], EAVES[1]), p(F.BRASS if lod < 3 else F.CAP), NOTHING, skip=((2, 1),))
    skirt = 3 if lod < 2 else 2 if lod < 3 else 1
    spire = 9 if lod < 2 else 4 if lod < 3 else 1
    for out, way in FACES:
        _slates(w, lod, out, way, EAVES, SKIRT, skirt)
        _slates(w, lod, out, way, SKIRT, TIP, spire, skirt)
    if lod < 3:
        for sx in (-1.0, 1.0):
            for sy in (-1.0, 1.0):
                for (h0, z0), (h1, z1) in ((EAVES, SKIRT), (SKIRT, TIP)):
                    w.beam(V(sx * (h0 + 0.012), sy * (h0 + 0.012), z0 + 0.03), V(sx * (h1 + 0.012), sy * (h1 + 0.012), z1 + 0.03), (0.08, 0.05), p(F.CAP),
                           NOTHING, face=Z)
    half, foot, apex, face = GABLET
    for out, way in FACES:
        tri = [(-half, foot), (half, foot), (0.0, apex)]
        w.board(tri, on_face(out, way, 0.0, 0.0, 0.0), way, Z, 1.0, face, p(F.PLASTER), NOTHING, back=False, sides=False)
        rise = (apex - foot) / half
        for s in (-1.0, 1.0):
            low, high = (s * (half + 0.10), foot - 0.10 * rise), (0.0, apex + 0.035)
            w.flat([on_face(out, way, face + 0.07, *low), on_face(out, way, face + 0.07, *high), on_face(out, way, 0.9, *high),
                    on_face(out, way, 0.9, *low)], p(F.ROOF_COURSE), NOTHING, out, way * s * rise + Z)
            w.flat([on_face(out, way, face + 0.07, low[0], low[1] - 0.05), on_face(out, way, 0.9, low[0], low[1] - 0.05),
                    on_face(out, way, 0.9, high[0], high[1] - 0.05), on_face(out, way, face + 0.07, high[0], high[1] - 0.05)], p(F.CAP), NOTHING,
                   out, -(way * s * rise + Z))
            if lod < 3:
                face_beam(w, out, way, (low[0], low[1] - 0.03), (high[0], high[1] - 0.03), face + 0.075, (0.085, 0.035), F.TIMBER, NOTHING)
        # the oculus, lit from within, in a brass ring
        eye = on_face(out, way, face, 0.0, foot + 0.27)
        sides = detail(16, n, 6)
        w.lathe([(0.0, 0.15), (0.012, 0.15), (0.012, 0.0)], sides, eye, out, p(F.ELIXIR, True), NOTHING, caps=(False, True))
        if lod < 3:
            w.ring([(0.0, 0.15), (0.03, 0.15), (0.03, 0.195), (0.0, 0.195)], sides, eye, out, p(F.BRASS), NOTHING)
        if lod < 2:
            for a in (0.0, 0.5 * np.pi):
                arm = way * np.cos(a) + Z * np.sin(a)
                w.beam(eye + out * 0.02 - arm * 0.15, eye + out * 0.02 + arm * 0.15, (0.02, 0.012), p(F.BRASS), NOTHING, face=out)
            w.ball(on_face(out, way, face + 0.07, 0.0, apex + 0.10), 0.055, 6, p(F.BRASS), NOTHING)
    # the finial: a collar, a ball and a cup, up to the spindle the armillary turns on
    w.lathe([(0.0, 0.215), (0.035, 0.215), (0.13, 0.085), (0.13, 0.0)], 4, V(0, 0, TIP[1] - 0.12), Z, p(F.BRASS), NOTHING, sharp=20.0, start=X,
            caps=(False, True))
    ball = [(0.20 + 0.15 * np.sin(a), 0.15 * np.cos(a)) for a in np.radians(np.linspace(-75, 75, detail(8, n, 3)))]
    foot = TIP[1] - 0.03
    w.lathe([(0.0, 0.085), (0.04, 0.055)] + ball + [(0.36, 0.035), (0.40, 0.06), (0.43, 0.06), (0.43, 0.0)], detail(14, n, 5), V(0, 0, foot), Z,
            p(F.BRASS), NOTHING, sharp=30.0, caps=(False, True))
    w.lathe([(0.0, 0.024), (SPINDLE - foot - 0.43, 0.02), (SPINDLE - foot - 0.43, 0.0)], 5, V(0, 0, foot + 0.43), Z, p(F.IRON), NOTHING,
            caps=(False, True))
    if lod < 3:
        # a brass crown round the spire, and a pinnacle on each corner of the eaves
        z = CROWN
        half = SKIRT[0] + (TIP[0] - SKIRT[0]) * (z - SKIRT[1]) / (TIP[1] - SKIRT[1])
        w.box((-half - 0.035, -half - 0.035, z - 0.045), (half + 0.035, half + 0.035, z + 0.045), p(F.BRASS), NOTHING)
        for sx in (-1.0, 1.0):
            for sy in (-1.0, 1.0):
                if lod < 2:
                    w.ball(V(sx * (half + 0.035), sy * (half + 0.035), z + 0.085), 0.05, 6, p(F.BRASS), NOTHING)
                w.lathe([(0.0, 0.07), (0.05, 0.07), (0.08, 0.035), (0.13, 0.065), (0.18, 0.035), (0.40, 0.0)] if lod < 2 else
                        [(0.0, 0.07), (0.13, 0.065), (0.40, 0.0)], detail(8, n, 4), V(sx * (EAVES[0] - 0.07), sy * (EAVES[0] - 0.07), EAVES[1]), Z,
                        p(F.BRASS), NOTHING, sharp=30.0, caps=(False, False))


def build(lod):
    """All of the core that stands still, at detail level `lod`."""
    w = Work()
    court(w, lod)
    base(w, lod)
    lamps(w, lod)
    porch(w, lod)
    case(w, lod)
    bearers(w, lod)
    back(w, lod)
    frame(w, lod)
    storey(w, lod)
    roof(w, lod)
    return w


def solids():
    """What of it is solid, for the game: boxes about its upright middle, each its half width, its foot and its top.
    The open works storey between the stone storey and the clock storey has only its posts()."""
    return [(STEPS[0][0], -0.5, FLOOR), (PIER[0], FLOOR, DECK), (STOREY, HEAD[0], EAVES[1]), (SKIRT[0], EAVES[1], CROWN)]


def posts():
    """The works' four posts, solid for the game: how far each stands from the middle along either way, its half
    width, its foot and its top."""
    return POST, POST_HALF, DECK, HEAD[0]


def shadow():
    """What casts the core's shadow: its masses, the works' posts and heart, and the roof."""
    w = Work()
    inset = 0.05                                 # within the faces it stands behind, which it would else shade
    step, wall, storey = STEPS[1][0] - inset, WALL - inset, PANEL - inset
    w.box((-step, -step, -0.1), (step, step, FLOOR - inset), p(F.PLINTH), NOTHING, skip=((2, -1),))
    w.box((-wall, -wall, FLOOR - inset), (wall, wall, DECK - inset), p(F.STONE), NOTHING, skip=((2, -1),))
    out, way = FACES[0]
    face_box(w, out, way, -PORCH[0], PORCH[0], FLOOR, PORCH[2] + 0.3, wall, PORCH[1] - inset, F.STONE, NOTHING, skip=((1, -1), (2, -1)))
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            w.box((sx * POST - POST_HALF, sy * POST - POST_HALF, DECK), (sx * POST + POST_HALF, sy * POST + POST_HALF, HEAD[0]), p(F.TIMBER), NOTHING,
                  skip=((2, -1), (2, 1)))
    centre, r = HEART
    w.ball(centre, r, 6, p(F.ELIXIR), NOTHING)
    w.lathe([(0.0, 0.2), (centre[2] - DECK, 0.08)], 4, V(0, 0, DECK), Z, p(F.BRASS), NOTHING, caps=(False, False))
    for out, way in FACES:
        w.lathe([(0.0, 0.0), (0.0, 0.70), (0.04, 0.70), (0.04, 0.0)], 8, on_face(out, way, WHEEL_D - 0.02, 0.0, AXLE), out, p(F.BRASS), NOTHING)
    w.box((-storey, -storey, HEAD[0] + inset), (storey, storey, EAVES[1] - 0.06), p(F.PLASTER), NOTHING)
    for out, way in FACES:
        for (h0, z0), (h1, z1) in ((EAVES, SKIRT), (SKIRT, TIP)):
            w.flat([on_face(out, way, h0, -h0, z0), on_face(out, way, h0, h0, z0), on_face(out, way, h1, h1, z1), on_face(out, way, h1, -h1, z1)],
                   p(F.ROOF), NOTHING, way, out + Z)
    w.box((-EAVES[0], -EAVES[0], EAVES[1] - 0.06), (EAVES[0], EAVES[0], EAVES[1]), p(F.CAP), NOTHING, skip=((2, 1),))
    w.lathe([(0.0, 0.09), (0.25, 0.15), (0.45, 0.04), (0.62, 0.02), (0.62, 0.0)], 4, V(0, 0, TIP[1] - 0.11), Z, p(F.BRASS), NOTHING, caps=(False, True))
    w.ball(V(0, 0, SPINDLE + 0.62), 0.45, 6, p(F.BRASS), NOTHING)
    return w
