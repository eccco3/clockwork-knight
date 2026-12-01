"""The Folio knight as she is drawn: a clockwork doll of turned wood in a storybook knight's harness. A round steel
helm with a brass brow band and crest, a red plume curling back off its crown, and in its open face a painted doll's
face: dark eyes with a glint, brows, rosy cheeks and a small smile. Round steel pauldrons; a red surcoat over steel,
and on its breast a brass-ringed window on her turning gears; a brass key on her back to wind her; a belt, and the
surcoat's skirt in four panels with a cream hem, split before, behind and at either side. Wooden upper arms and
thighs on brass ball joints, steel vambraces, cops and greaves, leather mitten gauntlets, blue boots. A broad sword
with a brass cross and pommel, its grip long enough for both hands. Her joints, her bones and her forms, at rest.

A point's colour is flat paint; its alpha is the number of the part it belongs to, for the style's lens to draw a
line where one part meets another (styles/folio/figure.gdshader). Points are metres in Blender's space: +X her
left, -Y forward, +Z up.
"""
import numpy as np
from ..form import ROUND, Form, Tube, srgb

X, Y, Z = np.eye(3)
AHEAD = -Y



def _tube(form, stations, colour, sides, step, across=(1.0, 0.0, 0.0), phase=0.5, flat=None):
    """As Form.tube was when she was built, every station kept: lofts a tube through `stations` and returns where its skin lies. `colour` is one paint (r, g, b, part) or
    is called with (t, turn, where) at a face's middle. A tube whose end faces the eye, as an eye does, has its
    strokes laid straight across the plane of the two axes `flat` instead, lest they whorl round its pole."""
    tube = Tube(stations, across)
    ts = [0.0]
    for k in range(len(stations) - 1):
        n = max(1, int(np.ceil(np.linalg.norm(tube.centres[k + 1] - tube.centres[k]) / step)))
        ts += [k + (m + 1) / n for m in range(n)]
    rings, along, before = [], 0.0, tube.centres[0]
    for t in ts:
        centre, u, v, r = tube.frame(t)
        along += np.linalg.norm(centre - before)
        before = centre
        hold = tube.hold(t)
        if r.max() < 1e-6:
            ring, round_ = [form._point(centre, hold)] * sides, ROUND
        else:
            ring = []
            for s in range(sides):
                _, (x, y), _, _ = tube.offset(t, (s + phase) / sides)
                ring.append(form._point(centre + x * u + y * v, hold))
            girth = sum(np.linalg.norm(form.pts[ring[s]] - form.pts[ring[s - 1]]) for s in range(sides))
            round_ = max(1.0, np.round(girth / ROUND)) * ROUND
        rings.append((t, centre, ring, round_, along))
    for (t0, c0, lower, r0, a0), (t1, c1, upper, r1, a1) in zip(rings[:-1], rings[1:]):
        for s in range(sides):
            n = (s + 1) % sides
            turn0, turn1 = (s + phase) / sides, (s + 1 + phase) / sides
            where = np.mean([form.pts[c] for c in (lower[s], lower[n], upper[n], upper[s])], axis=0)
            shade = colour(0.5 * (t0 + t1), ((s + 0.5 + phase) / sides) % 1.0, where) if callable(colour) else colour
            corners = [lower[s], lower[n], upper[n], upper[s]]
            uvs = [(turn0 * r0, a0), (turn1 * r0, a0), (turn1 * r1, a1), (turn0 * r1, a1)] if flat is None else \
                [(np.dot(form.pts[c], flat[0]), np.dot(form.pts[c], flat[1])) for c in corners]
            form._face(corners, uvs, shade, 0.5 * (c0 + c1))
    return tube

def _paint(colour, part):
    return np.append(srgb(colour), 0.45 + 0.038 * part)


PAL = dict(wood=_paint((0.83, 0.70, 0.50), 0), steel=_paint((0.71, 0.75, 0.81), 1), face=_paint((0.90, 0.80, 0.66), 2),
           nose=_paint((0.87, 0.75, 0.60), 2), eye=_paint((0.12, 0.13, 0.20), 3), cheek=_paint((0.89, 0.60, 0.52), 4),
           cloth=_paint((0.70, 0.31, 0.26), 5), lining=_paint((0.47, 0.21, 0.21), 5), hem=_paint((0.88, 0.82, 0.68), 6),
           deep=_paint((0.17, 0.23, 0.42), 7), brass=_paint((0.85, 0.68, 0.33), 8), brass_dark=_paint((0.58, 0.46, 0.27), 9),
           leather=_paint((0.47, 0.35, 0.28), 10), mouth=_paint((0.58, 0.27, 0.26), 11), glint=_paint((0.98, 0.96, 0.89), 12),
           fuller=_paint((0.55, 0.60, 0.70), 13), window=_paint((0.20, 0.17, 0.20), 3))

# The sides of the head's tubes, of the body's and of the limbs', the metres between rings, and whether the small
# things are made: the drawn figure, and the stand-in that casts her shadow.
DETAIL = dict(knight=(32, 24, 14, 0.02, True), shadow=(8, 6, 5, 0.1, False))


def _unit(v):
    v = np.asarray(v, dtype=np.float64)
    return v / np.linalg.norm(v)


