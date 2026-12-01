"""The Folio knight's clips, keyed on the controls of `motion`: a wound-up toy who ticks from pose to pose, snaps
through her blows and settles with a spring. She carries her sword on her right shoulder and her left fist on her
hip, swings the sword off the shoulder into every blow and claps it back on after.

The clips keep the realistic knight's names, lengths and root travel, and through every blow's window her blade
passes where the realistic one does (scripts/knight.gd's BLOWS and BLADE), so she fights at its pace and reach;
the rest, and how her body gets the blade there, is her own. Moves played once are keyed in frames, loops in
phase, and sampled RATE times a frame. A blade is keyed by where its measured edge runs, (guard, tip), in her terms
from the root: x to her left, ahead, up; through a window, at every half frame, where the realistic blade passes
as the game plays it between its keys. Where an arm or a leg is asked past its reach, `reach` bends and shifts her
trunk until it can.
"""
import numpy as np
from grinner.keys import Curve
from .figure import JOINTS, SWORD, SECOND
from .motion import rx, ry, rz, shift, about, at, spin, onto, sword_turn, AHEAD

FPS = 30
RATE = 2
BLOWS = {"Sword_Regular_A": [(0.19, 0.31)], "Sword_Regular_B": [(0.19, 0.32)],
         "Sword_Regular_C": [(0.04, 0.21), (0.58, 0.75)], "Sword_Heavy_Combo": [(2.52, 2.66)]}


def landing(clip, seconds):
    return any(a <= seconds <= b for a, b in BLOWS.get(clip, []))


def _b(p):
    return np.array((p[0], -p[1], p[2]), dtype=np.float64)


def _unit(v):
    return v / np.linalg.norm(v)


def ease(s):
    s = min(max(s, 0.0), 1.0)
    return s * s * (3.0 - 2.0 * s)


def per_frame(*values):
    return Curve(*((k, v) for k, v in enumerate(values)), loop=False)


# ---------------------------------------------------------------- how she stands

CARRY = dict(grip_x=-0.2, grip_fwd=0.17, grip_up=1.21, blade_yaw=-4.0, blade_pitch=122.0, blade_roll=90.0)
ON_HIP = dict(fist_x_l=0.2, fist_fwd_l=0.0, fist_up_l=1.0, hand_out_l=-80.0, hand_pitch_l=0.0, hand_yaw_l=0.0,
              elbow_out_l=55.0, elbow_up_l=25.0)
STAND = dict(CARRY, **ON_HIP, foot_x_l=0.035, foot_x_r=0.035, foot_yaw_l=8.0, foot_yaw_r=10.0, knee_out_l=5.0,
             knee_out_r=5.0, hips_up=-0.025, foot_fwd_l=0.05, foot_fwd_r=-0.04, spine3_pitch=-2.0, neck_pitch=-2.0,
             head_pitch=3.0)


def clunk(pitch=0.0, up=0.0):
    """The carry, its blade `pitch` further back and its grip `up` higher, as it lands on her shoulder and rocks."""
    return dict(CARRY, blade_pitch=CARRY["blade_pitch"] + pitch, grip_up=CARRY["grip_up"] + up)


# ---------------------------------------------------------------- her sword

SHOULDER_R = JOINTS["upperarm_r"]
FOREARM_R = _unit(JOINTS["hand_r"] - JOINTS["lowerarm_r"])
SWORD_KEYS = tuple(CARRY)
TURNS = ("blade_yaw", "blade_pitch", "blade_roll")


def angles(turn, near):
    """The (yaw, pitch, roll) of a 3x3 turn of her sword, the reading of the two nearer `near`."""
    way = turn @ np.array((0.0, -1.0, 0.0))
    first = np.degrees(np.arcsin(np.clip(way[2], -1.0, 1.0)))
    best = None
    for pitch in (first, 180.0 - first):
        level = np.cos(np.radians(pitch))
        yaw = np.degrees(np.arctan2(way[0] / level, -way[1] / level)) if abs(level) > 1e-6 else near[0]
        m = (rz(yaw) @ rx(-pitch))[:3, :3].T @ turn
        reading = [v + 360.0 * np.round((n - v) / 360.0)
                   for v, n in zip((yaw, pitch, np.degrees(np.arctan2(m[0, 2], m[0, 0]))), near)]
        cost = sum(abs(v - n) for v, n in zip(reading, near))
        if best is None or cost < best[0]:
            best = (cost, reading)
    return best[1]


def held(guard, tip, near, shoulder=None):
    """The sword's controls that lay its measured edge from `guard` to `tip`, turned about itself so that her
    forearm comes from her shoulder (where she stands, or `shoulder`), its angles read near `near`."""
    g, t = _b(guard), _b(tip)
    way = _unit(t - g)
    grip = g - way * 0.06
    s = SHOULDER_R if shoulder is None else _b(shoulder)
    s = s + (grip - s) * max(0.0, 1.0 - 0.5 / np.linalg.norm(grip - s))
    turn = onto(AHEAD, way)[:3, :3]
    a, b = turn @ FOREARM_R, grip - s
    a, b = a - np.dot(a, way) * way, b - np.dot(b, way) * way
    turn = spin(way, np.arctan2(np.dot(np.cross(a, b), way), np.dot(a, b)))[:3, :3] @ turn
    return dict(zip(SWORD_KEYS, (grip[0], -grip[1], grip[2], *angles(turn, near))))


def sword(*keys):
    """Her sword's channels through keys (time, pose): a pose is its controls or where its edge runs, (guard, tip)
    or (guard, tip, shoulder). Also returns the edges keyed, time -> (guard, tip)."""
    out, edges = {name: [] for name in SWORD_KEYS}, {}
    near = [CARRY[name] for name in TURNS]
    for t, pose in keys:
        if isinstance(pose, dict):
            c = dict(pose)
            c.update(zip(TURNS, angles(sword_turn(pose)[:3, :3], near)))
        else:
            c = held(pose[0], pose[1], near, *pose[2:])
            edges[t] = (np.asarray(pose[0], dtype=np.float64), np.asarray(pose[1], dtype=np.float64))
        near = [c[name] for name in TURNS]
        for name in SWORD_KEYS:
            out[name].append((t, c[name]))
    return out, edges


# ---------------------------------------------------------------- what her limbs can reach

REACH_R, REACH_L, LEG = 0.475, 0.55, 0.80
HELP = dict(hips_fwd=0.1, hips_x=0.06, hips_up=0.08, pelvis_yaw=12.0, pelvis_pitch=6.0, spine2_pitch=10.0,
            spine3_pitch=8.0, spine2_yaw=10.0, spine3_yaw=10.0, spine2_roll=6.0, reach_r=18.0, shrug_r=10.0,
            reach_l=18.0, shrug_l=10.0)
LIMBS = ("arm_r", "arm_l", "leg_l", "leg_r")


def _turned(c, part):
    return rz(c.get(part + "_yaw", 0.0)) @ ry(c.get(part + "_roll", 0.0)) @ rx(c.get(part + "_pitch", 0.0))


def strain(c):
    """How far past an easy reach each limb is asked: her sword hand, her left hand when it holds the hilt too, and
    each foot from its hip, in metres."""
    pelvis = shift((c.get("hips_x", 0.0), -c.get("hips_fwd", 0.0), c.get("hips_up", 0.0))) \
        @ about(JOINTS["pelvis"], _turned(c, "pelvis"))
    chest = pelvis
    for bone, part in (("spine_01", "spine1"), ("spine_02", "spine2"), ("spine_03", "spine3")):
        chest = chest @ about(JOINTS[bone], _turned(c, part))
    grip = (c.get("grip_x", SWORD[0]), -c.get("grip_fwd", -SWORD[1]), c.get("grip_up", SWORD[2]))
    held_ = shift(grip) @ sword_turn(c) @ shift(-SWORD)
    out = []
    for side, flip, hand, limit, share in (("_r", -1.0, JOINTS["hand_r"], REACH_R, 1.0),
                                           ("_l", 1.0, SWORD + AHEAD * SECOND, REACH_L, c.get("grip_l", 0.0))):
        clavicle = chest @ about(JOINTS["clavicle" + side],
                                 rz(-flip * c.get("reach" + side, 0.0)) @ ry(-flip * c.get("shrug" + side, 0.0)))
        out.append((np.linalg.norm(at(held_, hand) - at(clavicle, JOINTS["upperarm" + side])) - limit) * share)
    for side, flip in (("_l", 1.0), ("_r", -1.0)):
        ankle = JOINTS["foot" + side] + (flip * c.get("foot_x" + side, 0.0), -c.get("foot_fwd" + side, 0.0),
                                         c.get("foot_up" + side, 0.0))
        out.append(np.linalg.norm(ankle - at(pelvis, JOINTS["thigh" + side])) - LEG)
    return np.array(out)


def reach(c):
    """Bends and shifts her trunk, as little as it can, until no limb is asked past its reach."""
    names = [n for n in HELP if not n.endswith("_l") or c.get("grip_l", 0.0) > 0.0]
    scale = np.array([HELP[n] for n in names])
    for _ in range(14):
        e = strain(c)
        if e.max() < 0.002:
            return
        live = e > -0.01
        jac = np.zeros((len(e), len(names)))
        for k, n in enumerate(names):
            nudged = dict(c)
            nudged[n] = c.get(n, 0.0) + 0.01 * scale[k]
            jac[:, k] = (strain(nudged) - e) / 0.01
        j = jac[live]
        step = j.T @ np.linalg.solve(j @ j.T + 1e-3 * np.eye(len(j)), -np.maximum(e[live], 0.0))
        for k, n in enumerate(names):
            c[n] = c.get(n, 0.0) + float(np.clip(step[k], -1.5, 1.5)) * scale[k]


