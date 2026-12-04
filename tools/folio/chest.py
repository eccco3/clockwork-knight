"""Folio's chest, which stands at a camp's middle (scripts/camp.gd) and gives what it holds once the camp has fallen,
in the towers' livery (tools/folio/folly.py): a box of light boards between dark corner posts, which stand on the
ground as its feet, under a blue barrel lid of staves. Two brass straps bind it round, riveted in iron, down its
front, over the lid and down its back to iron hinges. A brass escutcheon on its front bears a clockwork lock, a
toothed wheel with its winding key in it, under the iron hasp that hangs from the lid; iron bail handles hang at its
ends, and brass plates guard the lid's corners. Inside lies a bundle of six logs, tied twice with cord.

Three pieces, each about its own origin: the box about its foot, the lid about its hinge, HINGE, and the bundle about
its middle, MIDDLE. The box stands with z = 0 at the highest ground under it, its posts reaching SUNK below. Each
paint is a colour and its part's number for the lens, so that each board, strap and rivet is inked round. Points
are metres in Blender's space: +X its left, -Y the way it faces, +Z up.
"""
import numpy as np
from .carpentry import Work, paint, X, Y, Z
from .folly import TIMBER, WOOD, ROOF, BRASS, IRON, FLOOR, CORD
from .woodshed import round_log, BARK, BARK_PART, OTHER_BARK

NOTHING = {}
V = lambda *a: np.array(a, dtype=np.float64)

HALF = 0.40, 0.25                              # the box: half its width and half its depth, at its boards' faces
TOP, SUNK = 0.44, 0.08                         # where the lid shuts on it; how far its posts reach below the ground
POST, PROUD = 0.05, 0.012                      # a corner post's reach inside the boards, and how far it stands out
BOARD, COURSES = 0.024, 3                      # the boards' thickness, and how many run round between the rails
SKIRT, RAIL, RAIL_PROUD = (0.05, 0.11), 0.05, 0.006   # the skirt rail's foot and top, the top rail's height
LID_RIM, RISE, STAVES = 0.05, 0.13, 6          # the lid's straight rim, how high its barrel rises over it, its staves
STRAP, STRAP_X, STRAP_T = 0.045, 0.24, 0.006   # the straps' width, how far each lies from the middle, thickness
RIVET = 0.014
LOCK = TOP - 0.115, 0.045, 10                  # the lock wheel's middle's height, its radius and teeth
LOG, LONG = 0.052, 0.6                         # the bundle's logs' radius and length

LX, LD = HALF[0] + PROUD, HALF[1] + PROUD      # the lid's half width and half depth
Z0 = TOP + LID_RIM                             # where the barrel springs from the rim
R = (LD * LD + RISE * RISE) / (2.0 * RISE)     # the barrel's radius
CZ = Z0 + RISE - R                             # the height of the barrel's axis
PHI = np.arcsin(LD / R)                        # the barrel's half angle
HINGE = V(0.0, HALF[1] + RAIL_PROUD + 2.0 * STRAP_T, TOP)
MIDDLE = V(0.0, 0.0, SKIRT[0] + BOARD + LOG * (1.0 + np.sqrt(3.0)))

BOARDS = [paint(WOOD[0], 12), paint(WOOD[0], 1)]
POSTS = paint(TIMBER[0], 3)
RAILS = paint(TIMBER[0], 6)
FLOORING = paint(FLOOR[0], 2)
SHELL = [paint(ROOF[0], 4), paint(ROOF[0], 8)]
FRAME = paint(TIMBER[0], 0)
STRAPS = paint(BRASS[0], 9)
WHEEL = paint(BRASS[0], 5)
KEY = paint(BRASS[0], 2)
RIVETS = paint(IRON[0], 10)
PLATES = paint(IRON[0], 11)
TIE = paint(CORD[0], 0)


def _ordered(a, b):
    a, b = np.asarray(a, dtype=np.float64), np.asarray(b, dtype=np.float64)
    return np.minimum(a, b), np.maximum(a, b)


