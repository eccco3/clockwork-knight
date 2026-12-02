"""Folio's clockwork lumberjack, whom a lumberyard (scripts/lumberyard.gd) winds up to fell its trees and fetch the
logs: a little figure half the knight's height, a barrel of a body in a red-checked shirt with a brass gauge on its
chest and a belt, on iron legs with brass knees, in leather boots and mittens; a pale wooden head with a ginger
beard under a blue knitted cap; a brass key turning in its back. It carries a felling axe with a steel bit.

Clips, in place: Idle, its axe on its shoulder; Walk, likewise; Chop, a loop of swings from over its right shoulder
whose bit strikes at the mark `hit`, a trunk standing to its front left; Carry, walking with a log in its arms and
its axe slung on its back. The skeleton's extras give `strike`, where the bit strikes, and `edge`, the way it cuts,
in Godot's metres from the figure's foot, and `speed`, the metres a second its Walk and Carry go at.

Each paint is a colour and its part's number for the lens. Points are metres in Blender's space: +X the figure's
left, -Y the way it faces, +Z up, its feet on the ground at z = 0 about its middle. Every point rides on one bone.
"""
import numpy as np
from .carpentry import Work, X, Y, Z, unit, detail
from .folly import p, BRASS, IRON, WOOD, PLASTER
from .rigging import rx, ry, rz, shift, about, at, ease, blend
from .woodshed import round_log

FPS = 30
IDLE, WALK, CHOP = 2.0, 0.6, 1.0                # seconds a loop of each takes; Carry's as Walk's
STRIDE, LIFT = 0.18, 0.045                     # how far a foot goes in a step, and how high it lifts
HIT = 0.58                                     # when the bit strikes in Chop
MARKS = {"Chop": {"hit": HIT}}
LOOPS = ["Idle", "Walk", "Chop", "Carry"]
CLIPS = {"Idle": round(IDLE * FPS), "Walk": round(WALK * FPS), "Chop": round(CHOP * FPS), "Carry": round(WALK * FPS)}

V = lambda *a: np.array(a, dtype=np.float64)
ONE = lambda bone: {bone: 1.0}
SIDES = (("_l", 1.0), ("_r", -1.0))

# paints: (sRGB colour, part)
SHIRT = (0.72, 0.29, 0.24), 4
CHECK = (0.40, 0.15, 0.16), 7
CAP = (0.30, 0.40, 0.64), 6
BAND = (0.22, 0.30, 0.52), 5
BOBBLE = (0.94, 0.90, 0.79), 2
FACE = (0.86, 0.72, 0.55), 12
BEARD = (0.68, 0.38, 0.20), 1
NOSE = (0.86, 0.52, 0.42), 8
EYE = (0.13, 0.14, 0.22), 7
STEEL = (0.84, 0.86, 0.90), 0
BOOT = (0.50, 0.38, 0.30), 6
SOLE = (0.26, 0.20, 0.17), 3
MITTEN = (0.56, 0.40, 0.27), 11
BELT = (0.36, 0.26, 0.20), 3
BARK = (0.48, 0.38, 0.30), 1                    # tools/folio/grove.py's

# joints at rest, the arms hanging straight down
HIP_C = V(0.0, 0.0, 0.30)                      # where the hips and body turn
NECK = V(0.0, 0.0, 0.605)
KEY_AT = V(0.0, 0.135, 0.45)                   # the key's shaft, out of its back along +Y
SHOULDER = {"_l": V(0.148, 0.0, 0.535), "_r": V(-0.148, 0.0, 0.535)}
UPPER, FORE, GRIP = 0.14, 0.135, 0.035         # the arm's two bones, and the mitten's middle beyond the wrist
ELBOW = {s: q - V(0, 0, UPPER) for s, q in SHOULDER.items()}
WRIST = {s: q - V(0, 0, FORE) for s, q in ELBOW.items()}
HIP = {"_l": V(0.062, 0.0, 0.29), "_r": V(-0.062, 0.0, 0.29)}
THIGH, SHIN = 0.125, 0.12
KNEE = {s: q - V(0, 0, THIGH) for s, q in HIP.items()}
ANKLE = {s: q - V(0, 0, SHIN) for s, q in KNEE.items()}
# the axe at rest, standing on its knob by the figure's right, its bit to the front; the hands' places on its handle
AXE_KNOB, HANDLE = V(-0.36, 0.0, 0.0), 0.44
LOW, HIGH = 0.04, 0.115
BIT = V(0.0, -0.107, 0.41)                     # the middle of the bit's edge, from the knob
LOG0, LOG_HALF, LOG_R = V(0.0, -0.165, 0.40), 0.2, 0.06    # the log it carries: its middle, half its length, radius

