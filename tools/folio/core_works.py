"""All of Folio's clockwork core that moves, hung on the tower of tools/folio/core.py, each piece riding whole on one
bone that turns about its own length:

- the outer train on the left face, a great brass wheel, an iron pinion and a lesser wheel, in mesh;
- the pendulum in its case on the right, its anchor rocking over the escape wheel, which ticks at every swing;
- the great key at the back;
- in the works, four great wheels about the heart, opposite ones on one axle, a ratchet before each, each driving a
  pinion with a small wheel behind it on its arbor; the heart's
  brass cage; and over it a governor, its two balls flung out;
- on each dial a minute hand and an hour hand that tell the run's time as a tower clock does, from twelve as it
  begins, both ticking on at each minute;
- on the finial the armillary, three rings each pivoted in the one outside it, about a glowing orb.

The game moves them (scripts/clockwork_core.gd) as SPINS, SWINGS and TICKS say, which the build writes into the
skeleton's extras; pose() is the same motion, for the build's pictures. Wheels in mesh are cut to one module, a tooth
of one made in a gap of the other, and turn as their tooth counts have them.

Each paint is a colour and its part's number for the lens. Points are metres in Blender's space: +X the tower's left,
-Y the way it faces, +Z up.
"""
import numpy as np
from .carpentry import Work, paint, unit, X, Y, Z, detail
from . import folly as F
from .folly import p, on_face, FACES
from . import core as C
from .rigging import about, ease

V = lambda *a: np.array(a, dtype=np.float64)
ONE = lambda bone: {bone: 1.0}

MINUTE = 60.0                                  # seconds between the hands' ticks
TICK_TAKES = 0.26                              # seconds a ticking hand or wheel takes to move
RINGS = 0.66, 0.55, 0.44                       # the armillary's rings' radii, outermost first
ORB = V(0.0, 0.0, C.SPINDLE + RINGS[0] + 0.06)  # its middle
TRAIN_TEETH = 40, 12, 22                       # the outer train's wheels, as core.TRAIN places them
TRAIN_MODULE = 0.031
GREAT, LESSER = 48, 12                         # a great wheel's teeth and its pinion's
GREAT_R = 0.68
LENGTH = 1.38                                  # the pendulum's, from its pivot to its bob's middle
SWING = 11.0                                   # degrees it swings either way
PERIOD = round(2.0 * np.pi * np.sqrt(LENGTH / 9.81), 2)
ESCAPE_TEETH = 15

BONES = [("root", None, V(0, 0, 0), V(0, 0, 0.3))]
AXES = {}                                      # bone: its parent, the point it turns about and the way of its length
SPINS, SWINGS, TICKS = {}, {}, {}              # bone: radians a second; (degrees either way, seconds); (degrees a tick, seconds between)


def _bone(name, pivot, axis, parent="root"):
    pivot, axis = np.asarray(pivot, dtype=np.float64), unit(axis)
    BONES.append((name, parent, pivot, pivot + axis * 0.2))
    AXES[name] = parent, pivot, axis


def _meshed(phase, teeth, toward, other):
    """The phase of a wheel of `other` teeth standing `toward` radians round from one of `teeth` teeth at `phase`,
    that puts a gap of it on a tooth of that one."""
    return (toward + np.pi) * other / (2.0 * np.pi) - (phase - toward * teeth / (2.0 * np.pi)) - 0.5


# the outer train, in the left face: its wheels turn about the face's outward way, angles from across it toward up
_out, _way = FACES[1]
TRAIN_AT = [on_face(_out, _way, C.TRAIN_D, u, z) for u, z in C.TRAIN]
TRAIN_PHASE = [0.0]
for _k in (1, 2):
    (_u0, _z0), (_u1, _z1) = C.TRAIN[_k - 1], C.TRAIN[_k]
    _toward = np.arctan2(_z1 - _z0, _u1 - _u0)
    if _k == 1:
        TRAIN_PHASE[0] = _toward * TRAIN_TEETH[0] / (2.0 * np.pi)
    TRAIN_PHASE.append(_meshed(TRAIN_PHASE[-1], TRAIN_TEETH[_k - 1], _toward, TRAIN_TEETH[_k]))
    assert abs(np.hypot(_u1 - _u0, _z1 - _z0) - 0.5 * TRAIN_MODULE * (TRAIN_TEETH[_k - 1] + TRAIN_TEETH[_k])) < 0.004, "the train is out of mesh"