def _on(a, b, share):
    return np.asarray(a, dtype=np.float64) + (np.asarray(b, dtype=np.float64) - a) * share


def _mirror(p):
    return np.asarray(p, dtype=np.float64) * (-1.0, 1.0, 1.0)


PELVIS, SPINE1, SPINE2 = np.array((0.0, 0.02, 0.95)), np.array((0.0, 0.015, 1.05)), np.array((0.0, 0.008, 1.17))
SPINE3, NECK, HEAD = np.array((0.0, 0.0, 1.29)), np.array((0.0, 0.0, 1.46)), np.array((0.0, -0.005, 1.53))
SKULL = np.array((0.0, -0.012, 1.635))           # the middle of her head
CLAVICLE, SHOULDER = np.array((0.035, 0.0, 1.415)), np.array((0.175, 0.02, 1.41))
ARM = _unit((0.30, -0.07, -0.95))
ELBOW = SHOULDER + 0.235 * ARM
WRIST = ELBOW + 0.265 * ARM
GRIP = WRIST + 0.085 * ARM                        # the middle of the fist, where a hilt passes through it
HIP, KNEE, ANKLE = np.array((0.095, 0.025, 0.915)), np.array((0.105, 0.0, 0.52)), np.array((0.11, 0.035, 0.105))
BALL, TOE = np.array((0.11, -0.095, 0.035)), np.array((0.11, -0.205, 0.03))
SWORD = _mirror(GRIP)                             # her sword lies along -Y from the middle of her right fist
GUARD, TIP, POMMEL = 0.06, 0.86, -0.185           # metres along the blade
SECOND = -0.105                                   # where her left hand takes the grip
KEY = np.array((0.0, 0.105, 1.32))
WINDOW, WINDOW_R = np.array((0.0, -0.143, 1.30)), 0.085
GEARS = dict(gear_a=((0.0, 0.0), 0.032, 12), gear_b=((0.0398, 0.0334), 0.02, 8), gear_c=((-0.0416, -0.024), 0.016, 6))
PLUME = [np.array(p) for p in ((0.0, 0.035, 1.835), (0.0, 0.045, 1.9), (0.0, 0.1, 1.955), (0.0, 0.2, 1.965),
                               (0.0, 0.3, 1.915), (0.0, 0.37, 1.82), (0.0, 0.395, 1.72), (0.0, 0.385, 1.65))]
EYE = 0.040, 0.012                                # across and up from the middle of her head


def _left(joints):
    out = dict(joints)
    out.update({name[:-2] + "_r": _mirror(p) for name, p in joints.items() if name.endswith("_l")})
    return out


# Her head, an egg about SKULL: its half width, depth behind and ahead, and height above and below.
W, BACK, FRONT, UP, DOWN = 0.105, 0.11, 0.112, 0.15, 0.125
# The face's opening in the helm, an ellipse on her face: its middle, half height and half width.
OPENING = (-0.04, 0.11, 0.088)


def _head_radii(f):
    """Across, behind and ahead, `f` of the way from the middle of her head to her crown (1) or chin (-1)."""
    s = np.sqrt(max(1.0 - f * f, 0.0))
    chin = max(-f, 0.0)
    return W * s * (1.0 - 0.14 * chin), BACK * s, FRONT * s * (1.0 - 0.04 * chin)


def _rows_at(rows, z):
    """(middle's y, radii) of a loft through `rows` (height, y, radii, hold) at height z, linearly between them."""
    zs = [r[0] for r in rows]
    k = int(np.clip(np.searchsorted(zs, z) - 1, 0, len(rows) - 2))
    share = (z - zs[k]) / (zs[k + 1] - zs[k])
    radii = lambda r: np.asarray(r[2] if np.ndim(r[2]) else (r[2],) * 3, dtype=np.float64)
    return rows[k][1] + (rows[k + 1][1] - rows[k][1]) * share, radii(rows[k]) + (radii(rows[k + 1]) - radii(rows[k])) * share


def _torso_rows():
    pelvis, s1, s2, s3 = {"pelvis": 1.0}, {"spine_01": 1.0}, {"spine_02": 1.0}, {"spine_03": 1.0}
    return [(0.86, 0.02, 0.0, pelvis), (0.875, 0.02, (0.115, 0.09, 0.09), pelvis), (0.92, 0.02, (0.142, 0.108, 0.104), pelvis),
            (0.99, 0.018, (0.143, 0.108, 0.104), {"pelvis": 0.6, "spine_01": 0.4}), (1.05, 0.015, (0.14, 0.105, 0.108), s1),
            (1.12, 0.012, (0.15, 0.106, 0.124), {"spine_01": 0.5, "spine_02": 0.5}), (1.19, 0.008, (0.165, 0.11, 0.14), s2),
            (1.26, 0.004, (0.176, 0.115, 0.146), {"spine_02": 0.35, "spine_03": 0.65}), (1.32, 0.0, (0.178, 0.115, 0.142), s3),
            (1.38, 0.0, (0.168, 0.11, 0.122), s3), (1.42, 0.0, (0.138, 0.095, 0.096), s3),
            (1.445, 0.0, (0.09, 0.07, 0.07), {"spine_03": 0.8, "neck_01": 0.2}), (1.46, 0.0, 0.0, {"spine_03": 0.8, "neck_01": 0.2})]


TORSO = _torso_rows()