# ---------------------------------------------------------------- feet on the ground

ANKLE_UP = 0.105
HEEL, BALL = 0.065, 0.13


def planted(ground, pitch):
    """foot_fwd and foot_up of a foot whose flat sole stood `ground` ahead, rocked by `pitch` up onto its ball
    (toes down, +) or back onto its heel, which stays where it touches."""
    a = np.radians(abs(pitch))
    if pitch >= 0.0:
        return ground + BALL - BALL * np.cos(a) + ANKLE_UP * np.sin(a), BALL * np.sin(a) + ANKLE_UP * np.cos(a) - ANKLE_UP
    return ground - HEEL + HEEL * np.cos(a) - ANKLE_UP * np.sin(a), HEEL * np.sin(a) + ANKLE_UP * np.cos(a) - ANKLE_UP


class Foot:
    """A foot standing at each of `stances`, (from, to, ahead): from frame `from` to `to`, its flat sole `ahead`
    of where its ankle rested as the clip began, as the root travels; rocked by `pitch` keys; swinging between
    stances `rise` high (a height, a list of them, or curves of the share of the swing), or from `before`, (fwd, up)
    from the root, into the first."""

    def __init__(self, stances, pitch=((0, 0.0),), rise=0.08, before=None):
        self.stances, self.pitch, self.before = stances, Curve(*pitch, loop=False), before
        self.rise = rise if isinstance(rise, list) else [rise] * len(stances)

    def __call__(self, t, travel):
        st, p = self.stances, self.pitch(t)
        k = next((i for i, s in enumerate(st) if t <= s[1]), len(st) - 1)
        if t >= st[k][0] or (k == 0 and self.before is None):
            fwd, up = planted(st[k][2] - travel(t), p)
            return dict(foot_fwd=fwd, foot_up=up, foot_pitch=p)
        if k == 0:
            a, (f0, u0) = 0.0, self.before
        else:
            a = st[k - 1][1]
            f0, u0 = planted(st[k - 1][2] - travel(a), self.pitch(a))
        b = st[k][0]
        s = (t - a) / (b - a)
        f1, u1 = planted(st[k][2] - travel(b), self.pitch(b))
        rise = self.rise[k - 1] if k > 0 else 0.0
        lift = rise(s) if callable(rise) else rise * np.sin(np.pi * s)
        w = f0 + travel(a) + (f1 + travel(b) - f0 - travel(a)) * ease(s)
        return dict(foot_fwd=w - travel(t), foot_up=u0 + (u1 - u0) * ease(s) + lift, foot_pitch=p)


# ---------------------------------------------------------------- a clip

class Clip:
    """`frames` frames of controls over `base`: keyed channels, name -> [(frame, value)] (or phase in a loop),
    the root's `travel`, `feet` (side -> Foot), her `sword` (from sword()) and `then`, which adds what keys
    cannot say, each frame helped to `reach`."""

    def __init__(self, frames, keys=None, base=STAND, loop=False, travel=None, feet=None, sword=None, then=None,
                 helped=True):
        self.frames, self.loop = frames, loop
        keys = dict(keys or {})
        self.edges = {}
        if sword:
            channels, self.edges = sword
            keys.update(channels)
        self.curves = {name: Curve(*ks, loop=loop) for name, ks in keys.items()}
        self.base, self.travel, self.feet, self.then = base, travel, feet or {}, then
        self.table = [self.at(k / RATE) for k in range(frames * RATE + 1)]
        if helped:
            self.table = _helped(self.table, loop)

    def at(self, f):
        x = f / self.frames if self.loop else f
        c = dict(self.base)
        c.update({name: curve(x) for name, curve in self.curves.items()})
        travel = self.travel or (lambda t: 0.0)
        c["travel"] = travel(x)
        for side, foot in self.feet.items():
            c.update({name + side: value for name, value in foot(x, travel).items()})
        if self.then:
            self.then(x, c)
        return c

    def __call__(self, phase):
        return self.table[int(round(phase * self.frames * RATE))]


SOFTEN = np.array((1.0, 2.0, 3.0, 4.0, 5.0, 4.0, 3.0, 2.0, 1.0)) / 25.0


def _helped(table, loop):
    """Each frame helped to reach, the help spread over the frames either side so that she leans into it, and
    whatever the spreading lost made up again."""
    names = list(HELP)
    help_ = []
    for c in table:
        h = dict(c)
        reach(h)
        help_.append(np.array([h.get(n, 0.0) - c.get(n, 0.0) for n in names]))
    help_ = np.array(help_)
    n, half = len(table), len(SOFTEN) // 2
    out = []
    for f, c in enumerate(table):
        spread = np.zeros(len(names))
        for k, w in enumerate(SOFTEN):
            g = f + k - half
            g = g % (n - 1) if loop else min(max(g, 0), n - 1)
            spread += w * help_[g]
        h = dict(c)
        for name, v in zip(names, spread):
            if v:
                h[name] = c.get(name, 0.0) + v
        reach(h)
        out.append(h)
    return out


# ---------------------------------------------------------------- idle: tick-tock, the sword on her shoulder

def _idle():
    return Clip(75, dict(
        hips_x=[(0.06, -0.006), (0.12, 0.012), (0.56, 0.012), (0.62, -0.01)],
        hips_up=[(0.06, -0.025), (0.09, -0.033), (0.14, -0.024), (0.56, -0.025), (0.59, -0.032), (0.64, -0.025)],
        pelvis_roll=[(0.06, 1.0), (0.12, -2.0), (0.56, -2.0), (0.62, 1.6)],
        spine2_pitch=[(0.0, 0.0), (0.3, -1.6), (0.55, 0.0), (0.8, -1.4)],
        spine3_roll=[(0.06, -0.5), (0.12, 1.5), (0.56, 1.5), (0.62, -1.2)],
        neck_yaw=[(0.2, 0.0), (0.23, 3.5), (0.45, 3.5), (0.48, 0.0), (0.72, 0.0), (0.75, -2.5), (0.9, -2.5),
                  (0.93, 0.0)],
        head_yaw=[(0.2, 0.0), (0.225, 12.0), (0.25, 10.0), (0.45, 10.0), (0.475, -1.5), (0.5, 0.0), (0.72, 0.0),
                  (0.745, -9.0), (0.77, -7.5), (0.9, -7.5), (0.925, 1.0), (0.95, 0.0)],
        head_roll=[(0.2, 0.0), (0.23, 5.0), (0.45, 5.0), (0.48, 0.0), (0.72, 0.0), (0.75, -4.0), (0.9, -4.0),
                   (0.93, 0.0)],
        head_pitch=[(0.0, 3.0), (0.3, 4.0), (0.55, 2.5), (0.8, 4.0)],
        grip_up=[(0.06, 1.21), (0.1, 1.203), (0.15, 1.212), (0.56, 1.21), (0.6, 1.204), (0.65, 1.211)],
        blade_pitch=[(0.06, 122.0), (0.1, 120.5), (0.16, 122.5), (0.56, 122.0), (0.6, 120.8), (0.66, 122.3)],
        fist_x_l=[(0.06, 0.194), (0.12, 0.212), (0.56, 0.212), (0.62, 0.19)]), loop=True)


def _sword_idle():
    return Clip(50, dict(
        grip_up=[(0.0, 1.21), (0.25, 1.21), (0.34, 1.25), (0.42, 1.2), (0.46, 1.214), (0.5, 1.21)],
        grip_fwd=[(0.0, 0.17), (0.25, 0.17), (0.34, 0.2), (0.42, 0.17)],
        blade_pitch=[(0.0, 122.0), (0.25, 122.0), (0.34, 104.0), (0.42, 124.5), (0.46, 121.0), (0.5, 122.0)],
        head_yaw=[(0.0, 0.0), (0.22, 0.0), (0.28, -14.0), (0.5, -14.0), (0.56, 0.0)],
        head_roll=[(0.0, 0.0), (0.22, 0.0), (0.28, -6.0), (0.5, -6.0), (0.56, 0.0)],
        hips_up=[(0.0, -0.025), (0.4, -0.025), (0.43, -0.034), (0.48, -0.025)]), loop=True)


# ---------------------------------------------------------------- walk and jog

def gait(phase, stride, lands, lifts, ahead, rock, swing):
    """One foot of a loop whose root goes `stride` a loop: it lands at phase `lands`, `ahead` of where its ankle
    rests, stands until `lifts` rocking by `rock` (share of the stance -> pitch) and swings by `swing` (share of the
    swing -> (pitch, rise)) until it lands again."""
    p = (phase - lands) % 1.0
    stand = (lifts - lands) % 1.0
    if p <= stand:
        fwd, up = planted(ahead - stride * p, rock(p / stand))
        return dict(foot_fwd=fwd, foot_up=up, foot_pitch=rock(p / stand))
    s = (p - stand) / (1.0 - stand)
    f0, u0 = planted(ahead - stride * stand, rock(1.0))
    f1, u1 = planted(ahead, rock(0.0))
    pitch, rise = swing(s)
    eased = ease((s - 0.05) / 0.9)
    return dict(foot_fwd=f0 + (f1 - f0) * eased, foot_up=u0 + (u1 - u0) * s + rise, foot_pitch=pitch)


WALK_ROCK = Curve((0.0, -14.0), (0.12, 0.0), (0.6, 0.0), (0.88, 18.0), (1.0, 36.0), loop=False)
WALK_SWING = (Curve((0.0, 36.0), (0.3, 10.0), (0.7, -8.0), (1.0, -14.0), loop=False),
              Curve((0.0, 0.0), (0.35, 0.095), (0.6, 0.07), (1.0, 0.0), loop=False))


