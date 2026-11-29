"""The clockwork knight drawn as the show draws its sorcerers, on her own rig: lean, long-legged, a little over
seven heads tall, and still a wooden doll: a face of honey-coloured wood, ball joints at elbow, wrist, knee and
ankle, her armour dark red-brown lacquer cut like a high-collared uniform, brass at its edges, her heart's gears on
her chest, her winding key, her teal tabard. Her round helm keeps its brass crest over a bob of black lacquer, as a
kokeshi's hair is painted, and her face is drawing: narrow eyes under a heavy lash line, small teal irises ringed in
brass, thin angled brows, a tick for a nose, hatching on the cheekbones. Lacquer, brass and steel take a hard streak
of light.
"""
import numpy as np
from . import kit
from .kit import V, CEL, FACE, INK, GLOW, tube, ball, surf, loft, lathe, both, Canvas, linear

SKIN = linear((0.95, 0.76, 0.54))
SHADOW = linear((0.74, 0.47, 0.36))
BLUSH = linear((0.93, 0.50, 0.40))
HAIR = linear((0.10, 0.09, 0.15))
DARK = linear((0.34, 0.15, 0.12))
CLOTH = linear((0.08, 0.24, 0.25))
BRASS = linear((0.95, 0.70, 0.26))
TEAL = linear((0.10, 0.44, 0.42))
TRIM = linear((0.80, 0.82, 0.60))
STEEL = linear((0.84, 0.90, 0.98))
LEATHER = linear((0.36, 0.20, 0.15))
WHITE = linear((0.95, 0.97, 1.0))
IRIS = linear((0.10, 0.55, 0.50))
BLACK = linear((0.03, 0.025, 0.05))
DEEP = -0.75              # dark lacquer and cloth lean this far into shade: black with planes of light
BIG = 1.07
EYE = V(0.0365, 1.6505)   # the left eye's middle on her face, across and up