BONES = [
    ("root", None, V(0, 0, 0), V(0, 0, 0.12)),
    ("hips", "root", HIP_C, HIP_C + V(0, 0, 0.08)),
    ("body", "hips", HIP_C, NECK),
    ("head", "body", NECK, NECK + V(0, 0, 0.2)),
    ("key", "body", KEY_AT, KEY_AT + V(0, 0.09, 0)),
    ("axe", "root", AXE_KNOB, AXE_KNOB + V(0, 0, HANDLE)),
    ("log", "body", LOG0, LOG0 + V(0.1, 0, 0)),
]
for _s, _ in SIDES:
    BONES += [("thigh" + _s, "hips", HIP[_s], KNEE[_s]), ("shin" + _s, "thigh" + _s, KNEE[_s], ANKLE[_s]),
              ("foot" + _s, "shin" + _s, ANKLE[_s], ANKLE[_s] + V(0, -0.08, 0)),
              ("upper" + _s, "body", SHOULDER[_s], ELBOW[_s]), ("fore" + _s, "upper" + _s, ELBOW[_s], WRIST[_s]),
              ("hand" + _s, "fore" + _s, WRIST[_s], WRIST[_s] - V(0, 0, GRIP))]


# ---------------------------------------------------------------- posing

def _frame(along, pole):
    x = unit(along)
    z = unit(pole - (pole @ x) * x)
    m = np.eye(4)
    m[:3, :3] = np.stack([x, np.cross(z, x), z], axis=1)
    return m


def _carry(joint, end, hinge, to_joint, to_end, to_hinge):
    """Carries a rigid bone from `joint` to `end` at rest, bending toward `hinge`, to lie from `to_joint` to `to_end`
    bending toward `to_hinge`."""
    return shift(to_joint) @ _frame(to_end - to_joint, to_hinge) @ _frame(end - joint, hinge).T @ shift(-joint)


def _bend(start, end, first, second, pole):
    """Where a limb of two bones bends toward `pole` to reach from `start` to `end`, the end it reaches, and the pole
    square to the reach."""
    reach = end - start
    far = float(np.clip(np.linalg.norm(reach), abs(first - second) + 1e-3, (first + second) * 0.999))
    reach = unit(reach) * far
    pole = unit(pole - (pole @ reach) / far ** 2 * reach)
    along = (first ** 2 - second ** 2 + far ** 2) / (2.0 * far)
    return start + reach / far * along + pole * np.sqrt(max(first ** 2 - along ** 2, 0.0)), start + reach, pole


def gone(carried, centre):
    """A carrying that shrinks its piece to nothing about `centre`: out of sight."""
    return carried @ about(centre, np.diag((1e-3, 1e-3, 1e-3, 1.0)))


def held(grip, handle, bit):
    """The axe's carrying that puts its lower hand's place at `grip`, its handle along `handle` and its bit as near
    `bit` as lies square to the handle."""
    h = unit(handle)
    b = unit(bit - (bit @ h) * h)
    m, m0 = np.eye(4), np.eye(4)
    m[:3, :3] = np.stack([h, b, np.cross(h, b)], axis=1)
    m0[:3, :3] = np.stack([Z, -Y, np.cross(Z, -Y)], axis=1)
    return shift(grip) @ m @ m0.T @ shift(-(AXE_KNOB + Z * LOW))


def on_axe(axe, place):
    return at(axe, AXE_KNOB + Z * place)