def _walk():
    def feet(phase, c):
        for side, lands in (("_l", 0.0), ("_r", 0.5)):
            foot = gait(phase, 1.3, lands, lands + 0.56, 0.3, WALK_ROCK, lambda s: (WALK_SWING[0](s), WALK_SWING[1](s)))
            c.update({name + side: value for name, value in foot.items()})
        c["travel"] = 1.3 * phase
    return Clip(40, dict(
        hips_up=[(0.0, -0.045), (0.25, -0.012), (0.5, -0.045), (0.75, -0.012)],
        hips_x=[(0.0, 0.0), (0.25, 0.022), (0.5, 0.0), (0.75, -0.022)],
        hips_fwd=[(0.0, 0.01), (0.5, 0.01)],
        pelvis_yaw=[(0.0, -6.0), (0.5, 6.0)],
        pelvis_roll=[(0.0, 0.0), (0.25, -3.0), (0.5, 0.0), (0.75, 3.0)],
        pelvis_pitch=[(0.0, 3.0), (0.25, 2.0), (0.5, 3.0), (0.75, 2.0)],
        spine2_yaw=[(0.0, 4.0), (0.5, -4.0)],
        spine3_yaw=[(0.0, 5.0), (0.5, -5.0)],
        spine3_roll=[(0.0, 0.0), (0.25, 2.0), (0.5, 0.0), (0.75, -2.0)],
        spine3_pitch=[(0.0, -3.0), (0.25, -1.0), (0.5, -3.0), (0.75, -1.0)],
        head_yaw=[(0.0, -3.0), (0.5, 3.0)],
        head_pitch=[(0.0, 2.0), (0.12, 5.0), (0.5, 2.0), (0.62, 5.0)],
        head_roll=[(0.0, 0.0), (0.25, -2.0), (0.5, 0.0), (0.75, 2.0)],
        fist_x_l=[(0.0, 0.215), (0.25, 0.2), (0.5, 0.2), (0.75, 0.21)],
        fist_fwd_l=[(0.0, -0.17), (0.5, 0.22)],
        fist_up_l=[(0.0, 0.93), (0.25, 0.9), (0.5, 1.0), (0.75, 0.9)],
        hand_pitch_l=[(0.0, -20.0), (0.5, 55.0)],
        hand_out_l=[(0.0, 8.0), (0.5, -12.0)],
        elbow_out_l=[(0.0, 10.0), (0.5, 5.0)],
        elbow_up_l=[(0.0, 0.0), (0.5, 0.0)],
        grip_up=[(0.0, 1.195), (0.25, 1.215), (0.5, 1.195), (0.75, 1.215)],
        blade_pitch=[(0.0, 120.0), (0.25, 123.0), (0.5, 120.0), (0.75, 123.0)]), loop=True, then=feet)


JOG_ROCK = Curve((0.0, -4.0), (0.2, 0.0), (0.55, 0.0), (1.0, 46.0), loop=False)
JOG_SWING = (Curve((0.0, 46.0), (0.2, 60.0), (0.55, 10.0), (0.85, -6.0), (1.0, -4.0), loop=False),
             Curve((0.0, 0.0), (0.18, 0.2), (0.38, 0.32), (0.6, 0.22), (0.85, 0.06), (1.0, 0.0), loop=False))


def _jog():
    def feet(phase, c):
        for side, lands in (("_l", 0.025), ("_r", 0.525)):
            foot = gait(phase, 5.0, lands, lands + 0.16, 0.33, JOG_ROCK, lambda s: (JOG_SWING[0](s), JOG_SWING[1](s)))
            c.update({name + side: value for name, value in foot.items()})
        c["travel"] = 5.0 * phase
    return Clip(28, dict(
        hips_up=[(0.025, -0.06), (0.105, -0.1), (0.185, -0.06), (0.35, 0.02), (0.525, -0.06), (0.605, -0.1),
                 (0.685, -0.06), (0.85, 0.02)],
        hips_fwd=[(0.0, 0.05), (0.5, 0.05)],
        hips_x=[(0.105, 0.018), (0.605, -0.018)],
        pelvis_pitch=[(0.0, 9.0), (0.105, 11.0), (0.35, 8.0), (0.605, 11.0), (0.85, 8.0)],
        pelvis_yaw=[(0.025, -9.0), (0.525, 9.0)],
        pelvis_roll=[(0.105, -3.0), (0.605, 3.0)],
        spine1_pitch=[(0.0, 4.0), (0.5, 4.0)],
        spine2_pitch=[(0.0, 3.0), (0.105, 5.0), (0.35, 2.0), (0.605, 5.0), (0.85, 2.0)],
        spine2_yaw=[(0.025, 6.0), (0.525, -6.0)],
        spine3_yaw=[(0.025, 7.0), (0.525, -7.0)],
        spine3_pitch=[(0.0, 0.0), (0.5, 0.0)],
        neck_pitch=[(0.0, -6.0), (0.5, -6.0)],
        head_pitch=[(0.0, -6.0), (0.105, -3.0), (0.35, -8.0), (0.605, -3.0), (0.85, -8.0)],
        head_yaw=[(0.025, -6.0), (0.525, 6.0)],
        fist_x_l=[(0.025, 0.24), (0.275, 0.2), (0.525, 0.13), (0.775, 0.2)],
        fist_fwd_l=[(0.025, -0.22), (0.525, 0.3)],
        fist_up_l=[(0.025, 0.98), (0.275, 1.04), (0.525, 1.2), (0.775, 1.04)],
        hand_pitch_l=[(0.025, -10.0), (0.525, 95.0)],
        hand_out_l=[(0.025, 10.0), (0.525, -40.0)],
        elbow_out_l=[(0.025, 10.0), (0.525, 25.0)],
        elbow_up_l=[(0.0, 0.0), (0.5, 0.0)],
        grip_up=[(0.025, 1.2), (0.105, 1.18), (0.35, 1.23), (0.525, 1.2), (0.605, 1.18), (0.85, 1.23)],
        grip_fwd=[(0.0, 0.2), (0.5, 0.2)],
        blade_pitch=[(0.025, 118.0), (0.105, 114.0), (0.35, 124.0), (0.525, 118.0), (0.605, 114.0),
                     (0.85, 124.0)]), loop=True, then=feet)


# ---------------------------------------------------------------- jumps

RAISED = held((-0.24, 0.06, 1.5), (-0.32, -0.52, 2.07), [CARRY[name] for name in TURNS])
UP_AND_OUT = dict(fist_x_l=0.42, fist_fwd_l=0.0, fist_up_l=1.15, hand_out_l=0.0, elbow_out_l=30.0, elbow_up_l=0.0)


def _jump_start():
    return Clip(40, dict(
        hips_up=[(0, -0.09), (1.5, -0.02), (3.6, 0.03), (9, 0.02), (18, 0.0), (40, 0.0)],
        pelvis_pitch=[(0, 12.0), (2, -4.0), (7.5, 6.0), (18, 4.0), (40, 4.0)],
        spine2_pitch=[(0, 6.0), (2, -6.0), (7.5, 4.0), (18, 2.0), (40, 2.0)],
        head_pitch=[(0, 8.0), (2, -8.0), (9, 4.0), (18, 6.0), (40, 6.0)],
        foot_fwd_l=[(0, 0.05), (1.5, 0.05), (6, 0.12), (12, 0.08), (24, 0.02), (40, 0.0)],
        foot_up_l=[(0, 0.0), (1.5, 0.02), (5.4, 0.32), (12, 0.26), (24, 0.14), (40, 0.12)],
        foot_pitch_l=[(0, 0.0), (1.8, 45.0), (6, 10.0), (15, 25.0), (40, 30.0)],
        foot_fwd_r=[(0, -0.04), (1.5, -0.06), (6, -0.02), (12, -0.1), (24, -0.12), (40, -0.1)],
        foot_up_r=[(0, 0.0), (1.8, 0.03), (6, 0.22), (12, 0.3), (24, 0.2), (40, 0.16)],
        foot_pitch_r=[(0, 0.0), (2.1, 50.0), (6, 20.0), (15, 35.0), (40, 35.0)],
        fist_x_l=[(0, 0.2), (3, 0.4), (9, 0.45), (40, 0.42)],
        fist_fwd_l=[(0, 0.0), (3, -0.05), (9, 0.05), (40, 0.0)],
        fist_up_l=[(0, 1.0), (3, 1.25), (9, 1.1), (40, 1.15)],
        hand_out_l=[(0, -80.0), (3, -10.0), (40, 0.0)],
        elbow_out_l=[(0, 55.0), (3, 25.0), (40, 30.0)],
        elbow_up_l=[(0, 25.0), (3, 0.0)]),
        sword=sword((0, CARRY), (3, clunk(-10.0, 0.04)), (9, RAISED), (40, RAISED)))


def _jump():
    return Clip(75, dict(
        foot_up_l=[(0.0, 0.12), (0.25, 0.2), (0.5, 0.12), (0.75, 0.06)],
        foot_fwd_l=[(0.0, 0.0), (0.25, 0.08), (0.5, 0.0), (0.75, -0.08)],
        foot_pitch_l=[(0.0, 30.0), (0.25, 22.0), (0.5, 30.0), (0.75, 38.0)],
        foot_up_r=[(0.0, 0.12), (0.25, 0.06), (0.5, 0.12), (0.75, 0.2)],
        foot_fwd_r=[(0.0, -0.1), (0.25, -0.18), (0.5, -0.1), (0.75, -0.02)],
        foot_pitch_r=[(0.0, 35.0), (0.25, 42.0), (0.5, 35.0), (0.75, 28.0)],
        hips_up=[(0.0, 0.0), (0.5, 0.01)],
        pelvis_pitch=[(0.0, 4.0), (0.5, 6.0)],
        spine2_pitch=[(0.0, 2.0), (0.5, 3.0)],
        head_pitch=[(0.0, 6.0), (0.5, 9.0)],
        fist_fwd_l=[(0.0, 0.0), (0.5, 0.04)],
        fist_up_l=[(0.0, 1.15), (0.25, 1.2), (0.5, 1.15), (0.75, 1.1)],
        grip_up=[(0.0, RAISED["grip_up"]), (0.5, RAISED["grip_up"] + 0.02)],
        blade_pitch=[(0.0, RAISED["blade_pitch"]), (0.5, RAISED["blade_pitch"] - 4.0)]),
        base=dict(STAND, **RAISED, **UP_AND_OUT), loop=True)