def _slab(w, out, across, d, u, z, colour):
    """A block lying in the face whose outward way is `out`: d0 to d1 out from the middle, u0 to u1 `across` it and
    z0 to z1 up."""
    w.box(*_ordered(out * d[0] + across * u[0] + Z * z[0], out * d[1] + across * u[1] + Z * z[1]), colour, NOTHING)


def _about(w, origin):
    """`w` about `origin` rather than the box's foot."""
    w.pts = [q - origin for q in w.pts]
    return w


def _arc(phi, r, x=0.0):
    """The point `phi` radians round the barrel from its crown toward the front, `r` from its axis."""
    return V(x, -r * np.sin(phi), CZ + r * np.cos(phi))


def _faces():
    """Each face of the box: its outward way, the way across it, how far out it lies and half its boards' run."""
    hx, hy = HALF
    return ((-Y, X, hy, hx - POST), (Y, X, hy, hx - POST), (X, Y, hx, hy - POST), (-X, Y, hx, hy - POST))


def box():
    """The box without its lid: posts, boards, rails, floor, straps, lock, handles and the hinges' knuckles."""
    w = Work()
    hx, hy = HALF
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            w.box(*_ordered((sx * (hx - POST), sy * (hy - POST), -SUNK), (sx * (hx + PROUD), sy * (hy + PROUD), TOP)),
                  POSTS, NOTHING)
    rises = np.linspace(SKIRT[1], TOP - RAIL, COURSES + 1)
    for out, across, depth, reach in _faces():
        for k, (z0, z1) in enumerate(zip(rises[:-1], rises[1:])):
            _slab(w, out, across, (depth - BOARD, depth), (-reach, reach), (z0, z1), BOARDS[(k + (out @ X != 0)) % 2])
        for z in (SKIRT, (TOP - RAIL, TOP)):
            _slab(w, out, across, (depth - BOARD, depth + RAIL_PROUD), (-reach, reach), z, RAILS)
    w.box((-hx + BOARD, -hy + BOARD, SKIRT[0]), (hx - BOARD, hy - BOARD, SKIRT[0] + BOARD), FLOORING, NOTHING)
    # the straps down front and back, riveted, and the hinges' knuckles at their heads behind
    for out in (-Y, Y):
        face = hy + RAIL_PROUD
        for s in (-1.0, 1.0):
            _slab(w, out, X, (face, face + STRAP_T), (s * STRAP_X - STRAP / 2, s * STRAP_X + STRAP / 2), (SKIRT[0], TOP),
                  STRAPS)
            for z in np.linspace(SKIRT[0] + 0.025, TOP - 0.03, 5):
                _slab(w, out, X, (face + STRAP_T, face + STRAP_T + 0.004), (s * STRAP_X - RIVET / 2, s * STRAP_X + RIVET / 2),
                      (z - RIVET / 2, z + RIVET / 2), RIVETS)
    for s in (-1.0, 1.0):
        w.lathe([(-STRAP / 2 - 0.012, 0.0), (-STRAP / 2 - 0.012, 0.012), (STRAP / 2 + 0.012, 0.012),
                 (STRAP / 2 + 0.012, 0.0)], 8, HINGE + X * s * STRAP_X, X, RIVETS, NOTHING)
    lock(w)
    for s in (-1.0, 1.0):
        handle(w, s)
    return w