for _k, _name in enumerate(("train_a", "train_b", "train_c")):
    _bone(_name, TRAIN_AT[_k], _out)
    SPINS[_name] = 0.5 * (-1.0) ** _k * TRAIN_TEETH[0] / TRAIN_TEETH[_k]

# the pendulum and the escape wheel, in the right face
_out, _way = FACES[3]
PIVOT = on_face(_out, _way, C.SWING_D, 0.0, C.PIVOT_Z)
_bone("pendulum", PIVOT, _out)
_bone("escape", PIVOT + Z * C.ESCAPE, _out)
SWINGS["pendulum"] = (SWING, PERIOD)
TICKS["escape"] = (-360.0 / (2 * ESCAPE_TEETH), 0.5 * PERIOD)

# the key, at the back
_out, _way = FACES[2]
KEY = on_face(_out, _way, C.WALL + 0.09, 0.0, C.KEY_Z)
_bone("key", KEY, _out)
SPINS["key"] = -0.7

# the great wheels and their pinions: the pair on the Y axle, front and back, and the pair on the X axle; angles are
# from up toward where the pinions stand
PAIRS = {"y": (Y, X, (0, 2)), "x": (-X, Y, (1, 3))}                # axle's way, pinions' way, the faces
_toward = np.arctan2(C.PINION[0], C.PINION[1])
GREAT_PHASE = _toward * GREAT / (2.0 * np.pi)
LESSER_PHASE = _meshed(GREAT_PHASE, GREAT, _toward, LESSER)
assert abs(np.hypot(*C.PINION) - GREAT_R * (1.0 + LESSER / GREAT)) < 0.004, "a great wheel's pinion is out of mesh"
for _pair, (_axle, _side, _faces) in PAIRS.items():
    _bone("wheel_" + _pair, V(0, 0, C.AXLE), _axle)
    _bone("pinion_" + _pair, V(0, 0, C.AXLE + C.PINION[1]) + _side * C.PINION[0], _axle)
    SPINS["wheel_" + _pair] = 0.32 if _pair == "y" else -0.32
    SPINS["pinion_" + _pair] = -SPINS["wheel_" + _pair] * GREAT / LESSER

# the heart's cage and the governor over it
_bone("heart", C.HEART[0], Z)
SPINS["heart"] = -0.45
GOVERNOR = V(0.0, 0.0, 4.62)
_bone("governor", GOVERNOR, Z)
SPINS["governor"] = 3.4

# the hands, each dial's turning the way of the clock as its face is seen: the minute hand once round an hour, the
# hour hand once in twelve
HANDS = {}
for _k, _tag in enumerate("flbr"):
    _out, _way = FACES[_k]
    HANDS[_tag] = on_face(_out, _way, C.PANEL + 0.05, 0.0, C.DIAL_Z)
    _bone("long_" + _tag, HANDS[_tag], -_out)
    _bone("short_" + _tag, HANDS[_tag], -_out)
    TICKS["long_" + _tag] = (360.0 / 60, MINUTE)
    TICKS["short_" + _tag] = (360.0 / (12 * 60), MINUTE)

# the armillary
_bone("ring_a", ORB, Z)
_bone("ring_b", ORB, X, "ring_a")
_bone("ring_c", ORB, Y, "ring_b")
SPINS.update(ring_a=0.55, ring_b=0.85, ring_c=-1.25)


