"""The copperplate grinner's form: a gaunt, hunched, long-armed grotesque on bird's legs, with a whip of a tail
and a grin of long teeth, drawn for the engraver.

Each part is a sculpt (a signed distance, as `sculpt.sdf` has them) wrapped by `sweep`: rings of points cast
outward from an axis that runs through the part, closed by a fan at each end. The rings are what the engraver
follows: every point carries how far along its axis it lies and how far round, so the game's shader can rule
lines round the form and cross them along it. A part is described once and meshed at any fineness, which is
how the detail levels are made, and its skin is a function of the same points.

Rest pose in Blender space: +X is the figure's left, -Y is forward, +Z up. Paired things are described on the
left and end in _l.
"""
import numpy as np
from sculpt import sdf as S
from sculpt.sdf import V
from sculpt.mesher import _cast
from sculpt.turns import turn, X, Y, Z

UNSHADOWED = ("tooth", "eye", "maw", "jaw")     # parts too small or too hidden to cast a shadow of their own
TAUT = 0.28                                     # how far an axis rounds its corners: 0.5 is loosest
PITCH = 0.004                                  # metres along a part between the lines the shader starts from
MIRROR = V(-1, 1, 1)


def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def unit(v):
    return S.normalize(np.asarray(v, dtype=np.float64))


# ---------------------------------------------------------------- landmarks

HIP, KNEE, HOCK = V(0.070, 0.050, 0.640), V(0.105, -0.120, 0.400), V(0.092, 0.110, 0.215)
BALL, TOE = V(0.100, -0.030, 0.030), V(0.105, -0.160, 0.008)
PELVIS, WAIST, CHEST = V(0, 0.050, 0.640), V(0, 0.045, 0.740), V(0, 0.010, 0.860)
NECK_A, NECK_B, CROWN = V(0, -0.085, 1.010), V(0, -0.215, 1.085), V(0, -0.240, 1.230)
STERNUM, SHOULDER = V(0.030, -0.070, 0.985), V(0.155, -0.040, 0.995)
ELBOW, WRIST, KNUCKLE = V(0.215, 0.015, 0.660), V(0.205, -0.180, 0.365), V(0.205, -0.238, 0.283)
TAIL = [V(0, 0.105, 0.650), V(0, 0.250, 0.585), V(0, 0.390, 0.490), V(0, 0.520, 0.440), V(0, 0.630, 0.470)]
HC = V(0, -0.285, 1.135)                        # the middle of the head
JAW_HINGE, CHIN = HC + V(0, -0.020, -0.024), HC + V(0, -0.128, -0.118)
EYE, GAZE = HC + V(0.044, -0.098, 0.006), unit(V(0.22, -1.0, -0.05))
EAR, EAR_TIP = HC + V(0.086, 0.005, 0.030), HC + V(0.205, 0.150, 0.160)

THIGH, SHIN, FOOT, TOES = unit(KNEE - HIP), unit(HOCK - KNEE), unit(BALL - HOCK), unit(TOE - BALL)
UPPER, FORE, HANDWARD = unit(ELBOW - SHOULDER), unit(WRIST - ELBOW), unit(KNUCKLE - WRIST)
ACROSS = unit(np.cross(HANDWARD, X))            # across the palm, toward the first finger
PALM = unit(np.cross(HANDWARD, ACROSS))        # the way the left palm faces: inward
CURL = -ACROSS if (turn(ACROSS, 10.0) @ HANDWARD) @ PALM < 0 else ACROSS      # fingers close about it

# each finger: where it leaves the palm across it, how far it fans, its bones' lengths; the last ends in the claw
FINGERS = {"index": (0.030, 0.30, (0.074, 0.060, 0.084)), "middle": (0.0, 0.02, (0.082, 0.066, 0.090)),
           "ring": (-0.030, -0.28, (0.070, 0.056, 0.080))}
REST_CURL = (9.0, 13.0, 15.0)


def _digit(base, way, lengths, curls, hinge):
    pts = [base]
    for length, curl in zip(lengths, curls):
        way = turn(hinge, curl) @ way
        pts.append(pts[-1] + way * length)
    return pts


