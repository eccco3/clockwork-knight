"""Builds the Chainsaw Man take's grinner: a devil of the waddling mob, drawn as the show draws its devils. A pale,
creased child with a bowl of clumped black hair, a grin of human teeth from ear to ear set in bare gums, lidless
bloodshot eyes with pinprick irises, and the long clawed arms of the realistic grinner, in a torn, blood-stained
shirt and braces and dark shorts. It stands on the realistic grinner's skeleton, skin field and hand-keyed clips
(tools/grinner), so scripts/grinner.gd and tools/grinner/import_grinner.gd take it as they take that one.

  blender --background --python build_grinner.py -- [--out dev/styles/anime/csm/models/grinner.glb] [--shots dir]

The paint chart lands beside --out as grinner_paint.png.
"""
import os, sys, time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, HERE)
import bpy
from sculpt import bl, sdf as S
from sculpt.bl import opt
from grinner import rig, pose, clips
import kit
import paint as P

LEVELS = (16000, 8000, 4000, 2000)
J = {name: (np.array(head, float), np.array(tail, float)) for name, _, head, tail in rig.BONES}
SKIN, SKIN_DARK, SKIN_SHADE = "b2b29a", "8f8d74", "7d7b66"
SHIRT, SHORTS, BRACES, HAIR = "cbc2a4", "3a3d45", "4a3426", "1c1715"
BLOOD, BLOOD_DARK = "741818", "3c0909"
TEETH, GUMS, MOUTH = "e4ddca", "9a4a4c", "1e0606"
SCLERA, NAIL = "d8d1ae", "2a221e"

# ---------------------------------------------------------------- charts: (x0, y0, x1, y1) of the paint
C_HEAD = (0.0, 0.75, 0.5, 1.0)
C_EYE, C_TOOTH, C_GUM, C_HAIR = (0.5, 0.9, 0.6, 1.0), (0.6, 0.9, 0.65, 1.0), (0.65, 0.9, 0.7, 1.0), (0.7, 0.9, 0.8, 1.0)
C_CLAW, C_NECK = (0.8, 0.9, 0.85, 1.0), (0.85, 0.9, 1.0, 1.0)
C_SHIRT, C_SLEEVE = (0.0, 0.25, 0.5, 0.75), (0.5, 0.75, 0.75, 0.9)
C_ARM, C_PALM, C_FINGER = (0.5, 0.5, 1.0, 0.75), (0.75, 0.75, 0.875, 0.9), (0.875, 0.75, 1.0, 0.9)
C_SHORTS, C_SHORT_LEG, C_LEG, C_FOOT = (0.0, 0.0, 0.5, 0.25), (0.5, 0.0, 0.75, 0.25), (0.5, 0.25, 0.75, 0.5), (0.75, 0.25, 1.0, 0.5)

# ---------------------------------------------------------------- the head
HEAD_C = np.array([0.0, 0.0, 1.168])
FACE = (np.array([0.0, 0.0, 1.15]), 0.125, 0.13, np.array([0.0, 0.0, 1.0]), np.array([0.0, -1.0, 0.0]))
EYE = np.array([0.041, -0.089, 1.158])
EYE_R = 0.0175
GRIN_HALF = 0.074                                      # half the grin's width, metres


GRIN_MID, GRIN_GAP = 1.0925, 0.039


def grin_lift(x):
    """How far the grin rises toward its corners."""
    return 0.014 * (x / GRIN_HALF) ** 2


def gum_line(x, sign):
    """The height of the upper (sign -1, its teeth hang down) or lower gum, which close toward the corners."""
    return GRIN_MID + grin_lift(x) - sign * 0.5 * GRIN_GAP * (1.0 - 0.6 * (x / GRIN_HALF) ** 2)


def lip_line(x, sign, spare=0.0065):
    half = (0.5 * GRIN_GAP + spare) * max(1.0 - (x / (GRIN_HALF * 1.22)) ** 2, 0.0) ** 0.6
    return GRIN_MID + grin_lift(x) - sign * half


def head_field(p):
    d = S.ellipsoid(p, HEAD_C, (0.094, 0.098, 0.097))
    d = S.smin(d, S.ellipsoid(p, (0.0, -0.032, 1.098), (0.095, 0.083, 0.06)), 0.04)
    for sx in (-1.0, 1.0):
        d = S.smin(d, S.ellipsoid(p, (sx * 0.062, -0.064, 1.128), (0.032, 0.03, 0.026)), 0.02)
        d = S.smax(d, -S.sphere(p, S.V(sx * EYE[0], -0.100, EYE[2]), 0.022), 0.008)
    d = S.smin(d, S.capsule(p, S.V(-0.062, -0.088, 1.182), S.V(0.062, -0.088, 1.182), 0.015), 0.02)
    return S.smax(d, -S.ellipsoid(p, (0.0, -0.136, 1.095), (0.09, 0.026, 0.026)), 0.012)


def face_point(x, z):
    return kit.surface_point(head_field, np.array([x * 0.4, 0.0, z]), np.array([x * 1.6, -1.0, 0.0]))


