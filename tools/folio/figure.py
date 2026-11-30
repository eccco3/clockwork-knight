"""The Folio grinner as it is drawn: a squat storybook goblin, pot-bellied and bandy-legged, with a head as wide as
its shoulders and a grin of square teeth from cheek to cheek under round yellow eyes and a long drooping nose, leaf
ears, a deep-blue knitted cap whose tail flops behind with a bobble on it, a striped shirt under red braces, brown
shorts, big flat feet, and arms long enough for its three claws to hang by its shins. Its joints, its bones and its
forms, at rest.

A point's colour is flat paint; its alpha is the number of the part it belongs to, for the style's lens to draw a
line where one part meets another (styles/folio/figure.gdshader).
"""
import numpy as np
from .form import Form, srgb

X, Y, Z = np.array((1.0, 0.0, 0.0)), np.array((0.0, 1.0, 0.0)), np.array((0.0, 0.0, 1.0))
AHEAD = -Y


def _paint(colour, part):
    return np.append(srgb(colour), 0.45 + 0.038 * part)


PAL = dict(skin=_paint((0.76, 0.71, 0.80), 0), skin_low=_paint((0.69, 0.62, 0.74), 0), cap=_paint((0.17, 0.23, 0.42), 1),
           band=_paint((0.26, 0.33, 0.54), 2), bobble=_paint((0.93, 0.90, 0.80), 3), shirt=_paint((0.92, 0.88, 0.76), 4),
           stripe=_paint((0.22, 0.29, 0.50), 4), braces=_paint((0.71, 0.32, 0.27), 5), shorts=_paint((0.52, 0.41, 0.32), 6),
           teeth=_paint((0.98, 0.96, 0.87), 7), mouth=_paint((0.30, 0.14, 0.22), 8), eye=_paint((0.98, 0.91, 0.56), 9),
           pupil=_paint((0.10, 0.11, 0.19), 10), claw=_paint((0.91, 0.86, 0.73), 11))

# Each detail level: the sides of the head's tubes, of the body's and of the limbs', the metres between rings, and
# whether it keeps the small things.
DETAIL = [(32, 18, 12, 0.02, True), (20, 12, 8, 0.035, True), (12, 8, 6, 0.06, False), (8, 6, 4, 0.1, False)]
LEVELS = len(DETAIL)


def _left(joints):
    out = dict(joints)
    out.update({name[:-2] + "_r": p * (-1.0, 1.0, 1.0) for name, p in joints.items() if name.endswith("_l")})
    return out


def _on(a, b, share):
    return a + (b - a) * share


HIPS, SPINE, CHEST = np.array((0.0, 0.02, 0.45)), np.array((0.0, 0.0, 0.54)), np.array((0.0, -0.01, 0.63))
NECK, HEAD = np.array((0.0, -0.03, 0.72)), np.array((0.0, -0.05, 0.79))
SKULL = HEAD + (0.0, -0.05, 0.17)              # the middle of its head
NOSE, NOSE_TIP = SKULL + (0.0, -0.19, 0.01), SKULL + (0.0, -0.33, -0.085)
CAP, CAP_TIP, CAP_END = SKULL + (0.0, 0.03, 0.2), SKULL + (0.0, 0.14, 0.25), SKULL + (0.0, 0.25, 0.16)
EAR, EAR_TIP = SKULL + (0.17, 0.0, 0.02), SKULL + (0.43, 0.08, 0.10)
SHOULDER, ELBOW, WRIST = np.array((0.15, 0.0, 0.67)), np.array((0.19, 0.06, 0.48)), np.array((0.20, -0.03, 0.27))
KNUCKLE, CLAW = np.array((0.20, -0.06, 0.19)), np.array((0.20, -0.03, 0.10))
HIP, KNEE, ANKLE, TOES = np.array((0.08, 0.02, 0.42)), np.array((0.125, -0.02, 0.24)), np.array((0.10, 0.03, 0.075)), \
    np.array((0.11, -0.20, 0.02))

JOINTS = _left(dict(
    root=np.zeros(3), hips=HIPS, spine=SPINE, chest=CHEST, neck=NECK, head=HEAD, nose=NOSE, cap=CAP, cap_tip=CAP_TIP,
    ear_l=EAR, upperarm_l=SHOULDER, forearm_l=ELBOW, hand_l=WRIST, claw_l=KNUCKLE, thigh_l=HIP, shin_l=KNEE,
    foot_l=ANKLE))