DIGITS = {name: _digit(KNUCKLE + ACROSS * off - HANDWARD * 0.006, unit(HANDWARD + ACROSS * fan), lengths, REST_CURL, CURL)
          for name, (off, fan, lengths) in FINGERS.items()}
THUMB_WAY = unit(HANDWARD * 0.45 + ACROSS * 0.75 + PALM * 0.45)
THUMB_HINGE = unit(np.cross(THUMB_WAY, PALM - ACROSS))
if (turn(THUMB_HINGE, 10.0) @ THUMB_WAY) @ (PALM - 0.5 * ACROSS + 0.5 * HANDWARD) < 0:
    THUMB_HINGE = -THUMB_HINGE
DIGITS["thumb"] = _digit(WRIST + (KNUCKLE - WRIST) * 0.30 + ACROSS * 0.034, THUMB_WAY, (0.052, 0.074), (6.0, 16.0), THUMB_HINGE)


def twin(name):
    return name[:-1] + "r" if name and name.endswith("_l") else name


def _both_sides(bones):
    for name, parent, head, tail in bones:
        yield name, parent, head, tail
        if name.endswith("_l"):
            yield twin(name), twin(parent), head * MIRROR, tail * MIRROR


def _digit_bones():
    for name, pts in DIGITS.items():
        for k, (a, b) in enumerate(zip(pts, pts[1:]), 1):
            yield "%s_%d_l" % (name, k), "%s_%d_l" % (name, k - 1) if k > 1 else "hand_l", a, b


BONES = list(_both_sides([
    ("root", None, V(0, 0, 0), V(0, 0, 0.15)),
    ("hips", "root", PELVIS, WAIST), ("spine", "hips", WAIST, CHEST), ("chest", "spine", CHEST, NECK_A),
    ("neck", "chest", NECK_A, NECK_B), ("head", "neck", NECK_B, CROWN), ("jaw", "head", JAW_HINGE, CHIN),
    *(("tail_%d" % k, "tail_%d" % (k - 1) if k > 1 else "hips", a, b) for k, (a, b) in enumerate(zip(TAIL, TAIL[1:]), 1)),
    ("clavicle_l", "chest", STERNUM, SHOULDER), ("upperarm_l", "clavicle_l", SHOULDER, ELBOW),
    ("forearm_l", "upperarm_l", ELBOW, WRIST), ("hand_l", "forearm_l", WRIST, KNUCKLE), *_digit_bones(),
    ("thigh_l", "hips", HIP, KNEE), ("shin_l", "thigh_l", KNEE, HOCK), ("foot_l", "shin_l", HOCK, BALL),
    ("toe_l", "foot_l", BALL, TOE)]))
NAMES = [bone[0] for bone in BONES]


# ---------------------------------------------------------------- sculpts

def _m(p):
    return S.mirror_x(p)


RIBS = S.euler(x=18.0)
RIB_C, RIB_R = V(0, 0.004, 0.925), V(0.120, 0.104, 0.136)


def _trunk(p):
    q = (p - RIB_C) @ RIBS
    rib = (0.5 + 0.5 * np.cos(2.0 * np.pi * (q[..., 2] - 0.42 * q[..., 1]) / 0.037)) ** 1.5
    shown = smoothstep(0.012, 0.045, np.abs(q[..., 0])) * (1.0 - smoothstep(0.045, 0.085, q[..., 1])) \
        * (1.0 - smoothstep(0.075, 0.118, np.abs(q[..., 2] + 0.01)))
    d = S.ellipsoid(p, RIB_C, RIB_R, RIBS) - 0.0065 * rib * shown
    d = S.smin(d, S.capsule(p, RIB_C + RIBS @ V(0, -0.100, 0.075), RIB_C + RIBS @ V(0, -0.104, -0.050), 0.012), 0.012)
    d = S.smin(d, S.capsule(p, V(0, 0.048, 0.670), V(0, 0.026, 0.840), 0.054), 0.022)
    d = S.smin(d, S.ellipsoid(p, V(0, 0.050, 0.645), V(0.088, 0.068, 0.062)), 0.030)
    d = S.smin(d, S.sphere(_m(p), V(0.078, 0.022, 0.688), 0.027), 0.020)
    d = S.smin(d, S.capsule(_m(p), STERNUM, SHOULDER, 0.021), 0.018)
    d = S.smin(d, S.capsule(_m(p), NECK_A + V(0.02, 0.035, 0.0), SHOULDER + V(-0.01, 0.01, 0.0), 0.030), 0.028)
    d = S.smin(d, S.sphere(_m(p), SHOULDER, 0.047), 0.022)
    d = S.smin(d, S.ellipsoid(_m(p), V(0.068, 0.088, 0.985), V(0.044, 0.024, 0.066), S.euler(x=14.0, z=-18.0)), 0.022)
    d = S.smin(d, S.cone(p, NECK_A + V(0, 0.012, -0.025), NECK_B + V(0, -0.02, 0.01), 0.050, 0.033), 0.030)
    return S.smin(d, S.sphere(p, V(0, -0.168, 1.030), 0.013), 0.014)


