"""Builds the Chainsaw Man take's knight: the clockwork knight drawn as the show draws its people. A slim wooden doll
seven and a half heads tall, her face a pale lacquered mask with the show's eyes (a heavy upper lash line that
flicks out, a small dark iris under the lid's shadow, one catchlight), a short nose line, a small closed mouth and
the seams of a marionette's jaw; a bob of clumped dark lacquer hair with a brass gear clipped in its fringe; an
oxblood lacquered cuirass with her three chest gears behind a window, brass collar and trim, lamed skirt, pauldrons,
couters, vambraces, greaves and sabatons; bare wooden joints, hands and neck; her green tabard with its gear; the
wind-up key in her back; and her sword.

Every part rides rigidly on the realistic knight's bones (the tabard down its own chain), so the style lays her on
that skeleton and plays its clips. Its own low cast of a mesh, KnightShadow, casts her shadow.

  blender --background --python build_knight.py -- [--out dev/styles/anime/csm/models/knight.glb] [--shots dir]

The paint chart lands beside --out as knight_paint.png.
"""
import os, sys, time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, HERE)
import bpy
from mathutils import Matrix
from sculpt import bl, sdf as S
from sculpt.bl import opt
import kit
import paint as P

REALISTIC = os.path.join(ROOT, "assets", "models", "knight.glb")
SHADOW = 4500
J = {}

SKIN, SKIN_SHADE, WOOD, WOOD_DARK = "dcbd9c", "b8957c", "c49a72", "8c6446"
LACQ, LACQ_DARK, LACQ_HI = "5c2c27", "3e1c19", "9a5248"
BRASS, BRASS_DARK, BRASS_HI = "c9a24f", "86682c", "f2deA2"
STEEL, STEEL_DARK, STEEL_HI = "c2c7cb", "7c848b", "f6f7f8"
LEATHER, CLOTH, CLOTH_DARK, GOLD = "4a2f24", "2e5c52", "203f39", "c09a50"
HAIR, HAIR_HI = "3a2420", "86584a"
IRIS, IRIS_DARK, SCLERA, LASH, BROW = "4a6a58", "22332b", "f2ece2", "1c1210", "3b2721"

# ---------------------------------------------------------------- charts: (x0, y0, x1, y1) of the paint
C_FACE = (0.0, 0.625, 0.625, 1.0)
C_HAIR, C_WOOD, C_LACQ = (0.625, 0.8125, 0.75, 1.0), (0.75, 0.8125, 0.875, 1.0), (0.875, 0.8125, 1.0, 1.0)
C_BRASS, C_STEEL, C_LEATHER = (0.625, 0.625, 0.75, 0.8125), (0.75, 0.625, 0.875, 0.8125), (0.875, 0.625, 1.0, 0.8125)
C_CUIRASS, C_TABARD, C_TABARD_BACK = (0.0, 0.3125, 0.5, 0.625), (0.5, 0.3125, 0.6875, 0.625), (0.6875, 0.3125, 0.875, 0.625)
C_TRIM = (0.875, 0.3125, 1.0, 0.625)
C_SKIRT, C_PELVIS, C_HAND, C_FINGER = (0.0, 0.15625, 0.5, 0.3125), (0.0, 0.0, 0.25, 0.15625), (0.25, 0.0, 0.375, 0.15625), (0.375, 0.0, 0.5, 0.15625)
C_GREAVE, C_BOOT, C_PAULDRON = (0.5, 0.0, 0.75, 0.3125), (0.75, 0.15625, 1.0, 0.3125), (0.75, 0.0, 1.0, 0.15625)

# ---------------------------------------------------------------- the head
HEAD_C = np.array([0.0, 0.004, 1.676])
FACE = (np.array([0.0, 0.0, 1.655]), 0.1, 0.13, np.array([0.0, 0.0, 1.0]), np.array([0.0, -1.0, 0.0]))
EYE = np.array([0.031, 1.648])                       # her left eye's middle on the face: x, z
FRINGE = 1.688                                       # where the fringe's points end over the brows


def head_field(p):
    d = S.ellipsoid(p, HEAD_C, (0.074, 0.09, 0.094))
    d = S.smin(d, S.ellipsoid(p, (0.0, -0.026, 1.612), (0.054, 0.06, 0.062)), 0.03)
    d = S.smin(d, S.ellipsoid(p, (0.0, -0.047, 1.562), (0.019, 0.021, 0.015)), 0.022)
    for sx in (-1.0, 1.0):
        d = S.smin(d, S.ellipsoid(p, (sx * 0.038, -0.052, 1.618), (0.022, 0.021, 0.019)), 0.02)
    return S.smin(d, S.ellipsoid(p, (0.0, -0.08, 1.626), (0.006, 0.011, 0.015)), 0.012)


def gear_outline(centre, radius, teeth, e1, e2, depth=0.16):
    pts = []
    for k in range(teeth):
        for a, r in ((0.0, 1 - depth), (0.18, 1 - depth), (0.3, 1.0), (0.7, 1.0), (0.82, 1 - depth)):
            ang = 2 * np.pi * (k + a) / teeth
            pts.append(centre + radius * r * (np.cos(ang) * e1 + np.sin(ang) * e2))
    return pts