def head(d):
    sides = max(12, round(28 * d))
    skull = loft([(1.538, -0.062, 0.012, 0.016), (1.554, -0.047, 0.034, 0.046), (1.583, -0.029, 0.060, 0.066),
                  (1.620, -0.014, 0.082, 0.077), (1.655, -0.008, 0.092, 0.084), (1.700, -0.004, 0.097, 0.087),
                  (1.740, 0.0, 0.088, 0.078), (1.770, 0.002, 0.060, 0.052), (1.784, 0.002, 0.024, 0.020)],
                 sides, 3 if d >= 0.5 else 1, square=2.25, w="Head", col=SKIN, kind=FACE)
    skull.painted(bias=-1.0, where=lambda p: (p[:, 2] < 1.560) & (p[:, 1] > -0.045))
    parts = [skull]
    parts.append(tube([V(0, 0.012, 1.455), V(0, 0.004, 1.52), V(0, -0.006, 1.575)], [0.040, 0.035, 0.036], max(8, round(14 * d)),
                      caps=(None, None), col=SKIN, kind=FACE, bias=-1.0, chain=[("neck_01", 0.0), ("Head", 0.8)]))
    if d < 0.5:
        return grown(parts + hair(d) + helm(d))
    parts.append(ball(V(0, -0.1005, 1.620), (0.0050, 0.011, 0.012), (8, 6), w="Head", col=SKIN, kind=FACE, line=0.0))
    face = Canvas([skull], (0, -0.4, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0), w="Head")
    fringe = [[-0.086, 1.716], [-0.074, 1.686], [-0.060, 1.698], [-0.047, 1.680], [-0.034, 1.696], [-0.021, 1.680], [-0.008, 1.696],
              [0.005, 1.681], [0.018, 1.697], [0.031, 1.682], [0.045, 1.698], [0.058, 1.684], [0.072, 1.698], [0.086, 1.716]]
    parts.append(face.shape(fringe, 1, col=SHADOW, kind=FACE))
    parts.append(face.shape([[0.0005, 1.632], [0.0075, 1.611], [-0.0005, 1.609]], 1, col=SHADOW, kind=FACE))
    parts.append(face.stroke([[0.0085, 1.6085], [0.003, 1.6065], [-0.002, 1.6075]], [0.0006, 0.0016, 0.0005], 2))
    parts.append(face.stroke([[-0.0165, 1.5880], [-0.005, 1.5858], [0.006, 1.5860], [0.0170, 1.5890]], [0.0006, 0.0020, 0.0020, 0.0006], 2))
    parts.append(face.stroke([[-0.0055, 1.5780], [0.0, 1.5773], [0.0055, 1.5780]], [0.0004, 0.0013, 0.0004], 2, col=SHADOW))
    for side in (-1, 1):
        m = np.array([side, 1.0])
        e = EYE * m
        white = np.array([[-0.0195, -0.0030], [-0.0105, 0.0048], [0.0015, 0.0074], [0.0135, 0.0056], [0.0200, 0.0018],
                          [0.0120, -0.0046], [0.0000, -0.0060], [-0.0115, -0.0050]]) * m + e
        parts.append(face.shape(white if side > 0 else white[::-1], 1, col=WHITE, kind=FACE))
        bone = "eye_l" if side > 0 else "eye_r"
        at = e + [0.0, 0.0022]
        parts.append(face.disc(at, 0.0066, 2, 14, col=BRASS, kind=INK, w=bone))
        parts.append(face.disc(at, 0.0054, 3, 14, col=IRIS, kind=INK, w=bone))
        parts.append(face.disc(at, 0.0024, 4, 10, col=BLACK, kind=INK, w=bone))
        parts.append(face.disc(at + [-0.0026, 0.0018], 0.0014, 5, 8, col=WHITE, kind=GLOW, w=bone))
        lid = np.array([[-0.0205, -0.0040], [-0.0110, 0.0058], [0.0015, 0.0086], [0.0140, 0.0068], [0.0210, 0.0028],
                        [0.0262, 0.0066]]) * m + e
        parts.append(face.stroke(lid, [0.0010, 0.0030, 0.0042, 0.0046, 0.0036, 0.0006], 6))
        parts.append(face.stroke(np.array([[0.0150, 0.0080], [0.0215, 0.0118]]) * m + e, [0.0020, 0.0004], 6, steps=1))
        parts.append(face.stroke(np.array([[0.0200, 0.0006], [0.0125, -0.0054], [0.0020, -0.0068]]) * m + e, [0.0012, 0.0008, 0.0003], 6))
        parts.append(face.stroke(np.array([[-0.0120, 0.0108], [0.0010, 0.0132], [0.0150, 0.0114]]) * m + e, [0.0003, 0.0009, 0.0003], 6))
        brow = np.array([[-0.0235, 0.0165], [-0.0060, 0.0238], [0.0130, 0.0258], [0.0265, 0.0215]]) * m + e
        parts.append(face.stroke(brow, [0.0034, 0.0030, 0.0020, 0.0005], 6, col=HAIR * 0.5))
        for k in range(3):
            tick = np.array([[0.0090 + 0.0055 * k, -0.0235 - 0.0012 * k], [0.0135 + 0.0055 * k, -0.0165 - 0.0012 * k]]) * m + e
            parts.append(face.stroke(tick, [0.0010, 0.0004], 2, col=BLUSH * 0.75, steps=1))
        parts.append(ball(V(side * 0.0835, 0.004, 1.640), (0.008, 0.016, 0.024), (8, 6), w="Head", col=SKIN, kind=FACE, line=0.7))
    return grown(parts + hair(d) + helm(d))


def grown(parts):
    """Her head a little larger than her rig's, as the show draws heads."""
    for part in parts:
        part.turned(np.eye(3) * BIG, (0, 0.0, 1.545))
    return parts