def _knobs():
    """The vertebrae: knobs down the back, set on the trunk's surface."""
    z = np.linspace(0.655, 1.075, 13)
    o = np.stack([np.zeros_like(z), np.interp(z, [0.64, 0.86, 1.01, 1.085], [0.05, 0.01, -0.085, -0.20]), z], axis=1)
    back = np.tile(unit(V(0, 1.0, 0.25)), (len(z), 1))
    back[z > 0.98] = unit(V(0, 0.75, 0.66))
    at, _ = _cast(_trunk, o, back, 0.3)
    return at - back * 0.004


KNOBS = _knobs()


def trunk(p):
    d = _trunk(p)
    for k, at in enumerate(KNOBS):
        d = S.smin(d, S.sphere(p, at, 0.0135 - 0.0005 * abs(k - 6)), 0.010)
    return d


def arm(p):
    d = S.smin(S.cone(p, SHOULDER, ELBOW, 0.034, 0.023), S.sphere(p, SHOULDER, 0.040), 0.020)
    d = S.smin(d, S.ellipsoid(p, SHOULDER + UPPER * 0.11 + V(0, -0.006, 0), V(0.031, 0.034, 0.085)), 0.02)
    d = S.smin(d, S.sphere(p, ELBOW + V(0.002, 0.012, 0.004), 0.030), 0.014)
    d = S.smin(d, S.cone(p, ELBOW, WRIST, 0.026, 0.017), 0.012)
    d = S.smin(d, S.ellipsoid(p, ELBOW + FORE * 0.09 + V(0.004, 0.004, 0), V(0.027, 0.030, 0.075), S.euler(x=33.0)), 0.016)
    d = S.smin(d, S.sphere(p, WRIST + V(0.004, 0.004, 0), 0.0225), 0.010)
    frame = np.stack([PALM, ACROSS, HANDWARD], axis=1)
    d = S.smin(d, S.ellipsoid(p, WRIST + HANDWARD * 0.056, V(0.0165, 0.046, 0.060), frame), 0.014)
    for pts in list(DIGITS.values())[:3]:
        d = S.smin(d, S.sphere(p, pts[0] - PALM * 0.004, 0.0145), 0.008)
    return d


def leg(p):
    d = S.cone(p, HIP, KNEE, 0.050, 0.029)
    d = S.smin(d, S.ellipsoid(p, HIP + THIGH * 0.10 + V(0.004, 0.022, 0), V(0.047, 0.058, 0.105), S.euler(x=-35.0)), 0.03)
    d = S.smin(d, S.sphere(p, KNEE + V(0, -0.008, 0), 0.033), 0.016)
    d = S.smin(d, S.cone(p, KNEE, HOCK, 0.029, 0.018), 0.014)
    d = S.smin(d, S.ellipsoid(p, KNEE + SHIN * 0.085 + V(0, 0.012, 0), V(0.026, 0.030, 0.07), S.euler(x=50.0)), 0.016)
    d = S.smin(d, S.sphere(p, HOCK, 0.0245), 0.012)
    d = S.smin(d, S.cone(p, HOCK, HOCK + V(0, 0.040, 0.022), 0.019, 0.005), 0.010)
    d = S.smin(d, S.cone(p, HOCK, BALL, 0.0185, 0.021), 0.012)
    return S.smin(d, S.ellipsoid(p, BALL + V(0, -0.006, -0.004), V(0.034, 0.042, 0.025)), 0.014)