def gear_centre(name):
    (x, z), r, teeth = GEARS[name]
    return chest_at(x, WINDOW[2] + z) + (0.0, -0.01, 0.0)


def chest_at(x, z, lifted=0.0):
    """The point of her front at `x` across and height `z`, raised `lifted` off it."""
    y, (across, behind, ahead) = _rows_at(TORSO, z)
    s = np.sqrt(max(1.0 - (x / across) ** 2, 0.0))
    out = _unit((x / across ** 2, -s / ahead, 0.0))
    return np.array((x, y - ahead * s, z)) + out * lifted


# The skirt: its top ring under the belt and its hem, each (height, radii across, behind and ahead), and the turns
# round from her left (+X) toward her back that each panel spans, of the left side; the right side mirrors them.
SKIRT_TOP, SKIRT_HEM = (0.99, (0.158, 0.118, 0.114)), (0.555, (0.268, 0.215, 0.21))
SKIRT_Y = 0.018
PANELS = dict(skirt_front_l=(0.756, 0.992), skirt_back_l=(1.008, 1.244))


def skirt_ring(z):
    """Radii of the skirt's ring at height z: it flares more toward its hem, as a bell does."""
    share = np.clip((SKIRT_TOP[0] - z) / (SKIRT_TOP[0] - SKIRT_HEM[0]), 0.0, 1.0) ** 1.35
    return np.asarray(SKIRT_TOP[1]) + (np.asarray(SKIRT_HEM[1]) - SKIRT_TOP[1]) * share


def skirt_at(z, turn, out=0.0):
    a = turn * 2.0 * np.pi
    across, behind, ahead = skirt_ring(z) + out
    return np.array((np.cos(a) * across, SKIRT_Y + np.sin(a) * (behind if np.sin(a) >= 0.0 else ahead), z))


def _panel_joint(name):
    t0, t1 = PANELS[name]
    mid = 0.5 * (t0 + t1)
    return skirt_at(SKIRT_TOP[0], mid), skirt_at(SKIRT_HEM[0], mid)


JOINTS = _left(dict(
    root=np.zeros(3), pelvis=PELVIS, spine_01=SPINE1, spine_02=SPINE2, spine_03=SPINE3, neck_01=NECK, Head=HEAD,
    plume=PLUME[0], plume_tip=PLUME[3], key=KEY, clavicle_l=CLAVICLE, upperarm_l=SHOULDER, pauldron_l=SHOULDER,
    lowerarm_l=ELBOW, hand_l=WRIST, weapon_r=SWORD, thigh_l=HIP, calf_l=KNEE, poleyn_l=KNEE, foot_l=ANKLE, ball_l=BALL,
    **{name: _panel_joint(name)[0] for name in PANELS}))
JOINTS.update({name: gear_centre(name) for name in GEARS})


def face_at(x, z, lifted=0.0):
    """The point of her face at `x` across and `z` up from the middle of her head, raised `lifted` off it."""
    across, behind, ahead = _head_radii(np.clip(z / (UP if z > 0.0 else DOWN), -1.0, 1.0))
    deep = ahead * np.sqrt(max(1.0 - (x / across) ** 2, 0.0)) if across > 0.0 else 0.0
    out = np.array((x / W ** 2, -deep / FRONT ** 2, z / (UP if z > 0.0 else DOWN) ** 2))
    return SKULL + (x, -deep, z) + _unit(out) * lifted


def _face_out(x, z):
    return _unit(face_at(x, z, 0.01) - face_at(x, z))


EYES = {side: face_at(flip * EYE[0], EYE[1]) for side, flip in (("_l", 1.0), ("_r", -1.0))}
JOINTS.update({"eye" + side: p - _face_out(np.sign(p[0]) * EYE[0], EYE[1]) * 0.03 for side, p in EYES.items()})

# bone -> (parent, tail)
BONES = dict(
    root=(None, (0.0, 0.15, 0.0)), pelvis=("root", SPINE1), spine_01=("pelvis", SPINE2), spine_02=("spine_01", SPINE3),
    spine_03=("spine_02", NECK), neck_01=("spine_03", HEAD), Head=("neck_01", HEAD + (0.0, 0.0, 0.2)),
    plume=("Head", PLUME[3]), plume_tip=("plume", PLUME[-1]), key=("spine_03", KEY + (0.0, 0.1, 0.0)),
    weapon_r=("hand_r", SWORD + (0.0, -0.1, 0.0)),
    **{"eye" + side: ("Head", JOINTS["eye" + side] + (0.0, -0.05, 0.0)) for side in ("_l", "_r")},
    **{name: ("spine_03", JOINTS[name] + (0.0, -0.05, 0.0)) for name in GEARS})
for side, flip in (("_l", 1.0), ("_r", -1.0)):
    at = lambda p: np.asarray(p, dtype=np.float64) * (flip, 1.0, 1.0)
    BONES.update({
        "clavicle" + side: ("spine_03", at(SHOULDER)), "upperarm" + side: ("clavicle" + side, at(ELBOW)),
        "pauldron" + side: ("clavicle" + side, at(SHOULDER + (0.06, 0.0, 0.08))),
        "lowerarm" + side: ("upperarm" + side, at(WRIST)), "hand" + side: ("lowerarm" + side, at(GRIP + ARM * 0.05)),
        "thigh" + side: ("pelvis", at(KNEE)), "calf" + side: ("thigh" + side, at(ANKLE)),
        "poleyn" + side: ("thigh" + side, at(KNEE + (0.0, -0.08, 0.0))),
        "foot" + side: ("calf" + side, at(BALL)), "ball" + side: ("foot" + side, at(TOE)),
        **{name[:-2] + side: ("pelvis", at(_panel_joint(name)[1])) for name in PANELS}})