def hair():
    """Clumps from the crown: a fringe falling to points over the brows, the rest down the skull and then hanging
    straight to a bob at the jaw, the ends curling in."""
    out = []
    rng = np.random.default_rng(7)
    n = 34
    for k in range(n):
        az = 2 * np.pi * (k + 0.5) / n + rng.uniform(-0.03, 0.03)
        fr = np.cos(az)
        way_at = lambda elev: np.array([np.sin(az) * np.cos(elev), -np.cos(az) * np.cos(elev), np.sin(elev)])
        path, fronts = [], []
        fringe = fr > 0.62
        if fringe:
            end_z = FRINGE + rng.uniform(-0.004, 0.006) - 0.008 * (fr < 0.8)
            end_elev = np.arcsin(np.clip((end_z - HEAD_C[2]) / 0.094, -1, 1))
            for t in np.linspace(0.0, 1.0, 11):
                elev = np.radians(84.0) + (end_elev - np.radians(84.0)) * t
                p, nrm = kit.surface_point(head_field, HEAD_C, way_at(elev))
                path.append(p + nrm * (0.004 + 0.009 * (1 - t) ** 1.5 + 0.003 * np.sin(np.pi * t)))
                fronts.append(nrm)
            column = k % 4
        else:
            for t in np.linspace(0.0, 1.0, 7):
                elev = np.radians(84.0 + (-8.0 - 84.0) * t)
                p, nrm = kit.surface_point(head_field, HEAD_C, way_at(elev))
                path.append(p + nrm * (0.005 + 0.007 * (1 - t) + 0.006 * t))
                fronts.append(nrm)
            end_z = np.interp(fr, [-1.0, 0.0, 0.62], [1.585, 1.568, 1.572]) + rng.uniform(-0.006, 0.006)
            top = path[-1]
            out_way = kit.unit(np.array([top[0], top[1] - HEAD_C[1], 0.0]))
            for t in np.linspace(0.0, 1.0, 7)[1:]:
                drop = (top[2] - end_z) * t
                swell = 0.006 * np.sin(np.pi * t) - 0.012 * t ** 3
                p = top + np.array([0.0, 0.0, -drop]) + out_way * swell
                for _ in range(30):
                    if head_field(p[None])[0] > 0.008:
                        break
                    p = p + out_way * 0.0015
                path.append(p)
                fronts.append(out_way)
            column = k % 4
        m = len(path)
        across = 2 * np.pi * 0.088 / n * rng.uniform(1.15, 1.35) * (1.25 if fringe else 1.0)
        shape = np.interp(np.linspace(0, 1, m), [0, 0.15, 0.6, 0.85, 1.0], [0.55, 1.0, 1.05, 0.7, 0.02])
        thick = np.interp(np.linspace(0, 1, m), [0, 0.5, 1.0], [0.007, 0.008, 0.002])
        chart = (C_HAIR[0] + (C_HAIR[2] - C_HAIR[0]) * column / 4, C_HAIR[1], C_HAIR[0] + (C_HAIR[2] - C_HAIR[0]) * (column + 1) / 4, C_HAIR[3])
        out.append(kit.tube("hair", path, np.stack([across * shape, thick, thick * 0.6], 1), 8, chart, "Head",
                            front=np.array(fronts), caps=(True, False)))
    # a brass gear clipped in the fringe, over her left brow
    p, nrm = kit.surface_point(head_field, HEAD_C, kit.unit(np.array([0.5, -0.75, 0.42])))
    e1 = kit.unit(np.cross(nrm, [0.0, 0.0, 1.0]))
    e2 = np.cross(nrm, e1)
    centre = p + nrm * 0.017
    out.append(kit.slab("clip", gear_outline(centre, 0.013, 8, e1, e2), 0.004, C_BRASS, "Head", ink=0.7, normal=nrm, bevel=0.15))
    return out


def head_pieces():
    skull, _ = kit.blob("head", head_field, (0.0, -0.02, 1.58), (0.0, 0.0, 1.71), (0.09, 0.11, 0.13), (14, 16, 18),
                        C_FACE, FACE, "Head", ink=1.0, subdivide=1)
    neck = kit.tube("neck", [(0.0, 0.012, 1.45), (0.0, 0.003, 1.52), (0.0, -0.008, 1.6)], [0.03, 0.027, 0.027], 16,
                    C_WOOD, "neck_01", caps=(False, False))
    collar = kit.tube("collar", [(0.0, 0.01, 1.448), (0.0, 0.008, 1.474), (0.0, 0.006, 1.492)],
                      [(0.06, 0.058, 0.054), (0.049, 0.047, 0.045), (0.041, 0.039, 0.038)], 24, C_BRASS, "spine_03",
                      caps=(False, False))
    return [skull, neck, collar] + hair()


# ---------------------------------------------------------------- the body

def resample(pts, n):
    pts = np.asarray(pts, float)
    d = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])
    s = np.linspace(0, d[-1], n)
    return np.stack([np.interp(s, d, pts[:, k]) for k in range(3)], 1)


def along(bone, share):
    head, tail = J[bone]
    return head + (tail - head) * share


def cuirass_field(p):
    d = S.ellipsoid(p, (0.0, -0.004, 1.36), (0.152, 0.106, 0.135))
    d = S.smin(d, S.ellipsoid(p, (0.0, 0.004, 1.255), (0.118, 0.09, 0.075)), 0.04)
    for sx in (-1.0, 1.0):
        d = S.smin(d, S.ellipsoid(p, (sx * 0.054, -0.06, 1.352), (0.056, 0.052, 0.05)), 0.03)
    return S.smax(d, S.plane(p, S.V(0.0, 0.0, 1.478), S.V(0.0, 0.0, 1.0)), 0.02)


CUIRASS = (np.array([0.0, 0.0, 1.33]), 0.17, 0.17, np.array([0.0, 0.0, 1.0]), np.array([0.0, -1.0, 0.0]))
SKIRT = [(0.995, 0.116, 0.092, 0.086), (0.95, 0.133, 0.108, 0.1), (0.9, 0.148, 0.12, 0.112), (0.855, 0.156, 0.128, 0.12)]