TOE_WAYS = {"mid": (V(0.0, -1.0, 0.0), 0.150), "in": (V(-0.50, -1.0, 0.0), 0.120), "out": (V(0.55, -1.0, 0.0), 0.125),
            "spur": (V(0.12, 1.0, 0.0), 0.070)}


def _toe(name):
    way, length = TOE_WAYS[name]
    way, base = unit(way), BALL + V(0, 0, -0.004)
    return [base, base + way * length * 0.32 + V(0, 0, 0.012), base + way * length * 0.62 + V(0, 0, 0.008),
            base + way * length * 0.84 + V(0, 0, 0.004), base + way * length - V(0, 0, 0.020)]


def toe(name):
    return lambda p: S.tube(p, _toe(name), [0.017, 0.015, 0.0115, 0.007, 0.0012])


def _claw(pts):
    """A digit's axis: its joints, then its claw hooking toward the palm."""
    a, b = pts[-2], pts[-1]
    way, hook = unit(b - a), unit(np.cross(unit(b - a), CURL if len(pts) == 4 else THUMB_HINGE))
    return pts[:-1] + [a + (b - a) * 0.36, a + (b - a) * 0.70 - hook * 0.004, b - hook * 0.016]


def digit(name):
    pts = _claw(DIGITS[name])
    thick = {"index": 1.0, "middle": 1.06, "ring": 0.94, "thumb": 1.1}[name]
    radii = ([0.0130, 0.0112, 0.0100] if name != "thumb" else [0.0135, 0.0115]) + [0.0086, 0.0050, 0.0010]

    def f(p):
        d = S.tube(p, pts, [r * thick for r in radii])
        for joint in pts[1:-3]:
            d = S.smin(d, S.sphere(p, joint + PALM * -0.002, 0.0128 * thick), 0.005)
        return d
    return f, pts


def tail(p):
    d = S.tube(p, TAIL, [0.031, 0.022, 0.015, 0.010, 0.008])
    way = unit(TAIL[4] - TAIL[3])
    frame = np.stack([X, way, np.cross(X, way)], axis=1)
    return S.smin(d, S.ellipsoid(p, TAIL[4] + way * 0.035, V(0.030, 0.050, 0.0065), frame), 0.008)


def smile(x):
    """How far the mouth's line rises toward its corners, by how far aside."""
    return -0.062 + 5.2 * x * x


def dental(turn_, inset=1.0, drop=0.0):
    """A point on the arch the teeth stand on, `turn_` radians round it from the front."""
    x = 0.070 * inset * np.sin(turn_)
    return HC + V(x, -0.062 - 0.066 * inset * np.cos(turn_), smile(x) + drop)


def head(p):
    q, m = p - HC, _m(p)
    d = S.ellipsoid(p, HC + V(0, 0.030, 0.035), V(0.097, 0.118, 0.092))
    d = S.smin(d, S.ellipsoid(p, HC + V(0, 0.085, 0.075), V(0.07, 0.07, 0.065)), 0.04)
    muzzle = S.smax(S.ellipsoid(p, HC + V(0, -0.062, -0.032), V(0.090, 0.086, 0.054)), smile(q[..., 0]) - q[..., 2], 0.005)
    d = S.smin(d, muzzle, 0.030)
    d = S.smin(d, S.capsule(m, HC + V(0.0, -0.100, 0.036), HC + V(0.066, -0.084, 0.040), 0.021), 0.016)
    d = S.smin(d, S.sphere(m, HC + V(0.082, -0.046, -0.010), 0.030), 0.022)
    d = S.ssub(d, S.sphere(m, EYE + V(0, -0.016, 0), 0.029), 0.008)
    d = S.ssub(d, S.ellipsoid(m, HC + V(0.094, -0.010, 0.030), V(0.022, 0.05, 0.035)), 0.02)
    d = S.smin(d, S.ellipsoid(p, HC + V(0, -0.142, -0.010), V(0.017, 0.020, 0.016)), 0.012)
    return S.ssub(d, S.sphere(m, HC + V(0.009, -0.160, -0.018), 0.0065), 0.003)