def teeth():
    out = []
    rng = np.random.default_rng(12)
    for row, sign in (("upper", -1.0), ("lower", 1.0)):
        n = 14
        xs = np.linspace(-GRIN_HALF, GRIN_HALF, n) + rng.uniform(-0.0012, 0.0012, n)
        for k, x in enumerate(xs):
            width = (2 * GRIN_HALF / (n - 1)) * 0.47 * rng.uniform(0.88, 1.08)
            canine = k in (2, n - 3)
            long = (0.0145 if row == "upper" else 0.0125) * rng.uniform(0.85, 1.1)
            long *= 1.25 if canine else 1.0 - 0.25 * abs(x / GRIN_HALF) ** 2
            path, fronts = [], []
            lean = rng.uniform(-0.12, 0.12)
            for t in np.linspace(0.0, 1.0, 5):
                z = gum_line(x, sign) + sign * long * t
                x_t = x + lean * long * t
                p, n_out = face_point(x_t, z)
                path.append(p + n_out * 0.0022)
                fronts.append(n_out)
            w = width * np.array([1.0, 1.0, 0.95, 0.8, 0.35 if canine else 0.55])
            radii = np.stack([w, w * 0.5, w * 0.45], 1)
            column = (C_TOOTH[0] + (C_TOOTH[2] - C_TOOTH[0]) * (k % 4) / 4, C_TOOTH[1],
                      C_TOOTH[0] + (C_TOOTH[2] - C_TOOTH[0]) * (k % 4 + 1) / 4, C_TOOTH[3])
            out.append(kit.tube("tooth", path, radii, 8, column, "head", ink=0.55, front=np.array(fronts), caps=(True, True)))
        gum = []
        gum_fronts = []
        for x in np.linspace(-GRIN_HALF * 1.1, GRIN_HALF * 1.1, 24):
            p, n_out = face_point(x, gum_line(x, sign) - sign * 0.003)
            gum.append(p + n_out * 0.0015)
            gum_fronts.append(n_out)
        r = np.full(len(gum), 0.0042)
        r[[0, -1]] = 0.001
        out.append(kit.tube("gum", gum, np.stack([r, r * 0.8, r * 0.5], 1), 8, C_GUM, "head", ink=0.6,
                            front=np.array(gum_fronts)))
    return out


def hair():
    """Clumps from the crown down to a bowl's rim: a fringe above the brows, lower over the ears and nape."""
    out = []
    rng = np.random.default_rng(5)
    n = 26
    for k in range(n):
        az = 2 * np.pi * k / n + rng.uniform(-0.05, 0.05)
        fr = np.cos(az)
        end_z = 1.193 + 0.004 * rng.uniform(-1, 1) if fr > 0.55 else np.interp(fr, [-1, 0, 0.55], [1.09, 1.13, 1.17])
        end_elev = np.degrees(np.arcsin(np.clip((end_z - HEAD_C[2]) / 0.097, -1, 1)))
        path, fronts = [], []
        for t in np.linspace(0.0, 1.0, 9):
            elev = np.radians(89.5 + (end_elev - 89.5) * t)
            way = np.array([np.sin(az) * np.cos(elev), -np.cos(az) * np.cos(elev), np.sin(elev)])
            p, nrm = kit.surface_point(head_field, HEAD_C, way)
            path.append(p + nrm * (0.003 + 0.010 * (1.0 - t * t) + (0.004 * t if fr > 0.55 else 0.0)))
            fronts.append(nrm)
        across = 2 * np.pi * 0.105 / n * rng.uniform(0.8, 0.95)
        wide = across * np.array([0.6, 0.95, 1.05, 1.1, 1.05, 0.95, 0.8, 0.5, 0.04])
        thick = np.array([0.006, 0.008, 0.008, 0.0075, 0.007, 0.0065, 0.006, 0.004, 0.001])
        out.append(kit.tube("hair", path, np.stack([wide, thick, thick * 0.5], 1), 8, C_HAIR, "head", ink=1.0,
                            front=np.array(fronts), caps=(True, False)))
    return out

def head_pieces():
    skull, _ = kit.blob("head", head_field, (0.0, -0.01, 1.08), (0.0, 0.0, 1.21), (0.115, 0.125, 0.11), (14, 14, 16),
                        C_HEAD, FACE, "head", ink=1.0, subdivide=1)
    eyes = []
    for sx in (1.0,):
        e = kit.ellipsoid_piece("eye", EYE * (sx, 1, 1), (EYE_R, EYE_R, EYE_R), np.eye(3), 10, 16, C_EYE, "head", ink=0.7)
        eyes += [e, e.mirrored()]
    return [skull] + eyes + teeth() + hair()


# ---------------------------------------------------------------- the body

def chain(*names, end=None, start_share=0.0, end_extra=0.0):
    pts = [J[n][0] for n in names]
    tail = J[names[-1]][1] if end is None else end
    pts.append(tail + (tail - pts[-1]) * end_extra)
    pts = np.array(pts)
    if start_share:
        pts[0] = pts[0] + (pts[1] - pts[0]) * start_share
    return pts