def _jump_land():
    return Clip(38, dict(
        hips_up=[(0, 0.0), (2, -0.05), (5, -0.3), (6, -0.31), (9, -0.05), (11, 0.01), (13, -0.06), (16, -0.02),
                 (19.5, -0.03), (38, -0.025)],
        pelvis_pitch=[(0, 4.0), (5, 22.0), (9, 4.0), (15, 0.0), (38, 0.0)],
        spine2_pitch=[(0, 2.0), (5, 14.0), (9, -2.0), (13.5, 2.0), (38, 0.0)],
        spine3_pitch=[(0, -2.0), (5, 8.0), (9, -4.0), (13.5, -1.0), (38, -2.0)],
        head_pitch=[(0, 6.0), (5, -12.0), (9, 6.0), (13.5, 2.0), (38, 3.0)],
        foot_x_l=[(0, 0.035), (2, 0.07), (9.5, 0.07), (13, 0.035)],
        foot_x_r=[(0, 0.035), (2, 0.07), (10, 0.07), (13.5, 0.035)],
        fist_x_l=[(0, 0.42), (5, 0.32), (10, 0.25), (14, 0.2)],
        fist_fwd_l=[(0, 0.0), (5, 0.25), (10, 0.08), (14, 0.0)],
        fist_up_l=[(0, 1.15), (5, 0.85), (10, 0.98), (14, 1.0)],
        hand_out_l=[(0, 0.0), (10, -60.0), (14, -80.0)],
        elbow_out_l=[(0, 30.0), (14, 55.0)],
        elbow_up_l=[(0, 0.0), (14, 25.0)]),
        feet=dict(_l=Foot([(2, 9.5, 0.0), (13, 38, 0.05)], pitch=[(0, 30.0), (2, 0.0), (9.5, 0.0), (11, 20.0), (13, 0.0)],
                          rise=0.04, before=(0.0, 0.12)),
                  _r=Foot([(2, 10, -0.06), (13.5, 38, -0.04)], pitch=[(0, 35.0), (2, 0.0), (10, 0.0), (11.5, 20.0),
                                                                     (13.5, 0.0)], rise=0.04, before=(-0.1, 0.12))),
        sword=sword((0, RAISED), (3.6, clunk(6.0, -0.04)), (7.5, clunk(-4.0, 0.01)), (12, CARRY)))


# ---------------------------------------------------------------- the roll: a tucked forward somersault

def ROLL_TRAVEL(t):
    return 4.991 * min(t / 26.0, 1.0)


CENTRE = np.array((0.0, -0.15, 0.2))                       # her middle from the pelvis joint


def _axis_angle(r):
    c = np.clip((np.trace(r) - 1.0) * 0.5, -1.0, 1.0)
    axis = np.array((r[2, 1] - r[1, 2], r[0, 2] - r[2, 0], r[1, 0] - r[0, 1]))
    s = np.linalg.norm(axis)
    return (axis / s if s > 1e-9 else np.array((1.0, 0.0, 0.0))), np.arccos(c)


class Table(Clip):
    """A clip from controls worked out frame by frame."""

    def __init__(self, table):
        self.frames, self.loop, self.table, self.edges = (len(table) - 1) // RATE, False, table, {}


def _roll():
    """Dives, tucks into a ball with her sword held out to her right like an axle, rolls over and comes up onto
    her feet, the sword back on her shoulder."""
    turn = Curve((0, 15.0), (2, 30.0), (6, 95.0), (9, 150.0), (13.5, 235.0), (18, 310.0), (22, 345.0), (24, 358.0),
                 (27, 362.0), (30, 360.0), loop=False)
    height = Curve((0, 0.98), (3, 0.8), (6, 0.55), (9, 0.42), (18, 0.4), (22, 0.5), (24, 0.62), (28.5, 0.95),
                   (33, 1.13), (36, 1.1), (39, 1.13), (44, 1.125), loop=False)
    ahead = Curve((0, 0.12), (6, 0.2), (18, 0.15), (24, 0.1), (30, 0.13), loop=False)
    tuck = Curve((0, 0.35), (3.6, 0.75), (7.5, 1.0), (20, 1.0), (23.4, 0.55), (27, 0.15), (31.5, 0.0), loop=False)
    ground = Curve((0, 1.0), (2, 0.0), (21.6, 0.0), (24, 1.0), loop=False)
    carried = Curve((0, 0.0), (4, 1.0), (24, 1.0), (30, 0.0), loop=False)
    side = held((-0.18, 0.32, 1.05), (-0.96, 0.32, 1.05), [CARRY[name] for name in TURNS])
    carry_turn, side_turn = sword_turn(CARRY)[:3, :3], sword_turn(side)[:3, :3]
    axis, radians = _axis_angle(side_turn @ carry_turn.T)
    near = [CARRY[name] for name in TURNS]
    tucked = {"_l": np.array((0.12, -0.08, 0.6)), "_r": np.array((-0.12, -0.08, 0.6))}
    stands = {"_l": (0.05, 5.04), "_r": (-0.04, 4.95)}
    table = []
    for f in np.arange(44 * RATE + 1) / RATE:
        k, theta, c = tuck(f), turn(f), dict(STAND)
        c["travel"] = travel = ROLL_TRAVEL(f)
        body = rx(theta)
        hips = np.array((0.0, -ahead(f), height(f))) - JOINTS["pelvis"] - body[:3, :3] @ CENTRE
        c.update(hips_x=hips[0], hips_fwd=-hips[1], hips_up=hips[2], pelvis_pitch=theta, spine1_pitch=10.0 * k,
                 spine2_pitch=15.0 * k, spine3_pitch=17.0 * k - 2.0, neck_pitch=22.0 * k - 2.0, head_pitch=22.0 * k + 3.0)
        pelvis = shift(hips) @ about(JOINTS["pelvis"], body)
        chest = pelvis
        for bone, part in (("spine_01", "spine1"), ("spine_02", "spine2"), ("spine_03", "spine3")):
            chest = chest @ about(JOINTS[bone], rx(c[part + "_pitch"]))
        g = ground(f)
        for s, flip in (("_l", 1.0), ("_r", -1.0)):
            rest = JOINTS["foot" + s]
            stood = rest + (flip * STAND["foot_x" + s], -STAND["foot_fwd" + s], 0.0)
            ankle = at(pelvis, stood + (tucked[s] - stood) * k)
            fwd = stands[s][1 if f > 15 else 0] - travel
            c["foot_fwd" + s] = -(ankle[1] - rest[1]) * (1.0 - g) + fwd * g
            c["foot_up" + s] = (ankle[2] - rest[2]) * (1.0 - g)
            c["foot_x" + s] = flip * (ankle[0] - rest[0]) * (1.0 - g) + STAND["foot_x" + s] * g
            c["foot_pitch" + s] = (theta + 30.0 * k) * (1.0 - g)
            c["knee_up" + s] = -theta * (1.0 - g)
            c["knee_out" + s] = 5.0 * (1.0 - k)
            c["foot_yaw" + s] = STAND["foot_yaw" + s] * (1.0 - k)
        share = carried(f)
        local = spin(axis, radians * share)[:3, :3] @ carry_turn
        grip = _b((CARRY["grip_x"], CARRY["grip_fwd"], CARRY["grip_up"])) * (1.0 - share) \
            + _b((side["grip_x"], side["grip_fwd"], side["grip_up"])) * share
        grip = at(chest, grip)
        near = angles(chest[:3, :3] @ local, near)
        c.update(zip(SWORD_KEYS, (grip[0], -grip[1], grip[2], *near)))
        fist = at(chest, _b((0.1, 0.3, 0.8)))
        c.update(fist_x_l=fist[0] * k + ON_HIP["fist_x_l"] * (1.0 - k), fist_fwd_l=-fist[1] * k,
                 fist_up_l=fist[2] * k + ON_HIP["fist_up_l"] * (1.0 - k), hand_out_l=ON_HIP["hand_out_l"] * (1.0 - k),
                 hand_pitch_l=(60.0 - theta) * k, elbow_out_l=ON_HIP["elbow_out_l"] * (1.0 - k),
                 elbow_up_l=ON_HIP["elbow_up_l"] * (1.0 - k) + theta * k, elbow_up_r=theta * share)
        reach(c)
        table.append(c)
    return Table(table)


# ---------------------------------------------------------------- blows

A_TRAVEL = per_frame(0.00, 0.00, 0.11, 0.23, 0.36, 0.48, 0.59, 0.67, 0.74, 0.79, 0.82, 0.84, 0.83, 0.82)
A_END = ((0.09, -0.29, 1.40), (0.03, 0.09, 2.08))