JAW_TURNS = np.radians(np.linspace(-104.0, 104.0, 15))
JAW_PTS = [JAW_HINGE + V(-0.068, 0.0, 0.0), *(dental(a, 1.0, -0.050) for a in JAW_TURNS), JAW_HINGE + V(0.068, 0.0, 0.0)]


def jaw(p):
    d = S.tube(p, JAW_PTS, [0.012, 0.014, 0.015] + [0.0155] * 4 + [0.017] * 3 + [0.0155] * 4 + [0.015, 0.014, 0.012])
    d = S.smin(d, S.ellipsoid(p, dental(0.0, 1.0, -0.060) + V(0, 0.004, 0), V(0.024, 0.018, 0.020)), 0.012)
    return S.smin(d, S.cone(_m(p), dental(1.80, 1.0, -0.050), JAW_HINGE + V(0.068, 0, 0.0), 0.016, 0.013), 0.01)


def maw(p):
    return S.ellipsoid(p, HC + V(0, -0.058, -0.074), V(0.064, 0.066, 0.026))


def eye(p):
    return S.sphere(p, EYE, 0.0215)


def ear(p):
    out = unit(EAR_TIP - EAR)
    thin = unit(np.cross(out, Z))
    q = p + thin * ((p - EAR) @ thin)[..., None] * 2.2
    bend = EAR + (EAR_TIP - EAR) * 0.45 + V(0, 0.012, -0.012)
    return S.tube(q, [EAR - out * 0.02, EAR + out * 0.03, bend, EAR + (EAR_TIP - EAR) * 0.8, EAR_TIP],
                  [0.016, 0.027, 0.033, 0.018, 0.002]) / 3.2


def _teeth():
    """Each tooth: its root, its tip, how thick it is, and whether the jaw carries it. Long, narrow and none
    quite like its neighbour; the lower ones stand in the gaps of the upper."""
    rng = np.random.default_rng(7)
    out = []
    for k, a in enumerate(np.radians(np.linspace(-92.0, 92.0, 13))):
        fang = abs(abs(np.degrees(a)) - 46.0) < 5.0
        long_ = (0.050 if fang else 0.033 - 0.012 * abs(np.sin(a))) * rng.uniform(0.85, 1.12)
        root = dental(a, 0.97, 0.006)
        lean_ = V(np.sin(a), -np.cos(a), 0.0) * 0.006 + V(rng.uniform(-0.003, 0.003), 0, 0)
        out.append((root, root + V(0, 0, -long_ - 0.006) + lean_, 0.0082 if fang else 0.0074, False))
    for a in np.radians(np.linspace(-84.3, 84.3, 12)):
        long_ = (0.030 - 0.008 * abs(np.sin(a))) * rng.uniform(0.8, 1.15)
        root = dental(a, 0.88, -0.040)
        lean_ = V(np.sin(a), -np.cos(a), 0.0) * 0.003 + V(rng.uniform(-0.003, 0.003), 0, 0)
        out.append((root, root + V(0, 0, long_ + 0.006) + lean_, 0.0068, True))
    return out


TEETH = _teeth()


def tooth(root, tip, thick):
    return lambda p: S.tube(p, [root, root + (tip - root) * 0.45, tip], [thick, thick * 0.80, 0.0012])


# ---------------------------------------------------------------- skins

def chained(t, first, *joints):
    """Shares down a chain of bones by how far along the axis each point lies: `first` up to the first joint,
    and each (at, bone, eases) takes over across `eases` metres either side of `at`."""
    held = [np.ones_like(t)] + [smoothstep(at - eases, at + eases, t) for at, _, eases in joints]
    names = [first] + [bone for _, bone, _ in joints]
    return {name: h - below for name, h, below in zip(names, held, held[1:] + [np.zeros_like(t)])}


def _trunk_skin(p, t, marks):
    w = chained(t, "hips", (marks[2], "spine", 0.045), (marks[3], "chest", 0.045), (marks[5], "neck", 0.035))
    for side, x in (("_l", p[:, 0]), ("_r", -p[:, 0])):
        girdle = smoothstep(0.070, 0.150, x) * smoothstep(0.90, 0.97, p[:, 2])
        w["clavicle" + side] = w["chest"] * girdle
    w["chest"] = w["chest"] * (1.0 - smoothstep(0.070, 0.150, np.abs(p[:, 0])) * smoothstep(0.90, 0.97, p[:, 2]))
    return w


