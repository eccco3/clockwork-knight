"""The Gouache dusk grinner as it is painted: lank and stooping, its hips behind its feet and its head craned out
ahead under a tall cap whose point flops, arms long enough for the claws to drag, a grin of teeth from ear to
ear. Its joints, its bones and its forms, at rest in the stoop it always keeps.

A point's colour is flat paint; its alpha says how much it glows by itself, 1 not at all: only the eyes do.
"""
import numpy as np
from .form import Form, srgb

X, Z = np.array((1.0, 0.0, 0.0)), np.array((0.0, 0.0, 1.0))
AHEAD = np.array((0.0, -1.0, 0.0))

PAL = {name: np.append(srgb(c), a) for name, (c, a) in dict(
    skin=((0.70, 0.66, 0.84), 1.0), skin_low=((0.56, 0.50, 0.76), 1.0), cap=((0.27, 0.11, 0.30), 1.0),
    cap_band=((0.80, 0.34, 0.26), 1.0), shirt=((0.90, 0.74, 0.64), 1.0), shorts=((0.21, 0.18, 0.42), 1.0),
    braces=((0.72, 0.28, 0.24), 1.0), teeth=((1.0, 0.93, 0.74), 1.0), mouth=((0.26, 0.06, 0.16), 1.0),
    eye=((1.0, 0.62, 0.18), 0.0), pupil=((0.10, 0.04, 0.10), 1.0), claw=((0.96, 0.86, 0.72), 1.0)).items()}

# Each detail level: a tube's sides, the metres between its rings, and whether it keeps the small things.
DETAIL = [(14, 0.03, True), (10, 0.05, True), (6, 0.09, False), (4, 0.17, False)]
LEVELS = len(DETAIL)


def _left(joints):
    out = dict(joints)
    out.update({name[:-2] + "_r": p * (-1.0, 1.0, 1.0) for name, p in joints.items() if name.endswith("_l")})
    return out


def _on(a, b, share):
    return a + (b - a) * share


HIPS, SPINE, CHEST = np.array((0.0, 0.13, 0.60)), np.array((0.0, 0.07, 0.70)), np.array((0.0, -0.03, 0.80))
NECK, HEAD = np.array((0.0, -0.17, 0.89)), np.array((0.0, -0.26, 0.93))
BIG_HEAD = 1.22                                  # its head is lofted at this size and scaled about the neck
JAW, CAP, CAP_TIP, POINT = (HEAD + np.array(p) * BIG_HEAD for p in ((0.0, 0.0, 0.05), (0.0, 0.02, 0.22), (0.0, 0.09, 0.40), (0.0, 0.21, 0.49)))
EAR, EAR_TIP = HEAD + np.array((0.092, 0.01, 0.10)) * BIG_HEAD, HEAD + np.array((0.26, 0.10, 0.17)) * BIG_HEAD
SHOULDER, ELBOW, WRIST = np.array((0.115, -0.15, 0.875)), np.array((0.15, 0.02, 0.515)), np.array((0.16, -0.19, 0.20))
KNUCKLE, CLAW = np.array((0.16, -0.195, 0.115)), np.array((0.16, -0.04, 0.005))
HIP, KNEE, ANKLE, TOES = np.array((0.07, 0.12, 0.58)), np.array((0.095, -0.05, 0.33)), np.array((0.085, 0.07, 0.065)), \
    np.array((0.095, -0.15, 0.018))

JOINTS = _left(dict(
    root=np.zeros(3), hips=HIPS, spine=SPINE, chest=CHEST, neck=NECK, head=HEAD, jaw=JAW, cap=CAP, cap_tip=CAP_TIP,
    ear_l=EAR, upperarm_l=SHOULDER, forearm_l=ELBOW, hand_l=WRIST, claw_l=KNUCKLE, thigh_l=HIP, shin_l=KNEE,
    foot_l=ANKLE))