def turned(bone, t):
    """Radians `bone` has turned about its length `t` seconds on."""
    if bone in SPINS:
        return SPINS[bone] * t
    if bone in SWINGS:
        most, period = SWINGS[bone]
        return np.radians(most) * np.sin(2.0 * np.pi * t / period)
    step, every = TICKS[bone]
    ticks = np.floor(t / every)
    return np.radians(step) * (ticks + ease(0.0, TICK_TAKES, t - ticks * every))


def _about_axis(axis, a):
    x, y, z = axis
    k = np.array([[0.0, -z, y], [z, 0.0, -x], [-y, x, 0.0]])
    m = np.eye(4)
    m[:3, :3] = np.eye(3) + np.sin(a) * k + (1.0 - np.cos(a)) * (k @ k)
    return m


def pose(t):
    """Every bone's carrying from its rest, `t` seconds on."""
    carried = {"root": np.eye(4)}
    for name, (parent, pivot, axis) in AXES.items():
        carried[name] = carried[parent] @ about(pivot, _about_axis(axis, turned(name, t)))
    return carried


# ---------------------------------------------------------------- pieces

def gear(w, lod, o, axis, start, teeth, radius, thick, hold, phase=0.0, spokes=6, spec=F.BRASS, solid=False):
    """A spur wheel about `o`, turning about `axis`, `radius` at its pitch circle: tooth k stands (k + phase) teeth
    round from `start` toward cross(axis, start). Spoked, or `solid`. Coarser levels thin its rim, then lose its
    teeth."""
    axis, start = unit(axis), unit(start)
    second = np.cross(axis, start)
    way = lambda a: np.cos(a) * start + np.sin(a) * second
    module = 2.0 * radius / teeth
    toothed = lod < 2
    root, tip = radius - 1.2 * module, radius + module
    edge = root if toothed else radius
    body = p(spec)
    steps = [teeth, max(10, teeth // 2), max(8, teeth // 4), 8][lod]
    half = 0.5 * thick
    if solid:
        w.lathe([(-half, 0.0), (-half, edge), (half, edge), (half, 0.0)], steps, o, axis, body, hold, start=start)
    else:
        rim = edge - max(0.04, 0.12 * radius)
        w.ring([(-half, rim), (half, rim), (half, edge), (-half, edge)], steps, o, axis, body, hold)
        hub = max(0.045, 0.17 * radius)
        w.lathe([(-0.75 * thick, 0.0), (-0.75 * thick, hub), (0.75 * thick, hub), (0.75 * thick, 0.0)], detail(12, [1.0, 0.7, 0.5, 0.4][lod], 5), o, axis,
                body, hold, start=start)
        for k in range(spokes if lod < 3 else max(2, spokes // 2)):
            a = 2.0 * np.pi * (k + 0.5) / (spokes if lod < 3 else max(2, spokes // 2))
            w.tapered(o + way(a) * hub * 0.9, o + way(a) * (rim + 0.004), (0.13 * radius + 0.012, 0.55 * thick), (0.08 * radius + 0.012, 0.55 * thick),
                      body, hold, face=axis, ends=(False, False))
    if toothed:
        for k in range(teeth):
            a = 2.0 * np.pi * (k + phase) / teeth
            w.tapered(o + way(a) * (root - 0.003), o + way(a) * tip, (1.9 * module, thick), (0.9 * module, thick), body, hold, face=axis,
                      ends=(False, True))


def train(w, lod):
    """The outer train: the great wheel, the pinion and the lesser wheel."""
    out, way = FACES[1]
    for k, bone in enumerate(("train_a", "train_b", "train_c")):
        radius = 0.5 * TRAIN_MODULE * TRAIN_TEETH[k]
        gear(w, lod, TRAIN_AT[k], out, way, TRAIN_TEETH[k], radius, 0.07, ONE(bone), TRAIN_PHASE[k], spokes=(6, 0, 4)[k],
             spec=F.IRON if k == 1 else F.BRASS, solid=k == 1)
        if lod < 2 and k != 1:
            w.ring([(-0.02, 0.48 * radius), (0.02, 0.48 * radius), (0.02, 0.48 * radius + 0.03), (-0.02, 0.48 * radius + 0.03)], [24, 14][lod],
                   TRAIN_AT[k], out, p(F.BRASS), ONE(bone))


def pendulum(w, lod):
    """The pendulum, the anchor on its arbor, and the escape wheel."""
    out, way = FACES[3]
    hold = ONE("pendulum")
    n = [1.0, 0.6, 0.4, 0.25][lod]
    bob = PIVOT - Z * LENGTH
    w.beam(PIVOT + Z * 0.02, bob - Z * 0.24, (0.034, 0.018), p(F.IRON), hold, face=out)
    lens = [(-0.045, 0.0), (-0.03, 0.15), (-0.008, 0.19), (0.008, 0.19), (0.03, 0.15), (0.045, 0.0)]
    w.lathe(lens if lod < 3 else [(-0.03, 0.0), (-0.03, 0.19), (0.03, 0.19), (0.03, 0.0)], detail(20, n, 8), bob, out, p(F.BRASS), hold, sharp=30.0)
    if lod < 2:
        w.ring([(0.03, 0.085), (0.04, 0.085), (0.04, 0.105), (0.03, 0.105)], 14, bob, out, p(F.IRON), hold)
        w.block(bob - Z * 0.225, (way, out, Z), (0.04, 0.03, 0.02), p(F.BRASS), hold)
    if lod < 3:
        # the anchor: two arms up from the arbor about the wheel, a pallet at each tip turned in to its teeth
        wheel = PIVOT + Z * C.ESCAPE
        for s in (-1.0, 1.0):
            tip = wheel + way * s * 0.185 + Z * 0.045
            w.beam(PIVOT, tip, (0.03, 0.02), p(F.IRON), hold, face=out)
            w.beam(tip, tip - way * s * 0.045 + Z * 0.03, (0.03, 0.02), p(F.BRASS), hold, face=out)
        w.lathe([(-0.02, 0.0), (-0.02, 0.04), (0.02, 0.04), (0.02, 0.0)], 8, PIVOT, out, p(F.BRASS), hold)
    # the escape wheel: a saw of pointed teeth cut from one plate, and its hub
    hold = ONE("escape")
    wheel = PIVOT + Z * C.ESCAPE
    teeth = ESCAPE_TEETH if lod < 2 else 8
    saw = []
    for k in range(teeth):
        a0, a1 = 2.0 * np.pi * k / teeth, 2.0 * np.pi * (k + 0.8) / teeth
        saw += [(0.145 * np.sin(a0), 0.145 * np.cos(a0)), (0.10 * np.sin(a1), 0.10 * np.cos(a1))]
    if lod < 3:
        w.board(saw, wheel, way, Z, -0.012, 0.012, p(F.BRASS), hold)
        w.lathe([(-0.02, 0.0), (-0.02, 0.035), (0.02, 0.035), (0.02, 0.0)], 6, wheel, out, p(F.IRON), hold)


def key(w, lod):
    """The great key: an iron shaft and a brass bow of two hoops, as a toy's."""
    out, way = FACES[2]
    hold = ONE("key")
    n = [1.0, 0.6, 0.4, 0.25][lod]
    w.lathe([(0.0, 0.0), (0.0, 0.055), (0.05, 0.055), (0.06, 0.075), (0.09, 0.075), (0.10, 0.05), (0.40, 0.045), (0.40, 0.0)]
            if lod < 2 else [(0.0, 0.05), (0.40, 0.05)], detail(10, n, 5), KEY, out, lambda ring, turn: p(F.BRASS if 2 <= ring <= 4 else F.IRON), hold,
            sharp=30.0, caps=(False, False))
    at = KEY + out * 0.42
    for s in (-1.0, 1.0):
        w.ring([(-0.04, 0.19), (0.04, 0.19), (0.04, 0.29), (-0.04, 0.29)], detail(28, n, 8), at + way * s * 0.35, out, p(F.BRASS), hold)
    w.block(at, (way, Z, out), (0.10, 0.12, 0.048), p(F.BRASS), hold)
    if lod < 2:
        w.lathe([(0.0, 0.0), (0.0, 0.07), (0.025, 0.07), (0.04, 0.04), (0.04, 0.0)], 10, at + out * 0.048, out, p(F.IRON), hold, sharp=30.0)


def wheels(w, lod):
    """The four great wheels and their pinions."""
    for pair, (axle, side, faces) in PAIRS.items():
        for k in faces:
            out, way = FACES[k]
            o = out * C.WHEEL_D + Z * C.AXLE
            gear(w, lod, o, axle, Z, GREAT, GREAT_R, 0.06, ONE("wheel_" + pair), GREAT_PHASE, spokes=6)
            if lod < 2:
                w.ring([(-0.018, 0.30), (0.018, 0.30), (0.018, 0.335), (-0.018, 0.335)], [32, 16][lod], o, axle, p(F.BRASS), ONE("wheel_" + pair))
                # a ratchet on the axle before the wheel, and a wheel on the pinion's arbor behind it
                saw = []
                for tooth in range(18):
                    a0, a1 = 2.0 * np.pi * tooth / 18, 2.0 * np.pi * (tooth + 0.85) / 18
                    saw += [(0.215 * np.sin(a0), 0.215 * np.cos(a0)), (0.165 * np.sin(a1), 0.165 * np.cos(a1))]
                w.board(saw, o, way, Z, 0.03, 0.065, p(F.IRON), ONE("wheel_" + pair))
                w.lathe([(0.0, 0.07), (0.03, 0.07), (0.05, 0.035), (0.05, 0.0)], 8, o + out * 0.065, out, p(F.BRASS), ONE("wheel_" + pair),
                        sharp=30.0, caps=(False, True))
            at = o + Z * C.PINION[1] + side * C.PINION[0]
            gear(w, lod, at, axle, Z, LESSER, GREAT_R * LESSER / GREAT, 0.09, ONE("pinion_" + pair), LESSER_PHASE, spec=F.IRON, solid=True)
            if lod < 3:
                gear(w, lod, at - out * 0.10, axle, Z, 14, 0.21, 0.05, ONE("pinion_" + pair), spokes=4)
            if lod < 2:
                w.lathe([(0.0, 0.0), (0.0, 0.05), (0.02, 0.05), (0.03, 0.03), (0.03, 0.0)], 8, at + out * 0.045, out, p(F.BRASS), ONE("pinion_" + pair),
                        sharp=30.0)


def heart(w, lod):
    """The heart's cage, a brass equator and meridians with a crown, and the governor on the spindle over it."""
    centre, r = C.HEART
    hold = ONE("heart")
    n = [1.0, 0.6, 0.4, 0.25][lod]
    hoop = [(-0.02, r + 0.035), (0.02, r + 0.035), (0.02, r + 0.07), (-0.02, r + 0.07)]
    steps = detail(28, n, 8)
    w.ring(hoop, steps, centre, Z, p(F.BRASS), hold)
    meridians = [3, 2, 1, 0][lod]
    for k in range(meridians):
        a = np.pi * k / meridians
        w.ring(hoop, steps, centre, X * np.cos(a) + Y * np.sin(a), p(F.BRASS), hold)
    if lod < 3:
        for s in (-1.0, 1.0):
            w.lathe([(0.0, 0.0), (0.0, 0.11), (0.03, 0.11), (0.06, 0.05), (0.10, 0.03), (0.10, 0.0)], detail(10, n, 5), centre + Z * s * (r + 0.05), Z * s,
                    p(F.BRASS), hold, sharp=30.0)
    hold = ONE("governor")
    foot, top = centre[2] + r + 0.15, C.HEAD[1]
    w.lathe([(0.0, 0.022), (top - foot, 0.022)], 5, V(0, 0, foot), Z, p(F.IRON), hold, caps=(False, False))
    if lod < 3:
        high, low = GOVERNOR + Z * 0.13, GOVERNOR - Z * 0.13
        for s in (-1.0, 1.0):
            ball = GOVERNOR + X * s * 0.27 - Z * 0.04
            w.beam(high, ball, (0.022, 0.022), p(F.IRON), hold, face=Y)
            w.ball(ball, 0.075, detail(10, n, 6), p(F.BRASS), hold)
            if lod < 2:
                w.beam(low, GOVERNOR + X * s * 0.17 - Z * 0.02, (0.018, 0.018), p(F.IRON), hold, face=Y)
        for at in (high, low):
            w.lathe([(-0.03, 0.0), (-0.03, 0.045), (0.03, 0.045), (0.03, 0.0)], 8, at, Z, p(F.BRASS), hold)


def hands(w, lod):
    """Each dial's long and short hands, cream on the blue, under a brass boss."""
    long = [(-0.032, -0.17), (0.032, -0.17), (0.026, 0.44), (0.07, 0.47), (0.0, 0.66), (-0.07, 0.47), (-0.026, 0.44)]
    short = [(-0.045, -0.12), (0.045, -0.12), (0.04, 0.19), (0.115, 0.27), (0.0, 0.44), (-0.115, 0.27), (-0.04, 0.19)]
    for k, tag in enumerate("flbr"):
        out, way = FACES[k]
        at = HANDS[tag]
        w.board(short, at, way, Z, 0.024, 0.040, p(F.PLASTER), ONE("short_" + tag), back=False)
        w.board(long, at, way, Z, 0.050, 0.064, p(F.PLASTER), ONE("long_" + tag), back=False)
        w.lathe([(0.0, 0.065), (0.07, 0.065), (0.085, 0.035), (0.085, 0.0)], detail(12, [1.0, 0.6, 0.4, 0.3][lod], 5), at, out, p(F.BRASS),
                ONE("long_" + tag), sharp=30.0, caps=(False, True))


def armillary(w, lod):
    """Three brass rings, each on pivots in the one outside it, the innermost carrying the glowing orb on its axle."""
    n = [1.0, 0.6, 0.4, 0.25][lod]
    steps = detail(36, n, 10)
    band = lambda r: [(-0.022, r - 0.02), (0.022, r - 0.02), (0.022, r + 0.02), (-0.022, r + 0.02)]
    for bone, r, outer, lies, pivots in (("ring_a", RINGS[0], 0.0, Y, Z), ("ring_b", RINGS[1], RINGS[0], Z, X), ("ring_c", RINGS[2], RINGS[1], X, Y)):
        w.ring(band(r), steps, ORB, lies, p(F.BRASS), ONE(bone))
        if lod < 3 and bone != "ring_a":
            for s in (-1.0, 1.0):
                w.lathe([(0.0, 0.03), (outer - r - 0.04, 0.03), (outer - r - 0.04, 0.0)], 6, ORB + pivots * s * (r + 0.02), pivots * s, p(F.IRON),
                        ONE(bone), caps=(False, True))
    hold = ONE("ring_a")
    w.lathe([(0.0, 0.0), (0.0, 0.05), (0.05, 0.05), (0.08, 0.02), (0.08, 0.0)], 6, ORB - Z * (RINGS[0] + 0.07), Z, p(F.BRASS), hold, sharp=30.0)
    w.lathe([(0.0, 0.045), (0.06, 0.02), (0.30, 0.0)], 6, ORB + Z * (RINGS[0] + 0.015), Z, p(F.BRASS), hold)
    hold = ONE("ring_c")
    w.lathe([(0.0, 0.014), (2.0 * RINGS[2] - 0.04, 0.014)], 4, ORB - Z * (RINGS[2] - 0.02), Z, p(F.IRON), hold, caps=(False, False))
    w.ball(ORB, 0.18, detail(14, n, 6), p(F.ELIXIR, True), hold)


def build(lod):
    """All of the core that moves, at detail level `lod`."""
    w = Work()
    train(w, lod)
    pendulum(w, lod)
    key(w, lod)
    wheels(w, lod)
    heart(w, lod)
    hands(w, lod)
    armillary(w, lod)
    return w