def skirt_front(z):
    return 0.008 - np.interp(z, [s[0] for s in SKIRT[::-1]], [s[2] for s in SKIRT[::-1]])


def skirt_back(z):
    return 0.008 + np.interp(z, [s[0] for s in SKIRT[::-1]], [s[3] for s in SKIRT[::-1]])


def tabard_hold(z, x, side):
    """Shares of the pelvis and the tabard's chain at height z, the left bones where x > 0."""
    marks = [0.97, 0.908, 0.836, 0.764]
    names = ["pelvis"] + ["tabard_%s_%d" % (side, k) for k in range(3)]
    shares = np.interp(z, marks[::-1], np.arange(len(marks))[::-1].astype(float))
    lo = int(np.floor(shares))
    frac = shares - lo
    hold = {}
    left = float(np.clip(0.5 + x / 0.05, 0.0, 1.0))
    for k, w in ((lo, 1.0 - frac), (min(lo + 1, 3), frac)):
        if w <= 0:
            continue
        if k == 0:
            hold["pelvis"] = hold.get("pelvis", 0.0) + w
        else:
            for suffix, share in (("_l", left), ("_r", 1.0 - left)):
                if share > 0:
                    hold[names[k] + suffix] = hold.get(names[k] + suffix, 0.0) + w * share
    return hold


def tabard(side):
    zs = np.linspace(0.985, 0.64, 9)
    cols = 7
    grid = np.zeros((len(zs), cols, 3))
    for i, z in enumerate(zs):
        half = np.interp(z, [0.64, 0.985], [0.1, 0.082])
        if side == "front":
            y = skirt_front(max(z, 0.855)) - 0.009 - 0.05 * max(0.855 - z, 0.0)
        else:
            y = skirt_back(max(z, 0.855)) + 0.009 + 0.04 * max(0.855 - z, 0.0)
        for j in range(cols):
            x = -half + 2 * half * j / (cols - 1)
            grid[i, j] = (x, y + (0.004 * (x / half) ** 2 if side == "front" else -0.004 * (x / half) ** 2), z)
    return kit.sheet("tabard_" + side, grid, 0.006, C_TABARD if side == "front" else C_TABARD_BACK,
                     lambda i, j: tabard_hold(grid[i, j][2], grid[i, j][0], side), ink=1.0,
                     out=np.array([0.0, -1.0 if side == "front" else 1.0, 0.0]))


def ball(name, centre, r, bone, chart=C_WOOD):
    return kit.ellipsoid_piece(name, centre, (r, r, r), np.eye(3), 8, 14, chart, bone, ink=0.8)


def torso_pieces():
    out = []
    plate, _ = kit.blob("cuirass", cuirass_field, (0.0, 0.0, 1.25), (0.0, 0.0, 1.43), (0.17, 0.13, 0.17), (18, 14, 16),
                        C_CUIRASS, CUIRASS, "spine_03", ink=1.0, subdivide=1)
    out.append(plate)
    waist = [(1.06, 0.004, 0.095, 0.072, 0.068), (1.12, 0.0, 0.098, 0.074, 0.07), (1.2, 0.0, 0.102, 0.078, 0.074),
             (1.27, 0.0, 0.106, 0.082, 0.078)]
    holds = [{"spine_01": 1.0 - t, "spine_02": t} for t in np.clip((np.array([w[0] for w in waist]) - 1.1) / 0.14, 0, 1)]
    out.append(kit.tube("waist", [(0.0, y, z) for z, y, *_ in waist], [(a, b, c) for _, _, a, b, c in waist], 24, C_SKIRT,
                        holds, caps=(True, False)))
    out.append(kit.tube("hips", [(0.0, 0.01, 0.87), (0.0, 0.01, 0.94), (0.0, 0.008, 1.0)],
                        [(0.11, 0.085, 0.085), (0.115, 0.09, 0.088), (0.11, 0.088, 0.084)], 20, C_PELVIS, "pelvis"))
    out.append(kit.tube("skirt", [(0.0, 0.008, z) for z, *_ in SKIRT], [(a, b, c) for _, a, b, c in SKIRT], 32, C_SKIRT,
                        "pelvis", caps=(False, False)))
    out.append(kit.tube("belt", [(0.0, 0.008, 0.972), (0.0, 0.008, 1.004)], [(0.124, 0.1, 0.093), (0.121, 0.097, 0.09)],
                        32, C_LEATHER, "pelvis", caps=(False, False)))
    buckle = [(-0.022, -0.096, 0.976), (0.022, -0.096, 0.976), (0.022, -0.096, 1.002), (-0.022, -0.096, 1.002)]
    out.append(kit.slab("buckle", buckle, 0.006, C_BRASS, "pelvis", ink=0.8, normal=np.array([0.0, -1.0, 0.0]), bevel=0.1))
    out += [tabard("front"), tabard("back")]
    # her chest gears behind their window, and the key in her back
    for bone, r, teeth in (("gear_a", 0.021, 10), ("gear_b", 0.015, 8), ("gear_c", 0.013, 7)):
        c = J[bone][0] + np.array([0.0, -0.006, 0.0])
        out.append(kit.slab(bone, gear_outline(c, r, teeth, np.array([1.0, 0, 0]), np.array([0, 0, 1.0])), 0.004,
                            C_BRASS, bone, ink=0.6, normal=np.array([0.0, -1.0, 0.0]), bevel=0.1))
    k0 = J["key"][0]
    out.append(kit.tube("key_shaft", [k0 + (0, -0.03, 0), k0 + (0, 0.075, 0)], [0.008, 0.008], 10, C_BRASS, "key",
                        front=(0, 0, 1)))
    th = np.linspace(0, 2 * np.pi, 40, endpoint=False)
    r = 0.012 + 0.03 * np.abs(np.cos(th)) ** 0.6
    bow = [k0 + (0.0, 0.098 + 0.55 * rr * np.sin(t), rr * np.cos(t)) for t, rr in zip(th, r)]
    out.append(kit.slab("key_bow", bow, 0.008, C_BRASS, "key", ink=0.8, normal=np.array([1.0, 0.0, 0.0]), bevel=0.15))
    return out