def hair(d):
    parts = []
    sides = max(4, round(6 * d))
    tips = ((-0.076, 1.684, 0.8), (-0.058, 1.676, 0.9), (-0.040, 1.682, 0.8), (-0.024, 1.674, 0.9), (-0.006, 1.684, 0.8),
            (0.010, 1.676, 0.9), (0.027, 1.683, 0.8), (0.044, 1.676, 0.9), (0.060, 1.684, 0.8), (0.076, 1.680, 0.8))
    for x, z, wide in tips if d >= 0.5 else ():
        y0 = -0.094 + 0.035 * (x / 0.087) ** 2
        lock = [V(x * 0.80, y0 + 0.012, 1.724), V(x * 0.95, y0 - 0.006, 1.700), V(x, y0 - 0.006 + 0.006 * abs(x) / 0.07, z)]
        parts.append(tube(kit.resample(lock, 2), np.array([[0.013, 0.005], [0.014, 0.005], [0.012, 0.004], [0.008, 0.003],
                     [0.001, 0.001]]) * [wide, 1.0], sides, up=(0, -1, 0.2), w="Head", col=HAIR, bias=DEEP, line=0.8))
    for side in (-1, 1):
        lock = [V(side * 0.084, -0.030, 1.700), V(side * 0.092, -0.046, 1.640), V(side * 0.090, -0.050, 1.585),
                V(side * 0.078, -0.056, 1.548)]
        parts.append(tube(kit.resample(lock, 2), np.array([[0.014, 0.024], [0.015, 0.027], [0.015, 0.028], [0.014, 0.026],
                     [0.012, 0.022], [0.009, 0.016], [0.002, 0.003]]), max(5, round(8 * d)), up=(0, -1, 0), w="Head", col=HAIR,
                          bias=DEEP, line=0.9))

    def nape(u, t):
        turn = np.radians(-112 + 224 * u)
        z = 1.71 - t * (0.160 + 0.012 * np.cos(turn * 5.0))
        r = 1.02 + 0.10 * t
        return V(np.sin(turn) * 0.090 * r, 0.004 + np.cos(turn) * 0.100 * r, z)

    parts.append(surf(nape, max(9, round(18 * d)), 4, w="Head", col=HAIR, bias=DEEP, line=0.9))
    return parts


def helm(d):
    sides = max(14, round(30 * d))

    def brim(turn):
        front = 0.5 + 0.5 * np.cos(turn)
        return 1.596 + 0.118 * front ** 1.6 + 0.012 * np.cos(turn * 2.0)

    def dome(u, t):
        turn = 2 * np.pi * u
        low = brim(turn)
        flare = 1.0 + 0.16 * (1 - t) ** 3 * (0.5 - 0.5 * np.cos(turn)) ** 2
        rise = np.sin(t * np.pi * 0.5)
        z = low + (1.806 - low) * rise
        r = np.cos(t * np.pi * 0.5) ** 0.75 * flare
        return V(np.sin(turn) * 0.0965 * r, 0.004 - np.cos(turn) * 0.1090 * r, z)

    shell = surf(dome, sides, max(5, round(10 * d)), closed=True, w="Head", col=DARK, bias=DEEP)
    parts = [shell]
    turn = np.linspace(0, 2 * np.pi, sides + 1)
    rim = np.array([dome(t / (2 * np.pi), 0.0) for t in turn])
    parts.append(tube(rim, [0.0052] * len(rim), max(4, round(6 * d)), up=(0, 0, 1), caps=(None, None), w="Head", col=BRASS, line=0.6))
    crest = np.array([dome(0.0 if t <= 1 else 0.5, t if t <= 1 else 2 - t) for t in np.linspace(0.04, 1.80, 15)]) * V(0, 1.035, 1.004)
    parts.append(tube(crest, [(0.006, 0.010)] * len(crest), max(4, round(6 * d)), up=(0, 0, 1), w="Head", col=BRASS, line=0.6))
    if d >= 0.5:
        for side in (-1, 1):
            parts.append(gear(V(side * 0.0985, 0.010, 1.690), V(side, 0, 0.15), 0.021, 8, "Head"))
    return parts