def lock(w):
    """The escutcheon on the front, the lock wheel on it and its winding key."""
    face = -(HALF[1] + RAIL_PROUD)
    shield = [(-0.075, TOP - 0.008), (0.075, TOP - 0.008), (0.075, TOP - 0.13), (0.045, TOP - 0.18), (0.0, TOP - 0.205),
              (-0.045, TOP - 0.18), (-0.075, TOP - 0.13)]
    w.board(shield, V(0, face, 0), X, Z, 0.0, STRAP_T, STRAPS, NOTHING)
    face -= STRAP_T
    height, r, teeth = LOCK
    rim = []
    for j in range(teeth * 4):
        a = 2.0 * np.pi * (j + 0.5) / (teeth * 4)
        reach = r * (1.0 if j % 4 in (1, 2) else 0.8)
        rim.append((reach * np.cos(a), height + reach * np.sin(a)))
    w.board(rim, V(0, face, 0), X, Z, 0.0, 0.008, WHEEL, NOTHING)
    for k in range(4):
        a = np.pi * (k + 0.25) / 2.0
        w.board([(0.006 * np.cos(t) + 0.024 * np.cos(a), height + 0.006 * np.sin(t) + 0.024 * np.sin(a))
                 for t in np.linspace(0.0, 2.0 * np.pi, 7)[:-1]], V(0, face - 0.008, 0), X, Z, 0.0, 0.002, RIVETS, NOTHING)
    hub = V(0.0, face - 0.008, height)
    w.lathe([(0.0, 0.0), (0.0, 0.015), (0.008, 0.013), (0.008, 0.0)], 10, hub, -Y, RIVETS, NOTHING)
    w.lathe([(0.0, 0.0), (0.0, 0.0045), (0.04, 0.0045), (0.04, 0.0)], 6, hub - Y * 0.008, -Y, KEY, NOTHING)
    bow = [((0.012 + 0.008 * abs(np.sin(a))) * np.cos(a) - 0.012, (0.012 + 0.018 * abs(np.sin(a))) * np.sin(a))
           for a in np.linspace(0.0, 2.0 * np.pi, 24, endpoint=False)]
    w.board(bow, hub - Y * 0.046, Y, Z, -0.004, 0.004, KEY, NOTHING)
    # the staple the hasp drops over
    w.box((-0.009, face - 0.016, TOP - 0.07), (0.009, face, TOP - 0.058), RIVETS, NOTHING)


def handle(w, s):
    """The iron bail handle at the end `s` (1 its left, -1 its right): a plate, two lugs and the bail hanging."""
    hx = HALF[0]
    z = TOP - 0.1
    w.box(*_ordered((s * hx, -0.075, z - 0.035), (s * (hx + 0.006), 0.075, z + 0.025)), PLATES, NOTHING)
    for y in (-0.055, 0.055):
        w.lathe([(0.0, 0.0), (0.0, 0.011), (0.018, 0.011), (0.018, 0.0)], 8, V(s * (hx + 0.006), y, z), X * s, RIVETS,
                NOTHING)
    w.cord([V(s * (hx + 0.016), 0.055 * np.cos(t), z - 0.06 * np.sin(t)) for t in np.linspace(0.0, np.pi, 13)], 0.0065, 6,
           RIVETS, NOTHING)