def resample(pts, n):
    pts = np.asarray(pts, float)
    d = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])
    s = np.linspace(0, d[-1], n)
    return np.stack([np.interp(s, d, pts[:, k]) for k in range(3)], 1)


def body_pieces():
    out = []
    # the shirt round the trunk, from inside the shorts to the collar
    trunk = [(0.56, 0.026, 0.104, 0.075, 0.070), (0.62, 0.024, 0.108, 0.078, 0.072), (0.70, 0.018, 0.100, 0.080, 0.066),
             (0.78, 0.014, 0.097, 0.074, 0.064), (0.86, 0.012, 0.106, 0.066, 0.068), (0.93, 0.004, 0.110, 0.058, 0.066),
             (0.968, 0.0, 0.096, 0.048, 0.056), (0.99, -0.004, 0.052, 0.040, 0.044), (1.0, -0.006, 0.040, 0.036, 0.040)]
    path = np.array([(0.0, y, z) for z, y, *_ in trunk])
    radii = np.array([s[2:] for s in trunk])
    out.append(kit.tube("shirt", path, radii, 28, C_SHIRT, None, caps=(True, False)))
    out.append(kit.tube("neck", [(0.0, 0.004, 0.95), (0.0, -0.006, 1.02), (0.0, -0.014, 1.09), (0.0, -0.02, 1.12)],
                        [0.034, 0.033, 0.035, 0.035], 14, C_NECK, None, caps=(False, False), ink=0.0))
    shorts = [(0.52, 0.03, 0.112, 0.080, 0.084), (0.58, 0.028, 0.118, 0.084, 0.082), (0.66, 0.022, 0.116, 0.086, 0.078),
              (0.685, 0.021, 0.114, 0.086, 0.076)]
    out.append(kit.tube("shorts", [(0.0, y, z) for z, y, *_ in shorts], [(a, b, c) for *_, a, b, c in shorts], 28,
                        C_SHORTS, None, caps=(True, False)))
    left = []
    thigh = resample([J["thigh_l"][0] + (0.0, 0.0, -0.02), J["thigh_l"][1]], 6)[:4]
    left.append(kit.tube("short_leg", thigh, [0.058, 0.056, 0.055, 0.056], 16, C_SHORT_LEG, None, caps=(False, False)))
    leg = resample(np.array([J["thigh_l"][0] + (J["thigh_l"][1] - J["thigh_l"][0]) * 0.45, J["shin_l"][0],
                             J["shin_l"][0] + (J["shin_l"][1] - J["shin_l"][0]) * 0.4, J["foot_l"][0]]), 12)
    leg_r = np.interp(np.linspace(0, 1, 12), [0, 0.38, 0.5, 0.75, 1.0], [0.042, 0.033, 0.034, 0.031, 0.022])
    left.append(kit.tube("leg", leg, leg_r, 14, C_LEG, None, caps=(False, True)))
    heel = J["foot_l"][0] + np.array([0.0, 0.03, -0.035])
    foot = resample([heel, J["foot_l"][0] * (1, 1, 0) + (0, 0.0, 0.03), J["toe_l"][0] + (0, 0, 0.012), J["toe_l"][1] + (0, 0.006, 0.006)], 10)
    fw = np.interp(np.linspace(0, 1, 10), [0, 0.3, 0.75, 1.0], [0.022, 0.026, 0.032, 0.012])
    fu = np.interp(np.linspace(0, 1, 10), [0, 0.3, 0.75, 1.0], [0.026, 0.034, 0.016, 0.005])
    left.append(kit.tube("foot", foot, np.stack([fw, fu, np.minimum(fu, 0.012)], 1), 12, C_FOOT, None,
                         front=(0, 0, 1)))
    # the sleeve, then the bare arm out of it, the hand and its clawed digits
    shoulder, elbow, wrist = J["upperarm_l"][0], J["forearm_l"][0], J["hand_l"][0]
    sleeve = resample([shoulder + (-0.03, 0.0, 0.004), shoulder + (elbow - shoulder) * 0.45], 5)
    left.append(kit.tube("sleeve", sleeve, [0.039, 0.043, 0.043, 0.042, 0.043], 16, C_SLEEVE, None, caps=(True, False),
                         front=(0, -1, 0)))
    arm = resample([shoulder + (elbow - shoulder) * 0.1, elbow, wrist], 16)
    arm_r = np.interp(np.linspace(0, 1, 16), [0, 0.45, 0.5, 0.56, 0.8, 1.0], [0.034, 0.025, 0.028, 0.024, 0.021, 0.018])
    left.append(kit.tube("arm", arm, arm_r, 14, C_ARM, None, caps=(False, False), front=(0, -1, 0)))
    bases = np.array([J[f + "_1_l"][0] for f in ("pinky", "ring", "middle", "index")])
    palm = resample([wrist, bases.mean(0) + (0.0, 0.0, 0.004)], 6)
    pw = np.interp(np.linspace(0, 1, 6), [0, 0.5, 1], [0.022, 0.027, 0.026])
    left.append(kit.tube("palm", palm, np.stack([pw, pw * 0.42, pw * 0.46], 1), 14, C_PALM, None,
                         front=(1.0, 0.0, 0.0)))
    for f, r0 in (("pinky", 0.0068), ("ring", 0.0075), ("middle", 0.008), ("index", 0.0077), ("thumb", 0.0085)):
        names = [f + "_%d_l" % k for k in ((1, 2) if f == "thumb" else (1, 2, 3))]
        pts = chain(*names)
        pts[0] = pts[0] + (pts[0] - pts[1]) * 0.25
        path = resample(pts, 10)
        rr = np.interp(np.linspace(0, 1, 10), [0, 0.3, 0.32, 0.62, 0.64, 1.0], [r0 * 1.15, r0, r0 * 1.08, r0 * 0.9, r0 * 0.96, r0 * 0.78])
        left.append(kit.tube(f, path, rr, 10, C_FINGER, None, caps=(False, False), ink=0.8, front=(1.0, 0.0, 0.0)))
        tip, way = path[-1], kit.unit(path[-1] - path[-3])
        claw = [tip - way * 0.004, tip + way * 0.006, tip + way * 0.014 + (0, 0, -0.003), tip + way * 0.02 + (0, 0, -0.008)]
        left.append(kit.tube("claw", resample(claw, 6), np.interp(np.linspace(0, 1, 6), [0, 1], [r0 * 0.9, 0.0005]),
                             8, C_CLAW, names[-1], ink=0.8, front=(1.0, 0.0, 0.0)))
    for pc in left:
        out += [pc, pc.mirrored()]
    return out