def gear(at, out, r, teeth, bone, col=BRASS, thick=0.006):
    """A toothed wheel lying flat, its face looking along `out`."""
    turn = np.linspace(0, 2 * np.pi, teeth * 4, endpoint=False)
    reach = np.where((np.arange(teeth * 4) % 4) < 2, r, r * 0.74)
    basis = kit.facing(out)
    rim = np.stack([np.cos(turn) * reach, np.sin(turn) * reach, np.zeros_like(turn)], 1)
    count = len(rim)
    v = np.vstack([rim + [0, 0, thick], rim, [[0, 0, thick]]])
    faces = [(2 * count, k, (k + 1) % count) for k in range(count)]
    faces += [(k, count + k, count + (k + 1) % count, (k + 1) % count) for k in range(count)]
    n = np.vstack([np.tile([0, 0, 1.0], (count, 1)), kit.unit(rim), [[0, 0, 1.0]]])
    part = kit.Part(v, faces, n, col=col, w=bone, line=0.6)
    part.col[2 * count] = col * 0.45
    return part.turned(basis).moved(at)


def torso(d):
    sides = max(10, round(24 * d))
    spine = [V(0, 0.030, 0.905), V(0, 0.026, 0.975), V(0, 0.020, 1.055), V(0, 0.012, 1.165), V(0, 0.006, 1.290),
             V(0, 0.000, 1.385), V(0, 0.010, 1.452), V(0, 0.012, 1.492)]
    radii = [(0.100, 0.082), (0.118, 0.094), (0.106, 0.084), (0.090, 0.074), (0.122, 0.094), (0.140, 0.104),
             (0.126, 0.086), (0.060, 0.052)]
    line = kit.resample(spine, 3 if d >= 0.5 else 1)
    r = np.stack([np.interp(np.linspace(0, 1, len(line)), np.linspace(0, 1, len(radii)), np.array(radii)[:, k]) for k in (0, 1)], 1)
    trunk = tube(line, r, sides, caps=(0.4, None), col=DARK, bias=DEEP, soft=0.03,
                 chain=[("pelvis", 0.0), ("spine_01", 0.25), ("spine_02", 0.46), ("spine_03", 0.68)])
    parts = [trunk]
    for z, wide, deep, bone in ((1.050, 0.110, 0.088, "pelvis"), (1.172, 0.094, 0.078, "spine_01"), (1.300, 0.128, 0.098, "spine_02")):
        ring = np.linspace(0, 2 * np.pi, sides + 1)
        loop = np.stack([np.sin(ring) * wide, 0.016 - np.cos(ring) * deep, np.full_like(ring, z)], 1)
        parts.append(tube(loop, [(0.004, 0.011) if z > 1.06 else (0.005, 0.020)] * len(loop), max(4, round(6 * d)), up=(0, 0, 1),
                          caps=(None, None), w=bone, col=BRASS if z > 1.06 else LEATHER, line=0.6))

    def collar(u, t):
        turn = 2 * np.pi * u
        open_ = np.exp(-(np.sin(turn * 0.5) / 0.20) ** 2)
        z = 1.448 + t * (0.094 - 0.050 * open_)
        r = 1.0 - 0.36 * t + 0.10 * t * t + 0.05 * open_ * t
        return V(np.sin(turn) * 0.088 * r, 0.012 - np.cos(turn) * 0.074 * r, z)

    parts += surf(collar, sides, 4, closed=True, w="spine_03", col=DARK, bias=DEEP).doubled(0.004)
    edge = np.array([collar(u, 1.0) for u in np.linspace(0, 1, sides + 1)])
    parts.append(tube(edge, [0.0036] * len(edge), max(4, round(5 * d)), up=(0, 0, 1), caps=(None, None), w="spine_03", col=BRASS, line=0.5))
    if d >= 0.5:
        front = Canvas([trunk], (0, -0.5, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0), w="spine_03")
        parts.append(front.disc((-0.004, 1.399), 0.037, 1, 20, col=BLACK, kind=INK))
        for (x, z, r, teeth), bone in zip(((-0.009, 1.396, 0.019, 9), (0.019, 1.384, 0.013, 7), (-0.022, 1.423, 0.012, 7)),
                                          ("gear_a", "gear_b", "gear_c")):
            spot = front.lay([[x, z]], [], 3).v[0]
            parts.append(gear(spot, V(0, -1, 0), r, teeth, bone, thick=0.004))
        ring = np.linspace(0, 2 * np.pi, 25)
        hoop = front.lay(np.stack([-0.004 + np.cos(ring) * 0.039, 1.399 + np.sin(ring) * 0.039], 1), [], 4).v
        parts.append(tube(hoop, [0.0035] * len(hoop), 5, up=(0, -1, 0), caps=(None, None), w="spine_03", col=BRASS, line=0.5))
        for side in (-1, 1):
            parts.append(front.stroke([[side * 0.030, 1.335], [side * 0.062, 1.318], [side * 0.098, 1.330]], [0.0008, 0.0032, 0.0008], 2))
            front.w = "spine_01"
            parts.append(front.stroke([[side * 0.020, 1.235], [side * 0.050, 1.200]], [0.0030, 0.0006], 2, steps=1))
            front.w = "spine_03"
    parts.append(tube([V(0, 0.100, 1.400), V(0, 0.205, 1.400)], [0.008, 0.008], max(5, round(8 * d)), up=(0, 0, 1), w="key", col=BRASS, line=0.6))
    for side in (-1, 1):
        ring = np.linspace(0, 2 * np.pi, max(8, round(14 * d)) + 1)
        bow = np.stack([side * (0.034 + np.cos(ring) * 0.026), np.full_like(ring, 0.205), 1.400 + np.sin(ring) * 0.030], 1)
        parts.append(tube(bow, [(0.0065, 0.005)] * len(bow), max(4, round(5 * d)), up=(0, 1, 0), caps=(None, None), w="key", col=BRASS, line=0.6))
    for name, y in (("front", -0.108), ("back", 0.128)):
        parts += tabard(d, name, y)
    return parts