def lid():
    """The lid about its hinge: its ends and rim, the barrel's staves, the straps over it and the hasp."""
    w = Work()
    ends =[(-LD, TOP), (LD, TOP), (LD, Z0)] + [(_arc(phi, R - BOARD)[1], _arc(phi, R - BOARD)[2])
                                                 for phi in np.linspace(-PHI, PHI, 13)] + [(-LD, Z0)]
    for s in (-1.0, 1.0):
        w.board(ends, V(0, 0, 0), Y, Z, *sorted((s * LX, s * (LX - 0.03))), FRAME, NOTHING)
        for y in (-1.0, 1.0):
            w.board([(y * LD, TOP), (y * (LD - 0.075), TOP), (y * LD, TOP + 0.075)], V(0, 0, 0), Y, Z,
                    *sorted((s * LX, s * (LX + 0.004))), STRAPS, NOTHING)
    for out in (-Y, Y):
        _slab(w, out, X, (LD - 0.03, LD), (-(LX - 0.03), LX - 0.03), (TOP, Z0), FRAME)
    for k in range(STAVES):
        f0, f1 = -PHI + 2.0 * PHI * k / STAVES, -PHI + 2.0 * PHI * (k + 1) / STAVES
        _band(w, (-LX, LX), f0, f1, R - BOARD, R, SHELL[k % 2], grain=0)
    for s in (-1.0, 1.0):
        x = (s * STRAP_X - STRAP / 2, s * STRAP_X + STRAP / 2)
        steps = np.linspace(-PHI, PHI, 15)
        for f0, f1 in zip(steps[:-1], steps[1:]):
            _band(w, x, f0, f1, R, R + STRAP_T, STRAPS, grain=1)
        for out in (-Y, Y):
            _slab(w, out, X, (LD, LD + STRAP_T), x, (TOP, Z0), STRAPS)
        for phi in np.linspace(-PHI, PHI, 7)[1:-1]:
            _band(w, (s * STRAP_X - RIVET / 2, s * STRAP_X + RIVET / 2), phi - RIVET / 2 / R, phi + RIVET / 2 / R,
                  R + STRAP_T, R + STRAP_T + 0.004, RIVETS)
    hasp = [(-0.02, Z0 - 0.008), (0.02, Z0 - 0.008), (0.02, TOP - 0.05), (0.0, TOP - 0.068), (-0.02, TOP - 0.05)]
    w.board(hasp, V(0, -LD, 0), X, Z, 0.0, 0.007, PLATES, NOTHING)
    w.box((-0.007, -LD - 0.011, Z0 - 0.026), (0.007, -LD - 0.007, Z0 - 0.012), RIVETS, NOTHING)
    return _about(w, HINGE)


def _band(w, x, f0, f1, r0, r1, colour, grain=None):
    """A curved slab of the barrel from x[0] to x[1], f0 to f1 radians round, between radii r0 and r1."""
    fm = 0.5 * (f0 + f1)
    radial = V(0.0, -np.sin(fm), np.cos(fm))
    tangent = V(0.0, -np.cos(fm), -np.sin(fm))
    centre = V(0.5 * (x[0] + x[1]), 0.0, CZ) + radial * 0.5 * (r0 + r1)
    w.block(centre, (X, tangent, radial), (0.5 * (x[1] - x[0]), r1 * np.sin(0.5 * (f1 - f0)), 0.5 * (r1 - r0)), colour,
            NOTHING, grain=grain)


def lumber():
    """The bundle of logs about its middle: three, two and one in rows, tied twice round with cord."""
    w = Work()
    rows = [(k, j) for k, many in enumerate((3, 2, 1)) for j in range(many)]
    centres = []
    for k, j in rows:
        many = 3 - k
        at = V(0.0, (j - (many - 1) / 2.0) * 2.0 * LOG, SKIRT[0] + BOARD + LOG * (1.0 + k * np.sqrt(3.0)))
        centres.append(at)
        bark = paint(BARK, BARK_PART if (j + k) % 2 == 0 else OTHER_BARK)
        round_log(w, at - X * LONG / 2.0, at + X * LONG / 2.0, LOG * (0.94 + 0.06 * ((j * 5 + k * 3) % 3) / 2.0), 9, bark)
    corners = [centres[2], centres[5], centres[0]]
    turns = [(-90.0, 30.0), (30.0, 150.0), (150.0, 270.0)]
    for x in (-0.17, 0.17):
        path = []
        for c, (a0, a1) in zip(corners, turns):
            path += [c + X * x + (LOG + 0.007) * (np.cos(a) * Y + np.sin(a) * Z) for a in np.radians(np.linspace(a0, a1, 5))]
        w.cord(path + path[:1], 0.007, 6, TIE, NOTHING, caps=(False, False))
    return _about(w, MIDDLE)


def godot(q):
    """A point of Blender's space in Godot's: +Y up, +Z toward Blender's -Y."""
    return [float(q[0]), float(q[2]), float(-q[1])]


def size():
    """Half the size of the box it is solid as, shut, in Godot's metres."""
    return [float(LX), float(0.5 * (Z0 + RISE + STRAP_T)), float(LD)]