def chain_holds(path, bones):
    """The bone each station of a path along a chain rides, the nearest segment's."""
    holds = []
    for p in path:
        best, pick = 1e9, bones[0]
        for b in bones:
            h, t = J[b]
            u = np.clip(np.dot(p - h, t - h) / max(np.dot(t - h, t - h), 1e-12), 0, 1)
            d = np.linalg.norm(p - (h + (t - h) * u))
            if d < best:
                best, pick = d, b
        holds.append(pick)
    return holds


def arm_pieces():
    left = []
    shoulder, elbow, wrist = J["upperarm_l"][0], J["lowerarm_l"][0], J["hand_l"][0]
    tilt = np.array([[np.cos(-0.35), 0, -np.sin(-0.35)], [0, 1, 0], [np.sin(-0.35), 0, np.cos(-0.35)]])
    left.append(kit.ellipsoid_piece("pauldron", shoulder + (0.03, -0.004, 0.012), (0.068, 0.078, 0.044), tilt, 10, 20,
                                    C_PAULDRON, "pauldron_l", ink=1.0))
    upper = resample([shoulder + (0.01, 0, 0), elbow], 6)
    left.append(kit.tube("upper_arm", upper, np.interp(np.linspace(0, 1, 6), [0, 1], [0.036, 0.029]), 14, C_WOOD,
                         "upperarm_l", caps=(False, False)))
    left.append(ball("elbow", elbow, 0.03, "lowerarm_l"))
    left.append(kit.ellipsoid_piece("couter", elbow + (0.004, 0.016, 0.0), (0.04, 0.03, 0.037), np.eye(3), 8, 16,
                                    C_PAULDRON, "couter_l", ink=1.0))
    fore = resample([elbow + (0.015, 0, 0), wrist], 7)
    left.append(kit.tube("forearm", fore, np.interp(np.linspace(0, 1, 7), [0, 1], [0.028, 0.021]), 14, C_WOOD,
                         "lowerarm_l", caps=(False, False)))
    brace = resample([along("lowerarm_l", 0.3), along("lowerarm_l", 0.93)], 6)
    left.append(kit.tube("vambrace", brace, np.interp(np.linspace(0, 1, 6), [0, 1], [0.034, 0.027]), 18, C_TRIM,
                         "lowerarm_l", caps=(False, False)))
    left.append(ball("wrist", wrist, 0.021, "hand_l"))
    bases = np.array([J[f + "_01_l"][0] for f in ("index", "middle", "ring", "pinky")])
    knuckles = bases.mean(0)
    palm = resample([wrist + (0.004, 0.004, 0.0), knuckles + (0.004, 0.0, 0.002)], 6)
    pw = np.interp(np.linspace(0, 1, 6), [0, 0.5, 1], [0.03, 0.04, 0.041])
    left.append(kit.tube("palm", palm, np.stack([pw, pw * 0.33, pw * 0.4], 1), 16, C_HAND, "hand_l", front=(0, 0, 1)))
    for f, r0 in (("index", 0.0085), ("middle", 0.009), ("ring", 0.0085), ("pinky", 0.0075), ("thumb", 0.0095)):
        names = [f + "_%02d_l" % k for k in (1, 2, 3)]
        tip = J[f + "_04_leaf_l"][1]
        pts = np.array([J[n][0] for n in names] + [tip])
        if f == "thumb":
            pts[0] = pts[0] + (pts[1] - pts[0]) * 0.2
        path = resample(pts, 10)
        rr = np.interp(np.linspace(0, 1, 10), [0, 0.5, 0.9, 1.0], [r0 * 1.1, r0, r0 * 0.85, r0 * 0.5])
        left.append(kit.tube(f, path, rr, 10, C_FINGER, chain_holds(path, names + [f + "_04_leaf_l"]), ink=0.8,
                             front=(0, 0, 1)))
    out = []
    for pc in left:
        out += [pc, pc.mirrored()]
    return out


