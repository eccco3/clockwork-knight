"""The siege's grinner drawn as the show draws its lesser curses: sickly grey-green, pot-bellied and hunched on the
realistic grinner's rig, a head too wide for it split by a grin of square human teeth in bared gums, six lidless
eyes of six sizes that neither match nor agree, a second mouth standing upright in its belly, lank hair, long arms
ending in stained bony hands, a ragged black wrap. Every part is a clean shape for the outline; the face is
drawing; eyes, teeth and gums are wet and take a hard streak of light.
"""
import numpy as np
from . import kit
from .kit import V, FACE, INK, tube, ball, surf, both, Canvas, linear

SKIN = linear((0.80, 0.83, 0.70))
SKIN_LOW = linear((0.64, 0.69, 0.57))
STAIN = linear((0.30, 0.25, 0.36))
GUM = linear((0.62, 0.10, 0.14))
MAW = linear((0.10, 0.015, 0.04))
TOOTH = linear((0.97, 0.94, 0.82))
EYE = linear((1.0, 0.97, 0.80))
SOCKET = linear((0.20, 0.10, 0.22))
IRIS = linear((0.55, 0.07, 0.07))
VEIN = linear((0.72, 0.12, 0.12))
BLACK = linear((0.03, 0.025, 0.05))
CLOTH = linear((0.09, 0.08, 0.13))
ROPE = linear((0.66, 0.47, 0.20))
NAIL = linear((0.16, 0.13, 0.22))
HAIR = linear((0.06, 0.06, 0.10))

HEAD = V(0.0, -0.055, 1.105)
HEAD_R = V(0.168, 0.135, 0.122)
GRIN = 0.142              # half its width
# Each eye: across, up, radius, and where it looks, in radii.
EYES = ((0.078, 1.158, 0.037, (-0.30, -0.12)), (-0.070, 1.150, 0.030, (0.18, 0.26)), (-0.012, 1.203, 0.019, (0.05, -0.30)),
        (0.140, 1.166, 0.015, (0.35, 0.10)), (-0.128, 1.190, 0.012, (-0.20, -0.25)), (0.034, 1.236, 0.010, (0.0, 0.3)))
TEETH = 11


def joints(rig):
    return {bone.name: np.array(bone.head_local) for bone in rig.data.bones} | \
        {bone.name + ".tail": np.array(bone.tail_local) for bone in rig.data.bones}


def grin_edges(x):
    k = (x / GRIN) ** 2
    return 1.074 + 0.050 * k, 1.022 + 0.094 * k


def mouth(d, face):
    xs = np.linspace(-GRIN, GRIN, 25)
    upper, lower = grin_edges(xs)
    gum = np.minimum(0.006, (upper - lower) * 0.14)
    parts = [face.band(np.stack([xs, upper], 1), np.stack([xs, lower], 1), 1, col=MAW, kind=INK)]
    if d < 0.3:
        return parts + [face.band(np.stack([xs, upper - 0.004], 1), np.stack([xs, lower + 0.004], 1), 2, col=TOOTH, kind=FACE)]
    parts.append(face.band(np.stack([xs, upper - 0.0008], 1), np.stack([xs, upper - gum], 1), 2, rows=1, col=GUM, kind=INK))
    parts.append(face.band(np.stack([xs, lower + gum * 0.8], 1), np.stack([xs, lower + 0.0008], 1), 2, rows=1, col=GUM, kind=INK))
    edges = np.linspace(-GRIN * 0.985, GRIN * 0.985, TEETH + 1)
    for k in range(TEETH):
        a, b = edges[k] + 0.0013, edges[k + 1] - 0.0013
        x = np.array([a, a + 0.001, (a + b) * 0.5, b - 0.001, b])
        top, low = grin_edges(x)
        deep = (top - low) * 0.5
        thin = np.minimum(0.0055, (top - low) * 0.12)
        over = top - np.array([thin[0], deep[1] - 0.0022, deep[2] - 0.0008, deep[3] - 0.0022, thin[4]])
        under = low + np.array([thin[0] * 0.8, deep[1] - 0.003, deep[2] - 0.0018, deep[3] - 0.003, thin[4] * 0.8])
        parts.append(face.shape(np.stack([x, over], 1), 3, col=TOOTH, kind=FACE))
        parts.append(face.shape(np.stack([x, under], 1)[::-1], 3, col=TOOTH * 0.90, kind=FACE))
    if d >= 0.5:
        parts.append(face.stroke(np.stack([xs, upper + 0.002], 1), [0.002, 0.007, 0.010, 0.007, 0.002], 4))
        parts.append(face.stroke(np.stack([xs, lower - 0.002], 1), [0.002, 0.006, 0.011, 0.006, 0.002], 4))
        for side in (-1, 1):
            at = np.array([side * (GRIN - 0.004), grin_edges(GRIN)[0] - 0.004])
            for reach, lift in ((0.022, 0.014), (0.026, 0.002), (0.018, -0.012)):
                parts.append(face.stroke([at + [side * 0.004, lift * 0.4], at + [side * reach, lift * 1.6]], [0.004, 0.0012], 4, steps=1))
            parts.append(face.stroke([[side * 0.011, 1.118], [side * 0.017, 1.103]], [0.006, 0.002], 4, steps=1))
    return parts