def solve(c):
    """Every bone's carrying from its rest, from the controls `c`: the hips' `bob` (metres up), `sway` (onto its left)
    and `hip_yaw`; the body's `twist` (to its left), `lean` (forward) and `tilt`; the head's `look` and `nod`; the
    key's turn; each ankle's place from rest, `foot_l` and `foot_r` as (outward, forward, up), and its `toe_l`,
    `toe_r` (toes down); `axe`, its carrying, or ("body", one in the body's frame); `hands`, where each mitten goes:
    a point, ("body", a point in the body's frame), or "low" or "high" on the axe's handle, by default the left low
    and the right high; `log`, true while it carries one. Angles are degrees."""
    g = lambda name: c.get(name, 0.0)
    d = {"root": np.eye(4)}
    d["hips"] = shift((0.0, 0.0, g("bob"))) @ about(HIP_C, rz(g("hip_yaw")) @ ry(g("sway")))
    d["body"] = d["hips"] @ about(HIP_C, rz(g("twist")) @ ry(g("tilt")) @ rx(g("lean")))
    d["head"] = d["body"] @ about(NECK, rz(g("look")) @ rx(g("nod")))
    d["key"] = d["body"] @ about(KEY_AT, ry(g("key")))
    d["log"] = d["body"] if c.get("log") else gone(d["body"], LOG0)
    axe = c["axe"]
    d["axe"] = d["body"] @ axe[1] if isinstance(axe, tuple) else axe
    turn = rz(g("hip_yaw"))[:3, :3]
    for s, flip in SIDES:
        out, fwd, up = c.get("foot" + s, (0.0, 0.0, 0.0))
        hip = at(d["hips"], HIP[s])
        knee, ankle, pole = _bend(hip, ANKLE[s] + V(flip * out, -fwd, up), THIGH, SHIN, turn @ V(flip * 0.12, -1.0, 0.0))
        d["thigh" + s] = _carry(HIP[s], KNEE[s], -Y, hip, knee, pole)
        d["shin" + s] = _carry(KNEE[s], ANKLE[s], -Y, knee, ankle, pole)
        d["foot" + s] = shift(ankle) @ rz(0.6 * g("hip_yaw")) @ rx(g("toe" + s)) @ shift(-ANKLE[s])
    hands = c.get("hands", {})
    for s, flip in SIDES:
        shoulder = at(d["body"], SHOULDER[s])
        target = hands.get(s, "low" if s == "_l" else "high")
        if isinstance(target, str):
            target = on_axe(d["axe"], LOW if target == "low" else HIGH)
        elif isinstance(target, tuple):
            target = at(d[target[0]], target[1])
        want = target - unit(target - shoulder) * GRIP
        elbow, wrist, pole = _bend(shoulder, want, UPPER, FORE, d["body"][:3, :3] @ unit(V(flip * 0.8, 0.5, -0.35)))
        d["miss" + s] = float(np.linalg.norm(want - wrist))
        d["upper" + s] = _carry(SHOULDER[s], ELBOW[s], Y, shoulder, elbow, pole)
        d["fore" + s] = _carry(ELBOW[s], WRIST[s], Y, elbow, wrist, pole)
        d["hand" + s] = d["fore" + s]
    return d


# the axe on its right shoulder, its head behind, held low by the right hand; and slung on its back
SHOULDERED = ("body", held(V(-0.11, -0.13, 0.42), V(-0.03, 0.62, 0.78), V(-1.0, 0.0, 0.0)))
SLUNG = ("body", held(V(0.10, 0.17, 0.30), V(-0.45, 0.08, 0.89), V(0.0, 1.0, 0.0)))
HANGS = V(0.195, 0.0, 0.27)                    # the left mitten by its side, in the body's frame


def _swing(t, keys):
    """The axe's carrying at `t` through keys of (seconds, carrying), eased from each to the next."""
    for (t0, m0), (t1, m1) in zip(keys, keys[1:]):
        if t <= t1:
            return blend(m0, m1, ease(t0, t1, t))
    return keys[-1][1]


def _keyed(t, keys):
    """A value at `t` through keys of (seconds, value), eased from each to the next."""
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            return v0 + (v1 - v0) * ease(t0, t1, t)
    return keys[-1][1]


