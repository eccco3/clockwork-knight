"""The lumberyard's woodshed, in the towers' livery (tools/folio/folly.py), small enough to stand among the grove's
trees on the rim of its round: an open log store, four dark timber posts sunk in the ground under a blue boarded roof
that falls to the back, two rails across its back, and a brass gear on its back plate for the clockwork that works
it. Its woodpile lies on a floor of boards, logs laid end on in TIERS, each tier its own piece, so that the pile
grows as lumber comes in; the sides and back stand open, so the pile shows from every side.

It is built for uneven ground: the floor is at z = FLOOR, and the posts and the sills under the floor reach SUNK
below it, so that it stands with z = 0 at the highest of the ground under it.

Each paint is a colour and its part's number for the lens, neighbouring logs on different parts so that each is inked
round. Points are metres in Blender's space: +X its left, -Y the way it faces, +Z up.
"""
import numpy as np
from .carpentry import Work, paint, X, Y, Z
from .folly import TIMBER, WOOD, ROOF, BRASS, IRON, p, course_parts

BARK, BARK_PART, OTHER_BARK = (0.48, 0.38, 0.30), 1, 11   # tools/folio/grove.py's bark
SAWN, RING, SAWN_PART = (0.86, 0.74, 0.55), (0.74, 0.60, 0.42), 3
HALF = 0.52, 0.28                              # the posts: half its width and half its depth, at their middles
FRONT, BACK = 1.32, 1.08                       # the roof's underside over the front posts and over the back
EAVES = 0.13, 0.12, 0.15                       # how far the roof reaches past the posts: at the sides, back and front
SUNK = 0.5                                     # how deep the posts and sills go below the floor
FLOOR = 0.05                                   # the floor's top
POST, PLATE, BOARD = 0.075, (0.07, 0.09), 0.024
RAILS = 0.22, 0.5                              # the back rails' heights over the floor
LOG, LONG, TIERS = 0.074, 0.44, 5              # a log's radius and length, and the woodpile's tiers
NOTHING = {}


def _roof_height(y):
    """The roof's underside over the place `y` deep."""
    return FRONT + (BACK - FRONT) * (y + HALF[1]) / (2.0 * HALF[1])


def round_log(w, a, b, radius, sides, bark, bands=3, hold=NOTHING):
    """A log from `a` to `b`: round bark and a sawn face at either end, its rings in `bands`."""
    a, b = np.asarray(a, dtype=np.float64), np.asarray(b, dtype=np.float64)
    w.lathe([(0.0, radius), (np.linalg.norm(b - a), radius)], sides, a, b - a, bark, hold, caps=(False, False))
    way = (b - a) / np.linalg.norm(b - a)
    side = np.cross(Z, way) if abs(way[2]) < 0.95 else np.cross(way, X)
    side /= np.linalg.norm(side)
    up = np.cross(way, side)
    turns = (np.arange(sides) + 0.5) / sides * 2.0 * np.pi
    for end, out in ((a, -way), (b, way)):
        shares = np.linspace(1.0, 0.0, bands + 1)
        for k, (s0, s1) in enumerate(zip(shares[:-1], shares[1:])):
            colour = paint(SAWN if k % 2 == 0 else RING, SAWN_PART)
            for j in range(sides):
                t0, t1 = turns[j], turns[(j + 1) % sides]
                ring = lambda s, t: end + radius * s * (np.cos(t) * side + np.sin(t) * up)
                corners = [ring(s0, t0), ring(s0, t1), ring(s1, t1), ring(s1, t0)]
                w.flat(corners if s1 > 0.0 else corners[:3], colour, hold, side, out)