def leg_pieces():
    left = []
    hip, knee, ankle = J["thigh_l"][0], J["calf_l"][0], J["foot_l"][0]
    thigh = resample([hip + (0, 0, 0.02), knee + (0, 0, 0.03)], 7)
    tr = np.interp(np.linspace(0, 1, 7), [0, 1], [0.064, 0.047])
    left.append(kit.tube("thigh", thigh, np.stack([tr, tr * 1.0, tr * 0.94], 1), 18, C_TRIM, "thigh_l", caps=(True, False)))
    left.append(ball("knee", knee, 0.042, "calf_l"))
    left.append(kit.ellipsoid_piece("poleyn", knee + (0.0, -0.032, 0.006), (0.05, 0.03, 0.056), np.eye(3), 8, 16,
                                    C_PAULDRON, "poleyn_l", ink=1.0))
    shin = resample([knee + (0, 0.001, -0.02), ankle + (0, -0.004, 0.03)], 8)
    sr = np.interp(np.linspace(0, 1, 8), [0, 0.3, 1], [0.047, 0.046, 0.034])
    back = np.interp(np.linspace(0, 1, 8), [0, 0.3, 1], [0.05, 0.056, 0.036])
    left.append(kit.tube("greave", shin, np.stack([sr, sr * 0.96, back], 1), 18, C_GREAVE, "calf_l", caps=(False, False)))
    left.append(ball("ankle", ankle, 0.03, "foot_l"))
    x = hip[0]
    stations = [(0.075, 0.045, 0.032, 0.04), (0.03, 0.06, 0.04, 0.045), (-0.04, 0.05, 0.044, 0.04),
                (-0.113, 0.035, 0.045, 0.03), (-0.175, 0.025, 0.038, 0.022), (-0.205, 0.02, 0.018, 0.012)]
    path = np.array([(x, y, z) for y, z, *_ in stations])
    radii = np.array([(a, up, z - 0.002) for (y, z, a, up) in stations])
    holds = ["foot_l" if y > -0.1 else "ball_l" for y, *_ in stations]
    left.append(kit.tube("sabaton", path, radii, 16, C_BOOT, holds, front=(0, 0, 1)))
    out = []
    for pc in left:
        out += [pc, pc.mirrored()]
    return out


def sword_pieces():
    w, tail = J["weapon_r"]
    d = kit.unit(tail - w)
    up = np.array([0.0, 0.0, 1.0])
    out = [kit.tube("grip", [w - d * 0.075, w + d * 0.045], [0.0135, 0.0135], 12, C_LEATHER, "weapon_r", front=(1, 0, 0)),
           kit.ellipsoid_piece("pommel", w - d * 0.088, (0.02, 0.017, 0.02), np.eye(3), 8, 12, C_BRASS, "weapon_r", ink=0.8),
           kit.tube("guard", [w + d * 0.05 - up * 0.095, w + d * 0.05 - up * 0.03, w + d * 0.05 + up * 0.03, w + d * 0.05 + up * 0.095],
                    [0.008, 0.011, 0.011, 0.008], 10, C_BRASS, "weapon_r", front=(1, 0, 0))]
    blade = resample([w + d * 0.055, w + d * 0.84], 9)
    across = np.interp(np.linspace(0, 1, 9), [0, 0.8, 1.0], [0.022, 0.018, 0.0005])
    thin = np.interp(np.linspace(0, 1, 9), [0, 1.0], [0.0042, 0.0012])
    out.append(kit.tube("blade", blade, np.stack([across, thin, thin], 1), 8, C_STEEL, "weapon_r", front=(1, 0, 0)))
    return out


# ---------------------------------------------------------------- the paint

def ink(region, pts, width=0.0009, taper=(0.4, 0.4), colour=P.INK, seed=None):
    pts = P.wobble(pts, width * 0.3, seed) if seed is not None else pts
    region.lay(colour, region.line(pts, width, taper))


def paint_face(cv):
    hw, hh, z0 = FACE[1], FACE[2], FACE[0][2]
    mid = 0.5 * (C_FACE[0] + C_FACE[2])
    front = cv.region((C_FACE[0], C_FACE[1], mid, C_FACE[3]), (-hw, hw), (z0 - hh, z0 + hh))
    back = cv.region((mid, C_FACE[1], C_FACE[2], C_FACE[3]), (-hw, hw), (z0 - hh, z0 + hh))
    back.lay(SKIN)
    f = front
    f.lay(SKIN)
    X, Y = f.X, f.Y
    # the fringe's shadow over the brow, ragged as its points
    jag = 0.004 * np.abs(((X * 160) % 2.0) - 1.0)
    f.shade(0.18, f.edge(FRINGE - 0.005 + jag - Y))
    for sx in (-1.0, 1.0):
        e = np.array([sx * EYE[0], EYE[1]])
        # the opening: a lid arching high toward the inner third, a flatter lower lid
        xs = np.linspace(-0.0145, 0.0145, 30)
        upper = np.array([(e[0] + sx * x, e[1] + 0.0062 * (1 - (x / 0.0145) ** 2) ** 0.8 + 0.0012 * (x / 0.0145)) for x in xs])
        lower = np.array([(e[0] + sx * x, e[1] - 0.0046 * (1 - (x / 0.0145) ** 2) ** 0.9 + 0.0008 * (x / 0.0145)) for x in xs])
        opening = np.vstack([upper, lower[::-1]])
        inside = f.polygon(opening)
        f.lay(SCLERA, inside)
        iris = f.disc(e + (0.0, -0.0004), 0.0054, (0.92, 1.0)) * inside
        f.lay(IRIS, iris)
        f.lay(IRIS_DARK, iris * f.edge(e[1] + 0.0018 - Y))
        f.lay("0f1312", f.disc(e + (0.0, 0.0002), 0.0026) * inside)
        f.lay(SKIN_SHADE, inside * f.edge(np.interp(sx * (X - e[0]), xs, upper[:, 1] - 0.0024) - Y) * 0.55, bias=0.2)
        f.lay("ffffff", f.disc(e + (sx * 0.0021, 0.0019), 0.0013) * inside, bias=1.0)
        # the lash line: heavy, thickest at the outer end, flicking up and out
        lash = np.vstack([upper[2:], [e + (sx * 0.0172, 0.0034), e + (sx * 0.0196, 0.0052)]])
        ink(f, lash, 0.0019, (0.35, 0.9), LASH)
        ink(f, [e + (sx * 0.0145, 0.0011), e + (sx * 0.019, 0.0024)], 0.0011, (1.0, 0.1), LASH)
        ink(f, lower[14:28], 0.0007, (0.1, 0.9), LASH)
        ink(f, P.curve(e + (sx * -0.009, 0.0089), e + (sx * 0.002, 0.0112), e + (sx * 0.0132, 0.0092)), 0.0006, (0.2, 0.6))
        # the brow, thin and level, a little apart from the eye
        ink(f, P.curve(e + (sx * -0.0135, 0.0188), e + (sx * 0.0, 0.0225), e + (sx * 0.016, 0.0205)), 0.0017, (0.9, 0.2), BROW)
        # the marionette's jaw: seams from the mouth's corners down to the chin's underside
        ink(f, P.curve((sx * 0.0165, 1.589), (sx * 0.0172, 1.573), (sx * 0.0162, 1.557)), 0.0008, (0.6, 0.2), WOOD_DARK)
    # the nose: one line down its shaded side and a tick under its tip
    ink(f, P.curve((-0.0032, 1.638), (-0.005, 1.627), (-0.0024, 1.6195)), 0.0009, (0.1, 0.9))
    ink(f, [(0.0016, 1.6178), (0.0056, 1.6196)], 0.0008, (0.9, 0.2))
    f.lay(SKIN_SHADE, f.polygon([(-0.0043, 1.636), (-0.006, 1.626), (-0.0024, 1.6202), (-0.0013, 1.629)]), bias=0.2)
    # a small closed mouth, the lower lip a shadow under it
    ink(f, P.curve((-0.0125, 1.5922), (-0.004, 1.5934), (0.004, 1.5934), (0.0125, 1.5918)), 0.0011, (0.3, 0.3), "4a2420")
    f.lay(SKIN_SHADE, f.disc((0.0, 1.5878), 0.005, (1.4, 0.35)), bias=0.25)