def eye(d, face, x, z, r, gaze):
    spot = face.lay([[x, z]], [], 0).v[0]
    out = kit.unit((spot - HEAD) / HEAD_R ** 2)
    segs = (max(8, round(16 * d)), max(5, round(10 * d)))
    parts = [ball(V(0, 0, 0), (r * 1.36, r * 1.36, r * 0.42), segs, w="head", col=SOCKET, line=0.7)
             .turned(kit.facing(out)).moved(spot - out * r * 0.08)]
    centre = spot - out * r * 0.22
    globe = ball(centre, r, segs, w="head", col=EYE, kind=FACE, line=0.6)
    parts.append(globe)
    look = Canvas([globe], centre + out * 0.3, np.cross(V(0, 0, 1), out), V(0, 0, 1), -out, w="head")
    gaze = np.array(gaze) * r
    if d >= 0.5:
        parts.append(look.disc(gaze, r * 0.24, 1, 12, col=IRIS, kind=INK))
        for turn in np.radians((25, 95, 160, 215, 290, 335)):
            way = np.array([np.cos(turn), np.sin(turn)])
            bend = np.array([-way[1], way[0]]) * r * 0.08
            parts.append(look.stroke([way * r * 0.86, way * r * 0.62 + bend, way * r * 0.42], [0.0022, 0.0012, 0.0004], 1,
                                     col=VEIN, steps=2))
    parts.append(look.disc(gaze, r * 0.115, 2, 8, col=BLACK, kind=INK))
    if d >= 0.5:
        for turn in np.radians((20, 55, 125, 160)):
            way = np.array([np.cos(turn), np.sin(turn)])
            parts.append(face.stroke([[x, z] + way * r * 1.55, [x, z] + way * r * 2.05], [0.0035, 0.001], 4, steps=1))
    return parts


def hair(d):
    rng = np.random.default_rng(4)
    count = 13 if d >= 0.5 else 6
    parts = []
    for k in range(count):
        turn = np.radians(-125 + 250 * k / (count - 1) + rng.uniform(-6, 6))
        s, c = np.sin(turn), np.cos(turn)
        drop = rng.uniform(0.10, 0.26)
        strand = [HEAD + V(s * 0.05, 0.02 + c * 0.05, 0.119), HEAD + V(s * 0.125, 0.012 + c * 0.105, 0.088),
                  HEAD + V(s * 0.178, 0.01 + c * 0.150, 0.0), HEAD + V(s * 0.186, 0.02 + c * 0.165, -drop)]
        wide = rng.uniform(0.010, 0.018) * (1.0 if d >= 0.5 else 1.8)
        parts.append(tube(kit.resample(strand, 3), np.linspace(1, 0.12, 10)[:, None] * V(wide, 0.005),
                          max(4, round(5 * d)), up=(s, c, 0.4), w="head", col=HAIR, line=0.75))
    return parts