def _a():
    """A rising cut: the sword drops off her shoulder behind her right hip as she lunges onto her right foot, and
    sweeps up across her to stand straight up overhead."""
    return Clip(13, dict(
        hips_up=[(0, -0.025), (2, -0.09), (5.5, -0.25), (7.5, -0.24), (9, -0.2), (11, -0.22), (13, -0.21)],
        hips_fwd=[(0, 0.0), (3, 0.04), (6, 0.02), (9, -0.04), (13, -0.05)],
        hips_x=[(0, 0.0), (6, -0.03), (9, 0.02), (13, 0.02)],
        pelvis_yaw=[(0, 0.0), (2, -12.0), (6, -18.0), (8, 8.0), (9, 16.0), (11, 19.0), (13, 15.0)],
        spine2_yaw=[(0, 0.0), (2, -8.0), (6, -12.0), (8, 8.0), (9, 13.0), (11, 15.0), (13, 12.0)],
        spine3_yaw=[(0, 0.0), (2, -6.0), (6, -10.0), (8, 6.0), (9, 10.0), (11, 12.0), (13, 9.0)],
        pelvis_pitch=[(0, 0.0), (3, 8.0), (6, 16.0), (8, 8.0), (9, 2.0), (13, 4.0)],
        spine2_pitch=[(0, 0.0), (6, 8.0), (8, 0.0), (9, -8.0), (11, -10.0), (13, -7.0)],
        spine3_pitch=[(0, -2.0), (6, 4.0), (9, -6.0), (13, -5.0)],
        neck_yaw=[(0, 0.0), (6, 10.0), (9, -10.0), (13, -8.0)],
        head_yaw=[(0, 0.0), (6, 12.0), (9, -14.0), (13, -12.0)],
        head_pitch=[(0, 3.0), (6, -6.0), (9, 6.0), (13, 4.0)],
        fist_x_l=[(0, 0.2), (3, 0.24), (6, 0.33), (9, 0.42), (13, 0.4)],
        fist_fwd_l=[(0, 0.0), (3, 0.25), (6, 0.12), (9, -0.25), (13, -0.22)],
        fist_up_l=[(0, 1.0), (3, 1.05), (6, 1.0), (9, 0.98), (13, 1.0)],
        hand_out_l=[(0, -80.0), (3, -10.0), (13, 0.0)],
        elbow_out_l=[(0, 55.0), (3, 20.0), (13, 25.0)],
        elbow_up_l=[(0, 25.0), (3, 0.0)]),
        travel=A_TRAVEL,
        feet=dict(_l=Foot([(0, 6, 0.05), (9.5, 13, 0.22)], pitch=[(0, 0.0), (5.5, 25.0), (13, 22.0)], rise=0.03),
                  _r=Foot([(0, 1, -0.04), (5.5, 13, 0.96)], pitch=[(0, 0.0), (1.2, 20.0), (4.5, -12.0), (5.5, -12.0),
                                                                  (7, 0.0)], rise=0.12)),
        sword=sword((0, CARRY), (2, ((-0.3, 0.02, 1.02), (-0.55, -0.62, 1.5))),
                    (3, ((-0.34, -0.06, 0.78), (-0.85, -0.55, 1.15))),
                    (4, ((-0.35, -0.12, 0.67), (-0.98, -0.51, 0.90))), (5, ((-0.37, -0.16, 0.63), (-0.59, -0.82, 0.99))),
                    (5.5, ((-0.53, -0.03, 0.57), (-0.80, -0.71, 0.82))), (6, ((-0.61, 0.18, 0.54), (-0.95, -0.53, 0.62))),
                    (6.5, ((-0.46, 0.62, 0.55), (-1.14, 0.31, 0.35))), (7, ((-0.08, 0.84, 0.78), (-0.74, 1.08, 0.45))),
                    (7.5, ((0.30, 0.71, 1.12), (0.02, 1.42, 0.93))), (8, ((0.35, 0.35, 1.43), (0.50, 1.11, 1.49))),
                    (8.5, ((0.30, 0.16, 1.50), (0.38, 0.84, 1.86))), (9, ((0.20, -0.02, 1.52), (0.09, 0.54, 2.06))),
                    (9.5, ((0.18, -0.06, 1.52), (0.09, 0.49, 2.07))),
                    (10, ((0.17, -0.09, 1.52), (0.08, 0.44, 2.08))), (11, ((0.13, -0.17, 1.50), (0.15, 0.35, 2.08))),
                    (12, ((0.08, -0.22, 1.46), (0.13, 0.23, 2.09))), (13, A_END)))


A_LUNGE = dict(hips_up=-0.21, hips_fwd=-0.05, hips_x=0.02, pelvis_yaw=15.0, spine2_yaw=12.0, spine3_yaw=9.0,
               pelvis_pitch=4.0, spine2_pitch=-7.0, spine3_pitch=-5.0, neck_yaw=-8.0, head_yaw=-12.0, head_pitch=4.0,
               fist_x_l=0.4, fist_fwd_l=-0.22, fist_up_l=1.0, hand_out_l=0.0, elbow_out_l=25.0, elbow_up_l=0.0)


def _settle(start, keys):
    """Keys from `start`'s values at frame 0 into each of `keys`, name -> [(frame, value)]; what `start` holds and
    `keys` leave alone stays held."""
    out = {name: [(0, v)] for name, v in start.items()}
    out.update({name: [(0, start.get(name, STAND.get(name, 0.0)))] + ks for name, ks in keys.items()})
    return out


def _a_rec():
    return Clip(29, _settle(A_LUNGE, dict(
        hips_up=[(3, -0.22), (7, -0.12), (11, -0.04), (14, -0.01), (17, -0.035), (21, -0.025)],
        hips_fwd=[(10, 0.0)], hips_x=[(10, 0.0)],
        pelvis_yaw=[(3, 15.0), (9, 4.0), (14, -2.0), (18, 0.0)],
        spine2_yaw=[(3, 12.0), (9, 3.0), (14, -2.0), (18, 0.0)],
        spine3_yaw=[(3, 9.0), (9, 2.0), (14, -1.0), (18, 0.0)],
        pelvis_pitch=[(8, 2.0), (14, 0.0)],
        spine2_pitch=[(3, -7.0), (9, 2.0), (13, -1.0), (17, 0.0)],
        spine3_pitch=[(9, 0.0), (14, -2.0)],
        neck_yaw=[(6, -8.0), (12, 0.0)],
        head_yaw=[(6, -12.0), (10, 2.0), (13, 0.0)],
        head_pitch=[(9, 0.0), (12, 5.0), (16, 3.0)],
        fist_x_l=[(6, 0.36), (12, 0.2)], fist_fwd_l=[(6, -0.1), (12, 0.0)], fist_up_l=[(12, 1.0)],
        hand_out_l=[(8, -40.0), (12, -80.0)], elbow_out_l=[(12, 55.0)], elbow_up_l=[(12, 25.0)])),
        travel=per_frame(0.00, .01, .01, .02, .03, .03, .04, .05, .06, .08, .10, .11, .13, .15, .18, .20, .22, .23, .25,
                         .27, .28, .29, .30, .30, .30, .31, .31, .31, .31, .31),
        feet=dict(_l=Foot([(0, 6, -0.60), (13, 29, 0.36)], pitch=[(0, 22.0), (5, 30.0), (13, -8.0), (16, 0.0)], rise=0.1),
                  _r=Foot([(0, 15, 0.14), (20, 29, 0.27)], pitch=[(0, 0.0), (15, 10.0), (20, -5.0), (22, 0.0)],
                          rise=0.05)),
        sword=sword((0, A_END), (3, ((0.1, -0.28, 1.41), (0.04, 0.1, 2.09))), (9, clunk(8.0, -0.03)),
                    (12, clunk(-5.0, 0.015)), (15, clunk(2.0)), (18, CARRY)))


B_TRAVEL = per_frame(0.00, -.01, -.03, -.06, -.07, -.08, -.07, -.06, -.04, -.03, -.02, -.02, -.03, -.03, -.04, -.05, -.05)
B_END = ((-0.54, -0.24, 1.17), (-1.30, -0.34, 1.32))