# bone -> (parent, tail)
BONES = dict(
    root=(None, (0.0, 0.0, 0.12)), hips=("root", SPINE), spine=("hips", CHEST), chest=("spine", NECK),
    neck=("chest", HEAD), head=("neck", SKULL + (0.0, 0.0, 0.12)), nose=("head", NOSE_TIP),
    cap=("head", CAP_TIP), cap_tip=("cap", CAP_END))
for side, flip in (("_l", 1.0), ("_r", -1.0)):
    at = lambda p: np.asarray(p) * (flip, 1.0, 1.0)
    BONES.update({
        "ear" + side: ("head", at(EAR_TIP)), "upperarm" + side: ("chest", at(ELBOW)),
        "forearm" + side: ("upperarm" + side, at(WRIST)), "hand" + side: ("forearm" + side, at(KNUCKLE)),
        "claw" + side: ("hand" + side, at(CLAW)), "thigh" + side: ("hips", at(KNEE)),
        "shin" + side: ("thigh" + side, at(ANKLE)), "foot" + side: ("shin" + side, at(TOES))})

# The head, as an egg about SKULL: its half width, height above and below, and depth ahead and behind.
WIDE, ABOVE, BELOW, FRONT, BACK = 0.205, 0.185, 0.16, 0.2, 0.19


def face_at(x, z, lifted=0.0):
    """The point of the head's front at `x` across and `z` up from its middle, raised `lifted` off it."""
    s = 1.0 - (x / WIDE) ** 2 - (z / (ABOVE if z > 0.0 else BELOW)) ** 2
    deep = FRONT * np.sqrt(max(s, 0.0))
    out = np.array((x / WIDE ** 2, -deep / FRONT ** 2, z / (ABOVE if z > 0.0 else BELOW) ** 2))
    return SKULL + (x, -deep, z) + out / np.linalg.norm(out) * lifted


def grin(x):
    """The heights of the top and the bottom of its grin at `x` across, from the middle of its head."""
    return -0.055 + 1.4 * x * x, -0.12 + 2.0 * x * x


GRIN = 0.17                                    # how far its grin reaches to either side