def shed():
    """The woodshed without its woodpile."""
    w = Work()
    hx, hy = HALF
    # posts, each sunk to SUNK and reaching the plate under the roof
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            x, y = sx * hx, sy * hy
            w.box((x - POST / 2, y - POST / 2, -SUNK), (x + POST / 2, y + POST / 2, _roof_height(y) - PLATE[1]), p(TIMBER),
                  NOTHING, skip=((2, -1),))
    # plates along the front and back, and rafters from front to back along each post and between
    for sy in (-1.0, 1.0):
        z = _roof_height(sy * hy) - PLATE[1]
        w.box((-hx - EAVES[0] * 0.6, sy * hy - PLATE[0] / 2, z), (hx + EAVES[0] * 0.6, sy * hy + PLATE[0] / 2, z + PLATE[1]),
              p(TIMBER), NOTHING)
    for x in np.linspace(-hx, hx, 3):
        a = np.array((x, -hy - EAVES[2] * 0.8, _roof_height(-hy - EAVES[2] * 0.8)))
        b = np.array((x, hy + EAVES[1] * 0.8, _roof_height(hy + EAVES[1] * 0.8)))
        w.beam(a, b, (0.05, 0.065), p(TIMBER), NOTHING, face=np.cross(b - a, X))
    # the roof's boards, each course a part of its own, lapping down the slope
    courses = 5
    y0, y1 = -hy - EAVES[2], hy + EAVES[1]
    for k in range(courses):
        ya, yb = y0 + (y1 - y0) * k / courses - 0.02, y0 + (y1 - y0) * (k + 1) / courses
        za, zb = _roof_height(ya) + 0.05, _roof_height(yb) + 0.05
        down = np.array((0.0, yb - ya, zb - za))
        w.block((0.0, 0.5 * (ya + yb), 0.5 * (za + zb) + 0.01 * (k % 2)), (X, down, np.cross(X, down)),
                (hx + EAVES[0], 0.5 * np.linalg.norm(down), BOARD * 0.5), course_parts(ROOF, k), NOTHING)
    # two rails across the backs of the back posts, behind the woodpile
    for k, z in enumerate(RAILS):
        w.box((-hx - POST / 2, hy + POST / 2, FLOOR + z - 0.035), (hx + POST / 2, hy + POST / 2 + 0.028, FLOOR + z + 0.035),
              course_parts(WOOD, k), NOTHING)
    # the floor the woodpile lies on, level wherever the ground falls away, and its sills, front and back
    inside = hx - POST / 2
    for k in range(4):
        ya, yb = -hy + 2 * hy * k / 4 + 0.003, -hy + 2 * hy * (k + 1) / 4 - 0.003
        w.box((-inside, ya, FLOOR - BOARD), (inside, yb, FLOOR), course_parts(WOOD, k + 1), NOTHING, skip=((2, -1),))
    for sy in (-1.0, 1.0):
        w.box((-hx, sy * hy - PLATE[0] / 2, -SUNK), (hx, sy * hy + PLATE[0] / 2, FLOOR - BOARD), p(TIMBER), NOTHING)
    # a brass gear on the back plate, toward whoever comes up to the grove
    z = _roof_height(hy) - PLATE[1] * 0.5
    teeth, r = 9, 0.075
    outline = []
    for j in range(teeth * 4):
        a = 2.0 * np.pi * j / (teeth * 4)
        reach = r * (1.0 if j % 4 in (1, 2) else 0.8)
        outline.append((reach * np.cos(a), reach * np.sin(a)))
    w.board(outline, (0.0, hy + PLATE[0] / 2, z), -X, Z, 0.0, 0.016, p(BRASS), NOTHING, back=False)
    w.board([(0.022 * np.cos(a), 0.022 * np.sin(a)) for a in np.linspace(0.0, 2.0 * np.pi, 9)[:-1]],
            (0.0, hy + PLATE[0] / 2 + 0.016, z), -X, Z, 0.0, 0.01, p(IRON), NOTHING, back=False)
    return w


def tier(k):
    """The woodpile's k-th tier from the floor up: logs end on, each lying in the hollow between two below."""
    w = Work()
    inside = HALF[0] - POST / 2 - 0.01
    many = int((2.0 * inside) // (2.0 * LOG))
    if k % 2:
        many -= 1
    z = FLOOR + LOG + k * LOG * np.sqrt(3.0)
    for j in range(many):
        x = (j - (many - 1) / 2.0) * 2.0 * LOG
        bark = paint(BARK, BARK_PART if (j + k) % 2 == 0 else OTHER_BARK)
        round_log(w, (x, -LONG / 2.0, z), (x, LONG / 2.0, z), LOG * (0.92 + 0.08 * ((j * 7 + k * 3) % 5) / 4.0), 8, bark)
    return w