def _whole(bone):
    return lambda p, t, marks: {bone: np.ones(len(p))}


# ---------------------------------------------------------------- parts

def _flesh(tone):
    return lambda p, t, marks: np.stack([np.full(len(p), tone), np.zeros(len(p))], axis=1)


def _trunk_tone(p, t, marks):
    back = smoothstep(0.02, 0.10, p[:, 1] - np.interp(p[:, 2], [0.64, 0.86, 1.01, 1.085], [0.05, 0.01, -0.085, -0.20]))
    return np.stack([0.94 - 0.16 * back, np.zeros(len(p))], axis=1)


def _limb_tone(dark_from):
    """Paler flesh that darkens toward the hand or foot."""
    return lambda p, t, marks: np.stack([0.94 - 0.22 * smoothstep(marks[dark_from] - 0.10, marks[-1], t), np.zeros(len(p))],
                                        axis=1)


def _claw_tone(p, t, marks):
    horn = smoothstep(marks[-3] - 0.004, marks[-3] + 0.004, t)
    return np.stack([0.72 + 0.28 * horn - 0.55 * smoothstep(marks[-2], marks[-1], t) * horn, 0.75 * horn], axis=1)


def _eye_tone(p, t, marks):
    off = np.degrees(np.arccos(np.clip(unit(p - EYE) @ GAZE, -1.0, 1.0)))
    tone = np.where(off < 21.0, 0.0, np.where(off < 40.0, 0.6, 1.0))
    return np.stack([tone, np.where(off < 21.0, 0.0, np.where(off < 40.0, 0.25, 1.0))], axis=1)


def _tooth_tone(p, t, marks):
    return np.stack([1.0 - 0.45 * (1.0 - smoothstep(0.0, 0.012, t)), np.full(len(p), 0.85)], axis=1)


def _part(name, f, pts, around, rings, lines, ref, skin, tone, mirror=False, caps=(3, 3), tmax=0.30, floor=(6, 4)):
    return dict(name=name, f=f, pts=[np.asarray(q, dtype=np.float64) for q in pts], around=around, rings=rings, lines=lines,
                ref=ref, skin=skin, tone=tone, mirror=mirror, caps=caps, tmax=tmax, floor=floor)