def idle(t):
    a = 2.0 * np.pi * t / IDLE
    return solve({"bob": -0.012 + 0.005 * np.sin(2 * a), "sway": 1.5 * np.sin(a), "twist": 4.0 * np.sin(a),
                  "look": 16.0 * np.sin(a), "nod": 4.0 + 3.0 * np.sin(2 * a + 1.0), "key": -360.0 * t / IDLE,
                  "foot_l": (0.012, 0.01, 0.0), "foot_r": (0.012, -0.01, 0.0), "axe": SHOULDERED,
                  "hands": {"_l": ("body", HANGS + V(0.0, -0.01 * np.sin(a), 0.0)), "_r": "low"}})


def _steps(t, carrying):
    q = (t / WALK) % 1.0
    a = 2.0 * np.pi * q
    c = {"bob": -0.016 - 0.008 * np.cos(2 * a), "sway": 4.0 * np.sin(a), "hip_yaw": -6.0 * np.cos(a),
         "twist": 5.0 * np.cos(a), "lean": 6.0 if carrying else 3.0, "nod": 6.0, "key": -180.0 * q}
    for s, shift_ in (("_l", 0.0), ("_r", 0.5)):
        b = 2.0 * np.pi * ((q + shift_) % 1.0)
        c["foot" + s] = (0.0, 0.5 * STRIDE * np.cos(b), LIFT * max(0.0, -np.sin(b)))
        c["toe" + s] = 18.0 * max(0.0, -np.sin(b)) ** 2 * (1.0 if np.cos(b) < 0.0 else -0.4)
    return c, a


def walk(t):
    c, a = _steps(t, False)
    c["axe"] = SHOULDERED
    c["hands"] = {"_l": ("body", HANGS + V(0.0, 0.07 * np.cos(a), 0.0)), "_r": "low"}
    return solve(c)


def carry(t):
    c, a = _steps(t, True)
    c["axe"], c["log"] = SLUNG, True
    c["hands"] = {s: ("body", LOG0 + V(flip * 0.13, 0.0, -0.045)) for s, flip in SIDES}
    return solve(c)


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


def chop(t):
    return solve({"bob": _keyed(t, BOB), "twist": _keyed(t, TWIST), "lean": _keyed(t, LEAN), "look": 22.0, "nod": 14.0,
                  "key": -180.0 * t / CHOP, "foot_l": (0.03, 0.05, 0.0), "foot_r": (0.02, -0.05, 0.0),
                  "axe": _swing(t, AXES)})


POSES = {"Idle": idle, "Walk": walk, "Chop": chop, "Carry": carry}


def strike():
    """Where the middle of the bit's edge is as it strikes, and the way it cuts, level."""
    axe = chop(HIT)["axe"]
    way = axe[:3, :3] @ -Y
    return at(axe, AXE_KNOB + BIT), unit(way * V(1, 1, 0))


def misses():
    """How far each hand falls short of where it should be, the worst in each clip: the arms must reach."""
    worst = {}
    for name, pose in POSES.items():
        for frame in range(CLIPS[name] + 1):
            d = pose(frame / FPS)
            for s, _ in SIDES:
                worst[(name, s)] = max(worst.get((name, s), 0.0), d["miss" + s])
    return worst


# ---------------------------------------------------------------- pieces