# ---------------------------------------------------------------- the paint

def ink(region, pts, width=0.0009, taper=(0.4, 0.4), colour=P.INK, seed=None):
    pts = P.wobble(pts, width * 0.3, seed) if seed is not None else pts
    region.lay(colour, region.line(pts, width, taper))


def paint_face(cv):
    hw, hh = FACE[1], FACE[2]
    front = cv.region((C_HEAD[0], C_HEAD[1], 0.5 * (C_HEAD[0] + C_HEAD[2]), C_HEAD[3]), (-hw, hw), (FACE[0][2] - hh, FACE[0][2] + hh))
    back = cv.region((0.5 * (C_HEAD[0] + C_HEAD[2]), C_HEAD[1], C_HEAD[2], C_HEAD[3]), (-hw, hw), (FACE[0][2] - hh, FACE[0][2] + hh))
    for r in (front, back):
        r.lay(SKIN)
        r.lay(SKIN_DARK, np.clip((r.noise(0.05, 3) - 0.58) * 6, 0, 1) * 0.55)
        r.shade(0.22, r.edge(1.168 - r.Y + 0.006 * np.sin(r.X * 260)))
    X, Y = front.X, front.Y
    # the mouth: dark behind the teeth, a thin raw lip round it
    xs = np.linspace(-GRIN_HALF * 1.22, GRIN_HALF * 1.22, 40)
    lips = np.array([(x, lip_line(x, -1.0)) for x in xs] + [(x, lip_line(x, 1.0)) for x in xs[::-1]])
    front.lay("5c1c1c", front.polygon(lips))
    inner = np.array([(x, lip_line(x, -1.0, 0.002)) for x in xs] + [(x, lip_line(x, 1.0, 0.002)) for x in xs[::-1]])
    front.lay(MOUTH, front.polygon(inner), bias=0.1)
    ink(front, np.vstack([lips, lips[:1]]), 0.0011, (1, 1), P.INK_DEEP)
    # the grin drags the cheeks into deep folds, and creases fan from its corners
    for sx in (-1.0, 1.0):
        ink(front, P.curve((sx * 0.012, 1.134), (sx * 0.05, 1.124), (sx * 0.083, 1.105), (sx * 0.095, 1.086)), 0.0014, (0.3, 0.9))
        ink(front, P.curve((sx * 0.02, 1.142), (sx * 0.058, 1.135), (sx * 0.09, 1.118)), 0.0009, (0.3, 0.2))
        for k in range(4):
            a = np.radians(20 + 22 * k)
            c = np.array([sx * (GRIN_HALF * 1.2 + 0.004), 1.092 + grin_lift(GRIN_HALF) * 0.6])
            ink(front, [c + (sx * np.cos(a) * 0.006, np.sin(a - 0.5) * 0.006), c + (sx * np.cos(a) * 0.02, np.sin(a - 0.5) * 0.022)],
                0.0008, (1.0, 0.1), seed=k)
        for k in range(3):
            y = 1.058 - 0.006 * k
            ink(front, P.curve((sx * 0.012, y + 0.002), (sx * 0.035, y), (sx * 0.055, y + 0.006)), 0.0007, (0.2, 0.2))
        # sockets: dark rings, creased bags beneath and crow's feet
        e = np.array([sx * EYE[0], EYE[2]])
        brow = front.disc(e + (0.0, 0.004), 0.026, (1.2, 0.9)) * front.edge(e[1] - 0.002 - front.Y + 0.003 * np.sin(front.X * 900))
        front.lay(SKIN_SHADE, brow, bias=0.2)
        ink(front, P.arc(e, 0.024, np.radians(20 if sx > 0 else 30), np.radians(150 if sx > 0 else 160), 14, (1.2, 0.9)), 0.0012, (0.2, 0.6) if sx > 0 else (0.6, 0.2))
        for k, r in enumerate((0.026, 0.031, 0.036)):
            ink(front, P.arc(e - (0, 0.003), r, np.radians(205 + 12 * k), np.radians(335 - 12 * k), 12, (1.1, 0.8)), 0.0008, (0.1, 0.1))
        for k in range(4):
            a = np.radians(-30 + 22 * k)
            o = e + (sx * 0.03, 0.0)
            ink(front, [o + (sx * np.cos(a) * 0.002, np.sin(a) * 0.002), o + (sx * np.cos(a) * 0.016, np.sin(a) * 0.016)],
                0.0007, (1.0, 0.1), seed=10 + k)
        # veins at the temples
        ink(front, P.curve((sx * 0.085, 1.19), (sx * 0.093, 1.172), (sx * 0.089, 1.15), (sx * 0.097, 1.135)), 0.0008, (0.5, 0.2), "4a3b44")
        front.lay(P.INK_DEEP, front.disc((sx * 0.0085, 1.131), 0.0036, (1.0, 0.55), turn=sx * 0.5))
    ink(front, P.curve((-0.006, 1.155), (0.0, 1.146), (0.006, 1.155)), 0.0007, (0.3, 0.3))
    # the back: creased nape under the hair
    for k in range(3):
        ink(back, P.curve((-0.05, 1.07 + 0.008 * k), (0.0, 1.064 + 0.008 * k), (0.05, 1.07 + 0.008 * k)), 0.0008, (0.2, 0.2))