def parts():
    out = [_part("trunk", trunk, [V(0, 0.05, 0.600), PELVIS, WAIST, CHEST, V(0, -0.035, 0.950), NECK_A,
                                  NECK_B + V(0, -0.015, 0.010)], 56, 84, 128, Y, _trunk_skin, _trunk_tone, caps=(5, 3))]
    out.append(_part("arm", arm, [SHOULDER - UPPER * 0.035, SHOULDER, ELBOW, WRIST, KNUCKLE - HANDWARD * 0.02,
                                  KNUCKLE + HANDWARD * 0.012], 22, 62, 32, -X,
                     lambda p, t, m: chained(t, "clavicle_l", (m[1] + 0.012, "upperarm_l", 0.03), (m[2], "forearm_l", 0.04),
                                             (m[3], "hand_l", 0.022)), _limb_tone(3), mirror=True, caps=(3, 4)))
    out.append(_part("leg", leg, [HIP - THIGH * 0.035, HIP, KNEE, HOCK, BALL + V(0, 0.01, 0.008), BALL + V(0, -0.018, -0.004)],
                     22, 56, 32, -X,
                     lambda p, t, m: chained(t, "hips", (m[1] + 0.015, "thigh_l", 0.035), (m[2], "shin_l", 0.04),
                                             (m[3], "foot_l", 0.03), (m[4] + 0.004, "toe_l", 0.012)),
                     _limb_tone(3), mirror=True, caps=(3, 4)))
    for name in TOE_WAYS:
        out.append(_part("toe_" + name, toe(name), _toe(name), 9, 10, 8, Z, _whole("toe_l"),
                         lambda p, t, m: _claw_tone(p, t, m[:2] + [m[3], m[3], m[4]]), mirror=True, caps=(2, 2), tmax=0.06,
                         floor=(5, 4)))
    for name in DIGITS:
        f, pts = digit(name)
        bones = ["%s_%d_l" % (name, k) for k in range(1, len(DIGITS[name]))]
        skin = (lambda bones: lambda p, t, m: chained(t, "hand_l", (m[0] + 0.004, bones[0], 0.008),
                                                       *((m[k], bones[k], 0.009) for k in range(1, len(bones)))))(bones)
        out.append(_part(name, f, pts, 11, 26 if name != "thumb" else 18, 8, PALM, skin, _claw_tone, mirror=True, caps=(2, 2),
                         tmax=0.05, floor=(5, 7)))
    out.append(_part("tail", tail, TAIL + [TAIL[4] + unit(TAIL[4] - TAIL[3]) * 0.07], 14, 44, 16, X,
                     lambda p, t, m: chained(t, "hips", (m[0] + 0.02, "tail_1", 0.03), (m[1], "tail_2", 0.04),
                                             (m[2], "tail_3", 0.04), (m[3], "tail_4", 0.035)),
                     lambda p, t, m: np.stack([0.9 - 0.4 * smoothstep(m[4] - 0.03, m[4] + 0.02, t), np.zeros(len(p))], axis=1),
                     caps=(2, 3), tmax=0.10))
    out.append(_part("head", head, [HC + V(0, -0.012, -0.046), HC, HC + V(0, 0.022, 0.070), HC + V(0, 0.035, 0.100)],
                     60, 34, 128, Y, _whole("head"), _flesh(0.95), caps=(6, 8)))
    out.append(_part("jaw", jaw, JAW_PTS, 12, 46, 16, Z, _whole("jaw"), _flesh(0.9), caps=(2, 2), tmax=0.08))
    out.append(_part("maw", maw, [HC + V(-0.045, -0.058, -0.074), HC + V(0.045, -0.058, -0.074)], 12, 8, 16, Z,
                     lambda p, t, m: {"head": np.full(len(p), 0.5), "jaw": np.full(len(p), 0.5)}, _flesh(0.0),
                     caps=(3, 3), tmax=0.12, floor=(6, 3)))
    out.append(_part("eye", eye, [EYE - GAZE * 0.012, EYE + GAZE * 0.012], 16, 3, 16, Z, _whole("head"), _eye_tone, mirror=True,
                     caps=(4, 6), tmax=0.05, floor=(8, 2)))
    out.append(_part("ear", ear, [EAR - unit(EAR_TIP - EAR) * 0.012, EAR + (EAR_TIP - EAR) * 0.45 + V(0, 0.012, -0.012),
                                  EAR_TIP - unit(EAR_TIP - EAR) * 0.004], 14, 18, 32, Y, _whole("head"), _flesh(0.86),
                     mirror=True, caps=(2, 2), tmax=0.08))
    for k, (root, tip, thick, lower) in enumerate(TEETH):
        out.append(_part("tooth_%d" % k, tooth(root, tip, thick), [root, tip], 6, 4, 8, Y, _whole("jaw" if lower else "head"),
                         _tooth_tone, caps=(1, 2), tmax=0.03, floor=(4, 2)))
    return out


# ---------------------------------------------------------------- meshing

def _spline(pts, n):
    """`n` points evenly along a smooth curve through `pts`, how far along each lies, and how far each of `pts` does."""
    p = np.array([2.0 * pts[0] - pts[1], *pts, 2.0 * pts[-1] - pts[-2]])
    fine, marks = [], [0]
    for k in range(1, len(p) - 2):
        s = np.linspace(0.0, 1.0, 24, endpoint=False)[:, None]
        b, c = p[k], p[k + 1]
        leaves, arrives = TAUT * (c - p[k - 1]), TAUT * (p[k + 2] - b)
        fine.append((2 * s ** 3 - 3 * s ** 2 + 1) * b + (s ** 3 - 2 * s ** 2 + s) * leaves + (3 * s ** 2 - 2 * s ** 3) * c
                    + (s ** 3 - s ** 2) * arrives)
        marks.append(marks[-1] + 24)
    fine = np.concatenate(fine + [p[-2][None]])
    arc = np.concatenate([[0.0], np.cumsum(S.length(np.diff(fine, axis=0)))])
    at = np.linspace(0.0, arc[-1], n)
    return np.stack([np.interp(at, arc, fine[:, i]) for i in range(3)], axis=1), at, [arc[m] for m in marks]