def paint_flats(cv):
    for c in range(4):
        r = cv.region((C_HAIR[0] + (C_HAIR[2] - C_HAIR[0]) * c / 4, C_HAIR[1], C_HAIR[0] + (C_HAIR[2] - C_HAIR[0]) * (c + 1) / 4, C_HAIR[3]), (0, 1), (0, 1))
        r.lay(HAIR)
        rng = np.random.default_rng(20 + c)
        for k in range(2):
            x = rng.uniform(0.25, 0.75)
            y0 = rng.uniform(0.18, 0.3)
            r.lay(HAIR_HI, r.line([(x, y0), (x + rng.uniform(-0.05, 0.05), y0 + rng.uniform(0.1, 0.18))], 0.05, (0.2, 0.9)), bias=1.0)
        r.shade(0.3, np.clip((r.Y - 0.85) * 8, 0, 1))
    r = cv.region(C_WOOD, (0, 0.2), (0, 0.4))
    r.lay(WOOD)
    rng = np.random.default_rng(3)
    for k in range(9):
        x = rng.uniform(0, 0.2)
        r.lay("b38a64", r.line(P.curve((x, 0.0), (x + rng.uniform(-0.01, 0.01), 0.2), (x + rng.uniform(-0.01, 0.01), 0.4)), 0.0012, (1, 1)))
    r = cv.region(C_LACQ, (0, 1), (0, 1))
    r.lay(LACQ)
    r = cv.region(C_BRASS, (0, 1), (0, 1))
    r.lay(BRASS)
    r.lay(BRASS_DARK, np.clip((0.3 - r.Y) * 5, 0, 1) * 0.6)
    r.lay(BRASS_HI, r.edge(np.abs(r.Y - 0.68) - 0.05), bias=1.0)
    r = cv.region(C_LEATHER, (0, 0.2), (0, 0.2))
    r.lay(LEATHER)
    for y in (0.03, 0.17):
        for x in np.arange(0.005, 0.2, 0.012):
            r.lay("8a6a4a", r.line([(x, y), (x + 0.006, y)], 0.0012, (1, 1)))
    r = cv.region(C_STEEL, (0, 1), (0, 1))
    r.lay(STEEL)
    for x in (0.0, 0.5, 1.0):
        r.lay(STEEL_DARK, r.edge(np.abs(r.X - x) - 0.035) * np.clip((0.8 - r.Y) * 6, 0, 1))
    r.lay(STEEL_HI, r.edge(np.abs(r.X - 0.32) - 0.05), bias=1.0)
    r.lay(STEEL_HI, r.edge(np.abs(r.X - 0.82) - 0.03), bias=1.0)
    r = cv.region(C_HAND, (0.12, -0.12), (0, 0.13))
    r.lay(WOOD)
    for k in range(3):
        x = -0.025 + 0.025 * k
        ink(r, [(x, 0.11), (x, 0.127)], 0.0008, (0.9, 0.2), WOOD_DARK)
    r = cv.region(C_FINGER, (0, 0.06), (0, 1))
    r.lay(WOOD)
    for t in (0.34, 0.64):
        r.lay(WOOD_DARK, r.edge(np.abs(r.Y - t) - 0.008))
    r = cv.region(C_PELVIS, (0, 1), (0, 1))
    r.lay(WOOD)


def lacquered(r, circ, length, ridge=True, highlight=0.36):
    """Lacquer down a tube: a hard highlight at one turn, its ridge in ink down the front."""
    r.lay(LACQ)
    r.lay(LACQ_HI, r.edge(np.abs(r.X - circ * (0.5 - highlight)) - circ * 0.025) * np.clip(r.Y / length * 6, 0, 1)
          * np.clip((1 - r.Y / length) * 6, 0, 1), bias=1.0)
    if ridge:
        ink(r, [(0.0, 0.0), (0.0, length)], 0.0011, (1, 1))