def head(d):
    skull = ball(HEAD, HEAD_R, (max(10, round(22 * d)), max(6, round(14 * d))), w="head", col=SKIN,
                 shape=lambda p: 1.0 + 0.10 * np.maximum(-p[:, 2], 0.0) * (1.0 - p[:, 1] ** 2) - 0.05 * np.maximum(p[:, 2], 0.0))
    skull.painted(SKIN_LOW, lambda p: p[:, 2] < 1.02)
    face = Canvas([skull], (0, -0.4, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0), w="head")
    parts = [skull] + mouth(d, face)
    if d >= 0.5:
        for k, z in enumerate((1.202, 1.189)):
            parts.append(face.stroke([[0.035 + 0.02 * k, z - 0.012 * k], [0.075, z - 0.004], [0.12, z - 0.02]], [0.001, 0.003, 0.001], 4))
    for x, z, r, gaze in EYES:
        parts += eye(d, face, x, z, r, gaze)
    for side in (-1, 1):
        at = HEAD + V(side * 0.165, 0.02, 0.005)
        parts.append(ball(at, (0.016, 0.034, 0.046), (8, 6), w="head", col=SKIN_LOW).turned(kit.rot((0, 0, 1), side * 25), at))
    return parts + (hair(d) if d >= 0.3 else [])


def torso(d, J):
    spine = [V(0, 0.03, 0.535), V(0, 0.02, 0.60), V(0, -0.012, 0.70), V(0, 0.008, 0.80), V(0, 0.03, 0.90),
             V(0, 0.025, 0.975), V(0, 0.0, 1.035), V(0, -0.025, 1.085)]
    radii = [(0.080, 0.070), (0.128, 0.108), (0.158, 0.150), (0.140, 0.130), (0.128, 0.115), (0.118, 0.098),
             (0.085, 0.078), (0.070, 0.066)]
    line = kit.resample(spine, 3 if d >= 0.5 else 2 if d >= 0.3 else 1)
    r = np.stack([np.interp(np.linspace(0, 1, len(line)), np.linspace(0, 1, len(radii)), np.array(radii)[:, k]) for k in (0, 1)], 1)
    trunk = tube(line, r, max(8, round(20 * d)), caps=(0.5, None), col=SKIN, soft=0.12,
                 chain=[("hips", 0.0), ("spine", 0.36), ("chest", 0.60), ("neck", 0.82), ("head", 0.97)])
    trunk.painted(SKIN_LOW, lambda p: (p[:, 2] < 0.80) & (p[:, 1] > -0.02))
    parts = [trunk]
    if d >= 0.5:
        front = Canvas([trunk], (0, -0.5, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0), w="spine")
        parts.append(front.stroke([[-0.012, 0.712], [0.0, 0.704], [0.012, 0.712]], [0.002, 0.006, 0.002], 2))
        parts.append(front.stroke([[-0.085, 0.640], [0.0, 0.618], [0.085, 0.640]], [0.001, 0.004, 0.001], 2))
        front.w = "chest"
        for side in (-1, 1):
            for k in range(3):
                z = 0.895 - 0.035 * k
                parts.append(front.stroke([[side * 0.035, z - 0.006], [side * (0.075 + 0.008 * k), z + 0.004]], [0.0015, 0.0045], 2, steps=1))
            parts.append(front.stroke([[side * 0.018, 0.972], [side * 0.060, 0.985], [side * 0.098, 0.978]], [0.001, 0.004, 0.001], 2))
    if d >= 0.5:
        parts += belly(Canvas([trunk], (0, -0.5, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0), w="spine"))
    if d >= 0.3:
        for z, y, bone in ((0.80, 0.136, "spine"), (0.86, 0.143, "chest"), (0.92, 0.140, "chest"), (0.975, 0.118, "chest")):
            parts.append(ball(V(0, y, z), (0.017, 0.016, 0.022), (8, 5), w=bone, col=SKIN_LOW, line=0.7))
    hem = max(12, round(28 * d))

    def wrap(u, t):
        turn = 2 * np.pi * u
        jag = abs(((u * hem / 2.0) % 1.0) - 0.5) * 2.0
        z = 0.672 - t * (0.165 + 0.055 * jag)
        wide = np.interp(z, [0.45, 0.60, 0.70], [0.150, 0.150, 0.166]) * (1.0 + 0.10 * t)
        deep = np.interp(z, [0.45, 0.60, 0.70], [0.130, 0.128, 0.158]) * (1.0 + 0.10 * t)
        return V(np.sin(turn) * wide, 0.012 - np.cos(turn) * deep - 0.012 * (1 - t), z)

    parts.append(surf(wrap, hem, 4 if d >= 0.5 else 3, closed=True, flip=True, w="hips", col=CLOTH, bias=-0.15))
    turn = np.linspace(0, 2 * np.pi, max(10, round(20 * d)) + 1)
    belt = np.stack([np.sin(turn) * 0.168, -0.004 - np.cos(turn) * 0.160, np.full_like(turn, 0.668) + 0.008 * np.sin(turn * 2)], 1)
    parts.append(tube(belt, [0.011] * len(belt), max(4, round(6 * d)), up=(0, 0, 1), caps=(None, None), w="hips", col=ROPE, line=0.6))
    if d >= 0.5:
        parts.append(tube([V(0.05, -0.165, 0.665), V(0.062, -0.185, 0.61), V(0.058, -0.180, 0.53)], [0.010, 0.009, 0.004], 5,
                          up=(1, 0, 0), w="hips", col=ROPE, line=0.6))
    return parts