def paint_eye(cv):
    r = cv.region(C_EYE, (np.pi * EYE_R, -np.pi * EYE_R), (-0.5 * np.pi * EYE_R, 0.5 * np.pi * EYE_R))
    r.lay(SCLERA)
    r.lay("a8a080", r.edge(-r.Y + 0.012))
    rng = np.random.default_rng(2)
    for k in range(14):
        a = rng.uniform(0, 2 * np.pi)
        far = rng.uniform(0.016, 0.026)
        start = np.array([np.cos(a), np.sin(a)]) * far
        mid = start * 0.6 + rng.uniform(-0.003, 0.003, 2)
        end = start * rng.uniform(0.25, 0.4)
        r.lay("9c2626", r.line(P.curve(start, mid, end, n=8), 0.0005, (1.0, 0.2)))
    r.lay("6a1d1a", r.disc((0, 0), 0.0055))
    r.lay("0c0606", r.disc((0, 0), 0.0034))
    r.lay("ffffff", r.disc((-0.0016, 0.0017), 0.0011), bias=1.0)
    r.shade(0.3, r.edge(0.011 - r.Y))


def paint_flats(cv):
    for chart, colour, x, y in ((C_TOOTH, TEETH, 1, 1), (C_GUM, GUMS, 1, 1), (C_CLAW, NAIL, 1, 1)):
        r = cv.region(chart, (0, x), (0, y))
        r.lay(colour)
    for k, tone in enumerate(("e4ddca", "d9cfb4", "e8e2d2", "d2c6a6")):
        r = cv.region((C_TOOTH[0] + (C_TOOTH[2] - C_TOOTH[0]) * k / 4, C_TOOTH[1], C_TOOTH[0] + (C_TOOTH[2] - C_TOOTH[0]) * (k + 1) / 4, C_TOOTH[3]), (0, 1), (0, 1))
        r.lay(tone)
        r.lay("a99a74", np.clip(1.0 - r.Y * 3.5, 0, 1) * 0.8)
    r = cv.region(C_GUM, (0, 1), (0, 1))
    r.lay("7a2a30", np.clip(np.abs(r.X - 0.5) * 2.5 - 0.6, 0, 1))
    r = cv.region(C_CLAW, (0, 1), (0, 1))
    r.lay("5a4c44", r.edge(np.abs(r.X - 0.62) - 0.05) * 0.7, bias=0.85)
    r = cv.region(C_HAIR, (0, 1), (0, 1))
    r.lay(HAIR)
    for x in (0.3, 0.47, 0.62):
        r.lay("3a3030", r.line([(x, 0.15), (x + 0.02, 0.85)], 0.012, (0.2, 1.0)))
    r = cv.region(C_NECK, (0, 0.22), (0, 0.17))
    r.lay(SKIN)
    for x in (0.08, 0.14):
        ink(r, [(x, 0.0), (x + 0.004, 0.12)], 0.0008, (0.3, 1.0))
    for y in (0.07, 0.1):
        ink(r, P.curve((0.06, y), (0.11, y - 0.004), (0.16, y)), 0.0007, (0.2, 0.2))


