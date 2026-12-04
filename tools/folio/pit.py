"""Folio's grinner pit (scripts/grinner_pit.gd), out of which walking grinners climb: an old well gone wrong. Its
shaft drops DEPTH into the dark, its earth walls in strata that darken as they go down to a floor of black mud, roots
poking out of them near the top, and the wall its grinners climb, at the front, raked by their claws. Round the
mouth lies what is left of its curb, rough fieldstones on the trodden ground, broken away at the front where the
grinners come over and a few fallen about; at either side stand the posts of its windlass, the left whole with the
stub of the axle in its fork and the old rope hanging from it down into the shaft, the right snapped off short, its
top lying behind the well.

Everything stands on the level ground about the mouth, which scripts/grinner_pit.gd lays out to APRON, and sinks a
little into it. Each paint is a colour and its part's number for the lens, neighbouring stones, strata and timbers on
different parts so that each is inked round. Points are metres in Blender's space: +X its left, -Y its front, the way
its grinners climb out, +Z up, the mouth's middle at the origin.
"""
import numpy as np
from .carpentry import Work, paint, unit, X, Y, Z
from .vein import hull
from .woodshed import round_log

MOUTH = 0.55                                   # the shaft's radius
DEPTH = 1.6                                    # how far its floor lies below the mouth
CLIMBS = 0.85                                  # how far in front of the shaft's middle a grinner stands once it is out
APRON = 1.25                                   # how far out the ground lies level about the mouth
SIDES = 28                                     # the shaft's sides round
STRATA = (0.0, 0.18, 0.42, 0.75, 1.1, DEPTH)   # the depths its strata meet at
FRONT = np.radians(50.0)                       # the curb is gone this far either side of the front
POSTS = 0.97, 0.06, 1.22, 0.56                 # the posts: how far out, half their thickness, the whole one's height, the broken one's
SUNK = 0.2                                     # how deep the posts go into the ground

V = lambda *a: np.array(a, dtype=np.float64)
NOTHING = {}

EARTH, DARK, MUD = (0.47, 0.40, 0.33), (0.21, 0.18, 0.17), (0.13, 0.12, 0.13)
STONES = [(0.73, 0.70, 0.64), (0.66, 0.64, 0.60), (0.77, 0.74, 0.67), (0.62, 0.59, 0.55)]
TIMBER, SPLINTER = (0.55, 0.48, 0.41), (0.72, 0.63, 0.50)
IRON, ROPE, ROOT = (0.36, 0.33, 0.36), (0.74, 0.66, 0.50), (0.48, 0.38, 0.30)
RAKE = paint((0.17, 0.14, 0.14), 12)


def _round(angle, r, z=0.0):
    """The point `angle` radians round from the front toward its left, `r` out and `z` up."""
    return V(r * np.sin(angle), -r * np.cos(angle), z)


def _wall(angle, depth):
    """The shaft's wall `angle` round and `depth` down: true round at the mouth, wandering in a little below."""
    wander = 0.035 * np.sin(3.0 * angle + 1.3) + 0.025 * np.sin(7.0 * angle + 0.4) + 0.02 * np.sin(5.0 * angle - depth * 4.0)
    return _round(angle, MOUTH * (1.0 + wander * min(depth / 0.3, 1.0)), -depth)


def _stratum(depth):
    """The paint of the stratum `depth` down: darker the deeper, every other one its own part."""
    k = int(np.searchsorted(STRATA, depth, side="right")) - 1
    share = (0.5 * (STRATA[k] + STRATA[k + 1]) / DEPTH) ** 0.7
    return paint(np.add(EARTH, np.subtract(DARK, EARTH) * share), 2 if k % 2 == 0 else 7)


def shaft():
    """The shaft's walls and floor, seen from within, the claw rakes on its front wall and the roots near its top."""
    w = Work()
    rows = sorted(set(np.concatenate([np.linspace(0.0, DEPTH, 9), STRATA])))
    turns = 2.0 * np.pi * np.arange(SIDES + 1) / SIDES
    for top, bottom in zip(rows[:-1], rows[1:]):
        for a0, a1 in zip(turns[:-1], turns[1:]):
            corners = [_wall(a0, top), _wall(a1, top), _wall(a1, bottom), _wall(a0, bottom)]
            middle = 0.5 * (a0 + a1)
            w.flat(corners, _stratum(0.5 * (top + bottom)), NOTHING, Z, -_round(middle, 1.0))
    floor = [_wall(a, DEPTH) for a in turns[:-1]]
    w.flat(floor, paint(MUD, 4), NOTHING, X, Z)
    rng = np.random.default_rng(5)
    for k in range(4):
        _stone(w, _round(rng.uniform(0, 2 * np.pi), rng.uniform(0.1, 0.4), -DEPTH), (0.08, 0.06, 0.05), rng.uniform(0, 6.3),
               paint(DARK, 9 if k % 2 else 11), rng, sunk=0.4)
    _rakes(w, rng)
    _roots(w, rng)
    return w


