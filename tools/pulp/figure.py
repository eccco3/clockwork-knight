"""The Pulp grinner as it is printed: a brute that walks on its knuckles, a barrel of a chest on short bowed legs,
arms like hams ending in great clawed fists, and a small skull sunk between its shoulders over a jaw that grins
from ear to ear. It wears a striped vest under braces and tattered shorts. Its joints, its bones and its forms,
at rest standing on its knuckles.

Clothes and a brow lie over the skin as forms of their own, so that the depth breaks at their edges take the
lens's ink; hems and the mouth's seam are painted in ink besides. The eyes glow.
"""
import numpy as np
from .form import Form, paint, SKIN, CLOTH

X, Y, Z = np.array((1.0, 0.0, 0.0)), np.array((0.0, 1.0, 0.0)), np.array((0.0, 0.0, 1.0))
AHEAD = -Y

PAL = dict(
    skin=paint((0.53, 0.77, 0.68), part=SKIN), skin_low=paint((0.40, 0.64, 0.58), part=SKIN),
    hair=paint((0.13, 0.13, 0.18)), vest=paint((0.95, 0.90, 0.77), part=CLOTH), stripe=paint((0.74, 0.68, 0.55), part=CLOTH),
    braces=paint((0.16, 0.15, 0.22)), shorts=paint((0.45, 0.17, 0.25)), patch=paint((0.66, 0.38, 0.22)),
    mouth=paint((0.42, 0.06, 0.10)), lip=paint((0.75, 0.14, 0.18)), teeth=paint((1.0, 0.96, 0.84)),
    eye=paint((1.0, 0.84, 0.26), glows=True), pupil=paint((0.04, 0.04, 0.06)), claw=paint((0.96, 0.90, 0.74)),
    ink=paint((0.043, 0.039, 0.063)))

# Each detail level: a tube's sides, the metres between its rings, and whether it keeps the small things.
DETAIL = [(16, 0.024, True), (11, 0.042, True), (7, 0.08, False), (5, 0.15, False)]
LEVELS = len(DETAIL)


def _left(joints):
    out = dict(joints)
    out.update({name[:-2] + "_r": p * (-1.0, 1.0, 1.0) for name, p in joints.items() if name.endswith("_l")})
    return out


def _on(a, b, share):
    return a + (b - a) * share


HIPS, SPINE, CHEST = np.array((0.0, 0.10, 0.50)), np.array((0.0, 0.04, 0.63)), np.array((0.0, -0.06, 0.76))
NECK, HEAD = np.array((0.0, -0.19, 0.86)), np.array((0.0, -0.26, 0.86))
BIG_HEAD = 1.25                                  # its head is lofted at this size and scaled about the neck
JAW = HEAD + np.array((0.0, -0.015, -0.025)) * BIG_HEAD
SHOULDER, ELBOW, WRIST = np.array((0.215, -0.15, 0.85)), np.array((0.29, -0.11, 0.52)), np.array((0.275, -0.33, 0.165))
KNUCKLE, CLAW = np.array((0.275, -0.375, 0.05)), np.array((0.275, -0.45, 0.012))
HIP, KNEE, ANKLE, TOES = np.array((0.115, 0.10, 0.47)), np.array((0.17, -0.03, 0.275)), np.array((0.155, 0.075, 0.08)), \
    np.array((0.165, -0.10, 0.02))

JOINTS = _left(dict(
    root=np.zeros(3), hips=HIPS, spine=SPINE, chest=CHEST, neck=NECK, head=HEAD, jaw=JAW,
    upperarm_l=SHOULDER, forearm_l=ELBOW, hand_l=WRIST, claw_l=KNUCKLE, thigh_l=HIP, shin_l=KNEE, foot_l=ANKLE))

# bone -> (parent, tail)
BONES = dict(
    root=(None, (0.0, 0.0, 0.12)), hips=("root", SPINE), spine=("hips", CHEST), chest=("spine", NECK),
    neck=("chest", HEAD), head=("neck", HEAD + (0.0, -0.06, 0.16)), jaw=("head", JAW + (0.0, -0.2, -0.04)))