def paint_shirt(cv):
    circ = 0.58
    r = cv.region(C_SHIRT, (circ / 2, -circ / 2), (0.0, 0.47))
    X, Y = r.X, r.Y
    r.lay(SHIRT)
    r.lay("b5ab8b", np.clip((r.noise(0.08, 7) - 0.55) * 5, 0, 1) * 0.5)
    # braces down the front and crossed behind, each between two ink lines
    for sx in (-1.0, 1.0):
        strap = [(sx * 0.048, 0.10), (sx * 0.056, 0.36), (sx * 0.07, 0.47)]
        r.lay(BRACES, r.line(strap, 0.02, (1, 1)))
        for side in (-1.0, 1.0):
            ink(r, [(x + side * 0.0105, y) for x, y in strap], 0.0009, (1, 1))
        r.lay("9b8a5a", r.polygon([(sx * 0.048 - 0.012, 0.10), (sx * 0.048 + 0.012, 0.10), (sx * 0.049 + 0.012, 0.125), (sx * 0.049 - 0.012, 0.125)]))
        ink(r, [(sx * 0.048 - 0.012, 0.125), (sx * 0.049 + 0.012, 0.125)], 0.0008, (1, 1))
        back = [(sx * (circ / 2 - 0.10), 0.10), (sx * (circ / 2 - 0.02), 0.30), (sx * (circ / 2 + 0.02), 0.47)]
        r.lay(BRACES, r.line(back, 0.02, (1, 1)))
        for side in (-1.0, 1.0):
            ink(r, [(x + side * 0.0105, y) for x, y in back], 0.0009, (1, 1))
    # buttons, folds pulled from the armpits and gathered at the waist
    for y in np.arange(0.16, 0.40, 0.06):
        r.lay("e2dcc6", r.disc((0.0, y), 0.0045))
        r.lay(P.INK, np.clip(r.disc((0.0, y), 0.0052) - r.disc((0.0, y), 0.0042), 0, 1))
    ink(r, [(0.0, 0.10), (0.002, 0.42)], 0.0008, (1, 1))
    for sx in (-1.0, 1.0):
        ink(r, P.curve((sx * 0.13, 0.36), (sx * 0.09, 0.28), (sx * 0.075, 0.22)), 0.0009, (0.2, 0.9), seed=1)
        ink(r, P.curve((sx * 0.14, 0.33), (sx * 0.12, 0.25)), 0.0008, (0.2, 0.6), seed=2)
        for k in range(3):
            ink(r, P.curve((sx * (0.02 + 0.04 * k), 0.115), (sx * (0.03 + 0.04 * k), 0.135)), 0.0008, (0.2, 0.9), seed=3 + k)
    ink(r, [(-circ / 2, 0.455), (circ / 2, 0.455)], 0.0012, (1, 1))
    # blood soaked down the front and spattered
    stain = np.clip((r.noise(0.05, 11) - 0.45) * 7, 0, 1) * r.edge(np.hypot((X + 0.03) / 1.3, Y - 0.2) - 0.075)
    r.lay(BLOOD, stain)
    r.lay(BLOOD_DARK, np.clip((r.noise(0.03, 12) - 0.6) * 8, 0, 1) * stain)
    rng = np.random.default_rng(4)
    for k in range(9):
        x0 = rng.uniform(-0.09, 0.05)
        y0 = rng.uniform(0.12, 0.2)
        r.lay(BLOOD, r.line([(x0, y0), (x0 + rng.uniform(-0.004, 0.004), y0 - rng.uniform(0.02, 0.07))], 0.004, (1.0, 0.5)))
        r.lay(BLOOD, r.disc((x0 + 0.002, y0 - rng.uniform(0.07, 0.09)), 0.003))
    for k in range(16):
        c = (rng.uniform(-0.1, 0.12), rng.uniform(0.18, 0.4))
        r.lay(BLOOD, r.disc(c, rng.uniform(0.0015, 0.005), (1.0, rng.uniform(1.0, 1.8)), rng.uniform(0, 3)))
    # a tear on the flank
    tear = [(0.13, 0.2), (0.142, 0.23), (0.137, 0.25), (0.15, 0.27), (0.128, 0.24)]
    r.lay(SKIN_SHADE, r.polygon(tear), bias=0.2)
    ink(r, tear + tear[:1], 0.0009, (1, 1))


def paint_sleeve(cv):
    circ = 0.31
    r = cv.region(C_SLEEVE, (circ / 2, -circ / 2), (0.0, 0.135))
    r.lay(SHIRT)
    r.lay("b5ab8b", np.clip((r.noise(0.06, 9) - 0.55) * 5, 0, 1) * 0.5)
    hem = [(x, 0.124 + 0.005 * np.sin(x * 90) + 0.003 * np.sin(x * 211)) for x in np.linspace(-circ / 2, circ / 2, 60)]
    r.lay(SKIN_SHADE, r.edge(0.128 - r.Y), bias=0.2)
    ink(r, hem, 0.001, (1, 1))
    for x in (-0.03, 0.04):
        ink(r, P.curve((x, 0.02), (x + 0.01, 0.06), (x + 0.004, 0.1)), 0.0008, (0.9, 0.2), seed=int(x * 100) + 50)