# bone -> (parent, tail)
BONES = dict(
    root=(None, (0.0, 0.0, 0.12)), hips=("root", SPINE), spine=("hips", CHEST), chest=("spine", NECK),
    neck=("chest", HEAD), head=("neck", HEAD + (0.0, -0.05, 0.17)), jaw=("head", JAW + (0.0, -0.2, -0.02)),
    cap=("head", CAP_TIP), cap_tip=("cap", POINT))
for side, flip in (("_l", 1.0), ("_r", -1.0)):
    at = lambda p: np.asarray(p) * (flip, 1.0, 1.0)
    BONES.update({
        "ear" + side: ("head", at(EAR_TIP)), "upperarm" + side: ("chest", at(ELBOW)),
        "forearm" + side: ("upperarm" + side, at(WRIST)), "hand" + side: ("forearm" + side, at(KNUCKLE)),
        "claw" + side: ("hand" + side, at(CLAW)), "thigh" + side: ("hips", at(KNEE)),
        "shin" + side: ("thigh" + side, at(ANKLE)), "foot" + side: ("shin" + side, at(TOES))})


def _torso(form, sides, step):
    hips, spine, chest, neck = {"hips": 1.0}, {"spine": 1.0}, {"chest": 1.0}, {"neck": 1.0}
    straps = [0.125, 0.375, 0.625, 0.875] if sides > 4 else []

    def colour(t, turn):
        if t < 2.35:
            return PAL["shorts"]
        if t > 6.0:
            return PAL["skin"]
        return PAL["braces"] if any(abs(turn - s) < 0.5 / sides for s in straps) else PAL["shirt"]
    form.tube([((0.0, 0.17, 0.50), 0.0, hips), ((0.0, 0.15, 0.55), (0.085, 0.075, 0.07), hips),
               ((0.0, 0.12, 0.61), (0.09, 0.08, 0.08), hips),
               ((0.0, 0.06, 0.71), (0.085, 0.07, 0.098), {"hips": 0.3, "spine": 0.7}),
               ((0.0, -0.04, 0.80), (0.095, 0.078, 0.082), {"spine": 0.4, "chest": 0.6}),
               ((0.0, -0.13, 0.87), (0.108, 0.074, 0.06), chest),
               ((0.0, -0.18, 0.90), (0.06, 0.05, 0.045), {"chest": 0.6, "neck": 0.4}),
               ((0.0, -0.245, 0.925), (0.04, 0.038, 0.035), neck), ((0.0, -0.27, 0.94), 0.0, {"head": 1.0})],
              colour, sides, step, seed=0.0)


