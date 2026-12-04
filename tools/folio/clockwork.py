"""The frame Folio's clockwork workers share, the lumberjack (tools/folio/lumberjack.py) and the miner (miner.py):
a little figure half the knight's height, a barrel of a body with a brass gauge on its chest and a belt, on iron legs
with brass knees, in leather boots and mittens, a brass key turning in its back, and a tool on a turned handle. Its
skeleton, how it is posed, its idle and walk, and the pieces each worker dresses in its own colours.

The tool stands on its knob by the figure's right, its head to the front, its handle up from TOOL_KNOB; the hands
take it at LOW and HIGH along the handle. A worker's own module makes its head, its tool's head and its work clips.

Each paint is a colour and its part's number for the lens. Points are metres in Blender's space: +X the figure's
left, -Y the way it faces, +Z up, its feet on the ground at z = 0 about its middle. Every point rides on one bone.
"""
import numpy as np
from .carpentry import Work, X, Y, Z, unit, detail
from .folly import p, BRASS, IRON, PLASTER
from .rigging import rx, ry, rz, shift, about, at, ease, blend

FPS = 30
IDLE, WALK = 2.0, 0.6                          # seconds a loop of each takes
STRIDE, LIFT = 0.18, 0.045                     # how far a foot goes in a step, and how high it lifts

V = lambda *a: np.array(a, dtype=np.float64)
ONE = lambda bone: {bone: 1.0}
SIDES = (("_l", 1.0), ("_r", -1.0))

# paints every worker wears: (sRGB colour, part)
EYE = (0.13, 0.14, 0.22), 7
BOOT = (0.50, 0.38, 0.30), 6
SOLE = (0.26, 0.20, 0.17), 3
MITTEN = (0.56, 0.40, 0.27), 11
BELT = (0.36, 0.26, 0.20), 3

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
# the tool at rest, standing on its knob by the figure's right; the hands' places on its handle
TOOL_KNOB, HANDLE = V(-0.36, 0.0, 0.0), 0.44
LOW, HIGH = 0.04, 0.115