def _within(angle, depth, by):
    """The point of the wall `angle` round and `depth` down, `by` metres in from it."""
    p = _wall(angle, depth)
    p[:2] *= 1.0 - by / np.linalg.norm(p[:2])
    return p


def _rakes(w, rng):
    """Claw rakes down the front wall, where the grinners climb: sets of three grooves, slanting a little."""
    half = 0.006 / MOUTH                                           # a groove's half width, as an angle
    for k in range(7):
        a = rng.uniform(-0.55, 0.55)
        top = rng.uniform(0.05, 0.5)
        long = rng.uniform(0.35, 0.7)
        lean = rng.uniform(-0.12, 0.12)
        for groove in (-1, 0, 1):
            path = [(a + groove * 0.045 + lean * s, top + long * s) for s in np.linspace(0.0, 1.0, 4)]
            for (b0, d0), (b1, d1) in zip(path[:-1], path[1:]):
                corners = [_within(b0 - half, d0, 0.004), _within(b1 - half, d1, 0.004), _within(b1 + half, d1, 0.004),
                           _within(b0 + half, d0, 0.004)]
                w.flat(corners, RAKE, NOTHING, Z, -_round(b0, 1.0))


def _roots(w, rng):
    """Roots poking out of the walls near the top and drooping into the shaft."""
    for k in range(7):
        a = rng.uniform(0, 2 * np.pi)
        if abs(np.angle(np.exp(1j * a))) < 0.6:
            a += 1.2                                               # none on the front wall, in the climbers' way
        depth = rng.uniform(0.08, 0.45)
        root = _within(a, depth, -0.02)
        inward = -_round(a, 1.0)
        long = rng.uniform(0.08, 0.2)
        bend = rng.uniform(0.5, 1.2)
        path = [root + inward * long * s + Z * (-bend * long * s * s) + X * rng.uniform(-0.01, 0.01) for s in np.linspace(0.0, 1.0, 5)]
        w.cord(path, np.linspace(0.016, 0.004, 5) * rng.uniform(0.8, 1.3), 5, paint(ROOT, 10 if k % 2 else 5), NOTHING,
               caps=(False, True))


def _stone(w, at, size, turn, colour, rng, sunk=0.3, points=14):
    """A rough fieldstone about `at`, `size` (across, across, up), turned `turn` about +Z, sunk `sunk` of its height."""
    ways = rng.normal(size=(points, 3))
    ways /= np.linalg.norm(ways, axis=1)[:, None]
    ways[:, 2] = np.abs(ways[:, 2]) * 0.8 + 0.2 * ways[:, 2]
    reach = ways * np.asarray(size) * rng.uniform(0.85, 1.05, (points, 1))
    c, s = np.cos(turn), np.sin(turn)
    turned = reach @ np.array([[c, s, 0.0], [-s, c, 0.0], [0.0, 0.0, 1.0]])
    low = turned[:, 2].min()
    pts = turned + np.asarray(at) + V(0.0, 0.0, -low - sunk * (turned[:, 2].max() - low))
    for f in hull(pts):
        corners = [pts[f[0]], pts[f[1]], pts[f[2]]]
        n = unit(np.cross(corners[1] - corners[0], corners[2] - corners[0]))
        if np.mean([q[2] for q in corners]) < at[2] - 0.03:
            continue                                               # under the ground, never seen
        w.flat(corners, colour, NOTHING, u=np.cross(n, Z) if abs(n[2]) < 0.95 else None, outward=n)
    return pts


def curb():
    """The curb's stones round the mouth, broken away at the front, and the few fallen about it."""
    w = Work()
    rng = np.random.default_rng(11)
    a = FRONT
    k = 0
    while a < 2.0 * np.pi - FRONT:
        long = rng.uniform(0.3, 0.38)
        step = long / (MOUTH + 0.19)
        if not 3.6 < a < 3.95:                                      # one more gone at the back, off to the right
            at = _round(a + step / 2.0, MOUTH + 0.19 + rng.uniform(-0.02, 0.02))
            _stone(w, at, (long / 2.0, rng.uniform(0.15, 0.19), rng.uniform(0.11, 0.17)), a + step / 2.0 + rng.uniform(-0.12, 0.12),
                   paint(STONES[k % 4], (1, 3, 6, 8)[k % 4]), rng, sunk=0.25, points=18)
            k += 1
        a += step * rng.uniform(0.95, 1.02)
    for angle, r, size in ((1.25, 1.02, (0.14, 0.11, 0.1)), (-1.4, 1.08, (0.15, 0.12, 0.09)), (3.75, 0.95, (0.13, 0.12, 0.11))):
        _stone(w, _round(angle, r), size, rng.uniform(0, 6.3), paint(STONES[k % 4], (1, 3, 6, 8)[k % 4]), rng, sunk=0.25)
        k += 1
    return w