for side, flip in (("_l", 1.0), ("_r", -1.0)):
    at = lambda p: np.asarray(p) * (flip, 1.0, 1.0)
    BONES.update({
        "upperarm" + side: ("chest", at(ELBOW)), "forearm" + side: ("upperarm" + side, at(WRIST)),
        "hand" + side: ("forearm" + side, at(KNUCKLE)), "claw" + side: ("hand" + side, at(CLAW)),
        "thigh" + side: ("hips", at(KNEE)), "shin" + side: ("thigh" + side, at(ANKLE)), "foot" + side: ("shin" + side, at(TOES))})


def _trunk(form, sides, step, small):
    hips, spine, chest, neck, head = {"hips": 1.0}, {"spine": 1.0}, {"chest": 1.0}, {"neck": 1.0}, {"head": 1.0}
    # radii: across, toward the back, toward the belly
    form.tube([((0.0, 0.16, 0.40), 0.0, hips), ((0.0, 0.145, 0.425), (0.15, 0.12, 0.10), hips),
               ((0.0, 0.11, 0.52), (0.175, 0.13, 0.14), hips),
               ((0.0, 0.05, 0.625), (0.20, 0.13, 0.175), {"hips": 0.3, "spine": 0.7}),
               ((0.0, -0.03, 0.725), (0.24, 0.145, 0.165), {"spine": 0.4, "chest": 0.6}),
               ((0.0, -0.11, 0.81), (0.25, 0.15, 0.12), chest),
               ((0.0, -0.17, 0.875), (0.19, 0.12, 0.075), {"chest": 0.75, "neck": 0.25}),
               ((0.0, -0.235, 0.895), (0.10, 0.075, 0.06), {"chest": 0.3, "neck": 0.7}),
               ((0.0, -0.28, 0.9), 0.0, head)],
              PAL["skin"], sides, step, seed=0.0)
    # the vest, striped, under two braces a face wide, hemmed in ink; far off, plain
    straps = (0.13, 0.37, 0.63, 0.87)
    last = 4.0

    def vest(t, turn):
        if small and (t < 0.16 or t > last - 0.14):
            return PAL["ink"]
        if small and any(abs(turn - s) < 0.5 / sides for s in straps):
            return PAL["braces"]
        return PAL["stripe"] if small and int(t * 3.2) % 2 else PAL["vest"]
    form.tube([((0.0, 0.115, 0.51), (0.19, 0.145, 0.155), hips),
               ((0.0, 0.05, 0.625), (0.217, 0.145, 0.19), {"hips": 0.3, "spine": 0.7}),
               ((0.0, -0.03, 0.725), (0.257, 0.16, 0.18), {"spine": 0.4, "chest": 0.6}),
               ((0.0, -0.105, 0.805), (0.262, 0.163, 0.135), chest),
               ((0.0, -0.15, 0.855), (0.2, 0.14, 0.09), chest)],
              vest, sides, step, seed=1.0)
    # the shorts, belted, a patch on the seat
    def shorts(t, turn):
        if small and t > 2.75:
            return PAL["ink"]
        return PAL["patch"] if small and abs(turn - 0.3) < 0.07 and 1.5 < t < 2.4 else PAL["shorts"]
    form.tube([((0.0, 0.175, 0.385), 0.0, hips), ((0.0, 0.17, 0.395), (0.1, 0.06, 0.06), hips), ((0.0, 0.15, 0.43), (0.168, 0.14, 0.12), hips),
               ((0.0, 0.12, 0.505), (0.192, 0.15, 0.158), hips), ((0.0, 0.10, 0.545), (0.197, 0.15, 0.165), hips)],
              shorts, sides, step, seed=2.0)


def _tooth(form, top, way, wide, deep, tall, hold, up, seed):
    """A blocky tooth `wide` along `way` and `deep` across it, hanging `tall` from `top`, or standing if `up`."""
    tip = top + Z * (tall if up else -tall)
    form.tube([(top - Z * (0.004 if up else -0.004), 0.0, hold), (top, (wide * 0.7, deep * 0.7), hold),
               (_on(top, tip, 0.8), (wide * 0.67, deep * 0.63), hold), (tip, (wide * 0.42, deep * 0.42), hold),
               (tip + Z * (0.002 if up else -0.002), 0.0, hold)], PAL["teeth"], 4, 1.0, across=way, seed=seed)