def paint_arm(cv):
    circ = 0.18
    length = 0.56
    r = cv.region(C_ARM, (circ / 2, -circ / 2), (0.0, length))
    r.lay(SKIN)
    r.lay(SKIN_DARK, np.clip((r.noise(0.04, 21) - 0.6) * 6, 0, 1) * 0.6)
    elbow = 0.268
    rng = np.random.default_rng(8)
    for k in range(5):
        y = elbow + (k - 2) * 0.006
        w = 0.022 - abs(k - 2) * 0.004
        ink(r, P.curve((circ / 2 - w, y), (circ / 2, y + 0.003), (circ / 2 + w, y)) - (circ / 2 - circ / 2, 0), 0.0008, (0.1, 0.1))
        ink(r, P.curve((-circ / 2 + 0.001, y), (-circ / 2 + w, y + 0.002)), 0.0008, (1.0, 0.1))
    for k in range(7):
        x = rng.uniform(-0.07, 0.07)
        y0 = rng.uniform(0.32, 0.38)
        ink(r, P.curve((x, y0), (x + rng.uniform(-0.01, 0.01), y0 + 0.05), (x + rng.uniform(-0.01, 0.01), y0 + 0.1)),
            0.0007, (0.1, 0.8), seed=30 + k)
    for k in range(6):
        y = rng.uniform(0.02, 0.18)
        x = rng.uniform(-0.06, 0.06)
        ink(r, [(x, y), (x + rng.uniform(0.01, 0.02), y + rng.uniform(-0.004, 0.004))], 0.0007, (0.1, 0.1), seed=40 + k)
    for k in range(3):
        c = (rng.uniform(-0.06, 0.06), rng.uniform(0.05, 0.38))
        blot = r.edge((np.hypot((r.X - c[0]) / 1.6, r.Y - c[1]) - 0.01) + (r.noise(0.01, 60 + k) - 0.5) * 0.012)
        r.lay(SKIN_SHADE, blot, bias=0.2)


def paint_hands(cv):
    r = cv.region(C_PALM, (0.09, -0.09), (0.0, 0.085))
    r.lay(SKIN)
    for k in range(4):
        x = -0.03 + 0.02 * k
        ink(r, P.curve((x - 0.004, 0.07), (x, 0.075), (x + 0.004, 0.07)), 0.0007, (0.2, 0.2))
        ink(r, [(x * 0.5, 0.02), (x, 0.065)], 0.0006, (0.1, 0.9))
    ink(r, P.curve((0.02, 0.03), (0.035, 0.05), (0.04, 0.07)) * (-1, 1) + (0.0, 0.0), 0.0008, (0.2, 0.8))
    r = cv.region(C_FINGER, (0.026, -0.026), (0.0, 1.0))
    r.lay(SKIN)
    for t in (0.3, 0.62):
        for dy in (-0.012, 0.0, 0.012):
            ink(r, [(-0.006, t + dy * 0.4), (0.006, t + dy * 0.4 + 0.004)], 0.0006, (0.2, 0.2))
    r.lay(SKIN_SHADE, r.edge(0.86 - r.Y), bias=0.3)


def paint_lower(cv):
    circ = 0.6
    r = cv.region(C_SHORTS, (circ / 2, -circ / 2), (0.0, 0.17))
    r.lay(SHORTS)
    r.lay("2c2e35", np.clip((r.noise(0.06, 31) - 0.5) * 5, 0, 1) * 0.6)
    ink(r, [(-circ / 2, 0.15), (circ / 2, 0.15)], 0.0012, (1, 1), "151418")
    for sx in (-1.0, 1.0):
        ink(r, P.curve((sx * 0.02, 0.15), (sx * 0.05, 0.09), (sx * 0.06, 0.02)), 0.0009, (0.9, 0.3), "151418")
    r.lay(BLOOD_DARK, np.clip((r.noise(0.03, 35) - 0.62) * 8, 0, 1) * r.edge(np.abs(r.X + 0.04) - 0.06))
    r = cv.region(C_SHORT_LEG, (0.18, -0.18), (0.0, 0.16))
    r.lay(SHORTS)
    ink(r, [(-0.18, 0.012), (0.18, 0.012)], 0.0012, (1, 1), "151418")
    for x in (-0.05, 0.03, 0.09):
        ink(r, P.curve((x, 0.02), (x + 0.01, 0.06), (x + 0.004, 0.1)), 0.0008, (0.9, 0.2), "151418")
    circ = 0.23
    r = cv.region(C_LEG, (circ / 2, -circ / 2), (0.0, 0.42))
    r.lay(SKIN)
    r.lay(SKIN_DARK, np.clip((r.noise(0.05, 41) - 0.55) * 6, 0, 1) * 0.6)
    r.lay("7f7b62", np.clip(1.0 - r.Y / 0.12, 0, 1) * 0.5)
    knee = 0.154
    for k in range(4):
        y = knee + (k - 1.5) * 0.007
        ink(r, P.curve((-0.025, y), (0.0, y - 0.004), (0.025, y)), 0.0008, (0.1, 0.1))
    ink(r, P.curve((-0.01, 0.21), (0.0, 0.32), (0.006, 0.42)), 0.0008, (0.2, 0.7))
    r = cv.region(C_FOOT, (0.09, -0.09), (0.0, 0.24))
    r.lay(SKIN)
    r.lay("7f7b62", 0.4)
    for k in range(4):
        x = -0.018 + 0.012 * k
        ink(r, [(x, 0.205), (x, 0.235)], 0.0008, (1.0, 0.6))
        r.lay(NAIL, r.disc((x + 0.006, 0.232), 0.004, (1.0, 0.6)))