def belly(front):
    """A second mouth, upright in the belly: a slit of dark maw edged with gums and teeth meeting across it."""
    zs = np.linspace(0.725, 0.815, 13)
    half = 0.026 * np.sin(np.pi * (zs - zs[0]) / (zs[-1] - zs[0])) ** 0.7 + 0.0008
    parts = [front.band(np.stack([-half, zs], 1), np.stack([half, zs], 1), 3, rows=1, col=MAW, kind=INK)]
    for side in (-1, 1):
        outer, inner = np.stack([side * half, zs], 1), np.stack([side * half * 0.62, zs], 1)
        parts.append(front.band(*((outer, inner) if side < 0 else (inner, outer)), 4, rows=1, col=GUM, kind=INK))
        for k in range(1, 12, 2):
            low, tip, high = [side * half[k - 1] * 0.7, zs[k - 1]], [side * half[k] * 0.08, zs[k]], [side * half[k + 1] * 0.7, zs[k + 1]]
            parts.append(front.shape([low, tip, high] if side < 0 else [low, high, tip], 5, col=TOOTH, kind=FACE))
        parts.append(front.stroke(np.stack([side * (half + 0.0015), zs], 1), [0.001, 0.0045, 0.0055, 0.0045, 0.001], 6))
    return parts


def arm(d, J):
    sides = max(5, round(12 * d))
    sh, el, wr, kn = J["upperarm_l"], J["forearm_l"], J["hand_l"], J["hand_l.tail"]
    line = [V(0.070, 0.012, 0.972), sh + V(0.004, 0, 0.012), (sh + el) * 0.5 + V(0.006, 0.006, 0), el + V(0.004, 0.006, 0),
            (el + wr) * 0.5 + V(0.004, 0.004, 0), wr]
    parts = [tube(line, [0.060, 0.050, 0.031, 0.036, 0.027, 0.023], sides, up=(0, -1, 0), caps=(0.4, 0.3), col=SKIN,
                  chain=[("chest", 0.0), ("upperarm_l", 1), ("forearm_l", 3), ("hand_l", 5)], soft=0.06)
             .painted(STAIN, lambda p: p[:, 2] < (el[2] + wr[2]) * 0.5 - 0.02)]
    ahead = kit.unit(kn - wr)
    parts.append(tube([wr - ahead * 0.012, wr + ahead * 0.035, kn + ahead * 0.010], [(0.020, 0.026), (0.019, 0.044), (0.017, 0.046)],
                      max(5, round(10 * d)), up=(0, -1, 0), caps=(0.4, 0.4), w="hand_l", col=STAIN))
    if d < 0.3:
        tip = J["middle_3_l.tail"]
        parts.append(tube([kn, (kn + tip) * 0.5, tip + kit.unit(tip - kn) * 0.03], [(0.016, 0.042), (0.014, 0.036), (0.006, 0.014)],
                          5, up=(0, -1, 0), w="middle_1_l", col=STAIN))
        return parts
    for name in ("pinky", "ring", "middle", "index", "thumb"):
        bones = ["%s_%d_l" % (name, k) for k in range(1, 3 if name == "thumb" else 4)]
        line = [J[b] for b in bones] + [J[bones[-1] + ".tail"]]
        tipward = kit.unit(line[-1] - line[-2])
        thick = 0.0125 if name != "pinky" else 0.0105
        parts.append(tube(line, list(np.linspace(thick, thick * 0.78, len(line))), max(4, round(7 * d)), up=(1, 0, 0),
                          caps=(0.5, None), col=STAIN, chain=[(b, k) for k, b in enumerate(bones)], soft=0.1, line=0.8))
        parts.append(tube([line[-1] - tipward * 0.004, line[-1] + tipward * 0.016, line[-1] + tipward * 0.040],
                          [thick * 0.80, thick * 0.62, 0.0012], max(4, round(6 * d)), up=(1, 0, 0), caps=(None, None),
                          w=bones[-1], col=NAIL, line=0.8))
    return parts