def sweep(part, fineness=1.0):
    """Mesh a part: points, triangles, normals, where each point lies round and along the axis (in lines), the
    metres along it, and the metres at which the axis passes each of the part's `pts`."""
    floor_a, floor_r = part["floor"]
    around = max(floor_a, int(round(part["around"] * fineness)))
    rings = max(floor_r, int(round(part["rings"] * fineness)))
    caps = [max(1, int(round(c * max(fineness, 0.5)))) for c in part["caps"]]
    axis, arc, marks = _spline(part["pts"], rings)
    way = np.gradient(axis, axis=0)
    way = unit(way)
    ref = np.asarray(part["ref"], dtype=np.float64)
    side = unit(ref - way * (way @ ref)[:, None])
    over = np.cross(way, side)
    theta = np.linspace(0.0, 2.0 * np.pi, around + 1)
    theta[-1] = 0.0
    stations = [(0, -np.pi / 2 * j / caps[0]) for j in range(caps[0], 0, -1)] + [(k, 0.0) for k in range(rings)] \
        + [(rings - 1, np.pi / 2 * j / caps[1]) for j in range(1, caps[1] + 1)]
    o = np.concatenate([np.tile(axis[k], (around + 1, 1)) for k, _ in stations])
    d = np.concatenate([np.cos(tilt) * (np.cos(theta)[:, None] * side[k] + np.sin(theta)[:, None] * over[k])
                        + np.sin(tilt) * way[k] for k, tilt in stations])
    f = part["f"]
    v, found = _cast(f, o, d, part["tmax"], coarse=56)
    if not found.all():
        print("  %s: %d of %d rays found nothing" % (part["name"], (~found).sum(), len(found)))
    n = unit(S.gradient(f, v))
    n[~found] = d[~found]
    reach = S.length(v - o).reshape(len(stations), around + 1).mean(1)
    along = np.array([arc[k] + tilt * (reach[caps[0]] if tilt < 0 else reach[-caps[1] - 1]) for k, tilt in stations])
    t = np.repeat(np.array([arc[k] for k, _ in stations]), around + 1)
    uv = np.stack([np.tile(np.arange(around + 1) / around * part["lines"], len(stations)),
                   np.repeat(along / PITCH, around + 1)], axis=1)
    tris, w = [], around + 1
    for i in range(len(stations) - 1):
        for j in range(around):
            a, b, c, e = i * w + j, i * w + j + 1, (i + 1) * w + j + 1, (i + 1) * w + j
            if i > 0:
                tris.append((a, b, c) if i < len(stations) - 2 else (a, b, e))
            if i < len(stations) - 2:
                tris.append((a, c, e))
    return dict(v=v, tris=np.array(tris), n=n, uv=uv, t=t, marks=marks)


def figure(fineness=1.0, shadow=False):
    """The whole figure at a fineness: points, triangles, normals, line coordinates, tones (how pale the flesh is,
    and how bare of lines it stays) and each point's share of every bone in NAMES."""
    vs, tris, ns, uvs, tones, ws, count = [], [], [], [], [], [], 0
    for part in [part for part in parts() if not (shadow and part["name"].split("_")[0] in UNSHADOWED)]:
        m = sweep(part, fineness)
        skin = part["skin"](m["v"], m["t"], m["marks"])
        tone = part["tone"](m["v"], m["t"], m["marks"])
        for flip in ((False, True) if part["mirror"] else (False,)):
            w = np.zeros((len(m["v"]), len(NAMES)))
            for bone, share in skin.items():
                w[:, NAMES.index(twin(bone) if flip else bone)] += share
            vs.append(m["v"] * MIRROR if flip else m["v"])
            ns.append(m["n"] * MIRROR if flip else m["n"])
            tris.append((m["tris"][:, ::-1] if flip else m["tris"]) + count)
            uvs.append(m["uv"])
            tones.append(tone)
            ws.append(w)
            count += len(m["v"])
    return dict(v=np.concatenate(vs), tris=np.concatenate(tris), n=np.concatenate(ns), uv=np.concatenate(uvs),
                tone=np.concatenate(tones), w=np.concatenate(ws))