def windlass():
    """The windlass's posts at either side: the left whole, the axle's stub in its fork under an iron band and the
    rope hanging from it into the shaft; the right snapped off, its splinters standing, its top lying behind."""
    w = Work()
    out, half, whole, broken = POSTS
    beam = paint(TIMBER, 3)
    left, right = V(out, 0.0, 0.0), V(-out, 0.0, 0.0)
    lean = unit(V(0.06, 0.0, 1.0))
    top = left + lean * whole
    w.beam(left - lean * SUNK, top - Z * 0.08, (2 * half, 2 * half), beam, NOTHING, face=Y)
    for side in (-1.0, 1.0):                                        # the fork's tines
        w.beam(top - Z * 0.08 + Y * side * half * 0.6, top + Y * side * half * 0.6 + Z * 0.04, (2 * half, half * 0.8), beam,
               NOTHING, face=Y)
    w.lathe([(-0.06, half * 1.5), (0.06, half * 1.5)], 8, top - Z * 0.16, lean, paint(IRON, 9), NOTHING)
    axle = top - Z * 0.02
    stub = axle - X * 0.34
    round_log(w, axle + X * 0.06, stub, 0.045, 8, paint(TIMBER, 5), bands=2)
    for s in np.linspace(0.08, 0.3, 3):
        w.lathe([(-0.008, 0.05), (0.008, 0.05)], 8, axle - X * s, X, paint(IRON, 9), NOTHING)
    rope = [stub + V(0.03, 0.0, -0.03), stub + V(0.03, 0.01, -0.5), V(MOUTH + 0.06, 0.02, 0.05), V(MOUTH - 0.01, 0.025, -0.02),
            V(MOUTH - 0.05, 0.03, -0.3), V(MOUTH - 0.07, 0.04, -0.75), V(MOUTH - 0.1, 0.05, -1.05)]
    w.cord(_smooth(rope, 4), 0.014, 6, paint(ROPE, 0), NOTHING)
    rng = np.random.default_rng(3)
    for k in range(4):                                             # its frayed end
        end = rope[-1] + V(rng.uniform(-0.04, 0.04), rng.uniform(-0.04, 0.04), -rng.uniform(0.06, 0.12))
        w.cord([rope[-1] + Z * 0.01, end], 0.004, 4, paint(ROPE, 0), NOTHING)
    w.beam(right - Z * SUNK, right + Z * broken, (2 * half, 2 * half), beam, NOTHING, face=Y)
    for k, (dx, dy, tall) in enumerate(((0.03, 0.02, 0.16), (-0.03, -0.01, 0.1), (0.0, -0.035, 0.22), (-0.035, 0.03, 0.08))):
        base = right + V(dx, dy, broken)
        w.tapered(base - Z * 0.02, base + V(dx * 0.6, dy * 0.6, tall), (0.04, 0.03), (0.006, 0.004),
                  paint(SPLINTER, 12 if k % 2 else 3), NOTHING, face=X)
    fallen = _round(3.55, 1.05, half * 0.8)
    way = unit(np.cross(Z, fallen))
    w.beam(fallen - way * 0.3, fallen + way * 0.33, (2 * half, 2 * half * 0.9), paint(TIMBER, 6), NOTHING, face=Z + 0.3 * way)
    return w


def _smooth(path, steps):
    """`path` eased through by Catmull-Rom curves, `steps` between each two points."""
    p = [path[0]] + list(path) + [path[-1]]
    out = []
    for k in range(1, len(p) - 2):
        for s in np.linspace(0.0, 1.0, steps, endpoint=False):
            a, b, c, d = p[k - 1], p[k], p[k + 1], p[k + 2]
            out.append(0.5 * (2 * b + (c - a) * s + (2 * a - 5 * b + 4 * c - d) * s * s + (3 * b - a - 3 * c + d) * s ** 3))
    return out + [path[-1]]


def godot(q):
    """A point of Blender's space in Godot's: +Y up, +Z toward Blender's -Y."""
    return [float(q[0]), float(q[2]), float(-q[1])]


def posts():
    """Where its posts stand, x and z in Godot's metres, their half thickness and their height, for their bodies."""
    return [[POSTS[0], 0.0, POSTS[1], POSTS[2]], [-POSTS[0], 0.0, POSTS[1], POSTS[3]]]