def _torso(form, sides, step, small):
    hips, spine, chest, neck = {"hips": 1.0}, {"spine": 1.0}, {"chest": 1.0}, {"neck": 1.0}
    # (height, how far back its middle lies, radii across, behind and ahead, held by)
    rows = [(0.36, 0.03, 0.0, hips), (0.38, 0.03, (0.10, 0.08, 0.09), hips), (0.42, 0.025, (0.135, 0.105, 0.115), hips),
            (0.47, 0.015, (0.146, 0.11, 0.14), hips), (0.505, 0.01, (0.155, 0.11, 0.165), {"hips": 0.6, "spine": 0.4}),
            (0.54, 0.005, (0.156, 0.105, 0.17), spine), (0.575, 0.0, (0.15, 0.10, 0.16), {"spine": 0.6, "chest": 0.4}),
            (0.61, -0.005, (0.14, 0.098, 0.14), {"spine": 0.3, "chest": 0.7}), (0.645, -0.01, (0.135, 0.094, 0.115), chest),
            (0.68, -0.015, (0.128, 0.085, 0.09), chest), (0.71, -0.02, (0.09, 0.065, 0.065), {"chest": 0.7, "neck": 0.3}),
            (0.745, -0.03, (0.055, 0.05, 0.05), neck), (0.79, -0.045, (0.05, 0.045, 0.045), {"neck": 0.5, "head": 0.5}),
            (0.83, -0.06, 0.0, {"head": 1.0})]

    def colour(t, turn, where):
        if t < 3.0:
            return PAL["shorts"]
        if t >= 10.0:
            return PAL["skin"]
        return PAL["stripe"] if small and int(t) % 2 == 0 and t < 9.0 else PAL["shirt"]
    torso = form.tube([((0.0, y, z), r, hold) for z, y, r, hold in rows], colour, sides, step)
    # braces: from the waist in front, over the shoulder and down to the waist behind
    for flip in (1.0, -1.0):
        path = [(torso.at(3.1, 0.86 if flip > 0 else 0.64, 0.004), hips), (torso.at(6.0, 0.86 if flip > 0 else 0.64, 0.004), chest),
                (torso.at(8.6, 0.9 if flip > 0 else 0.6, 0.006), chest), ((0.088 * flip, -0.012, 0.722), chest),
                (torso.at(8.6, 0.1 if flip > 0 else 0.4, 0.006), chest), (torso.at(6.0, 0.14 if flip > 0 else 0.36, 0.004), chest),
                (torso.at(3.1, 0.14 if flip > 0 else 0.36, 0.004), hips)]
        form.tube([(p, (0.016, 0.0045, 0.0045), hold) for p, hold in path], PAL["braces"], max(4, sides // 3), step, across=X)
    return torso


def _head(form, side, sides, step, small):
    head, nose = {"head": 1.0}, {"nose": 1.0}
    few = max(4, sides // 2)
    q = lambda p: SKULL + np.asarray(p)
    # lofted from the chin up to the crown, so that the pen's strokes ring it and gather only where the neck and the
    # cap hide them
    form.tube([(q((0.0, 0.0, f * (ABOVE if f > 0.0 else BELOW))), (WIDE * s, BACK * s, FRONT * s) if s > 0.0 else 0.0, head)
               for f, s in ((f, np.sqrt(1.0 - f * f)) for f in (-1.0, -0.96, -0.85, -0.6, -0.3, 0.0, 0.3, 0.6, 0.85, 0.96, 1.0))],
              PAL["skin"], sides, step)

    # its grin, a ribbon over the face from cheek to cheek, pinched to a point at either corner
    def lips(x, down):
        top, bottom = grin(x)
        half = 0.5 * (top - bottom) * np.sqrt(np.clip((1.12 * GRIN - abs(x)) / (0.2 * GRIN), 0.0, 1.0))
        return 0.5 * (top + bottom) + half * (1.0 - 2.0 * down)
    xs = np.linspace(-1.12, 1.12, max(6, sides // 2) + 1) * GRIN
    form.sheet([[face_at(x, lips(x, down), 0.002) for x in xs] for down in np.linspace(0.0, 1.0, 5)], PAL["mouth"], head,
               SKULL)

    # square teeth along the grin, the upper row hanging from its top and the lower standing on its bottom
    count = 11 if small else 7
    for row, (lip, long) in enumerate(((0, 0.026), (1, 0.017))):
        for k in range(count):
            x0 = GRIN * (2.0 * (k + 0.1) / count - 1.0) * 0.92
            x1 = GRIN * (2.0 * (k + 0.9) / count - 1.0) * 0.92
            edge = [(x, grin(x)[lip]) for x in (x0, x1)]
            hangs = -long if lip == 0 else long
            near = [face_at(x, z + 0.002 * np.sign(hangs), 0.005) for x, z in edge]
            far = [face_at(x, z + hangs * (1.0 - 0.25 * abs(x) / GRIN), 0.005) for x, z in edge]
            if row == 1 and not small:
                continue
            form.strip(near, far, PAL["teeth"], head, SKULL)

    # the nose, drooping from between its eyes to over its grin
    form.tube([(face_at(0.0, 0.015, -0.01), 0.0, head), (face_at(0.0, 0.01, 0.0), (0.04, 0.038, 0.032), head),
               (_on(NOSE, NOSE_TIP, 0.35) + (0.0, 0.0, 0.012), (0.032, 0.03, 0.028), nose),
               (_on(NOSE, NOSE_TIP, 0.75), (0.026, 0.024, 0.024), nose), (NOSE_TIP, (0.022, 0.02, 0.02), nose),
               (NOSE_TIP + (0.0, -0.012, -0.012), 0.0, nose)], PAL["skin_low"], few, step, across=X)

    # round eyes either side of it, a pupil in each
    eye = face_at(0.076, 0.025, 0.0)
    out = (eye - SKULL) / np.array((WIDE, FRONT, ABOVE)) ** 2
    out /= np.linalg.norm(out)
    side.tube([(eye - out * 0.012, 0.0, head), (eye - out * 0.006, 0.047, head), (eye + out * 0.006, 0.044, head),
               (eye + out * 0.009, 0.0, head)], PAL["eye"], few, 1.0, across=Z, flat=(X, Z))
    look = eye + out * 0.008 + (-0.012, -0.004, -0.006)
    side.tube([(look - out * 0.003, 0.0, head), (look, 0.017 if small else 0.02, head), (look + out * 0.004, 0.0, head)],
              PAL["pupil"], max(4, few // 2), 1.0, across=Z, flat=(X, Z))

    # leaf ears, out to either side and a little back
    side.tube([(SKULL + (0.15, 0.0, 0.015), (0.014, 0.04), head), (_on(EAR, EAR_TIP, 0.3), (0.012, 0.058), {"ear_l": 1.0}),
               (_on(EAR, EAR_TIP, 0.65), (0.01, 0.05), {"ear_l": 1.0}), (_on(EAR, EAR_TIP, 0.9), (0.007, 0.022), {"ear_l": 1.0}),
               (EAR_TIP, 0.0, {"ear_l": 1.0})], PAL["skin_low"], few, step, across=AHEAD)

    # the knitted cap: a ribbed band and a dome, out of whose top a tail rises and flops behind, a bobble at its end
    cap, tip = {"cap": 1.0}, {"cap_tip": 1.0}
    form.tube([(q((0.0, 0.0, 0.06)), (0.185, 0.17, 0.18), head), (q((0.0, 0.005, 0.08)), (0.206, 0.196, 0.203), head),
               (q((0.0, 0.01, 0.12)), (0.19, 0.18, 0.186), head), (q((0.0, 0.015, 0.16)), (0.156, 0.15, 0.148), head),
               (q((0.0, 0.02, 0.19)), (0.11, 0.105, 0.1), head), (q((0.0, 0.025, 0.205)), 0.0, head)],
              lambda t, turn, where: PAL["band"] if t < 1.6 else PAL["cap"], sides, step)
    form.tube([(q((0.0, 0.0, 0.15)), 0.0, head), (q((0.0, 0.01, 0.185)), 0.09, {"head": 0.7, "cap": 0.3}),
               (q((0.0, 0.05, 0.225)), 0.068, cap), (CAP_TIP, 0.048, {"cap": 0.6, "cap_tip": 0.4}),
               (q((0.0, 0.2, 0.225)), 0.033, tip), (CAP_END + (0.0, 0.0, 0.02), 0.02, tip), (CAP_END, 0.0, tip)],
              PAL["cap"], sides, step)
    bob = CAP_END + (0.0, 0.01, -0.01)
    form.tube([(bob + (0.0, 0.0, 0.048), 0.0, tip), (bob + (0.0, 0.0, 0.034), 0.034, tip), (bob, 0.048, tip),
               (bob - (0.0, 0.0, 0.034), 0.034, tip), (bob - (0.0, 0.0, 0.048), 0.0, tip)], PAL["bobble"], few, step, across=X)


def _arm(form, sides, step, small):
    chest, upper, fore, hand, claw = {"chest": 1.0}, {"upperarm_l": 1.0}, {"forearm_l": 1.0}, {"hand_l": 1.0}, {"claw_l": 1.0}
    form.tube([(SHOULDER + (-0.03, 0.0, 0.02), 0.0, chest), (SHOULDER, 0.03, {"chest": 0.5, "upperarm_l": 0.5}),
               (_on(SHOULDER, ELBOW, 0.3), 0.027, upper), (_on(SHOULDER, ELBOW, 0.85), 0.025, upper),
               (ELBOW, 0.03, {"upperarm_l": 0.5, "forearm_l": 0.5}), (_on(ELBOW, WRIST, 0.3), 0.027, fore),
               (_on(ELBOW, WRIST, 0.85), 0.024, fore), (WRIST, 0.028, {"forearm_l": 0.7, "hand_l": 0.3}),
               (_on(WRIST, KNUCKLE, 0.5), (0.046, 0.022), hand), (KNUCKLE, (0.044, 0.02), hand),
               (KNUCKLE + (0.0, -0.004, -0.018), 0.0, hand)], PAL["skin"], sides, step)
    # a puffed short sleeve with a stripe at its hem
    form.tube([(SHOULDER + (-0.02, 0.0, 0.03), 0.0, chest), (SHOULDER + (0.0, 0.0, 0.01), 0.056, {"chest": 0.5, "upperarm_l": 0.5}),
               (_on(SHOULDER, ELBOW, 0.22), 0.052, upper), (_on(SHOULDER, ELBOW, 0.36), 0.046, upper),
               (_on(SHOULDER, ELBOW, 0.42), 0.02, upper)],
              lambda t, turn, where: PAL["stripe"] if 1.9 < t < 3.0 and small else PAL["shirt"], sides, step * 0.6)
    few = max(3, sides // 3)
    for off, long in (((-0.028, 0.85), (0.0, 1.0), (0.028, 0.85)) if small else ((0.0, 1.0),)):
        base = KNUCKLE + (off, 0.0, -0.01)
        tip = base + (CLAW - KNUCKLE) * long + (off * 0.4, 0.0, 0.0)
        form.tube([(base + (0.0, 0.01, 0.012), 0.0, claw), (base, 0.011 if small else 0.028, claw),
                   (_on(base, tip, 0.5) + (0.0, -0.016, 0.0), 0.008 if small else 0.02, claw), (tip, 0.0, claw)],
                  PAL["claw"], few, step * 2.0)


def _leg(form, sides, step, small):
    hips, thigh, shin, foot = {"hips": 1.0}, {"thigh_l": 1.0}, {"shin_l": 1.0}, {"foot_l": 1.0}
    form.tube([(HIP + (-0.01, 0.0, 0.04), 0.0, hips), (HIP, 0.03, {"hips": 0.5, "thigh_l": 0.5}),
               (_on(HIP, KNEE, 0.5), 0.026, thigh), (_on(HIP, KNEE, 0.85), 0.025, thigh),
               (KNEE, 0.032, {"thigh_l": 0.5, "shin_l": 0.5}), (_on(KNEE, ANKLE, 0.3), 0.026, shin),
               (_on(KNEE, ANKLE, 0.8), 0.022, shin), (ANKLE, 0.026, {"shin_l": 0.7, "foot_l": 0.3}),
               (ANKLE + (0.0, 0.01, -0.03), 0.0, foot)], PAL["skin"], sides, step)
    # the shorts' leg, wide over the thigh
    form.tube([(HIP + (-0.03, 0.0, 0.05), 0.0, hips), (HIP + (0.0, 0.0, 0.01), 0.08, {"hips": 0.6, "thigh_l": 0.4}),
               (_on(HIP, KNEE, 0.3), 0.074, {"hips": 0.2, "thigh_l": 0.8}), (_on(HIP, KNEE, 0.45), 0.07, thigh),
               (_on(HIP, KNEE, 0.5), 0.028, thigh)], PAL["shorts"], sides, step * 0.6)
    form.tube([(ANKLE + (0.0, 0.09, -0.04), 0.0, foot), (ANKLE + (0.0, 0.07, -0.035), (0.04, 0.03, 0.03), foot),
               (ANKLE + (0.002, 0.0, -0.03), (0.05, 0.048, 0.035), foot), (ANKLE + (0.006, -0.11, -0.045), (0.058, 0.03, 0.024), foot),
               (TOES + (0.0, 0.03, 0.0), (0.055, 0.022, 0.017), foot), (TOES, 0.0, foot)],
              PAL["skin_low"], max(6, sides), step, across=X)
    if small:
        for off in (-0.032, 0.0, 0.032):
            base = TOES + (off, 0.035, 0.004)
            form.tube([(base + (0.0, 0.02, 0.0), 0.0, foot), (base, 0.01, foot),
                       (base + (off * 0.3, -0.04, -0.012), 0.0, foot)], PAL["claw"], 4, 1.0)


def build(level):
    """Every form of the figure at a detail level, 0 the finest."""
    head_sides, sides, limb, step, small = DETAIL[level]
    figure, side = Form(), Form()
    _torso(figure, sides, step, small)
    _head(figure, side, head_sides, step, small)
    _arm(side, limb, step, small)
    _leg(side, limb, step, small)
    figure.add(side)
    figure.add(side.mirrored())
    return figure