def _ball(form, centre, r, colour, hold, sides, step, squash=(1.0, 1.0, 1.0)):
    c = np.asarray(centre, dtype=np.float64)
    rows = []
    for f in (-1.0, -0.96, -0.82, -0.58, -0.3, 0.0, 0.3, 0.58, 0.82, 0.96, 1.0):
        s = np.sqrt(max(1.0 - f * f, 0.0))
        rows.append((c + (0.0, 0.0, f * r * squash[2]), (r * s * squash[0], r * s * squash[1], r * s * squash[1]) if s > 0.0 else 0.0, hold))
    _tube(form, rows, colour, sides, step)


def _along(start, way, stations, hold, colour, form, sides, step, across=X):
    """A tube along `way` from `start`: stations (metres along, radii)."""
    way = _unit(way)
    _tube(form, [(start + way * s, r, hold) for s, r in stations], colour, sides, step, across=across)


def _bands(spans, base, band):
    """Paint for a tube: `band` from t0 to t1 of each of `spans`, `base` elsewhere."""
    return lambda t, turn, where: band if any(t0 <= t <= t1 for t0, t1 in spans) else base


# ---------------------------------------------------------------- head and helm

def _head(form, side, sides, step, small):
    head = {"Head": 1.0}
    rows = [(SKULL + (0.0, 0.0, f * (UP if f > 0.0 else DOWN)), _head_radii(f) if abs(f) < 1.0 else 0.0, head)
            for f in (-1.0, -0.97, -0.88, -0.7, -0.45, -0.2, 0.0, 0.25, 0.5, 0.72, 0.88, 0.97, 1.0)]
    _tube(form, rows, PAL["face"], sides, step)
    few = max(6, sides // 2)
    _ball(form, face_at(0.0, -0.03, -0.006), 0.014, PAL["nose"], head, few, 1.0)

    if small:
        for flip in (1.0, -1.0):
            x0, z0 = flip * 0.062, -0.034
            out = _face_out(x0, z0)
            p = face_at(x0, z0)
            _tube(form, [(p - out * 0.004, 0.0, head), (p, 0.018, head), (p + out * 0.0018, 0.016, head),
                       (p + out * 0.0022, 0.0, head)], PAL["cheek"], few, 1.0, across=X, flat=(X, Z))
        xs = np.linspace(-0.022, 0.022, 9)
        form.sheet([[face_at(x, -0.074 + 0.9 * x * x + dz, 0.0015) for x in xs] for dz in (0.0032, -0.0032)],
                   PAL["mouth"], head, SKULL)
        for flip in (1.0, -1.0):
            xs = flip * np.linspace(0.02, 0.062, 7)
            arch = lambda x: 0.052 + 0.008 * (1.0 - ((abs(x) - 0.04) / 0.022) ** 2)
            form.sheet([[face_at(x, arch(x) + dz, 0.0015) for x in xs] for dz in (0.0028, -0.0028)],
                       PAL["leather"], head, SKULL)

    # eyes: dark ovals that turn on their bones, a glint in each
    p, flip = EYES["_l"], 1.0
    out = _face_out(EYE[0], EYE[1])
    eye = {"eye_l": 1.0}
    _tube(side, [(p - out * 0.006, 0.0, eye), (p, (0.0105, 0.0145), eye), (p + out * 0.0035, (0.0095, 0.013), eye),
               (p + out * 0.005, 0.0, eye)], PAL["eye"], few, 1.0, across=X, flat=(X, Z))
    if small:
        g = p + out * 0.0052 + (0.0035, 0.0, 0.006)
        _tube(side, [(g - out * 0.002, 0.0, eye), (g, 0.0032, eye), (g + out * 0.0012, 0.0, eye)], PAL["glint"], 6, 1.0,
                  across=X, flat=(X, Z))


def _opening(dz):
    c, h, w = OPENING
    q = 1.0 - ((dz - c) / h) ** 2
    return w * np.sqrt(q) if q > 0.0 else 0.0


def _helm_ring(dz):
    """The helm's ring `dz` above the middle of her head: radii across, behind and ahead. Where her face shows, its
    front dips inside her head, so that her face stands through it as far as the opening reaches."""
    k = np.sqrt(max(1.0 - (max(dz, 0.0) / 0.173) ** 2, 0.0))
    flare = 0.034 * np.clip((-dz - 0.05) / 0.098, 0.0, 1.0) ** 1.5
    across = 0.134 * k - 0.05 * max(-dz - 0.06, 0.0)
    behind = 0.136 * k + flare
    f = dz / (UP if dz > 0.0 else DOWN)
    wide = _opening(dz)
    if abs(f) >= 1.0:
        ahead = 0.025
    else:
        h_across, _, h_ahead = _head_radii(f)
        if wide <= 0.0:
            ahead = max(0.128 * k, h_ahead + 0.016)
        elif wide >= h_across:
            ahead = 0.025
        else:
            ahead = h_ahead * np.sqrt(1.0 - (wide / h_across) ** 2) / np.sqrt(1.0 - (wide / across) ** 2)
    return np.array((across, behind, ahead))


HELM = [-0.152, -0.148, -0.13, -0.11, -0.08, -0.04, 0.0, 0.03, 0.05, 0.06, 0.066, 0.07, 0.085, 0.105, 0.125, 0.145, 0.16,
        0.168, 0.173]


def _helm(form, sides, step, small):
    head = {"Head": 1.0}
    rows = [(SKULL + (0.0, 0.0, dz), _helm_ring(dz) if 0 < k < len(HELM) - 1 else 0.0, head) for k, dz in enumerate(HELM)]
    _tube(form, rows, PAL["steel"], sides, step)
    # the brow band, round the helm over her forehead
    band = [(0.071, 0.0), (0.0712, 0.006), (0.093, 0.006), (0.0932, 0.0)]
    _tube(form, [(SKULL + (0.0, 0.0, dz), _helm_ring(dz) + out if out else 0.0, head) for dz, out in band], PAL["brass"],
              sides, step)
    # the crest, from her brow over the crown to her nape, and the socket her plume stands in
    crest = [SKULL + (0.0, -_helm_ring(dz)[2], dz) for dz in (0.082, 0.11, 0.135, 0.155)] + \
        [SKULL + (0.0, 0.0, 0.173)] + [SKULL + (0.0, _helm_ring(dz)[1], dz) for dz in (0.155, 0.13, 0.09, 0.04, 0.0)]
    if small:
        _tube(form, [(crest[0] + (0.0, 0.004, -0.004), 0.0, head)] + [(p, (0.008, 0.012, 0.012), head) for p in crest] +
                  [(crest[-1] + (0.0, -0.004, -0.008), 0.0, head)], PAL["brass"], 8, step, across=X)
    socket = SKULL + (0.0, 0.035, 0.162)
    _along(socket, PLUME[0] - socket, [(0.0, 0.0), (0.002, 0.02), (0.05, 0.017), (0.056, 0.019), (0.062, 0.0)], head,
           PAL["brass"], form, max(6, sides // 3), step)


def _plume(form, sides, step):
    holds = [{"Head": 1.0}, {"plume": 1.0}, {"plume": 1.0}, {"plume": 0.5, "plume_tip": 0.5}, {"plume_tip": 1.0},
             {"plume_tip": 1.0}, {"plume_tip": 1.0}, {"plume_tip": 1.0}]
    radii = [0.016, (0.042, 0.03), (0.056, 0.036), (0.06, 0.036), (0.056, 0.032), (0.046, 0.027), (0.03, 0.018), 0.0]
    _tube(form, [(p, r, h) for p, r, h in zip(PLUME, radii, holds)],
              lambda t, turn, where: PAL["hem"] if t > 5.3 else PAL["cloth"], sides, step, across=X)


# ---------------------------------------------------------------- body

def _torso(form, sides, step, small):
    def colour(t, turn, where):
        z = where[2]
        if z < 1.012:
            return PAL["leather"] if z > 0.966 else PAL["cloth"]
        coat = abs(turn - 0.75) < 0.17 or abs(turn - 0.25) < 0.17 or z > 1.37
        return PAL["cloth"] if coat else PAL["steel"]
    _tube(form, [((0.0, y, z), r, hold) for z, y, r, hold in TORSO], colour, sides, step)
    belt = {"pelvis": 0.6, "spine_01": 0.4}
    rows = []
    for z, out in ((0.966, 0.0), (0.9662, 0.009), (1.012, 0.009), (1.0122, 0.0)):
        y, r = _rows_at(TORSO, z)
        rows.append(((0.0, y, z), r + out if out else 0.0, belt))
    _tube(form, rows, PAL["leather"], sides, step)
    front = chest_at(0.0, 0.989)
    _along(front + (0.0, 0.02, 0.0), AHEAD, [(0.0, 0.0), (0.0005, (0.032, 0.025)), (0.03, (0.032, 0.025)),
                                             (0.036, (0.026, 0.02)), (0.038, 0.0)], belt, PAL["brass"], form, 8, 1.0, across=X)
    # the gorget, a brass collar on which her helm turns
    neck = {"spine_03": 1.0}
    _tube(form, [((0.0, 0.0, 1.415), 0.0, neck), ((0.0, 0.0, 1.418), (0.122, 0.1, 0.104), neck),
               ((0.0, 0.0, 1.44), (0.112, 0.092, 0.096), neck), ((0.0, 0.0, 1.462), (0.082, 0.072, 0.074), neck),
               ((0.0, 0.0, 1.478), (0.06, 0.056, 0.056), neck), ((0.0, 0.0, 1.48), 0.0, neck)], PAL["brass"], sides, step)
    _tube(form, [((0.0, 0.0, 1.43), 0.0, neck), ((0.0, 0.0, 1.44), 0.047, neck), ((0.0, -0.003, 1.52), 0.047, {"neck_01": 1.0}),
               ((0.0, -0.005, 1.57), 0.046, {"Head": 1.0}), ((0.0, -0.005, 1.6), 0.0, {"Head": 1.0})], PAL["wood"],
              max(8, sides // 2), step)
    if small:
        _window(form, sides, small)


def _window(form, sides, small):
    """The window on her breast: a brass ring on the surcoat round a dark well, her gears turning in it."""
    chest = {"spine_03": 1.0}
    ring = [chest_at(WINDOW_R * np.cos(a), WINDOW[2] + WINDOW_R * np.sin(a), 0.006) for a in np.linspace(0.0, 2.0 * np.pi, 25)]
    _tube(form, [(p, (0.012, 0.009), chest) for p in ring], PAL["brass"], max(6, sides // 3), 0.02, across=-Y)
    well = [[chest_at(r * np.cos(a), WINDOW[2] + r * np.sin(a), 0.002) for a in np.linspace(0.0, 2.0 * np.pi, 25)]
            for r in (WINDOW_R, 0.6 * WINDOW_R, 0.25 * WINDOW_R, 0.0)]
    form.sheet(well, PAL["window"], chest, WINDOW + (0.0, 0.2, 0.0))
    for name, ((x, z), r, teeth) in GEARS.items():
        centre = gear_centre(name)
        _gear(form, centre, r, teeth if small else 0, 0.006, {name: 1.0},
              PAL["brass"] if name == "gear_a" else PAL["brass_dark"])


def _gear(form, centre, r, teeth, depth, hold, colour):
    """A gear facing forward: a disc of `teeth` square teeth (none, a plain disc) and a hub, `depth` thick."""
    n = max(teeth * 4, 16)
    turns = np.arange(n) / n
    radius = [r * (1.0 if teeth and (k % 4) in (1, 2) else 0.84 if teeth else 1.0) for k in range(n)]
    rim = [np.asarray(centre) + (np.cos(2 * np.pi * u) * q, 0.0, np.sin(2 * np.pi * u) * q) for u, q in zip(turns, radius)]
    back = [p + (0.0, depth, 0.0) for p in rim]
    middle = form._point(np.asarray(centre), hold)
    ids = [form._point(p, hold) for p in rim]
    behind = [form._point(p, hold) for p in back]
    uv = lambda p: (p[0], p[2])
    inside = np.asarray(centre) + (0.0, depth * 0.5, 0.0)
    for k in range(n):
        j = (k + 1) % n
        form._face([middle, ids[k], ids[j]], [uv(centre), uv(rim[k]), uv(rim[j])], colour, centre + (0.0, 1.0, 0.0))
        form._face([ids[k], ids[j], behind[j], behind[k]], [(0.0, 0.0), (np.linalg.norm(rim[j] - rim[k]), 0.0),
                                                            (np.linalg.norm(rim[j] - rim[k]), depth), (0.0, depth)], colour, inside)
    hub = np.asarray(centre) + (0.0, -0.002, 0.0)
    _along(hub, AHEAD, [(-0.002, 0.0), (0.0, 0.3 * r), (0.004, 0.25 * r), (0.005, 0.0)], hold, PAL["brass"], form, 8, 1.0)


def _key(form, sides, step, small):
    key = {"key": 1.0}
    _along(KEY, Y, [(-0.01, 0.0), (0.0, 0.014), (0.105, 0.014), (0.11, 0.0)], key, PAL["brass"], form, 8, step)
    _along(KEY + (0.0, 0.025, 0.0), Y, [(0.0, 0.0), (0.001, 0.027), (0.012, 0.027), (0.013, 0.0)], key, PAL["brass_dark"],
           form, 12, step)
    hub = KEY + (0.0, 0.125, 0.0)
    _ball(form, hub, 0.026, PAL["brass"], key, 12, step, squash=(1.0, 0.7, 1.0))
    for flip in (1.0, -1.0):
        _tube(form, [(hub + (flip * 0.012, 0.0, 0.0), 0.0, key), (hub + (flip * 0.03, 0.0, 0.0), (0.03, 0.011), key),
                   (hub + (flip * 0.07, 0.0, 0.0), (0.05, 0.013), key), (hub + (flip * 0.105, 0.0, 0.0), (0.042, 0.012), key),
                   (hub + (flip * 0.125, 0.0, 0.0), (0.02, 0.009), key), (hub + (flip * 0.13, 0.0, 0.0), 0.0, key)],
                  PAL["brass"], max(8, sides // 2), step, across=Z)


def _skirt(form, sides, step, small):
    """Four panels of the surcoat's skirt, each stiff and on its own bone: red, lined darker, hemmed in cream."""
    zs = [SKIRT_TOP[0], 0.93, 0.86, 0.78, 0.7, 0.63, 0.6]
    hem = [0.6, 0.578, SKIRT_HEM[0]]
    for name, (t0, t1) in PANELS.items():
        hold = {name: 1.0}
        turns = np.linspace(t0, t1, max(4, sides // 3) + 1)
        mid = 0.5 * (t0 + t1)
        out = skirt_at(0.8, mid) - (0.0, SKIRT_Y, 0.8)
        outside = skirt_at(0.8, mid) + out * 4.0
        inside = np.array((0.0, SKIRT_Y, 0.8))
        form.sheet([[skirt_at(z, u) for u in turns] for z in zs], PAL["cloth"], hold, inside)
        form.sheet([[skirt_at(z, u) for u in turns] for z in hem], PAL["hem"], hold, inside)
        lining = [[skirt_at(z, u, -0.004) for u in turns] for z in zs + hem[1:]]
        form.sheet(lining, PAL["lining"], hold, outside)
        form.strip([skirt_at(hem[-1], u) for u in turns], [skirt_at(hem[-1], u, -0.004) for u in turns], PAL["hem"], hold,
                   skirt_at(0.7, mid))
        for u in (t0, t1):
            edge = zs + hem[1:]
            form.strip([skirt_at(z, u) for z in edge], [skirt_at(z, u, -0.004) for z in edge], PAL["cloth"], hold,
                       skirt_at(0.8, 2.0 * mid - u))


# ---------------------------------------------------------------- limbs

def _arm(form, sides, step, small):
    upper, fore, hand, pauldron = {"upperarm_l": 1.0}, {"lowerarm_l": 1.0}, {"hand_l": 1.0}, {"pauldron_l": 1.0}
    _ball(form, SHOULDER, 0.05, PAL["wood"], upper, sides, step)
    _along(SHOULDER, ARM, [(0.01, 0.0), (0.015, 0.04), (0.12, 0.038), (0.2, 0.034), (0.215, 0.0)], upper, PAL["wood"],
           form, sides, step)
    # two lames of the pauldron, each a steel bell over her shoulder rimmed in brass
    for lift, scale, length in ((0.0, 1.0, 0.0), (0.05, 1.08, 0.03)):
        top = SHOULDER - ARM * (0.088 - lift)
        rows = [(0.0, 0.0), (0.006, 0.042), (0.024, 0.075), (0.048, 0.094), (0.075, 0.104), (0.098 + length, 0.108),
                (0.112 + length, 0.108), (0.113 + length, 0.06), (0.114 + length, 0.0)]
        rim = 0.098 + length
        _tube(form, [(top + ARM * s, r * scale, pauldron) for s, r in rows],
                  lambda t, turn, where, top=top, rim=rim: PAL["brass"] if np.dot(where - top, ARM) > rim - 0.004 else PAL["steel"],
                  sides, step, across=AHEAD)
    _ball(form, ELBOW, 0.042, PAL["brass"], {"upperarm_l": 1.0}, sides, step)
    _along(ELBOW, ARM, [(0.03, 0.0), (0.031, 0.044), (0.045, 0.045), (0.06, 0.043), (0.2, 0.038), (0.255, 0.037), (0.256, 0.0)],
           fore, _bands([(0.0, 3.0)], PAL["steel"], PAL["brass"]), form, sides, step)
    # the gauntlet: a flared leather cuff and a mitten fist round GRIP, its thumb along the grip
    _along(WRIST, ARM, [(-0.06, 0.0), (-0.059, 0.038), (-0.02, 0.042), (0.005, 0.051), (0.008, 0.0)], hand, PAL["leather"],
           form, sides, step)
    across = AHEAD - np.dot(AHEAD, ARM) * ARM
    _along(WRIST, ARM, [(-0.03, 0.0), (-0.02, (0.03, 0.022)), (0.01, (0.038, 0.027)), (0.04, (0.045, 0.031)),
                        (0.075, (0.048, 0.033)), (0.1, (0.046, 0.032)), (0.118, (0.036, 0.026)), (0.128, (0.02, 0.015)),
                        (0.132, 0.0)], hand, PAL["leather"], form, sides, step, across=_unit(across))
    palm = _unit(np.cross(ARM, AHEAD))           # toward her middle, as the left hand hangs
    base = WRIST + ARM * 0.03 + palm * 0.02 - across * 0.02
    tip = GRIP + palm * 0.03 + AHEAD * 0.045
    _tube(form, [(base - ARM * 0.012, 0.0, hand), (base, 0.015, hand), (_on(base, tip, 0.6), 0.014, hand), (tip, 0.012, hand),
               (tip + AHEAD * 0.01, 0.0, hand)], PAL["leather"], max(6, sides // 2), step)


def _leg(form, sides, step, small):
    thigh, calf, foot, ball, poleyn = {"thigh_l": 1.0}, {"calf_l": 1.0}, {"foot_l": 1.0}, {"ball_l": 1.0}, {"poleyn_l": 1.0}
    leg, shin = _unit(KNEE - HIP), _unit(ANKLE - KNEE)
    _ball(form, HIP, 0.06, PAL["wood"], thigh, sides, step)
    _along(HIP, leg, [(0.02, 0.0), (0.025, 0.062), (0.2, 0.06), (0.33, 0.054), (0.36, 0.0)], thigh, PAL["wood"], form,
           sides, step)
    _ball(form, KNEE, 0.054, PAL["brass"], poleyn, sides, step)
    cop = KNEE + AHEAD * 0.022
    _along(cop, AHEAD, [(0.0, 0.0), (0.001, (0.064, 0.074)), (0.012, (0.062, 0.072)), (0.026, (0.052, 0.06)),
                        (0.038, (0.034, 0.04)), (0.045, 0.0)], poleyn, _bands([(0.0, 1.5)], PAL["steel"], PAL["brass"]),
           form, sides, step, across=X)
    _along(KNEE, shin, [(0.045, 0.0), (0.046, (0.054, 0.052, 0.058)), (0.12, (0.052, 0.05, 0.056)),
                        (0.3, (0.046, 0.045, 0.049)), (0.33, (0.045, 0.044, 0.048)), (0.331, 0.0)], calf, PAL["steel"], form,
           sides, step, across=X)
    # the boot: a turned-down leather cuff, a blue shaft, foot and toe, and a ball at the ankle
    _tube(form, [((ANKLE[0], ANKLE[1], 0.235), 0.0, calf), ((ANKLE[0], ANKLE[1], 0.234), 0.066, calf),
               ((ANKLE[0], ANKLE[1], 0.205), 0.064, calf), ((ANKLE[0], ANKLE[1], 0.2), 0.0, calf)], PAL["leather"], sides, step)
    _tube(form, [((ANKLE[0], ANKLE[1], 0.21), 0.0, calf), ((ANKLE[0], ANKLE[1], 0.205), 0.059, calf),
               ((ANKLE[0], ANKLE[1], 0.13), 0.056, calf), ((ANKLE[0], ANKLE[1], 0.11), 0.0, calf)], PAL["deep"], sides, step)
    _ball(form, ANKLE, 0.054, PAL["deep"], foot, sides, step)
    x = ANKLE[0]
    rows = [(0.128, 0.062, 0.0, 0.0, 0.0), (0.122, 0.062, 0.036, 0.04, 0.058), (0.095, 0.066, 0.047, 0.05, 0.064),
            (0.045, 0.07, 0.053, 0.055, 0.068), (-0.015, 0.06, 0.056, 0.046, 0.058), (-0.065, 0.049, 0.057, 0.036, 0.047),
            (-0.1, 0.043, 0.057, 0.031, 0.041)]
    _tube(form, [((x, y, zc), (a, u, d) if a > 0.0 else 0.0, foot) for y, zc, a, u, d in rows], PAL["deep"], sides, step,
              across=X)
    rows = [(-0.08, 0.042, 0.0, 0.0, 0.0), (-0.085, 0.042, 0.056, 0.031, 0.04), (-0.13, 0.037, 0.055, 0.029, 0.035),
            (-0.17, 0.033, 0.047, 0.025, 0.031), (-0.197, 0.031, 0.03, 0.017, 0.021), (-0.207, 0.031, 0.0, 0.0, 0.0)]
    _tube(form, [((x, y, zc), (a, u, d) if a > 0.0 else 0.0, ball) for y, zc, a, u, d in rows], PAL["deep"], sides, step,
              across=X)


def _sword(form, sides, step, small):
    """Along -Y from the middle of her right fist: pommel, grip, cross and blade."""
    hold = {"weapon_r": 1.0}
    at = lambda s: SWORD + AHEAD * s
    _ball(form, at(POMMEL), 0.027, PAL["brass"], hold, max(8, sides // 2), step)
    _tube(form, [(at(POMMEL + 0.02), 0.0, hold), (at(POMMEL + 0.024), 0.017, hold), (at(-0.1), 0.0165, hold),
               (at(0.0), 0.016, hold), (at(GUARD - 0.008), 0.016, hold), (at(GUARD - 0.006), 0.0, hold)], PAL["leather"],
              max(6, sides // 3), step)
    _tube(form, [(at(GUARD) + Z * 0.11, 0.0, hold), (at(GUARD) + Z * 0.104, (0.019, 0.016), hold),
               (at(GUARD) + Z * 0.085, (0.012, 0.011), hold), (at(GUARD) + Z * 0.03, (0.014, 0.012), hold),
               (at(GUARD), (0.018, 0.014), hold), (at(GUARD) - Z * 0.03, (0.014, 0.012), hold),
               (at(GUARD) - Z * 0.085, (0.012, 0.011), hold), (at(GUARD) - Z * 0.104, (0.019, 0.016), hold),
               (at(GUARD) - Z * 0.11, 0.0, hold)], PAL["brass"], max(8, sides // 2), step, across=X)
    # the blade, lens-shaped across with a fuller down the middle of either flat
    blade = [(GUARD + 0.004, 0.0), (GUARD + 0.005, (0.032, 0.0075)), (0.3, (0.03, 0.007)), (0.62, (0.027, 0.0062)),
             (0.74, (0.022, 0.0052)), (0.81, (0.012, 0.0036)), (TIP, 0.0)]

    def paint(t, turn, where):
        along = np.dot(where - SWORD, AHEAD)
        flat = min(abs(turn - 0.25), abs(turn - 0.75)) < 0.03
        return PAL["fuller"] if small and flat and along < 0.66 else PAL["steel"]
    _tube(form, [(at(s), r, hold) for s, r in blade], paint, 16 if small else 4, step, across=Z, phase=0.5)


def build(kind):
    """Every form of the figure, `kind` knight or shadow."""
    head_sides, sides, limb, step, small = DETAIL[kind]
    figure, side = Form(), Form()
    _head(figure, side, head_sides, step, small)
    _helm(figure, head_sides, step, small)
    _plume(figure, max(8, sides // 2), step)
    _torso(figure, sides, step, small)
    _key(figure, sides, step, small)
    _skirt(side, sides, step, small)
    _arm(side, limb, step, small)
    _leg(side, limb, step, small)
    _sword(figure, limb, step, small)
    figure.add(side)
    figure.add(side.mirrored())
    return figure