def brass_band(r, y0, y1, circ):
    r.lay(BRASS, r.edge(np.maximum(y0 - r.Y, r.Y - y1)))
    r.lay(BRASS_HI, r.edge(np.abs(r.Y - (y0 + (y1 - y0) * 0.7)) - (y1 - y0) * 0.12), bias=1.0)
    for y in (y0, y1):
        ink(r, [(-circ / 2, y), (circ / 2, y)], 0.0009, (1, 1))


def paint_armour(cv):
    # tubes of lacquer with brass at both ends: vambraces and cuisses
    circ, length = 0.2, 0.2
    r = cv.region(C_TRIM, (circ / 2, -circ / 2), (0, length))
    lacquered(r, circ, length)
    brass_band(r, 0.0, 0.016, circ)
    brass_band(r, length - 0.014, length, circ)
    # greaves
    circ, length = 0.3, 0.4
    r = cv.region(C_GREAVE, (circ / 2, -circ / 2), (0, length))
    lacquered(r, circ, length)
    brass_band(r, 0.0, 0.016, circ)
    brass_band(r, length - 0.022, length, circ)
    # sabatons: lames across the instep, the toe a cap
    circ, length = 0.25, 0.3
    r = cv.region(C_BOOT, (circ / 2, -circ / 2), (0, length))
    r.lay(LACQ_DARK)
    for y in (0.09, 0.13, 0.17, 0.21):
        ink(r, P.curve((-0.06, y - 0.006), (0.0, y), (0.06, y - 0.006)), 0.0011, (0.3, 0.3))
    r.lay(LACQ_HI, r.edge(np.abs(r.X + 0.02) - 0.005) * np.clip((r.Y - 0.1) * 30, 0, 1), bias=1.0)
    # domes: pauldrons, couters, poleyns: lacquer, a brass rim with rivets just above the middle
    r = cv.region(C_PAULDRON, (0, 1), (0, 1))
    r.lay(LACQ)
    r.lay(LACQ_DARK, np.clip((0.5 - r.Y) * 20, 0, 1))
    r.lay(BRASS, r.edge(np.abs(r.Y - 0.505) - 0.025))
    ink(r, [(0, 0.48), (1, 0.48)], 0.004, (1, 1))
    r.lay(LACQ_HI, r.disc((0.42, 0.8), 0.06, (1.8, 0.6)), bias=1.0)


def paint_cuirass(cv):
    hw, hh, z0 = CUIRASS[1], CUIRASS[2], CUIRASS[0][2]
    mid = 0.5 * (C_CUIRASS[0] + C_CUIRASS[2])
    for half, chart in ((1, (C_CUIRASS[0], C_CUIRASS[1], mid, C_CUIRASS[3])), (-1, (mid, C_CUIRASS[1], C_CUIRASS[2], C_CUIRASS[3]))):
        r = cv.region(chart, (-hw, hw), (z0 - hh, z0 + hh))
        X, Y = r.X, r.Y
        r.lay(LACQ)
        hem = 1.198 + 0.012 * (X / 0.12) ** 2
        r.lay(BRASS, r.edge(Y - hem))
        ink(r, [(x, 1.198 + 0.012 * (x / 0.12) ** 2) for x in np.linspace(-hw, hw, 40)], 0.0012, (1, 1))
        r.lay(BRASS, r.edge(1.452 - Y))
        ink(r, [(-hw, 1.452), (hw, 1.452)], 0.0012, (1, 1))
        if half > 0:
            # the window on her gears, ringed in brass, and the ridge down from it
            c = np.array([0.0, 1.403])
            r.lay(BRASS, r.disc(c, 0.041))
            r.lay("1a1210", r.disc(c, 0.034), bias=0.1)
            for rad in (0.034, 0.041):
                r.lay(P.INK, np.clip(r.disc(c, rad + 0.0006) - r.disc(c, rad - 0.0006), 0, 1))
            for k in range(8):
                a = 2 * np.pi * k / 8
                r.lay(BRASS_HI, r.disc(c + 0.0375 * np.array([np.cos(a), np.sin(a)]), 0.0022), bias=1.0)
            ink(r, [(0.0, 1.21), (0.0, 1.362)], 0.0011, (1, 0.4))
            for sx in (-1.0, 1.0):
                # the plate's turn under each breast, and a hard highlight on its upper slope
                ink(r, P.curve((sx * 0.012, 1.318), (sx * 0.05, 1.305), (sx * 0.09, 1.318), (sx * 0.112, 1.34)), 0.0011, (0.2, 0.9))
                r.lay(LACQ_HI, r.disc((sx * 0.07, 1.392), 0.022, (1.5, 0.45), turn=-sx * 0.5), bias=1.0)
        else:
            r.lay(BRASS, r.disc((0.0, 1.40), 0.022))
            r.lay(P.INK, np.clip(r.disc((0.0, 1.40), 0.0227) - r.disc((0.0, 1.40), 0.0213), 0, 1))
            ink(r, [(0.0, 1.21), (0.0, 1.375)], 0.0011, (1, 1))
            for sx in (-1.0, 1.0):
                ink(r, P.curve((sx * 0.03, 1.44), (sx * 0.07, 1.36), (sx * 0.075, 1.26)), 0.0009, (0.2, 0.8))