def _b_():
    """A backhand: from overhead the sword snaps down to coil at her left hip, and whips flat across her front to
    stand out at her right."""
    return Clip(16, _settle(A_LUNGE, dict(
        hips_up=[(2, -0.22), (4, -0.27), (5, -0.28), (6, -0.27), (8, -0.24), (10, -0.22), (12, -0.23), (16, -0.22)],
        hips_fwd=[(5, -0.06), (8, -0.02), (16, -0.03)],
        hips_x=[(5, 0.05), (8, -0.04), (16, -0.04)],
        pelvis_yaw=[(2, 18.0), (4, 28.0), (5, 30.0), (6, 24.0), (7, 5.0), (8, -15.0), (9, -24.0), (11, -28.0),
                    (13, -24.0), (16, -25.0)],
        spine2_yaw=[(4, 20.0), (5, 22.0), (6, 16.0), (7, 0.0), (8, -14.0), (9, -20.0), (11, -24.0), (13, -20.0),
                    (16, -21.0)],
        spine3_yaw=[(4, 14.0), (5, 16.0), (6, 12.0), (7, 0.0), (8, -10.0), (9, -15.0), (11, -18.0), (13, -15.0),
                    (16, -16.0)],
        pelvis_pitch=[(5, 12.0), (8, 10.0), (16, 8.0)],
        spine2_pitch=[(5, 8.0), (8, 4.0), (16, 3.0)],
        spine2_roll=[(5, -6.0), (9, 6.0), (16, 4.0)],
        neck_yaw=[(5, -18.0), (8, 6.0), (11, 14.0), (16, 12.0)],
        head_yaw=[(5, -25.0), (8, 8.0), (11, 20.0), (16, 18.0)],
        head_pitch=[(5, -4.0), (9, 4.0), (16, 3.0)],
        fist_x_l=[(4, 0.18), (6, 0.2), (9, 0.45), (16, 0.43)],
        fist_fwd_l=[(4, 0.22), (6, 0.2), (9, -0.2), (16, -0.18)],
        fist_up_l=[(4, 0.95), (9, 1.08), (16, 1.05)],
        elbow_out_l=[(9, 35.0)])),
        travel=B_TRAVEL,
        feet=dict(_l=Foot([(0, 16, -0.60)], pitch=[(0, 22.0), (5, 26.0), (9, 20.0), (16, 22.0)]),
                  _r=Foot([(0, 16, 0.14)])),
        sword=sword((0, A_END), (2, ((0.12, -0.28, 1.42), (0.08, 0.12, 2.1))),
                    (4, ((0.31, -0.16, 0.88), (-0.33, -0.6, 1.05))), (5, ((0.31, -0.15, 0.86), (-0.38, -0.58, 1.0))),
                    (5.5, ((0.34, -0.07, 0.83), (-0.34, -0.42, 1.01))), (6, ((0.36, 0.03, 0.79), (-0.19, -0.51, 0.91))),
                    (6.5, ((0.44, 0.42, 0.72), (0.56, -0.34, 0.81))), (7, ((0.21, 0.80, 0.74), (0.88, 0.41, 0.66))),
                    (7.5, ((-0.34, 0.95, 0.76), (0.27, 1.38, 0.53))), (8, ((-0.79, 0.59, 0.99), (-0.98, 1.34, 0.86))),
                    (8.5, ((-0.81, 0.27, 1.10), (-1.40, 0.79, 1.10))), (9, ((-0.67, -0.03, 1.17), (-1.42, 0.08, 1.34))),
                    (9.5, ((-0.62, -0.09, 1.20), (-1.37, -0.07, 1.40))), (10, ((-0.56, -0.15, 1.22), (-1.30, -0.21, 1.46))), (11, ((-0.5, -0.22, 1.21), (-1.2, -0.42, 1.45))),
                    (13, ((-0.53, -0.2, 1.18), (-1.29, -0.3, 1.36))), (16, B_END)))


B_LUNGE = dict(hips_up=-0.22, hips_fwd=-0.03, hips_x=-0.04, pelvis_yaw=-25.0, spine2_yaw=-21.0, spine3_yaw=-16.0,
               pelvis_pitch=8.0, spine2_pitch=3.0, spine3_pitch=-5.0, spine2_roll=4.0, neck_yaw=12.0, head_yaw=18.0,
               head_pitch=3.0,
               fist_x_l=0.43, fist_fwd_l=-0.18, fist_up_l=1.05, hand_out_l=0.0, elbow_out_l=35.0, elbow_up_l=0.0)


def _b_rec():
    return Clip(31, _settle(B_LUNGE, dict(
        hips_up=[(4, -0.22), (9, -0.15), (14, -0.05), (17, -0.01), (20, -0.035), (24, -0.025)],
        hips_fwd=[(14, 0.0)], hips_x=[(14, 0.0)],
        pelvis_yaw=[(4, -25.0), (10, -8.0), (15, 2.0), (19, 0.0)],
        spine2_yaw=[(4, -21.0), (10, -6.0), (15, 2.0), (19, 0.0)],
        spine3_yaw=[(4, -16.0), (10, -5.0), (15, 1.0), (19, 0.0)],
        pelvis_pitch=[(10, 3.0), (15, 0.0)],
        spine2_pitch=[(10, 0.0), (14, -2.0), (18, 0.0)],
        spine3_pitch=[(10, -1.0), (15, -2.0)],
        spine2_roll=[(10, 0.0)],
        neck_yaw=[(6, 12.0), (12, 0.0)],
        head_yaw=[(6, 18.0), (11, -2.0), (14, 0.0)],
        head_pitch=[(12, 5.0), (16, 3.0)],
        fist_x_l=[(8, 0.35), (14, 0.2)], fist_fwd_l=[(8, -0.08), (14, 0.0)], fist_up_l=[(14, 1.0)],
        hand_out_l=[(10, -40.0), (14, -80.0)], elbow_out_l=[(14, 55.0)], elbow_up_l=[(14, 25.0)])),
        travel=per_frame(0.00, 0, .01, .01, 0, -.01, -.01, -.02, -.03, -.03, -.03, -.03, -.02, 0, .02, .04, .06, .09, .12,
                         .15, .18, .21, .24, .27, .29, .32, .33, .35, .36, .37, .37, .37),
        feet=dict(_l=Foot([(0, 10, -0.55), (19, 31, 0.42)], pitch=[(0, 22.0), (9, 30.0), (19, -6.0), (22, 0.0)], rise=0.1),
                  _r=Foot([(0, 19, 0.19), (25, 31, 0.33)], rise=0.05)),
        sword=sword((0, B_END), (4, ((-0.54, -0.24, 1.18), (-1.30, -0.32, 1.34))),
                    (8, ((-0.45, -0.1, 1.35), (-1.0, -0.2, 1.95))), (12, clunk(8.0, -0.03)), (15, clunk(-5.0, 0.015)),
                    (18, clunk(2.0)), (21, CARRY)))


C_TRAVEL = per_frame(0, 0, .01, .05, .11, .20, .32, .45, .59, .71, .79, .84, .87, .90, .91, .94, .98, 1.05, 1.13, 1.22,
                     1.30, 1.37, 1.41, 1.44, 1.45, 1.46, 1.46, 1.45, 1.45, 1.45, 1.44, 1.43, 1.43, 1.43, 1.43, 1.43,
                     1.44, 1.44, 1.45, 1.46, 1.46, 1.47, 1.48, 1.48, 1.48, 1.49, 1.49, 1.49, 1.49, 1.49, 1.49, 1.50,
                     1.50, 1.51, 1.52, 1.52, 1.53, 1.54, 1.55, 1.55, 1.56)
HIGH_KNEE = Curve((0.0, 0.0), (0.3, 0.42), (0.75, 0.45), (1.0, 0.0), loop=False)