def _head(form, side, sides, step, small):
    head, jaw = {"head": 1.0}, {"jaw": 1.0}
    few = max(4, sides // 2)
    at = lambda p: HEAD + np.asarray(p)
    # the skull, low and broad, its underside the roof of the mouth
    form.tube([(at((0.0, 0.075, 0.06)), 0.0, head), (at((0.0, 0.055, 0.08)), (0.08, 0.06, 0.05), head),
               (at((0.0, 0.0, 0.095)), (0.105, 0.085, 0.07), head), (at((0.0, -0.07, 0.095)), (0.108, 0.075, 0.07), head),
               (at((0.0, -0.125, 0.085)), (0.09, 0.05, 0.055), head), (at((0.0, -0.15, 0.08)), 0.0, head)],
              lambda t, turn: PAL["mouth"] if turn > 0.5 and t > 2.6 else PAL["skin"], sides, step, seed=3.0)
    # a flat-top of hair over the back of it
    form.tube([(at((0.0, 0.075, 0.115)), 0.0, head), (at((0.0, 0.055, 0.135)), (0.072, 0.04, 0.03), head),
               (at((0.0, -0.01, 0.165)), (0.092, 0.035, 0.035), head), (at((0.0, -0.075, 0.16)), (0.082, 0.025, 0.03), head),
               (at((0.0, -0.095, 0.15)), 0.0, head)], PAL["hair"], sides, step, seed=4.0)
    # the brow: one heavy shelf from temple to temple
    brow = [(at((x, -0.13 - 0.02 * (1.0 - abs(x) / 0.105), 0.135 - 0.015 * abs(x) / 0.105)),
             0.03 * min(1.0, (0.105 - abs(x)) / 0.03) ** 0.5, head) for x in np.linspace(-0.105, 0.105, 9)]
    form.tube(brow, PAL["skin_low"], few, step, across=Z, seed=5.0)
    # the muzzle: a broad upper lip, red beneath, a flat nose on it
    form.tube([(at((0.0, -0.07, 0.045)), 0.0, head), (at((0.0, -0.095, 0.045)), (0.112, 0.028, 0.03), head),
               (at((0.0, -0.15, 0.045)), (0.112, 0.03, 0.028), head), (at((0.0, -0.195, 0.043)), (0.088, 0.027, 0.024), head),
               (at((0.0, -0.218, 0.042)), 0.0, head)],
              lambda t, turn: PAL["lip"] if turn > 0.55 else PAL["skin"], sides, step, seed=6.0)
    form.tube([(at((0.0, -0.18, 0.08)), 0.0, head), (at((0.0, -0.195, 0.08)), (0.036, 0.02, 0.015), head),
               (at((0.0, -0.228, 0.073)), (0.042, 0.018, 0.014), head), (at((0.0, -0.238, 0.069)), 0.0, head)],
              PAL["skin_low"], few, step, seed=7.0)
    # the jaw: an underbite wider than the head, its floor the mouth's
    form.tube([(at((0.0, 0.0, -0.035)), 0.0, jaw), (at((0.0, -0.03, -0.04)), (0.115, 0.03, 0.055), jaw),
               (at((0.0, -0.11, -0.045)), (0.126, 0.04, 0.06), jaw),
               (at((0.0, -0.185, -0.04)), (0.11, 0.035, 0.05), jaw), (at((0.0, -0.23, -0.035)), (0.065, 0.028, 0.035), jaw),
               (at((0.0, -0.245, -0.035)), 0.0, jaw)],
              lambda t, turn: PAL["mouth"] if 0.1 < turn < 0.4 and 0.5 < t < 4.5 else PAL["skin"], sides, step, seed=8.0)

    # the grin: blocky teeth hanging all round the lip, and an underbite of them standing on the jaw before them,
    # two tusks at its corners; far off, one band of teeth each
    def arc(a, wide, deep, behind):
        return np.array((np.sin(a) * wide, behind - np.cos(a) * deep, 0.0)), np.array((np.cos(a), np.sin(a), 0.0))
    if small:
        for k in range(10):
            a = (k / 9.0 - 0.5) * np.pi * 0.86
            p, way = arc(a, 0.097, 0.1, -0.1)
            _tooth(form, at(p + (0.0, 0.0, 0.024)), way, 0.017, 0.012, 0.026 - 0.008 * abs(a), head, False, 9.0)
        for k in range(8):
            a = (k / 7.0 - 0.5) * np.pi * 0.8
            p, way = arc(a, 0.104, 0.11, -0.106)
            _tooth(form, at(p + (0.0, 0.0, -0.01)), way, 0.02, 0.013, 0.03 - 0.008 * abs(a), jaw, True, 10.0)
        for a in (-0.42 * np.pi, 0.42 * np.pi):
            p, way = arc(a, 0.106, 0.11, -0.104)
            base = at(p + (0.0, 0.0, -0.012))
            form.tube([(base - Z * 0.005, 0.0, jaw), (base, 0.014, jaw), (base + (0.0, -0.006, 0.05), 0.009, jaw),
                       (base + (0.0, -0.012, 0.075), 0.0, jaw)], PAL["teeth"], 5, 1.0, seed=10.0)
    else:
        for top, wide, deep, behind, tall, hold, up in ((0.024, 0.097, 0.1, -0.1, 0.024, head, False),
                                                        (-0.01, 0.104, 0.11, -0.106, 0.03, jaw, True)):
            near = [at(arc(a, wide, deep, behind)[0] + (0.0, 0.0, top)) for a in np.linspace(-0.43, 0.43, 7) * np.pi]
            form.strip(near, [p + Z * (tall if up else -tall) for p in near], PAL["teeth"], hold, HEAD + (0.0, -0.05, 0.02), seed=9.0)

    # its eyes, small and mean under the brow, glowing
    eye = at((0.048, -0.152, 0.091))
    out = np.array((0.3, -1.0, 0.05)) / np.linalg.norm((0.3, -1.0, 0.05))
    side.tube([(eye - out * 0.012, 0.0, head), (eye - out * 0.006, 0.026, head), (eye + out * 0.005, 0.024, head),
               (eye + out * 0.0095, 0.0, head)], PAL["eye"], few if not small else sides, 1.0, across=Z, seed=11.0)
    if small:
        side.tube([(eye + out * 0.0075, 0.0095, head), (eye + out * 0.0105, 0.008, head), (eye + out * 0.011, 0.0, head)],
                  PAL["pupil"], few, 1.0, across=Z, seed=11.0)
    # ears: little cauliflowers low on the skull
    ear = at((0.1, -0.01, 0.06))
    side.tube([(ear + (-0.012, 0.0, 0.0), 0.0, head), (ear, (0.03, 0.014, 0.014), head),
               (ear + (0.022, 0.012, 0.006), (0.026, 0.012, 0.012), head), (ear + (0.03, 0.02, 0.008), 0.0, head)],
              PAL["skin_low"], few, step, across=Z, seed=12.0)

def _arm(form, sides, step, small):
    chest, upper, fore, hand, claw = {"chest": 1.0}, {"upperarm_l": 1.0}, {"forearm_l": 1.0}, {"hand_l": 1.0}, {"claw_l": 1.0}
    form.tube([(SHOULDER + (-0.05, 0.0, 0.04), 0.0, chest), (SHOULDER + (-0.015, 0.0, 0.02), 0.085, chest),
               (SHOULDER, 0.112, {"chest": 0.5, "upperarm_l": 0.5}),
               (_on(SHOULDER, ELBOW, 0.3), 0.094, upper), (_on(SHOULDER, ELBOW, 0.78), 0.072, upper),
               (ELBOW, 0.074, {"upperarm_l": 0.5, "forearm_l": 0.5}), (_on(ELBOW, WRIST, 0.3), 0.108, fore),
               (_on(ELBOW, WRIST, 0.62), 0.094, fore), (WRIST, 0.064, {"forearm_l": 0.6, "hand_l": 0.4}),
               (_on(WRIST, KNUCKLE, 0.45), (0.07, 0.088), hand), (KNUCKLE + (0.0, 0.01, 0.012), (0.062, 0.092), hand),
               (KNUCKLE + (0.0, 0.004, -0.018), 0.0, hand)],
              PAL["skin"], sides, step, across=AHEAD, seed=13.0)
    # the knuckles, and three hooked claws thrust out of them
    form.tube([(KNUCKLE + (-0.085, -0.014, 0.0), 0.0, hand), (KNUCKLE + (-0.068, -0.018, 0.0), 0.034, hand),
               (KNUCKLE + (0.0, -0.025, 0.004), 0.038, hand), (KNUCKLE + (0.068, -0.018, 0.0), 0.034, hand),
               (KNUCKLE + (0.085, -0.014, 0.0), 0.0, hand)], PAL["skin_low"], max(4, sides // 2), step, across=AHEAD, seed=14.0)
    few = max(3, sides // 3)
    for off, long in (((-0.04, 0.85), (0.0, 1.0), (0.04, 0.85)) if small else ((0.0, 1.0),)):
        base = KNUCKLE + (off, -0.025, 0.012)
        tip = base + (CLAW - KNUCKLE) * long
        form.tube([(base + (0.0, 0.012, 0.0), 0.0, claw), (base, 0.014 if small else 0.032, claw),
                   (_on(base, tip, 0.5) + (0.0, 0.0, 0.016), 0.009 if small else 0.02, claw), (tip, 0.0, claw)],
                  PAL["claw"], few, step * 2.0, seed=15.0)


def _leg(form, sides, step, small):
    hips, thigh, shin, foot = {"hips": 1.0}, {"thigh_l": 1.0}, {"shin_l": 1.0}, {"foot_l": 1.0}
    form.tube([(HIP + (-0.02, 0.0, 0.06), 0.0, hips), (HIP + (0.0, 0.0, 0.02), 0.085, {"hips": 0.6, "thigh_l": 0.4}),
               (_on(HIP, KNEE, 0.4), 0.09, thigh), (_on(HIP, KNEE, 0.8), 0.072, thigh),
               (KNEE, 0.068, {"thigh_l": 0.5, "shin_l": 0.5}), (_on(KNEE, ANKLE, 0.35), 0.074, shin),
               (_on(KNEE, ANKLE, 0.8), 0.052, shin), (ANKLE, 0.046, {"shin_l": 0.6, "foot_l": 0.4}),
               (ANKLE + (0.0, 0.01, -0.035), 0.0, foot)],
              PAL["skin"], sides, step, seed=16.0)
    # the shorts' leg, ragged in ink at its hem
    form.tube([(HIP + (0.0, 0.0, 0.035), 0.1, {"hips": 0.6, "thigh_l": 0.4}), (_on(HIP, KNEE, 0.35), 0.105, thigh),
               (_on(HIP, KNEE, 0.62), 0.096, thigh)],
              lambda t, turn: PAL["ink"] if small and t > 1.72 else PAL["shorts"], sides, step, seed=17.0)
    # a broad flat foot and stubby clawed toes
    form.tube([((0.155, 0.14, 0.035), 0.0, foot), ((0.155, 0.12, 0.04), (0.045, 0.035, 0.035), foot),
               ((0.16, 0.06, 0.045), (0.058, 0.045, 0.04), foot), ((0.165, -0.03, 0.033), (0.07, 0.028, 0.03), foot),
               ((0.165, -0.09, 0.024), (0.068, 0.016, 0.02), foot), (TOES, 0.0, foot)],
              PAL["skin_low"], max(5, sides * 2 // 3), step, seed=18.0)
    if small:
        for off in (-0.04, 0.0, 0.04):
            base = np.array((0.165 + off, -0.10, 0.022))
            form.tube([(base + (0.0, 0.02, 0.0), 0.0, foot), (base, 0.011, foot), (base + (off * 0.3, -0.035, -0.014), 0.0, foot)],
                      PAL["claw"], 3, 1.0, seed=19.0)


def build(level):
    """Every form of the figure at a detail level, 0 the finest."""
    sides, step, small = DETAIL[level]
    figure, side = Form(), Form()
    _trunk(figure, sides, step, small)
    head, eyes = Form(), Form()
    _head(head, eyes, sides, step / BIG_HEAD, small)
    figure.add(head.scaled(BIG_HEAD, HEAD))
    side.add(eyes.scaled(BIG_HEAD, HEAD))
    _arm(side, max(5, sides * 3 // 4), step, small)
    _leg(side, max(5, sides * 2 // 3), step, small)
    figure.add(side)
    figure.add(side.mirrored())
    return figure