def tabard(d, name, y):
    across, down = (max(5, round(9 * d)), max(5, round(10 * d)))
    fore = -1.0 if name == "front" else 1.0

    def cloth(u, t):
        x = (u - 0.5) * (0.150 + 0.090 * t)
        fork = 0.085 * abs(u - 0.5) * 2.0 if name == "front" else 0.04 * (1.0 - abs(u - 0.5) * 2.0)
        z = 1.045 - t * (0.330 + fork)
        bulge = 0.020 * np.cos(np.pi * (u - 0.5)) * (1 - t) + 0.008 * np.sin(u * np.pi * 3.0) * t
        return V(x, y + fore * (bulge + 0.020 * t), z)

    panel = surf(cloth, across, down, flip=name == "front", col=TEAL, bias=-0.1)
    weights = []
    for p in panel.v:
        left = float(np.clip(0.5 + p[0] / 0.07, 0.0, 1.0))
        rows = kit.held(1.045 - p[2], [("pelvis", 0.0)] + [("tabard_%s_%d" % (name, k), 0.11 + 0.072 * k) for k in range(3)], 0.05)
        share = {}
        for bone, part in rows.items():
            if bone == "pelvis":
                share[bone] = part
            else:
                share[bone + "_l"], share[bone + "_r"] = part * left + 1e-6, part * (1.0 - left) + 1e-6
        weights.append(share)
    panel.w = weights
    edge = (np.abs(np.arange(len(panel.v)) % across - (across - 1) / 2.0) > (across - 1) / 2.0 - 0.5) | \
        (np.arange(len(panel.v)) // across == down - 1)
    panel.col[edge] = TRIM
    return panel.doubled()


def arm(d, J):
    sides = max(6, round(14 * d))
    sh, el, wr = J["upperarm_l"], J["lowerarm_l"], J["hand_l"]
    out = kit.unit(el - sh)
    parts = [ball(sh + V(0.012, -0.004, 0.016), (0.074, 0.064, 0.054), (max(8, round(14 * d)), max(5, round(8 * d))),
                  w="pauldron_l", col=DARK, bias=DEEP)]
    ring = np.linspace(0, 2 * np.pi, sides + 1)
    hem = np.stack([np.full_like(ring, sh[0] + 0.058), sh[1] - 0.004 + np.cos(ring) * 0.058, sh[2] + 0.006 + np.sin(ring) * 0.048], 1)
    parts.append(tube(hem, [0.0045] * len(hem), max(4, round(5 * d)), up=(1, 0, 0), caps=(None, None), w="pauldron_l", col=BRASS, line=0.5))
    parts.append(tube([sh + out * 0.02, sh + out * 0.11, el - out * 0.02], [0.037, 0.036, 0.031], sides, up=(0, 0, 1),
                      caps=(0.3, 0.3), w="upperarm_l", col=CLOTH, bias=DEEP))
    parts.append(ball(el, 0.033, (max(8, round(12 * d)), max(5, round(8 * d))), w="lowerarm_l", col=SKIN))
    parts.append(tube([el + out * 0.022, el + out * 0.050, el + out * 0.14, wr - out * 0.030], [0.044, 0.040, 0.037, 0.029], sides,
                      up=(0, 0, 1), caps=(0.15, 0.15), w="lowerarm_l", col=DARK, bias=DEEP))
    for along, r in ((0.030, 0.0445), (np.linalg.norm(wr - el) - 0.036, 0.031)):
        loop = el + out * along + np.stack([np.zeros_like(ring), np.cos(ring) * r, np.sin(ring) * r], 1)
        parts.append(tube(loop, [0.004] * len(loop), max(4, round(5 * d)), up=(1, 0, 0), caps=(None, None), w="lowerarm_l", col=BRASS, line=0.5))
    if d >= 0.5:
        parts.append(gear(el + V(0, 0.030, 0), V(0, 1, 0), 0.020, 8, "couter_l"))
    parts.append(ball(wr - out * 0.004, 0.023, (max(8, round(10 * d)), max(5, round(6 * d))), w="hand_l", col=SKIN))
    palm = V(wr[0], 0.069, wr[2])
    parts.append(tube([palm + V(0.012, 0, 0), palm + V(0.060, 0, 0), palm + V(0.118, 0, 0)], [(0.027, 0.012), (0.041, 0.014), (0.040, 0.011)],
                      max(6, round(10 * d)), up=(0, 0, 1), caps=(0.4, 0.3), w="hand_l", col=SKIN))
    if d < 0.5:
        parts.append(tube([palm + V(0.118, 0, 0), palm + V(0.19, 0, 0), palm + V(0.245, 0, 0)], [(0.040, 0.011), (0.036, 0.009), (0.015, 0.005)],
                          5, up=(0, 0, 1), w="middle_01_l", col=SKIN))
        return parts
    for name in ("index", "middle", "ring", "pinky", "thumb"):
        bones = ["%s_0%d_l" % (name, k) for k in (1, 2, 3)]
        line = [J[b] for b in bones] + [J[bones[-1] + ".tail"]]
        thick = {"pinky": 0.0078, "thumb": 0.0105}.get(name, 0.0090)
        if name == "thumb":
            line = [line[0] - kit.unit(line[1] - line[0]) * 0.02] + line
            holds = [(bones[0], 0)] + [(b, k + 1) for k, b in enumerate(bones)][1:]
        else:
            line = [line[0] - kit.unit(line[1] - line[0]) * 0.012] + line
            holds = [(bones[0], 0)] + [(b, k + 1) for k, b in enumerate(bones)][1:]
        parts.append(tube(line, list(np.linspace(thick * 1.1, thick * 0.74, len(line))), max(5, round(7 * d)), up=(0, 0, 1),
                          caps=(0.5, 0.7), col=SKIN, chain=holds, soft=0.03, line=0.75))
    return parts


def leg(d, J):
    sides = max(6, round(16 * d))
    hip, knee, ankle, ball_, toe = J["thigh_l"], J["calf_l"], J["foot_l"], J["ball_l"], J["ball_l.tail"]
    parts = [tube([hip + V(0, 0, 0.035), hip + V(0.004, 0, -0.06), (hip + knee) * 0.5, knee + V(0, 0, 0.035)],
                  [0.078, 0.080, 0.064, 0.050], sides, up=(0, -1, 0), caps=(0.5, 0.2), w="thigh_l", col=CLOTH, bias=DEEP)]

    def tasset(u, t):
        turn = np.radians(35 + 110 * u)
        return V(hip[0] + np.sin(turn) * (0.086 + 0.01 * t), hip[1] - np.cos(turn) * (0.090 + 0.01 * t), 1.02 - t * (0.235 - 0.04 * abs(u - 0.5)))

    parts += surf(tasset, max(5, round(8 * d)), 4, w="thigh_l", col=DARK, bias=DEEP).doubled(0.004)
    parts.append(ball(knee, 0.048, (max(8, round(12 * d)), max(5, round(8 * d))), w="calf_l", col=SKIN))
    if d >= 0.5:
        parts.append(gear(knee + V(0, -0.046, 0), V(0, -1, 0), 0.027, 8, "poleyn_l"))
    parts.append(tube([knee + V(0, 0.004, -0.030), knee + V(0, 0.016, -0.13), knee + V(0, 0.026, -0.27), ankle + V(0, 0, 0.045)],
                      [0.050, 0.056, 0.045, 0.034], sides, up=(0, -1, 0), caps=(0.2, 0.2), w="calf_l", col=DARK, bias=DEEP))
    ring = np.linspace(0, 2 * np.pi, sides + 1)
    loop = knee + V(0, 0.004, -0.036) + np.stack([np.cos(ring) * 0.051, np.sin(ring) * 0.051, np.zeros_like(ring)], 1)
    parts.append(tube(loop, [0.0045] * len(loop), max(4, round(5 * d)), up=(0, 0, 1), caps=(None, None), w="calf_l", col=BRASS, line=0.5))
    parts.append(ball(ankle + V(0, 0, 0.008), 0.031, (max(8, round(10 * d)), max(5, round(6 * d))), w="foot_l", col=SKIN))
    parts.append(tube([ankle + V(0, 0.050, -0.062), ankle + V(0, -0.010, -0.050), ball_ + V(0, 0, 0.018), toe + V(0, -0.012, 0.006)],
                      [(0.034, 0.030), (0.041, 0.038), (0.046, 0.026), (0.030, 0.016)], max(6, round(12 * d)), up=(0, 0, 1),
                      caps=(0.6, 0.6), col=DARK, bias=DEEP, chain=[("foot_l", 0.0), ("ball_l", 2)], soft=0.1))
    return parts


def sword(d):
    grip = V(-0.740, 0.062, 1.416)
    ahead = V(0, -1, 0)
    parts = [tube([grip - ahead * 0.105, grip + ahead * 0.045], [0.0135, 0.0125], max(5, round(8 * d)), up=(0, 0, 1), w="weapon_r", col=LEATHER),
             ball(grip - ahead * 0.122, 0.021, (8, 5), w="weapon_r", col=BRASS),
             tube([grip + ahead * 0.052 + V(0, 0, -0.085), grip + ahead * 0.052, grip + ahead * 0.052 + V(0, 0, 0.085)],
                  [(0.008, 0.012), (0.011, 0.015), (0.008, 0.012)], max(4, round(6 * d)), up=(0, -1, 0), w="weapon_r", col=BRASS),
             tube([grip + ahead * 0.06, grip + ahead * 0.20, grip + ahead * 0.72, grip + ahead * 0.86],
                  [(0.0045, 0.026), (0.0042, 0.024), (0.0034, 0.019), (0.0004, 0.001)], 4, up=(0, 0, 1), caps=(None, None),
                  w="weapon_r", col=STEEL, bias=0.3)]
    if d >= 0.5:
        for side in (-1, 1):
            ridge = [grip + ahead * 0.075 + V(side * 0.0052, 0, 0), grip + ahead * 0.70 + V(side * 0.0042, 0, 0)]
            parts.append(kit.Part([ridge[0] + V(0, 0, 0.0035), ridge[0] - V(0, 0, 0.0035), ridge[1] - V(0, 0, 0.0008), ridge[1] + V(0, 0, 0.0008)],
                                  [(0, 1, 2, 3) if side > 0 else (3, 2, 1, 0)], V(side, 0, 0), col=BLACK, kind=INK, line=0.0, w="weapon_r"))
    return parts


def build(d, J):
    parts = head(d) + torso(d) + sword(d)
    for part in arm(d, J) + leg(d, J):
        parts += both(part)
    for part in parts:
        for col, shine in ((DARK, 0.45), (HAIR, 1.0), (BRASS, 0.6), (STEEL, 0.9)):
            part.shine[np.all(np.isclose(part.col, col), axis=1)] = shine
    return parts