BONES = [
    ("root", None, V(0, 0, 0), V(0, 0, 0.12)),
    ("hips", "root", HIP_C, HIP_C + V(0, 0, 0.08)),
    ("body", "hips", HIP_C, NECK),
    ("head", "body", NECK, NECK + V(0, 0, 0.2)),
    ("key", "body", KEY_AT, KEY_AT + V(0, 0.09, 0)),
    ("tool", "root", TOOL_KNOB, TOOL_KNOB + V(0, 0, HANDLE)),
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


def held(grip, handle, head):
    """The tool's carrying that puts its lower hand's place at `grip`, its handle along `handle` and its head's front
    as near `head` as lies square to the handle."""
    h = unit(handle)
    b = unit(head - (head @ h) * h)
    m, m0 = np.eye(4), np.eye(4)
    m[:3, :3] = np.stack([h, b, np.cross(h, b)], axis=1)
    m0[:3, :3] = np.stack([Z, -Y, np.cross(Z, -Y)], axis=1)
    return shift(grip) @ m @ m0.T @ shift(-(TOOL_KNOB + Z * LOW))


def on_tool(tool, place):
    return at(tool, TOOL_KNOB + Z * place)


def solve(c):
    """Every bone's carrying from its rest, from the controls `c`: the hips' `bob` (metres up), `sway` (onto its left)
    and `hip_yaw`; the body's `twist` (to its left), `lean` (forward) and `tilt`; the head's `look` and `nod`; the
    key's turn; each ankle's place from rest, `foot_l` and `foot_r` as (outward, forward, up), and its `toe_l`,
    `toe_r` (toes down); `tool`, its carrying, or ("body", one in the body's frame); `hands`, where each mitten goes:
    a point, ("body", a point in the body's frame), or "low" or "high" on the tool's handle, by default the left low
    and the right high. Angles are degrees."""
    g = lambda name: c.get(name, 0.0)
    d = {"root": np.eye(4)}
    d["hips"] = shift((0.0, 0.0, g("bob"))) @ about(HIP_C, rz(g("hip_yaw")) @ ry(g("sway")))
    d["body"] = d["hips"] @ about(HIP_C, rz(g("twist")) @ ry(g("tilt")) @ rx(g("lean")))
    d["head"] = d["body"] @ about(NECK, rz(g("look")) @ rx(g("nod")))
    d["key"] = d["body"] @ about(KEY_AT, ry(g("key")))
    tool = c["tool"]
    d["tool"] = d["body"] @ tool[1] if isinstance(tool, tuple) else tool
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
            target = on_tool(d["tool"], LOW if target == "low" else HIGH)
        elif isinstance(target, tuple):
            target = at(d[target[0]], target[1])
        want = target - unit(target - shoulder) * GRIP
        elbow, wrist, pole = _bend(shoulder, want, UPPER, FORE, d["body"][:3, :3] @ unit(V(flip * 0.8, 0.5, -0.35)))
        d["miss" + s] = float(np.linalg.norm(want - wrist))
        d["upper" + s] = _carry(SHOULDER[s], ELBOW[s], Y, shoulder, elbow, pole)
        d["fore" + s] = _carry(ELBOW[s], WRIST[s], Y, elbow, wrist, pole)
        d["hand" + s] = d["fore" + s]
    return d


# the tool on its right shoulder, its head behind, held low by the right hand
SHOULDERED = ("body", held(V(-0.11, -0.13, 0.42), V(-0.03, 0.62, 0.78), V(-1.0, 0.0, 0.0)))
HANGS = V(0.195, 0.0, 0.27)                    # the left mitten by its side, in the body's frame


def swing(t, keys):
    """The tool's carrying at `t` through keys of (seconds, carrying), eased from each to the next."""
    for (t0, m0), (t1, m1) in zip(keys, keys[1:]):
        if t <= t1:
            return blend(m0, m1, ease(t0, t1, t))
    return keys[-1][1]


def keyed(t, keys):
    """A value at `t` through keys of (seconds, value), eased from each to the next."""
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            return v0 + (v1 - v0) * ease(t0, t1, t)
    return keys[-1][1]


def idle(t, left=HANGS):
    """Standing at ease, the tool on its shoulder, looking about, the left mitten at `left` in the body's frame."""
    a = 2.0 * np.pi * t / IDLE
    return solve({"bob": -0.012 + 0.005 * np.sin(2 * a), "sway": 1.5 * np.sin(a), "twist": 4.0 * np.sin(a),
                  "look": 16.0 * np.sin(a), "nod": 4.0 + 3.0 * np.sin(2 * a + 1.0), "key": -360.0 * t / IDLE,
                  "foot_l": (0.012, 0.01, 0.0), "foot_r": (0.012, -0.01, 0.0), "tool": SHOULDERED,
                  "hands": {"_l": ("body", left + V(0.0, -0.01 * np.sin(a), 0.0)), "_r": "low"}})


def walk(t):
    q = (t / WALK) % 1.0
    a = 2.0 * np.pi * q
    c = {"bob": -0.016 - 0.008 * np.cos(2 * a), "sway": 4.0 * np.sin(a), "hip_yaw": -6.0 * np.cos(a),
         "twist": 5.0 * np.cos(a), "lean": 3.0, "nod": 6.0, "key": -180.0 * q, "tool": SHOULDERED,
         "hands": {"_l": ("body", HANGS + V(0.0, 0.07 * np.cos(a), 0.0)), "_r": "low"}}
    for s, shift_ in (("_l", 0.0), ("_r", 0.5)):
        b = 2.0 * np.pi * ((q + shift_) % 1.0)
        c["foot" + s] = (0.0, 0.5 * STRIDE * np.cos(b), LIFT * max(0.0, -np.sin(b)))
        c["toe" + s] = 18.0 * max(0.0, -np.sin(b)) ** 2 * (1.0 if np.cos(b) < 0.0 else -0.4)
    return solve(c)


def misses(poses, clips):
    """How far each hand falls short of where it should be, the worst in each clip: the arms must reach."""
    worst = {}
    for name, pose in poses.items():
        for frame in range(clips[name] + 1):
            d = pose(frame / FPS)
            for s, _ in SIDES:
                worst[(name, s)] = max(worst.get((name, s), 0.0), d["miss" + s])
    return worst


# ---------------------------------------------------------------- pieces

def body(w, lod, hold, cloth):
    """The barrel of a body in its `cloth`, a paint or a function of (ring, turn) giving one, with its belt and
    buckle and the brass gauge on its chest."""
    sides = [16, 12, 8][lod]
    profile = [(0.0, 0.0), (0.0, 0.098), (0.045, 0.125), (0.09, 0.140), (0.135, 0.147), (0.18, 0.148), (0.225, 0.144),
               (0.27, 0.134), (0.31, 0.116), (0.345, 0.085), (0.345, 0.0)]
    w.lathe(profile, sides, V(0, 0, 0.255), Z, cloth, hold, sharp=35.0)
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


def key(w, lod, hold):
    """The brass key in its back, on an iron shaft."""
    w.lathe([(0.0, 0.0), (0.0, 0.011), (0.075, 0.011), (0.075, 0.0)], 6 if lod < 2 else 4, KEY_AT, Y, p(IRON), hold)
    steps = [32, 20, 12][lod]
    bow = [((0.022 + 0.03 * abs(np.cos(a))) * np.cos(a), (0.022 + 0.03 * abs(np.cos(a))) * np.sin(a))
           for a in np.linspace(0.0, 2.0 * np.pi, steps, endpoint=False)]
    w.board(bow, KEY_AT + V(0, 0.087, 0), X, Z, 0.0, 0.014, p(BRASS), hold)


def arm(w, lod, s, sleeve):
    sides = [10, 8, 6][lod]
    w.ball(SHOULDER[s], 0.042, sides, p(sleeve), ONE("upper" + s))
    w.lathe([(0.0, 0.034), (UPPER, 0.028)], sides, SHOULDER[s], -Z, p(sleeve), ONE("upper" + s), caps=(False, False))
    w.ball(ELBOW[s], 0.023, max(6, sides - 2), p(BRASS), ONE("fore" + s))
    w.lathe([(0.0, 0.0), (0.0, 0.015), (FORE, 0.014), (FORE, 0.0)], max(5, sides - 4), ELBOW[s], -Z, p(IRON), ONE("fore" + s))
    mitten = WRIST[s] - V(0, 0, GRIP)
    w.ball(mitten, 0.033, sides, p(MITTEN), ONE("hand" + s), squash=1.1)
    if lod < 2:
        w.ball(mitten + V(0, -0.026, 0.012), 0.014, 6, p(MITTEN), ONE("hand" + s))
        w.lathe([(0.0, 0.026), (0.016, 0.026)], sides, WRIST[s] + V(0, 0, 0.004), -Z, p(MITTEN), ONE("hand" + s), caps=(False, True))


def leg(w, lod, s):
    sides = [8, 6, 5][lod]
    w.lathe([(0.0, 0.0), (0.0, 0.017), (THIGH, 0.017), (THIGH, 0.0)], sides, HIP[s], -Z, p(IRON), ONE("thigh" + s))
    w.ball(KNEE[s], 0.024, sides, p(BRASS), ONE("shin" + s))
    w.lathe([(0.0, 0.0), (0.0, 0.016), (SHIN, 0.016), (SHIN, 0.0)], sides, KNEE[s], -Z, p(IRON), ONE("shin" + s))
    x = ANKLE[s][0]
    foot = ONE("foot" + s)
    w.block(V(x, -0.03, 0.036), (X, Y, Z), (0.035, 0.066, 0.026), p(BOOT), foot)
    w.ball(V(x, -0.092, 0.032), 0.036, sides, p(BOOT), foot, squash=0.75)
    w.box(V(x - 0.04, -0.13, 0.0), V(x + 0.04, 0.04, 0.012), p(SOLE), foot)
    w.lathe([(0.0, 0.031), (0.05, 0.028)], sides + 2, V(x, 0.0, 0.035), Z, p(BOOT), foot, caps=(False, True))


def shadow(head, cloth, skin, handle):
    """What casts a worker's shadow: its body, its head as the lathe `head` profile from the neck up, its legs and
    arms, and its tool's handle; the caller adds the tool's head."""
    w = Work()
    w.lathe([(0.0, 0.0), (0.0, 0.13), (0.34, 0.13), (0.34, 0.0)], 6, V(0, 0, 0.255), Z, p(cloth), ONE("body"))
    w.lathe(head, 6, V(0, 0, 0.61), Z, p(skin), ONE("head"))
    for s, _ in SIDES:
        w.beam(HIP[s], KNEE[s], (0.04, 0.04), p(IRON), ONE("thigh" + s), face=-Y)
        w.beam(KNEE[s], ANKLE[s] - V(0, 0, 0.04), (0.06, 0.06), p(IRON), ONE("shin" + s), face=-Y)
        w.beam(SHOULDER[s], WRIST[s] - V(0, 0, GRIP), (0.05, 0.05), p(cloth), ONE("fore" + s), face=-Y)
    w.beam(TOOL_KNOB, TOOL_KNOB + V(0, 0, HANDLE), (0.03, 0.03), p(handle), ONE("tool"), face=-Y)
    return w