def paint(path):
    cv = P.Canvas(2048, SKIN)
    paint_face(cv)
    paint_eye(cv)
    paint_flats(cv)
    paint_shirt(cv)
    paint_sleeve(cv)
    paint_arm(cv)
    paint_hands(cv)
    paint_lower(cv)
    cv.save(path)
    return path


# ---------------------------------------------------------------- build

def preview(path, ob, texture, views=((0, 0), (90, 0), (0, 25), (35, -10))):
    """Workbench renders of the paint on the mesh, flat lit, side by side."""
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.display.shading.light = "FLAT"
    sc.display.shading.color_type = "TEXTURE"
    m = ob.data.materials[0]
    m.use_nodes = True
    tex = m.node_tree.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(texture)
    m.node_tree.nodes.active = tex
    tiles = []
    for k, (yaw, pitch) in enumerate(views):
        for zoom, at, scale in (("full", (0, 0, 0.66), 1.45), ("head", (0, -0.04, 1.14), 0.32)):
            cam = bl.camera_ortho((0, -3, 0), (0, 0, 0), scale, (640, 640))
            pivot = bpy.data.objects.new("pivot", None)
            sc.collection.objects.link(pivot)
            pivot.location = at
            cam.parent = pivot
            cam.location = (0, -3, 0)
            pivot.rotation_euler = (np.radians(-pitch), 0, np.radians(yaw))
            bl.render(path + ".tmp.png")
            tiles.append(bl.read_image(path + ".tmp.png"))
            bpy.data.objects.remove(cam, do_unlink=True)
            bpy.data.objects.remove(pivot, do_unlink=True)
    os.remove(path + ".tmp.png")
    rows = [np.concatenate(tiles[k::2], axis=1) for k in (0, 1)]
    bpy.data.images.remove(bl.save_image(path, np.concatenate(rows[::-1], axis=0)))
    print("SHOT", path)


def main():
    t0 = time.time()
    bl.reset_scene()
    out = opt("--out", os.path.join(HERE, "..", "..", "..", "dev", "styles", "anime", "csm", "models", "grinner.glb"))
    out = os.path.abspath(out)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    texture = paint(os.path.join(os.path.dirname(out), "grinner_paint.png"))
    print("PAINTED t=%.1fs" % (time.time() - t0))
    pieces = head_pieces() + body_pieces()
    lod0 = kit.build("grinner_lod0", pieces, rig.NAMES, weigh=rig.weights, material="grinner_paint")
    print("LOD grinner_lod0: %d triangles, %d points  t=%.1fs" % (kit.triangles(lod0), len(lod0.data.vertices), time.time() - t0))
    if opt("--shots"):
        preview(os.path.join(os.path.abspath(opt("--shots")), "grinner_preview.png"), lod0, texture)
    levels = [lod0]
    for k, ceiling in enumerate(LEVELS[1:], 1):
        levels.append(kit.reduce(lod0, "grinner_lod%d" % k, ceiling))
        print("LOD %s: %d triangles" % (levels[-1].name, kit.triangles(levels[-1])))
    assert kit.triangles(lod0) <= 38000
    skeleton = rig.armature("grinner")
    for ob in levels:
        kit.attach(ob, skeleton)
    kind = clips.GRINNER
    actions = {name: pose.record(skeleton, name, clip, frames) for name, (clip, frames) in kind.clips.items()}
    pose.use(skeleton, None)
    pose.strike(skeleton, {})
    skeleton["marks"], skeleton["gait"] = kind.marks, kind.gait
    pose.shelve(skeleton, actions.values())
    for ob in levels:
        ob.data.materials[0].use_nodes = False
    bl.export_glb(out, [skeleton] + levels, active=skeleton, export_animations=True, export_extras=True,
                  export_animation_mode="NLA_TRACKS", export_force_sampling=True, export_optimize_animation_size=False,
                  export_reset_pose_bones=True, export_skins=True, export_tangents=False)
    print("DONE t=%.1fs" % (time.time() - t0))


main()