def _c():
    """A forehand sweep from her right that hops her forward onto her right foot, her left knee high as a tin
    soldier's while both hands wind the sword over her left shoulder; she stamps down into a cut from high on her
    right to low on her left, holds it, and stands."""
    return Clip(60, _settle(B_LUNGE, dict(
        hips_up=[(3, -0.18), (6, -0.08), (8, -0.03), (11, 0.0), (15, -0.02), (17, -0.08), (19, -0.2), (21, -0.3),
                 (23, -0.31), (26, -0.29), (30, -0.3), (34, -0.3), (40, -0.12), (45, -0.02), (48, -0.035),
                 (52, -0.025)],
        pelvis_yaw=[(2, -22.0), (4, -5.0), (6, 15.0), (8, 25.0), (11, 30.0), (15, 30.0), (17, 25.0), (19, 5.0),
                    (20, -10.0), (22, -5.0), (26, -4.0), (34, -4.0), (42, 0.0)],
        spine2_yaw=[(2, -18.0), (4, -4.0), (6, 12.0), (8, 20.0), (11, 24.0), (15, 24.0), (17, 20.0), (19, 4.0),
                    (20, -8.0), (22, -4.0), (34, -3.0), (42, 0.0)],
        spine3_yaw=[(2, -14.0), (4, -3.0), (6, 9.0), (8, 15.0), (11, 18.0), (15, 18.0), (17, 15.0), (19, 3.0),
                    (20, -6.0), (22, -3.0), (34, -2.0), (42, 0.0)],
        pelvis_pitch=[(6, 2.0), (11, -4.0), (15, -4.0), (18, 8.0), (21, 22.0), (24, 24.0), (34, 22.0), (42, 6.0),
                      (48, 0.0)],
        spine2_pitch=[(6, 0.0), (11, -10.0), (15, -10.0), (17, -12.0), (19, 4.0), (21, 14.0), (24, 16.0), (34, 14.0),
                      (42, 2.0), (48, 0.0)],
        spine3_pitch=[(11, -6.0), (17, -8.0), (21, 8.0), (24, 8.0), (34, 8.0), (44, -2.0)],
        spine2_roll=[(6, 0.0)],
        head_pitch=[(11, -4.0), (17, -6.0), (21, -14.0), (24, -16.0), (34, -14.0), (44, 4.0), (48, 3.0)],
        neck_yaw=[(4, 2.0), (8, -10.0), (15, -12.0), (19, -2.0), (21, 6.0), (34, 3.0), (42, 0.0)],
        head_yaw=[(4, 4.0), (8, -15.0), (15, -18.0), (19, -2.0), (21, 8.0), (34, 4.0), (42, 0.0)],
        hips_fwd=[(8, 0.02), (15, 0.0), (21, 0.08), (24, 0.1), (34, 0.1), (44, 0.0)],
        hips_x=[(8, 0.03), (15, 0.04), (21, 0.0)],
        grip_l=[(11, 0.0), (13, 1.0), (23, 1.0), (26, 0.0)],
        fist_x_l=[(6, 0.4), (10, 0.3), (26, 0.35), (34, 0.38), (42, 0.2)],
        fist_fwd_l=[(6, -0.25), (10, 0.1), (26, -0.15), (34, -0.15), (42, 0.0)],
        fist_up_l=[(10, 1.3), (26, 0.95), (34, 0.95), (42, 1.0)],
        hand_out_l=[(34, 0.0), (40, -40.0), (42, -80.0)],
        elbow_out_l=[(34, 35.0), (42, 55.0)],
        elbow_up_l=[(34, 0.0), (42, 25.0)])),
        travel=C_TRAVEL,
        feet=dict(_l=Foot([(0, 1.5, -0.55), (18, 60, 1.62)], pitch=[(0, 22.0), (1.5, 30.0), (8, 40.0), (14, 20.0),
                                                                   (17, -10.0), (18, -10.0), (20, 0.0)],
                          rise=[HIGH_KNEE]),
                  _r=Foot([(0, 4, 0.19), (8, 38, 0.72), (44, 60, 1.52)],
                          pitch=[(0, 0.0), (3, 25.0), (6, 10.0), (8, -5.0), (10, 0.0), (17, 15.0), (19, 25.0), (36, 22.0),
                                 (40, 25.0), (44, -5.0), (46, 0.0)], rise=[0.12, 0.06])),
        sword=sword((0, ((-0.54, -0.17, 1.22), (-1.28, -0.26, 1.46))), (1, ((-0.61, -0.13, 1.16), (-1.38, -0.14, 1.28))),
                    (1.5, ((-0.69, -0.08, 1.06), (-1.46, 0.04, 1.01))), (2, ((-0.74, -0.01, 0.95), (-1.46, 0.24, 0.76))),
                    (2.5, ((-0.76, 0.10, 0.82), (-1.34, 0.52, 0.50))), (3, ((-0.72, 0.23, 0.70), (-1.10, 0.79, 0.32))),
                    (3.5, ((-0.62, 0.36, 0.63), (-0.82, 1.03, 0.27))), (4, ((-0.49, 0.47, 0.60), (-0.49, 1.19, 0.30))),
                    (4.5, ((-0.36, 0.55, 0.62), (-0.26, 1.30, 0.42))), (5, ((-0.23, 0.61, 0.66), (-0.04, 1.35, 0.54))),
                    (5.5, ((-0.11, 0.71, 0.74), (0.08, 1.46, 0.81))), (6, ((0.02, 0.78, 0.84), (0.18, 1.50, 1.08))),
                    (6.5, ((0.20, 0.79, 0.93), (0.21, 1.49, 1.29))), (7, ((0.36, 0.75, 1.04), (0.20, 1.44, 1.36))),
                    (8, ((0.57, 0.49, 1.13), (0.43, 1.26, 1.20))), (9, ((0.6, 0.25, 1.3), (0.72, 1.0, 1.42))),
                    (11, ((0.45, -0.12, 1.55), (0.8, 0.5, 1.75))), (14, ((0.32, -0.2, 1.62), (0.78, 0.35, 1.58))),
                    (16, ((0.20, -0.23, 1.65), (0.78, 0.24, 1.44))), (17, ((0.11, -0.25, 1.65), (0.82, -0.05, 1.39))),
                    (17.5, ((0.00, -0.24, 1.67), (0.74, -0.33, 1.45))), (18, ((-0.12, -0.20, 1.68), (0.54, -0.58, 1.52))),
                    (18.5, ((-0.55, 0.06, 1.69), (-0.22, -0.61, 1.92))), (19, ((-0.76, 0.47, 1.49), (-0.92, -0.15, 1.94))),
                    (19.5, ((-0.64, 0.86, 1.04), (-1.24, 0.80, 1.54))), (20, ((-0.17, 0.95, 0.74), (-0.65, 1.51, 1.00))),
                    (20.5, ((0.03, 0.83, 0.62), (-0.26, 1.56, 0.70))), (21, ((0.20, 0.64, 0.56), (0.21, 1.42, 0.50))),
                    (21.5, ((0.27, 0.51, 0.54), (0.47, 1.25, 0.43))), (22, ((0.30, 0.36, 0.55), (0.70, 1.02, 0.40))),
                    (22.5, ((0.31, 0.29, 0.55), (0.81, 0.87, 0.41))), (23, ((0.30, 0.22, 0.55), (0.90, 0.70, 0.43))),
                    (24, ((0.29, 0.16, 0.56), (0.96, 0.53, 0.44))), (26, ((0.28, 0.15, 0.6), (0.95, 0.52, 0.52))),
                    (29, ((0.28, 0.14, 0.55), (0.97, 0.45, 0.4))), (33, ((0.27, 0.15, 0.53), (0.93, 0.5, 0.3))),
                    (37, ((0.0, 0.3, 0.9), (0.2, 0.85, 1.4))), (42, clunk(8.0, -0.03)), (45, clunk(-5.0, 0.015)),
                    (48, clunk(2.0)), (51, CARRY)))


HEAVY_TRAVEL = Curve(*((f, v) for f, v in zip(range(69, 131), (
    3.86, 3.88, 3.90, 3.95, 4.01, 4.08, 4.17, 4.28, 4.40, 4.66, 4.77, 4.82, 4.82, 4.82, 4.82, 4.82, 4.82, 4.82, 4.82,
    4.82, 4.82, 4.82, 4.82, 4.82, 4.82, 4.82, 4.82, 4.82, 4.82, 4.82, 4.82, 4.84, 4.86, 4.90, 4.93, 4.97, 5.02, 5.06,
    5.10, 5.14, 5.18, 5.21, 5.24, 5.26, 5.27, 5.29, 5.29, 5.30, 5.31, 5.31, 5.31, 5.31, 5.31, 5.32, 5.32, 5.32, 5.32,
    5.32, 5.32, 5.32, 5.32, 5.32))), loop=False)
LEAP = Curve((0.0, 0.0), (0.25, 0.3), (0.6, 0.25), (1.0, 0.0), loop=False)
STEP_IN = Curve((0.0, 0.0), (0.2, 0.32), (0.6, 0.38), (0.8, 0.3), (1.0, 0.0), loop=False)


def _heavy():
    """The air slash (played from 2.3 s): before it, she raises her sword in both hands in three ticks, crouches
    and springs; from it, she arches with the sword wound behind her head, steps in on her right foot and hammers
    the blade flat onto the ground ahead, where it bounces, rests, and rises back to her shoulder."""
    return Clip(130, dict(
        hips_up=[(0, -0.025), (18, -0.03), (24, -0.06), (36, -0.22), (40, -0.24), (44, 0.02), (48, 0.04), (60, 0.0),
                 (69, -0.02), (72, 0.0), (75, -0.02), (77, -0.12), (79, -0.26), (80, -0.3), (82, -0.28), (85, -0.3),
                 (98, -0.3), (102, -0.26), (108, -0.12), (113, -0.01), (116, -0.035), (120, -0.025)],
        pelvis_pitch=[(0, 0.0), (36, 12.0), (44, -4.0), (60, -6.0), (69, -4.0), (75, -8.0), (77, 8.0), (79, 24.0),
                      (80, 26.0), (98, 26.0), (106, 12.0), (114, 0.0)],
        spine2_pitch=[(0, 0.0), (18, -6.0), (36, 6.0), (44, -8.0), (60, -10.0), (72, -12.0), (75, -14.0), (77, 6.0),
                      (79, 22.0), (80, 24.0), (82, 22.0), (84, 24.0), (98, 24.0), (106, 10.0), (114, 0.0)],
        spine3_pitch=[(0, -2.0), (18, -6.0), (60, -8.0), (75, -10.0), (78, 10.0), (80, 14.0), (98, 14.0), (108, 2.0),
                      (114, -2.0)],
        head_pitch=[(0, 3.0), (18, -12.0), (36, -6.0), (60, -10.0), (75, -14.0), (79, -20.0), (80, -22.0), (98, -20.0),
                    (106, -4.0), (114, 3.0)],
        pelvis_yaw=[(0, 0.0), (69, 0.0), (75, -6.0), (79, 4.0), (98, 4.0), (110, 0.0)],
        hips_fwd=[(0, 0.0), (69, -0.02), (75, -0.05), (78, 0.1), (80, 0.14), (98, 0.14), (108, 0.04), (114, 0.0)],
        grip_l=[(0, 0.0), (4, 1.0), (100, 1.0), (104, 0.0)],
        fist_x_l=[(0, 0.2), (100, 0.2), (106, 0.3), (112, 0.2)],
        fist_fwd_l=[(0, 0.0), (100, 0.0), (106, 0.2), (112, 0.0)],
        fist_up_l=[(0, 1.0), (100, 1.0), (106, 1.1), (112, 1.0)]),
        travel=HEAVY_TRAVEL,
        feet=dict(_l=Foot([(0, 44, 3.91), (72, 108, 4.22), (117, 130, 5.37)],
                          pitch=[(0, 0.0), (40, 0.0), (44, 40.0), (60, 30.0), (70, 5.0), (72, 0.0), (79, 25.0), (98, 25.0),
                                 (106, 30.0), (110, -5.0), (114, 0.0)], rise=[LEAP, 0.08]),
                  _r=Foot([(0, 44, 3.82), (78.5, 118, 5.12), (122, 130, 5.28)],
                          pitch=[(0, 0.0), (40, 0.0), (44, 40.0), (60, 30.0), (76, -15.0), (78.5, -15.0), (81, 0.0)],
                          rise=[STEP_IN, 0.05])),
        sword=sword((0, CARRY), (6, ((-0.15, 0.2, 1.45), (-0.25, -0.35, 2.05))),
                    (12, ((-0.08, 0.15, 1.7), (-0.12, -0.45, 2.25))), (18, ((0.0, 0.05, 1.9), (0.0, -0.6, 2.4))),
                    (24, ((0.0, 0.06, 1.86), (0.0, -0.58, 2.36))), (36, ((0.0, 0.1, 1.72), (0.0, -0.5, 2.2))),
                    (48, ((0.02, 0.0, 1.95), (0.05, -0.62, 2.4))), (60, ((0.1, -0.2, 1.85), (0.25, -0.85, 1.55))),
                    (69, ((0.05, -0.3, 1.78), (0.3, -1.0, 1.6))), (72, ((0.08, -0.35, 1.72), (0.39, -1.06, 1.66))),
                    (74, ((0.32, -0.11, 1.81), (0.47, -0.86, 1.70))), (75, ((0.36, -0.07, 1.80), (0.31, -0.82, 1.61))),
                    (75.5, ((0.27, 0.04, 1.86), (0.28, -0.73, 1.71))), (76, ((0.18, 0.15, 1.90), (0.23, -0.62, 1.79))),
                    (76.5, ((0.01, 0.62, 1.80), (0.13, -0.10, 2.06))), (77, ((0.09, 1.01, 1.48), (0.26, 0.52, 2.06))),
                    (77.5, ((0.03, 1.06, 1.24), (0.16, 0.71, 1.93))), (78, ((0.01, 1.04, 0.97), (0.12, 0.88, 1.72))),
                    (78.5, ((-0.04, 0.99, 0.62), (0.04, 1.49, 1.22))), (79, ((-0.07, 0.76, 0.32), (-0.03, 1.54, 0.31))),
                    (79.5, ((-0.06, 0.72, 0.29), (0.02, 1.50, 0.24))),
                    (80, ((-0.05, 0.69, 0.26), (0.05, 1.46, 0.18))), (82, ((-0.05, 0.67, 0.33), (0.1, 1.42, 0.33))),
                    (84, ((-0.06, 0.66, 0.27), (0.11, 1.41, 0.17))), (86, ((-0.07, 0.65, 0.29), (0.1, 1.4, 0.21))),
                    (88, ((-0.08, 0.64, 0.27), (0.09, 1.38, 0.16))), (98, ((-0.18, 0.6, 0.26), (-0.06, 1.36, 0.15))),
                    (100, ((-0.22, 0.62, 0.31), (0.02, 1.35, 0.17))), (104, ((-0.25, 0.5, 0.65), (-0.12, 1.15, 1.05))),
                    (108, ((-0.25, 0.3, 1.1), (-0.3, 0.6, 1.85))), (112, clunk(8.0, -0.03)), (115, clunk(-5.0, 0.015)),
                    (118, clunk(2.0)), (121, CARRY)))