def _head(form, side, sides, step, small):
    head, jaw = {"head": 1.0}, {"jaw": 1.0}
    few = max(3, sides // 2)
    at = lambda p: HEAD + np.asarray(p)
    skull = form.tube([(at((0.0, 0.085, 0.075)), 0.0, head), (at((0.0, 0.05, 0.08)), (0.075, 0.07, 0.03), head),
                       (at((0.0, -0.02, 0.08)), (0.10, 0.085, 0.02), head), (at((0.0, -0.10, 0.07)), (0.095, 0.07, 0.012), head),
                       (at((0.0, -0.17, 0.058)), (0.075, 0.048, 0.01), head),
                       (at((0.0, -0.215, 0.05)), (0.05, 0.03, 0.008), head), (at((0.0, -0.235, 0.048)), 0.0, head)],
                      lambda t, turn: PAL["mouth"] if turn > 0.5 and t > 1.5 else PAL["skin"], sides, step, seed=1.0)
    chin = form.tube([(at((0.0, 0.0, 0.055)), 0.0, jaw), (at((0.0, -0.04, 0.045)), (0.092, 0.006, 0.04), jaw),
                      (at((0.0, -0.10, 0.04)), (0.09, 0.006, 0.045), jaw), (at((0.0, -0.17, 0.035)), (0.07, 0.006, 0.035), jaw),
                      (at((0.0, -0.21, 0.035)), (0.045, 0.005, 0.02), jaw), (at((0.0, -0.228, 0.036)), 0.0, jaw)],
                     lambda t, turn: PAL["mouth"] if turn < 0.5 else PAL["skin"], sides, step, seed=2.0)
    form.tube([(at((0.0, -0.17, 0.08)), 0.0, head), (at((0.0, -0.19, 0.085)), (0.03, 0.028), head),
               (at((0.0, -0.26, 0.088)), (0.02, 0.018), head), (at((0.0, -0.325, 0.108)), 0.0, head)],
              PAL["skin_low"], few, step, seed=3.0)

    # the grin: a crescent of teeth round the muzzle from cheek to cheek, and a lower row that shows as the jaw drops
    def row(tube, span, hold, tall, hangs, lifted, jagged):
        count = 25 if small else 9
        near, far = [], []
        for k in range(count):
            f = k / (count - 1)
            t = span[0] + (span[1] - span[0]) * (1.0 - abs(2.0 * f - 1.0))
            p = tube.at(t, 0.0 if f < 0.5 else 0.5, lifted)
            swell = np.sin(np.pi * f) ** 0.4
            curl = 0.03 * (1.0 - swell)
            bite = 0.7 if jagged and small and k % 2 else 1.0
            near.append(p + Z * (tall * swell + curl))
            far.append(p + Z * (curl - hangs * swell * bite))
        form.strip(near, far, PAL["teeth"], hold, HEAD + (0.0, -0.08, 0.06), seed=4.0)
    row(skull, (1.7, 5.55), head, 0.014, 0.034, 0.005, True)
    if small:
        row(chin, (0.8, 4.6), jaw, 0.022, 0.0, -0.004, False)

    eye, out = skull.at(3.1, 0.13), skull.out(3.1, 0.13)
    side.tube([(eye - out * 0.008, 0.0, head), (eye - out * 0.006, 0.029, head), (eye + out * 0.005, 0.027, head),
               (eye + out * 0.007, 0.0, head)], PAL["eye"], sides, 1.0, across=Z, seed=5.0)
    if small:
        side.tube([(eye + out * 0.006, 0.011, head), (eye + out * 0.009, 0.010, head), (eye + out * 0.0095, 0.0, head)],
                  PAL["pupil"], few, 1.0, across=Z, seed=5.0)
    ear, ear_tip = at((0.092, 0.01, 0.10)), at((0.26, 0.10, 0.17))
    side.tube([(_on(ear, ear_tip, -0.08), (0.014, 0.036), head), (_on(ear, ear_tip, 0.45), (0.009, 0.026), {"ear_l": 1.0}),
               (ear_tip, 0.0, {"ear_l": 1.0})], PAL["skin_low"], few, step * 2.0, across=AHEAD, seed=6.0)

    flop, tip = {"cap": 1.0}, {"cap_tip": 1.0}
    form.tube([(at((0.0, 0.0, 0.10)), 0.0, head), (at((0.0, -0.005, 0.118)), (0.122, 0.108), head),
               (at((0.0, 0.005, 0.15)), (0.092, 0.082), head), (at((0.0, 0.03, 0.26)), (0.058, 0.052), {"head": 0.4, "cap": 0.6}),
               (at((0.0, 0.07, 0.38)), (0.03, 0.028), flop), (at((0.0, 0.13, 0.465)), 0.014, {"cap": 0.3, "cap_tip": 0.7}),
               (at((0.0, 0.21, 0.49)), 0.0, tip)], lambda t, turn: PAL["cap_band"] if 1.0 < t < 2.0 else PAL["cap"], sides, step, seed=7.0)


def _arm(form, sides, step, small):
    chest, upper, fore, hand, claw = {"chest": 1.0}, {"upperarm_l": 1.0}, {"forearm_l": 1.0}, {"hand_l": 1.0}, {"claw_l": 1.0}
    form.tube([(SHOULDER + (-0.02, 0.0, 0.03), 0.0, chest), (SHOULDER, 0.036, {"chest": 0.5, "upperarm_l": 0.5}),
               (_on(SHOULDER, ELBOW, 0.3), 0.026, upper), (_on(SHOULDER, ELBOW, 0.85), 0.023, upper),
               (ELBOW, 0.03, {"upperarm_l": 0.5, "forearm_l": 0.5}), (_on(ELBOW, WRIST, 0.25), 0.024, fore),
               (WRIST, 0.02, {"forearm_l": 0.7, "hand_l": 0.3}), (_on(WRIST, KNUCKLE, 0.5), (0.03, 0.016), hand),
               (KNUCKLE, (0.033, 0.014), hand), (KNUCKLE + (0.0, -0.004, -0.016), 0.0, hand)],
              lambda t, turn: PAL["shirt"] if t < 1.7 else PAL["skin"], sides, step, seed=8.0)
    few = max(3, sides // 3)
    for off, long in (((-0.03, 0.9), (0.0, 1.0), (0.03, 0.9)) if small else ((0.0, 1.0),)):
        base = KNUCKLE + (off, 0.0, 0.0)
        tip = base + (CLAW - KNUCKLE) * long + (off * 0.5, 0.0, 0.0)
        form.tube([(base + (0.0, 0.01, 0.012), 0.0, claw), (base, 0.012 if small else 0.03, claw),
                   (_on(base, tip, 0.5) + (0.0, 0.0, 0.018), 0.009 if small else 0.02, claw), (tip, 0.0, claw)],
                  PAL["claw"], few, step * 2.0, seed=9.0)


def _leg(form, sides, step, small):
    hips, thigh, shin, foot = {"hips": 1.0}, {"thigh_l": 1.0}, {"shin_l": 1.0}, {"foot_l": 1.0}
    form.tube([(HIP + (0.0, 0.01, 0.05), 0.0, hips), (HIP, 0.05, {"hips": 0.5, "thigh_l": 0.5}),
               (_on(HIP, KNEE, 0.45), 0.042, thigh), (_on(HIP, KNEE, 0.55), 0.03, thigh),
               (KNEE, 0.033, {"thigh_l": 0.5, "shin_l": 0.5}), (_on(KNEE, ANKLE, 0.3), 0.027, shin),
               (ANKLE, 0.022, {"shin_l": 0.7, "foot_l": 0.3}), (ANKLE + (0.0, 0.01, -0.03), 0.0, foot)],
              lambda t, turn: PAL["shorts"] if t < 2.5 else PAL["skin"], sides, step, seed=10.0)
    form.tube([((0.085, 0.13, 0.03), 0.0, foot), ((0.085, 0.10, 0.035), 0.03, foot),
               ((0.085, 0.05, 0.04), (0.035, 0.04, 0.035), foot), ((0.09, -0.04, 0.028), (0.04, 0.022, 0.026), foot),
               ((0.095, -0.12, 0.02), (0.045, 0.014, 0.018), foot), (TOES, 0.0, foot)],
              PAL["skin_low"], max(4, sides * 2 // 3), step, seed=11.0)
    if small:
        for off in (-0.026, 0.026):
            base = np.array((0.095 + off, -0.125, 0.022))
            form.tube([(base + (0.0, 0.02, 0.0), 0.0, foot), (base, 0.011, foot), (base + (off * 0.4, -0.07, -0.014), 0.0, foot)],
                      PAL["claw"], 3, 1.0, seed=12.0)


def build(level):
    """Every form of the figure at a detail level, 0 the finest."""
    sides, step, small = DETAIL[level]
    figure, side = Form(), Form()
    _torso(figure, sides, step)
    head, ears = Form(), Form()
    _head(head, ears, sides, step / BIG_HEAD, small)
    figure.add(head.scaled(BIG_HEAD, HEAD))
    side.add(ears.scaled(BIG_HEAD, HEAD))
    _arm(side, max(4, sides * 2 // 3), step, small)
    _leg(side, max(4, sides * 2 // 3), step, small)
    figure.add(side)
    figure.add(side.mirrored())
    return figure