def paint_skirt(cv):
    circ, length = 0.75, 0.16
    r = cv.region(C_SKIRT, (circ / 2, -circ / 2), (0, length))
    r.lay(LACQ)
    for y in (0.055, 0.105):
        r.lay(LACQ_DARK, r.edge(np.abs(r.Y - (y - 0.006)) - 0.006), bias=0.2)
        ink(r, [(-circ / 2, y), (circ / 2, y)], 0.0012, (1, 1))
        for x in np.arange(-circ / 2 + 0.02, circ / 2, 0.06):
            r.lay(BRASS, r.disc((x, y + 0.008), 0.0035))
    for x in np.arange(-circ / 2, circ / 2, 0.125):
        ink(r, [(x, 0.0), (x, length)], 0.0009, (1, 1))
    brass_band(r, 0.0, 0.012, circ)
    r.lay(LACQ_HI, r.edge(np.abs(r.X - 0.05) - 0.008) * np.clip((r.Y - 0.11) * 40, 0, 1), bias=1.0)


def paint_tabard(cv):
    for chart, emblem in ((C_TABARD, True), (C_TABARD_BACK, False)):
        r = cv.region(chart, (0, 1), (0, 1))
        X, Y = r.X, r.Y
        r.lay(CLOTH)
        border = np.minimum(np.minimum(X, 1 - X) * 0.55, Y)
        r.lay(GOLD, r.edge(border - 0.09) * (1 - r.edge(border - 0.045)))
        ink(r, [(0.09 / 0.55, 0.09), (0.09 / 0.55, 1.0)], 0.006, (1, 1))
        ink(r, [(1 - 0.09 / 0.55, 0.09), (1 - 0.09 / 0.55, 1.0)], 0.006, (1, 1))
        ink(r, [(0.09 / 0.55, 0.09), (1 - 0.09 / 0.55, 0.09)], 0.006, (1, 1))
        for x in (0.38, 0.62):
            ink(r, P.curve((x, 0.12), (x + 0.02, 0.45), (x - 0.01, 0.7)), 0.008, (0.9, 0.1), "18302b")
        r.lay(CLOTH_DARK, np.clip((Y - 0.93) * 20, 0, 1), bias=0.2)
        if emblem:
            c = np.array([0.5, 0.6])
            ang = np.arctan2((Y - c[1]) * 1.92, X - c[0])
            rad = np.hypot(X - c[0], (Y - c[1]) * 1.92)
            teeth = 0.25 + 0.045 * (np.cos(ang * 10) > 0.2)
            r.lay(GOLD, r.edge(rad - teeth))
            r.lay(CLOTH, r.edge(rad - 0.16))
            r.lay(GOLD, r.edge(rad - 0.07))
            r.lay(P.INK, np.clip(r.edge(rad - teeth - 0.006) - r.edge(rad - teeth + 0.006), 0, 1))


def paint(path):
    cv = P.Canvas(2048, WOOD)
    paint_face(cv)
    paint_flats(cv)
    paint_armour(cv)
    paint_cuirass(cv)
    paint_skirt(cv)
    paint_tabard(cv)
    cv.save(path)
    return path


# ---------------------------------------------------------------- build

def preview(path, ob, texture, views=((0, 0), (90, 0), (180, 0), (35, -10))):
    """Workbench renders of the paint on the mesh, flat lit, side by side: her whole and her head."""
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
    for yaw, pitch in views:
        for at, scale in (((0, 0, 0.92), 2.0), ((0, -0.03, 1.65), 0.3)):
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


def rig():
    """The realistic knight's armature alone, its meshes and clips cleared away."""
    bpy.ops.import_scene.gltf(filepath=REALISTIC)
    skeleton = next(ob for ob in bpy.data.objects if ob.type == "ARMATURE")
    for ob in list(bpy.data.objects):
        if ob.type != "ARMATURE":
            bpy.data.objects.remove(ob, do_unlink=True)
    for action in list(bpy.data.actions):
        bpy.data.actions.remove(action)
    skeleton.animation_data_clear()
    for b in skeleton.data.bones:
        J[b.name] = (np.array(skeleton.matrix_world @ b.head_local), np.array(skeleton.matrix_world @ b.tail_local))
    return skeleton


def main():
    t0 = time.time()
    bl.reset_scene()
    out = os.path.abspath(opt("--out", os.path.join(ROOT, "dev", "styles", "anime", "csm", "models", "knight.glb")))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    skeleton = rig()
    print("RIG %d bones t=%.1fs" % (len(J), time.time() - t0))
    texture = paint(os.path.join(os.path.dirname(out), "knight_paint.png"))
    print("PAINTED t=%.1fs" % (time.time() - t0))
    pieces = head_pieces() + torso_pieces() + arm_pieces() + leg_pieces() + sword_pieces()
    body = kit.build("Knight", pieces, list(J), material="knight_paint")
    print("MESH Knight: %d triangles, %d points  t=%.1fs" % (kit.triangles(body), len(body.data.vertices), time.time() - t0))
    if opt("--shots"):
        preview(os.path.join(os.path.abspath(opt("--shots")), "knight_preview.png"), body, texture)
    caster = kit.reduce(body, "KnightShadow", SHADOW)
    print("MESH KnightShadow: %d triangles" % kit.triangles(caster))
    for ob in (body, caster):
        ob.parent = skeleton
        ob.matrix_parent_inverse = skeleton.matrix_world.inverted()
        ob.modifiers.new("rig", "ARMATURE").object = skeleton
        ob.data.materials[0].use_nodes = False
    bl.export_glb(out, [skeleton, body, caster], active=skeleton, export_animations=False, export_skins=True,
                  export_tangents=False)
    print("DONE t=%.1fs" % (time.time() - t0))


main()