def leg(d, J):
    sides = max(5, round(12 * d))
    hip, knee, ankle, ball_, toe = J["thigh_l"], J["shin_l"], J["foot_l"], J["toe_l"], J["toe_l.tail"]
    line = [hip + V(0.004, 0, 0.03), (hip + knee) * 0.5 + V(0.01, 0.01, 0), knee, (knee + ankle) * 0.5 + V(0, 0.012, 0), ankle]
    parts = [tube(line, [0.078, 0.060, 0.044, 0.036, 0.027], sides, up=(0, -1, 0), caps=(0.4, 0.3), col=SKIN_LOW,
                  chain=[("hips", 0.0), ("thigh_l", 0.06), ("shin_l", 2), ("foot_l", 4)], soft=0.07)
             .painted(STAIN, lambda p: p[:, 2] < 0.20)]
    ahead = kit.unit((toe - ankle) * V(1, 1, 0))
    across = np.cross(V(0, 0, 1), ahead)
    parts.append(tube([ankle + V(0, 0.02, -0.02), ankle - V(0, 0, 0.03) + ahead * 0.04, ball_ + V(0, 0, 0.012)],
                      [(0.028, 0.030), (0.040, 0.024), (0.052, 0.018)], max(5, round(10 * d)), up=(0, 0, 1),
                      caps=(0.5, 0.3), col=STAIN, chain=[("foot_l", 0.0), ("toe_l", 0.9)]))
    if d >= 0.3:
        for k in (-1, 0, 1):
            way = kit.unit(ahead + across * 0.45 * k)
            root = ball_ + across * 0.030 * k + V(0, 0, 0.008)
            parts.append(tube([root, root + way * 0.045, root + way * 0.062], [(0.016, 0.013), (0.014, 0.011), (0.008, 0.006)],
                              max(4, round(6 * d)), up=(0, 0, 1), caps=(None, None), w="toe_l", col=STAIN, line=0.8))
            parts.append(tube([root + way * 0.058, root + way * 0.078, root + way * 0.098 - V(0, 0, 0.008)],
                              [0.008, 0.006, 0.001], 4, up=(0, 0, 1), caps=(None, None), w="toe_l", col=NAIL, line=0.8))
    return parts


def build(d, J):
    parts = head(d) + torso(d, J)
    for part in arm(d, J) + leg(d, J):
        parts += both(part)
    for part in parts:
        for col, shine in ((EYE, 1.0), (TOOTH, 0.7), (TOOTH * 0.90, 0.7), (GUM, 1.0), (NAIL, 0.8)):
            part.shine[np.all(np.isclose(part.col, col), axis=1)] = shine
    return parts