def body(w, lod, hold):
    """The barrel of a body in its checked shirt, with its belt and buckle and the brass gauge on its chest."""
    sides = [16, 12, 8][lod]
    profile = [(0.0, 0.0), (0.0, 0.098), (0.045, 0.125), (0.09, 0.140), (0.135, 0.147), (0.18, 0.148), (0.225, 0.144),
               (0.27, 0.134), (0.31, 0.116), (0.345, 0.085), (0.345, 0.0)]
    checked = lambda k, turn: p(SHIRT) if k < 1 or k > 8 or (k + int(turn * sides / 2)) % 2 == 0 else p(CHECK)
    w.lathe(profile, sides, V(0, 0, 0.255), Z, checked, hold, sharp=35.0)
    w.ring([(0.0, 0.128), (0.032, 0.131), (0.032, 0.142), (0.0, 0.139)], sides, V(0, 0, 0.292), Z, p(BELT), hold)
    w.box(V(-0.024, -0.151, 0.294), V(0.024, -0.136, 0.326), p(BRASS), hold)
    if lod < 2:
        n = detail(14, [1.0, 0.6][lod], 8)
        w.lathe([(0.0, 0.0), (0.0, 0.036), (0.014, 0.036), (0.014, 0.0)], n, V(0, -0.135, 0.47), -Y, p(BRASS), hold)
        w.lathe([(0.0, 0.0), (0.0, 0.026), (0.003, 0.0)], n, V(0, -0.149, 0.47), -Y, p(PLASTER), hold)
        if lod == 0:
            w.beam(V(0.0, -0.153, 0.47), V(0.014, -0.153, 0.488), (0.004, 0.003), p(EYE), hold, face=-Y)
    w.lathe([(0.0, 0.058), (0.024, 0.05), (0.024, 0.0)], sides, V(0, 0, 0.594), Z, p(IRON), hold)
    w.lathe([(0.0, 0.0), (0.0, 0.074), (0.05, 0.086), (0.05, 0.0)], sides, V(0, 0, 0.24), Z, p(IRON), ONE("hips"))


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
    w.lathe([(0.0, 0.097), (0.036, 0.097)], sides, V(0, 0, 0.712), Z, p(BAND), hold, caps=(False, False))
    w.lathe([(0.0, 0.094), (0.03, 0.090), (0.07, 0.072), (0.105, 0.040), (0.122, 0.0)], sides, V(0, 0, 0.745), Z, p(CAP),
            hold, sharp=60.0)
    w.ball(V(0, 0, 0.877), 0.028, max(6, sides // 2), p(BOBBLE), hold)


def key(w, lod, hold):
    """The brass key in its back, on an iron shaft."""
    w.lathe([(0.0, 0.0), (0.0, 0.011), (0.075, 0.011), (0.075, 0.0)], 6 if lod < 2 else 4, KEY_AT, Y, p(IRON), hold)
    steps = [32, 20, 12][lod]
    bow = [((0.022 + 0.03 * abs(np.cos(a))) * np.cos(a), (0.022 + 0.03 * abs(np.cos(a))) * np.sin(a))
           for a in np.linspace(0.0, 2.0 * np.pi, steps, endpoint=False)]
    w.board(bow, KEY_AT + V(0, 0.087, 0), X, Z, 0.0, 0.014, p(BRASS), hold)


def arm(w, lod, s):
    sides = [10, 8, 6][lod]
    w.ball(SHOULDER[s], 0.042, sides, p(SHIRT), ONE("upper" + s))
    w.lathe([(0.0, 0.034), (UPPER, 0.028)], sides, SHOULDER[s], -Z, p(SHIRT), ONE("upper" + s), caps=(False, False))
    w.ball(ELBOW[s], 0.023, max(6, sides - 2), p(BRASS), ONE("fore" + s))
    w.lathe([(0.0, 0.0), (0.0, 0.015), (FORE, 0.014), (FORE, 0.0)], max(5, sides - 4), ELBOW[s], -Z, p(IRON), ONE("fore" + s))
    mitten = WRIST[s] - V(0, 0, GRIP)
    w.ball(mitten, 0.033, sides, p(MITTEN), ONE("hand" + s), squash=1.1)
    if lod < 2:
        w.ball(mitten + V(0, -0.026, 0.012), 0.014, 6, p(MITTEN), ONE("hand" + s))
        w.lathe([(0.0, 0.026), (0.016, 0.026)], sides, WRIST[s] + V(0, 0, 0.004), -Z, p(MITTEN), ONE("hand" + s), caps=(False, True))


def leg(w, lod, s):
    sides = [8, 6, 5][lod]
    flip = 1.0 if s == "_l" else -1.0
    w.lathe([(0.0, 0.0), (0.0, 0.017), (THIGH, 0.017), (THIGH, 0.0)], sides, HIP[s], -Z, p(IRON), ONE("thigh" + s))
    w.ball(KNEE[s], 0.024, sides, p(BRASS), ONE("shin" + s))
    w.lathe([(0.0, 0.0), (0.0, 0.016), (SHIN, 0.016), (SHIN, 0.0)], sides, KNEE[s], -Z, p(IRON), ONE("shin" + s))
    x = ANKLE[s][0]
    foot = ONE("foot" + s)
    w.block(V(x, -0.03, 0.036), (X, Y, Z), (0.035, 0.066, 0.026), p(BOOT), foot)
    w.ball(V(x, -0.092, 0.032), 0.036, sides, p(BOOT), foot, squash=0.75)
    w.box(V(x - 0.04, -0.13, 0.0), V(x + 0.04, 0.04, 0.012), p(SOLE), foot)
    w.lathe([(0.0, 0.031), (0.05, 0.028)], sides + 2, V(x, 0.0, 0.035), Z, p(BOOT), foot, caps=(False, True))


def axe(w, lod, hold):
    """The felling axe standing on its knob: a turned handle, an iron head with a steel bit, a brass collar."""
    sides = [8, 6, 5][lod]
    o = AXE_KNOB
    w.lathe([(0.0, 0.0), (0.0, 0.017), (0.022, 0.017), (0.032, 0.013), (HANDLE - 0.03, 0.012), (HANDLE, 0.013),
             (HANDLE, 0.0)], sides, o, Z, p(WOOD), hold, sharp=30.0)
    head = [(-0.035, 0.375), (0.02, 0.382), (0.07, 0.356), (0.09, 0.34), (0.09, 0.48), (0.07, 0.466), (0.02, 0.442),
            (-0.035, 0.448)]
    w.board(head, o, -Y, Z, -0.012, 0.012, p(IRON), hold)
    w.board([(0.088, 0.338), (0.109, 0.33), (0.109, 0.49), (0.088, 0.482)], o, -Y, Z, -0.0125, 0.0125, p(STEEL), hold)
    if lod < 2:
        w.lathe([(0.0, 0.0), (0.0, 0.017), (0.014, 0.017), (0.014, 0.0)], sides, o + V(0, 0, 0.356), Z, p(BRASS), hold)


def log(w, lod, hold):
    round_log(w, LOG0 - X * LOG_HALF, LOG0 + X * LOG_HALF, LOG_R, [10, 8, 6][lod], p(BARK), bands=[3, 2, 1][lod], hold=hold)


def build(lod):
    w = Work()
    body(w, lod, ONE("body"))
    head(w, lod, ONE("head"))
    key(w, lod, ONE("key"))
    for s, _ in SIDES:
        arm(w, lod, s)
        leg(w, lod, s)
    axe(w, lod, ONE("axe"))
    log(w, lod, ONE("log"))
    return w


def shadow():
    """What casts its shadow: its body, head and cap, its legs, the axe's handle and head, and the log."""
    w = Work()
    w.lathe([(0.0, 0.0), (0.0, 0.13), (0.34, 0.13), (0.34, 0.0)], 6, V(0, 0, 0.255), Z, p(SHIRT), ONE("body"))
    w.lathe([(0.0, 0.0), (0.0, 0.095), (0.2, 0.08), (0.27, 0.0)], 6, V(0, 0, 0.61), Z, p(FACE), ONE("head"))
    for s, _ in SIDES:
        w.beam(HIP[s], KNEE[s], (0.04, 0.04), p(IRON), ONE("thigh" + s), face=-Y)
        w.beam(KNEE[s], ANKLE[s] - V(0, 0, 0.04), (0.06, 0.06), p(IRON), ONE("shin" + s), face=-Y)
        w.beam(SHOULDER[s], WRIST[s] - V(0, 0, GRIP), (0.05, 0.05), p(SHIRT), ONE("fore" + s), face=-Y)
    w.beam(AXE_KNOB, AXE_KNOB + V(0, 0, HANDLE), (0.03, 0.03), p(WOOD), ONE("axe"), face=-Y)
    w.box(AXE_KNOB + V(-0.012, -0.1, 0.34), AXE_KNOB + V(0.012, 0.03, 0.48), p(IRON), ONE("axe"))
    w.beam(LOG0 - X * LOG_HALF, LOG0 + X * LOG_HALF, (0.11, 0.11), p(BARK), ONE("log"))
    return w