# ---------------------------------------------------------------- struck, and run down

def _hit():
    return Clip(10, dict(
        spine2_pitch=[(0, 0.0), (1.5, -12.0), (3.6, -16.0), (6.6, 5.0), (10, 0.0)],
        spine3_pitch=[(0, -2.0), (1.5, -10.0), (3.6, -12.0), (6.6, 2.0), (10, -2.0)],
        pelvis_pitch=[(0, 0.0), (1.8, -6.0), (4.5, -4.0), (7.5, 2.0), (10, 0.0)],
        hips_fwd=[(0, 0.0), (1.8, -0.07), (4.5, -0.06), (10, -0.01)],
        hips_up=[(0, -0.025), (1.8, -0.01), (4.5, -0.06), (10, -0.03)],
        head_pitch=[(0, 3.0), (1.2, -22.0), (3.6, -14.0), (6, 10.0), (10, 3.0)],
        head_roll=[(0, 0.0), (1.5, 8.0), (3.6, -6.0), (6.6, 4.0), (10, 0.0)],
        fist_x_l=[(0, 0.2), (1.5, 0.42), (4.5, 0.38), (10, 0.24)],
        fist_fwd_l=[(0, 0.0), (1.5, -0.05), (4.5, -0.02), (10, 0.0)],
        fist_up_l=[(0, 1.0), (1.5, 1.18), (4.5, 1.12), (10, 1.02)],
        hand_out_l=[(0, -80.0), (1.5, -20.0), (10, -60.0)],
        elbow_out_l=[(0, 55.0), (1.5, 30.0), (10, 50.0)]),
        feet=dict(_r=Foot([(0, 1, -0.04), (3.6, 10, -0.18)], pitch=[(0, 0.0), (2, 10.0), (3.6, 0.0)], rise=0.05)),
        sword=sword((0, CARRY), (1.5, dict(CARRY, grip_up=1.27, grip_fwd=0.22, blade_pitch=104.0)),
                    (4, dict(CARRY, grip_up=1.25, blade_pitch=112.0)), (7.5, clunk(4.0)), (10, CARRY)))


KNEEL = -0.56                                       # a kneeling foot's flat sole, rocked 62 degrees onto its ball
PLANTED = ((-0.06, 0.45, 0.81), (-0.03, 0.47, 0.03), (-0.175, 0.05, 1.0))


def _collapse():
    """Her clockwork runs down: the sword comes off her shoulder to stand point-down before her, she drops to one
    knee and then both, her hands on its pommel, and bows over it in three last ticks."""
    return Clip(72, dict(
        hips_up=[(0, -0.03), (5, -0.05), (12, -0.08), (18.6, -0.33), (21, -0.31), (28.5, -0.36), (33, -0.43),
                 (36, -0.42), (72, -0.43)],
        hips_fwd=[(0, 0.0), (18, 0.03), (33, 0.0)],
        pelvis_pitch=[(0, 0.0), (18, 4.0), (33, 6.0), (41, 8.0), (48, 10.0)],
        spine2_pitch=[(0, 0.0), (18, 4.0), (33, 6.0), (40.8, 6.0), (42.6, 9.0), (46.8, 9.0), (48.6, 12.0), (52.8, 12.0),
                      (54.6, 15.0)],
        spine3_pitch=[(0, -2.0), (18, 2.0), (33, 4.0), (72, 6.0)],
        neck_pitch=[(0, -2.0), (33, 4.0), (54.6, 10.0)],
        head_pitch=[(0, 3.0), (6, 14.0), (18, 10.0), (33, 16.0), (40.8, 16.0), (42.6, 24.0), (46.8, 24.0), (48.6, 32.0),
                    (52.8, 32.0), (54.6, 42.0)],
        head_roll=[(0, 0.0), (6, 4.0), (33, 6.0), (54.6, 10.0)],
        shrug_r=[(0, 0.0), (33, -3.0), (54.6, -8.0)],
        shrug_l=[(0, 0.0), (33, -3.0), (54.6, -8.0)],
        grip_l=[(0, 0.0), (12, 0.0), (18, 1.0)]),
        feet=dict(_r=Foot([(0, 10, -0.04), (18.6, 72, KNEEL)], pitch=[(0, 0.0), (10, 10.0), (16, 40.0), (18.6, 62.0)],
                          rise=0.04),
                  _l=Foot([(0, 24, 0.05), (33, 72, KNEEL)], pitch=[(0, 0.0), (24, 15.0), (30, 50.0), (33, 62.0)],
                          rise=0.04)),
        sword=sword((0, CARRY), (6, clunk(6.0, -0.04)), (12, ((-0.15, 0.35, 1.05), (-0.1, 0.62, 0.28))),
                    (18, PLANTED), (72, PLANTED)))


# ---------------------------------------------------------------- the clips

_MAKERS = {"Idle": _idle, "Sword_Idle": _sword_idle, "Walk": _walk, "Jog_Fwd": _jog, "Jump_Start": _jump_start,
           "Jump": _jump, "Jump_Land": _jump_land, "Roll": _roll, "Sword_Regular_A": _a, "Sword_Regular_A_Rec": _a_rec,
           "Sword_Regular_B": _b_, "Sword_Regular_B_Rec": _b_rec, "Sword_Regular_C": _c, "Sword_Heavy_Combo": _heavy,
           "Hit_Chest": _hit, "Collapse": _collapse}
LOOPS = {"Idle", "Sword_Idle", "Walk", "Jog_Fwd", "Jump"}
LENGTHS = {"Idle": 75, "Sword_Idle": 50, "Walk": 40, "Jog_Fwd": 28, "Jump_Start": 40, "Jump": 75, "Jump_Land": 38,
           "Roll": 44, "Sword_Regular_A": 13, "Sword_Regular_A_Rec": 29, "Sword_Regular_B": 16,
           "Sword_Regular_B_Rec": 31, "Sword_Regular_C": 60, "Sword_Heavy_Combo": 130, "Hit_Chest": 10, "Collapse": 72}
# Contact sheets: steps, views, the camera's scale and how far its target is raised.
SHEETS = {"Idle": (16, (-25,), 2.2, 0.0), "Sword_Idle": (10, (-25,), 2.2, 0.0), "Walk": (16, (-90, -25), 2.4, 0.0),
          "Jog_Fwd": (14, (-90, -25), 2.6, 0.0), "Jump_Start": (12, (-90, -25), 2.4, 0.0),
          "Jump": (12, (-90,), 2.4, 0.0), "Jump_Land": (12, (-90, -25), 2.4, 0.0), "Roll": (16, (-90, -25), 2.8, 0.0),
          "Sword_Regular_A": (14, (-25, 40), 3.0, 0.0), "Sword_Regular_A_Rec": (15, (-25,), 3.0, 0.0),
          "Sword_Regular_B": (16, (-25, 40), 3.0, 0.0), "Sword_Regular_B_Rec": (16, (-25,), 3.0, 0.0),
          "Sword_Regular_C": (24, (-25, 40), 3.0, 0.0), "Sword_Heavy_Combo": (24, (-25, -90), 3.0, 0.0),
          "Hit_Chest": (10, (-25, -90), 2.4, 0.0), "Collapse": (16, (-25, -90), 2.4, 0.0)}


def build(only=None):
    """name -> (clip, frames) of every clip or those named in `only`, each clip a function of phase returning
    controls."""
    return {name: (clip, clip.frames) for name, clip in ((n, make()) for n, make in _MAKERS.items()
                                                          if only is None or n in only)}


def check(clips):
    """Fails the build where a clip lost the length the game expects of it."""
    for name, (clip, frames) in clips.items():
        assert LENGTHS[name] == frames, "%s has %d frames, not %d" % (name, frames, LENGTHS[name])
