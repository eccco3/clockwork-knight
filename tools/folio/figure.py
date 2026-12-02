"""The Folio grinner as it is drawn: the realistic grinner of tools/grinner, on its landmarks and in its clothes. A
ten-year-old's head, its heavy bowl cut low over the brows and its ears standing off it, black eyes in dark sockets
and a grin of small teeth that runs past them under a short turned-up nose; a thin neck in a band collar; a linen
shirt buttoned down a placket, its sleeves cut for a shorter arm, under braces that meet in a Y behind; short wool
trousers to above the knee; long arms whose dead-dark fingers end in hooked claws below the knee, and legs that
fold the wrong way onto long bare feet. Its joints, its bones and its forms, at rest. The scuttler is the same
figure, hinged as the realistic one is: its lower jaw swings open, its thumbs give against the ground and its toes
bend at the ball.

A point's colour is flat paint; its alpha is the number of the part it belongs to, for the style's lens to draw a
line where one part meets another (styles/folio/figure.gdshader). The line falls in the part numbered higher, so
small pale parts are numbered low and keep their paint clean.
"""
import numpy as np
from grinner import body as real, head as real_head
from .form import Form, srgb

X, Y, Z = np.array((1.0, 0.0, 0.0)), np.array((0.0, 1.0, 0.0)), np.array((0.0, 0.0, 1.0))
AHEAD = -Y
PARTS = ("skin", "teeth", "button", "shirt", "placket", "collar", "braces", "shorts", "claw", "eye", "hair", "lock",
         "maw")


def _paint(colour, part):
    return np.append(srgb(colour), 0.45 + 0.038 * PARTS.index(part))


PAL = dict(skin=_paint((0.78, 0.72, 0.78), "skin"), low=_paint((0.70, 0.63, 0.72), "skin"),
           dead=_paint((0.55, 0.49, 0.59), "skin"), scraped=_paint((0.76, 0.56, 0.62), "skin"),
           ear=_paint((0.79, 0.69, 0.75), "skin"), socket=_paint((0.67, 0.58, 0.68), "skin"),
           rim=_paint((0.66, 0.37, 0.45), "skin"), lip=_paint((0.60, 0.38, 0.45), "skin"),
           teeth=_paint((0.93, 0.89, 0.74), "teeth"), bone=_paint((0.93, 0.90, 0.81), "button"),
           brass=_paint((0.84, 0.68, 0.33), "button"), shirt=_paint((0.85, 0.82, 0.72), "shirt"),
           cuff=_paint((0.68, 0.62, 0.53), "shirt"), placket=_paint((0.79, 0.75, 0.65), "placket"),
           collar=_paint((0.85, 0.82, 0.72), "collar"), braces=_paint((0.32, 0.23, 0.20), "braces"),
           shorts=_paint((0.33, 0.31, 0.32), "shorts"), hem=_paint((0.24, 0.22, 0.24), "shorts"),
           claw=_paint((0.21, 0.19, 0.24), "claw"), eye=_paint((0.09, 0.09, 0.14), "eye"),
           hair=_paint((0.25, 0.22, 0.23), "hair"), under=_paint((0.17, 0.15, 0.17), "hair"),
           streak=_paint((0.35, 0.30, 0.30), "hair"), lock=_paint((0.35, 0.30, 0.30), "lock"),
           maw=_paint((0.20, 0.09, 0.14), "maw"))

# Each detail level: the sides of the head's rings, of the body's and of the limbs', the metres between rings, its
# teeth in a row, and how many of the small things it keeps: at 2 fingers, toes, buttons and the locks of its fringe,
# at 1 its fingers alone.
DETAIL = [(28, 18, 10, 0.022, 18, 2), (18, 12, 7, 0.04, 12, 1), (12, 8, 5, 0.07, 8, 0), (8, 6, 4, 0.11, 0, 0)]
LEVELS = len(DETAIL)


def _left(joints):
    out = dict(joints)
    out.update({name[:-2] + "_r": p * (-1.0, 1.0, 1.0) for name, p in joints.items() if name.endswith("_l")})
    return out


def _on(a, b, share):
    return a + (b - a) * share


# The realistic grinner's landmarks (tools/grinner/body.py), and its middle as tools/grinner/rig.py lays it.
HIP, KNEE, ANKLE, SHOULDER, ELBOW, WRIST = real.HIP, real.KNEE, real.ANKLE, real.SHOULDER, real.ELBOW, real.WRIST
NECK, HEAD, HAND, CUFF, HEM = real.NECK_A, real.NECK_B, real.HF, real.CUFF, real.HEM
PELVIS, WAIST, CHEST = np.array((0.0, HIP[1], HIP[2])), np.array((0.0, 0.015, 0.734)), np.array((0.0, 0.015, 0.860))
CROWN = HEAD + (0.0, -0.020, 0.130)
MIDDLE = real.FINGERS["middle"]
KNUCKLE, JOINT, CLAW = HAND.w(MIDDLE["chain"][0]), HAND.w(MIDDLE["chain"][1]), HAND.w(MIDDLE["claw"][0][-1])
THUMB_ROOT, THUMB_JOINT = HAND.w(real.THUMB["chain"][0]), HAND.w(real.THUMB["chain"][2])
BALL, TOE_TIP = real.from_foot([(0.0, 0.095, 0.012), (0.0, 0.142, 0.010)])
TOE_LINE = (0.097, -0.18)                        # where the toes bend, as the realistic rig has it: the foot frame's
                                                 # y at x = 0, and its slope across the foot
HINGE, CHIN = real_head.from_head(real_head.JAW_HINGE), real_head.from_head(real_head.CHIN)
FACE = real_head.from_head(np.zeros(3))         # between the eyes, in the middle of the skull
INSIDE = np.array((0.0, -0.026, 1.15))           # inside the head, which its paint faces away from

JOINTS = _left(dict(
    root=np.zeros(3), hips=PELVIS, spine=WAIST, chest=CHEST, neck=NECK, head=HEAD, upperarm_l=SHOULDER,
    forearm_l=ELBOW, hand_l=WRIST, claw_l=KNUCKLE, tip_l=JOINT, thigh_l=HIP, shin_l=KNEE, foot_l=ANKLE,
    toe_l=BALL, thumb_l=THUMB_ROOT, jaw=HINGE))

# bone -> (parent, tail)
BONES = dict(root=(None, (0.0, 0.0, 0.12)), hips=("root", WAIST), spine=("hips", CHEST), chest=("spine", NECK),
             neck=("chest", HEAD), head=("neck", CROWN))
for side, flip in (("_l", 1.0), ("_r", -1.0)):
    at = lambda p: np.asarray(p) * (flip, 1.0, 1.0)
    BONES.update({
        "upperarm" + side: ("chest", at(ELBOW)), "forearm" + side: ("upperarm" + side, at(WRIST)),
        "hand" + side: ("forearm" + side, at(KNUCKLE)), "claw" + side: ("hand" + side, at(JOINT)),
        "tip" + side: ("claw" + side, at(CLAW)), "thigh" + side: ("hips", at(KNEE)),
        "shin" + side: ("thigh" + side, at(ANKLE)), "foot" + side: ("shin" + side, at(BALL))})
# The scuttler's bones beyond these: the lower jaw, the thumbs and the toes.
HINGED = dict(jaw=("head", CHIN), thumb_l=("hand_l", THUMB_JOINT), thumb_r=("hand_r", THUMB_JOINT * (-1.0, 1.0, 1.0)),
              toe_l=("foot_l", TOE_TIP), toe_r=("foot_r", TOE_TIP * (-1.0, 1.0, 1.0)))

HELD = {bone: {bone: 1.0} for bone in ("hips", "spine", "chest", "neck", "head")}


def _both(a, b, share=0.5):
    return {a: 1.0 - share, b: share}


# ---------------------------------------------------------------- the head

# Level rings of its skin from under the chin to the crown, as the realistic head's lie without its ears, nose and
# hair: (height, middle, (across, behind, ahead)).
SKULL = [(1.036, -0.104, 0.0), (1.042, -0.100, (0.017, 0.010, 0.011)), (1.050, -0.078, (0.034, 0.044, 0.043)),
         (1.062, -0.066, (0.044, 0.053, 0.053)), (1.078, -0.055, (0.053, 0.061, 0.064)),
         (1.095, -0.046, (0.061, 0.070, 0.073)), (1.112, -0.037, (0.066, 0.079, 0.082)),
         (1.130, -0.031, (0.069, 0.087, 0.088)), (1.150, -0.027, (0.0715, 0.091, 0.091)),
         (1.170, -0.026, (0.0745, 0.093, 0.093)), (1.190, -0.026, (0.072, 0.090, 0.090)),
         (1.210, -0.026, (0.0655, 0.082, 0.082)), (1.228, -0.026, (0.055, 0.068, 0.068)),
         (1.242, -0.026, (0.041, 0.051, 0.051)), (1.252, -0.026, (0.024, 0.030, 0.030)), (1.257, -0.026, 0.0)]
# The realistic hair's dome, an ellipsoid round the skull: its middle, and its radii across, front to back and up.
DOME = real_head.from_head(real_head.HAIR_C), np.asarray(real_head.HAIR_R)


def _almond(wide, up, down, n, phase=0.5):
    """(across, up) at n points round an almond, from its outer corner over the top."""
    a = 2.0 * np.pi * (np.arange(n) + phase) / n
    s = np.sin(a)
    return np.stack([wide * np.cos(a), np.where(s > 0.0, up, down) * s], axis=1)


def _dome(turn, z):
    """The point of the hair's dome `turn` of the way round from the figure's left toward its back, at height `z`."""
    (cx, cy, cz), (rx, ry, rz) = DOME
    k = np.sqrt(max(1.0 - ((z - cz) / rz) ** 2, 0.0))
    a = turn * 2.0 * np.pi
    return np.array((np.cos(a) * rx * k, cy + np.sin(a) * ry * k, z))


def _hairline(turn):
    """The height of the hair's cut edge round the head: low over the brows, above the ears, down the nape."""
    a = turn * 2.0 * np.pi
    az = np.arctan2(abs(np.cos(a)) * DOME[1][0], -np.sin(a) * DOME[1][1])
    return FACE[2] + np.interp(az, real_head.HAIRLINE_AZ, real_head.HAIRLINE_Z)


# The bowl cut is combed out of a whorl behind the crown: the way to the whorl from the dome's middle, the turns
# the hair has still to go round it as it leaves it, and its locks. Lock k lies from PARTED[k] to PARTED[k + 1],
# in turns round the whorl from the front toward the figure's left, and its cut hangs HANGS[k] metres below the
# hairline. Before each lock of NOTCHED the cut is notched, (half as wide in turns, metres deep). Over each lock of
# STRANDS lies a strand of another paint, which comes to a point that share of the way from the whorl to the cut.
WHORL = np.array((0.10, 0.60, 0.80)) / np.linalg.norm((0.10, 0.60, 0.80))
SWIRL = 0.09
LOCKS = 16
PARTED = (np.arange(LOCKS) + np.random.default_rng(7).uniform(-0.22, 0.22, LOCKS)) / LOCKS
HANGS = np.random.default_rng(8).uniform(-0.003, 0.004, LOCKS)
NOTCHED, NOTCH = (1, 4, 8, 11, 14), (0.007, 0.013)
STRANDS = {0: 0.45, 2: 0.62, 5: 0.38, 7: 0.55, 10: 0.40, 12: 0.60, 14: 0.36}


def _ease(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3.0 - 2.0 * x)


def _combed(about, down, lifted=0.0):
    """The point of the hair's dome `down` radians from its whorl, `about` of the way round the whorl from the
    front toward the figure's left, raised `lifted` off the dome; and its turn round the head."""
    centre, radii = DOME
    ahead = AHEAD - np.dot(AHEAD, WHORL) * WHORL
    ahead /= np.linalg.norm(ahead)
    a = about * 2.0 * np.pi
    way = np.cos(down) * WHORL + np.sin(down) * (np.cos(a) * ahead + np.sin(a) * np.cross(WHORL, ahead))
    out = way / radii
    return centre + way * radii + out / np.linalg.norm(out) * lifted, np.arctan2(way[1], way[0]) / (2.0 * np.pi)


def _fringe(turn):
    """How much the hair at `turn` round the head is of the fringe over the brow."""
    return np.clip(1.0 - abs(turn % 1.0 - 0.75) / 0.2, 0.0, 1.0) ** 0.5


def _cut(about, hangs):
    """How far down from the whorl, in radians, the hair combed `about` of the way round it is cut: at the
    hairline, lower over the brow, and `hangs` metres lower still."""
    def above(down):
        p, turn = _combed(about, down)
        return p[2] - (_hairline(turn) - 0.006 * _fringe(turn) - hangs)
    hi = next(down for down in np.arange(0.4, np.pi, 0.1) if above(down) < 0.0)
    lo = hi - 0.1
    for _ in range(30):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if above(mid) > 0.0 else (lo, mid)
    return 0.5 * (lo + hi)


def _hung(about, cut, raised, f, over=0.0):
    """The hair combed `about` of the way round the whorl and cut `cut` radians from it, `f` of the way to its cut:
    it leaves the whorl turning, fills out as it falls, `raised` (0 to 1) into a lock's ridge, and stands off
    the head at its cut, most over the brow; `over` metres more lie over it."""
    stands = 0.003 + 0.004 * _fringe(_combed(about, cut)[1])
    lifted = 0.0025 * f + 0.0035 * raised * _ease(f / 0.4) + stands * _ease((f - 0.7) / 0.3) + over
    return _combed(about + SWIRL * (1.0 - f) ** 2, cut * f, lifted)[0]


def _under(head, about, cut):
    """The skin under the cut of the hair combed `about` of the way round the whorl."""
    p, turn = _combed(about, cut)
    return head.at(turn, p[2] + 0.003, 0.0004)


def _hair(form, head, sides, step, fine):
    """The bowl cut, heavy and low over the brows: locks combed out of the whorl, each raised into a ridge, to an
    uneven cut that stands off the head, is notched here and there, and rolls under onto the skin; and over some
    locks a strand of paler hair, drawn round by the lens as another part. Far off the locks are fewer, their
    ridges and notches go, and the strands are paint on the locks."""
    count = max(2, int(np.ceil(0.2 / step)))
    within = INSIDE + Z * 0.03
    kept = list(range(0, LOCKS, 1 if 2 * sides > LOCKS else 2))
    columns = []
    for k in kept:
        a, b = PARTED[k], PARTED[(k + 1) % LOCKS] + (k + 1) // LOCKS
        if fine and k in NOTCHED:
            columns += [(a - NOTCH[0], HANGS[k - 1], 0.5), (a, min(HANGS[k - 1], HANGS[k]) - NOTCH[1], 0.0), (a + NOTCH[0], HANGS[k], 0.5)]
        elif fine == 2:
            columns.append((a, min(HANGS[k - 1], HANGS[k]) - 0.003, 0.0))
        columns.append((0.5 * (a + b), HANGS[k], 1.0))
    columns = [(about, _cut(about, hangs), raised) for about, hangs, raised in columns]
    rings = [_combed(0.0, 0.0, 0.0015)[0]]
    rings += [[_hung(about, cut, raised, j / count) for about, cut, raised in columns] for j in range(1, count + 1)]
    rings.append([_under(head, about, cut) for about, cut, _ in columns])

    def paint(t, turn, where):
        if t > count:
            return PAL["under"]
        return PAL["streak"] if not fine and kept[int(turn * len(kept))] in STRANDS else PAL["hair"]
    form.loft(rings, paint, [HELD["head"]] * len(rings), phase=0.0, inside=within)
    if not fine:
        return
    for k, starts in STRANDS.items():
        a, b = PARTED[k], PARTED[(k + 1) % LOCKS] + (k + 1) // LOCKS
        middle, half = 0.5 * (a + b), 0.45 * (b - a)
        cuts = [_cut(middle + side * half, HANGS[k] + 0.003) for side in (-1.0, 0.0, 1.0)]
        shares = np.linspace(0.0, 1.0, max(3, int(np.ceil((1.0 - starts) * 0.2 / step)) + 1))
        lines = []
        for side, cut in zip((-1.0, 0.0, 1.0), cuts):
            line = []
            for share in shares:
                wide = max(0.05, min(1.0, share / 0.4) ** 0.8)
                over = 0.0006 + 0.003 * _ease(share / 0.3) if side == 0.0 else -0.0015
                line.append(_hung(middle + side * half * wide, cuts[1] + (cut - cuts[1]) * wide, 1.0 - 0.9 * wide * abs(side),
                                  starts + (1.0 - starts) * share, over))
            lines.append(line + [_under(head, middle + side * half, cut)])
        form.sheet(lines, PAL["lock"], HELD["head"], within)


def _eyes(side, head, n):
    """Black, held wide open, rimmed red where the lids meet them, in sockets gone a little dark."""
    eye = real_head.from_head(real_head.EYE * (-1.0, 1.0, 1.0))
    on = lambda shape, lifted: [head.front(eye[0] + x, eye[2] + z, lifted) for x, z in shape]
    lid = _almond(0.0124, 0.0080, 0.0066, n)
    side.loft([on(_almond(0.0175, 0.0128, 0.0108, n), 0.0007), on(_almond(0.0146, 0.0100, 0.0086, n), 0.0009), on(lid, 0.0011)],
              lambda t, turn, where: PAL["socket"] if t < 1.0 else PAL["rim"], [HELD["head"]] * 3, inside=INSIDE)
    side.loft([on(lid, 0.0016), on(lid * 0.55, 0.0021), head.front(eye[0], eye[2], 0.0024)], PAL["eye"],
              [HELD["head"]] * 3, flat=(X, Z), inside=INSIDE)


def _grin(x):
    """Where the grin lies at `x` across: the height of its middle and its half opening, from the realistic one's
    tooth ellipse, and how far its lips are drawn in toward the corner."""
    th = np.arcsin(np.clip(x / (real_head.MA * 1.05), -1.0, 1.0))
    s = abs(th) / real_head.TH_M
    middle = FACE[2] + real_head.MZ0 + real_head.RISE * min(s, 1.0) ** 2.2
    half = real_head.MH * max(1.0 - s * s, 0.0) ** 0.36
    return middle, half, float(np.clip((1.09 - s) / 0.09, 0.0, 1.0)) ** 0.5


def _mouth(form, head, teeth, points, hinged):
    """The grin, a slot from past one eye to past the other, rising at its corners, its thin lips drawn tight over
    two rows of small square teeth that close on a dark line; far off, the teeth are all that shows. On a hinged
    jaw each lower tooth goes with it whole, as the realistic one's do: the more, the further it stands from the
    corners, which stay shut. Returns the teeth's points."""
    wide = real_head.MA * 1.05 * np.sin(1.09 * real_head.TH_M)
    xs = np.linspace(-wide, wide, points)
    rows = []
    for x in xs:
        middle, half, drawn = _grin(x)
        rows.append([middle + half + 0.0028 * drawn, middle + half, middle, middle - half, middle - half - 0.0038 * drawn])
    rows = np.array(rows).T
    slot = PAL["maw"] if teeth else PAL["teeth"]
    form.sheet([[head.front(x, z, 0.0009) for x, z in zip(xs, row)] for row in rows], [PAL["lip"], slot, slot, PAL["lip"]],
               HELD["head"], INSIDE)
    rng = np.random.default_rng(11)
    first = len(form.pts)
    span = real_head.MA * 1.05 * np.sin(real_head.TH_M - 0.07)
    for k in range(teeth):
        a, b = -span + 2.0 * span * (k + np.array((0.08, 0.92))) / teeth
        cell = np.arcsin(np.clip(0.5 * (a + b) / (real_head.MA * 1.05), -1.0, 1.0))
        follows = _ease((real_head.MYC + real_head.MB * np.cos(cell) - real_head.JAW_SHUT)
                        / (real_head.JAW_FULL - real_head.JAW_SHUT)) if hinged else 0.0
        for row in (1.0, -1.0):
            hold = {"head": 1.0 - follows, "jaw": follows} if row < 0.0 and follows > 0.02 else HELD["head"]
            long = rng.uniform(0.82, 0.97)
            edge = [(x, _grin(x)[0] + row * (0.0006 + rng.uniform(0.0, 0.0006))) for x in (a, b)]
            root = [(x, _grin(x)[0] + row * _grin(x)[1] * 1.02) for x in (a, b)]
            tip = [(x, r + (e - r) * long) for (x, e), (_, r) in zip(edge, root)]
            form.strip([head.front(x, z, 0.0014) for x, z in root], [head.front(x, z, 0.0014) for x, z in tip], PAL["teeth"],
                       hold, INSIDE)
    return range(first, len(form.pts))


def _hinged(form, kept=range(0)):
    """Hands the jaw its share of whatever the head alone holds, as the realistic jaw takes it: all below the
    parting of the lips, the more the further forward of the grin's corners, and less under the chin. The points
    `kept`, the teeth, keep the shares they were given."""
    at = [k for k, hold in enumerate(form.holds) if hold == HELD["head"] and k not in kept]
    shares = real_head.jaw(real_head.to_head(np.array([form.pts[k] for k in at]))) if at else []
    for k, share in zip(at, shares):
        if share > 0.02:
            form.holds[k] = {"head": 1.0 - share, "jaw": share} if share < 0.98 else {"jaw": 1.0}


def _toed(form):
    """Hands the toes their share of whatever the left foot alone holds, beyond the line across the ball where the
    realistic rig bends them."""
    for k, hold in enumerate(form.holds):
        if hold == {"foot_l": 1.0}:
            x, y, _ = real.to_foot(form.pts[k][None])[0]
            share = float(_ease((y - TOE_LINE[0] - TOE_LINE[1] * x + 0.012) / 0.022))
            if share > 0.02:
                form.holds[k] = {"foot_l": 1.0 - share, "toe_l": share} if share < 0.98 else {"toe_l": 1.0}


def _nose(form, head, sides, step):
    """Short and soft, rising out of the face and turned up at its tip."""
    on = lambda z, ahead: head.front(0.0, z, 0.0) + AHEAD * ahead
    hold = HELD["head"]
    form.tube([(on(1.141, -0.004), 0.0, hold), (on(1.133, -0.001), (0.0042, 0.0038), hold), (on(1.121, 0.003), (0.0055, 0.0048), hold),
               (on(1.110, 0.0062), (0.0082, 0.0066), hold), (on(1.103, 0.0045), (0.0078, 0.0048), hold), (on(1.099, -0.001), 0.0, hold)],
              PAL["skin"], sides, step * 0.4)


def _ear(side, head, sides, step, bowl):
    """An ear standing off the side of the head, its back edge out, flushed, hollowed in its bowl."""
    centre = real_head.from_head(real_head.EAR * (-1.0, 1.0, 1.0)) + (-0.003, 0.0, 0.0)
    out = np.array((np.cos(np.radians(24.0)), -np.sin(np.radians(24.0)), 0.0))
    deep = np.cross(Z, out)
    rows = [(-0.0255, 0.0), (-0.022, (0.0042, 0.0105, 0.0095)), (-0.010, (0.0052, 0.0142, 0.0130)),
            (0.004, (0.0055, 0.0150, 0.0138)), (0.015, (0.0050, 0.0128, 0.0118)), (0.022, (0.0040, 0.0090, 0.0085)),
            (0.0262, 0.0)]
    side.tube([(centre + Z * z, r, HELD["head"]) for z, r in rows], PAL["ear"], sides, max(0.008, step * 0.4), across=out)
    if bowl:
        shape = _almond(0.0075, 0.0125, 0.0105, 10)
        side.loft([[centre + out * 0.0056 - deep * 0.0015 + deep * x + Z * (z - 0.002) for x, z in shape],
                   [centre + out * 0.0055 - deep * 0.0015 + deep * x * 0.5 + Z * (z * 0.5 - 0.002) for x, z in shape]],
                  PAL["low"], [HELD["head"]] * 2, inside=centre)


def _head(form, side, sides, step, teeth, fine, hinged):
    """The head; returns its teeth's points."""
    head = form.stack([(z, m, r, HELD["head"]) for z, m, r in SKULL], PAL["skin"], sides, step)
    _hair(form, head, sides, step, fine)
    _eyes(side, head, (6, 8, 12)[fine])
    teeth = _mouth(form, head, teeth, (9, 15, 23)[fine], hinged)
    _nose(form, head, max(4, sides // 4), step)
    _ear(side, head, max(5, sides // 3), step, fine > 0)
    return teeth


# ---------------------------------------------------------------- shirt, braces and trousers

# Level rings of the shirt from inside the waistband to its collar, and of the neck above it into the head:
# (height, middle, (across, behind, ahead), bones).
TORSO = [(0.690, 0.003, (0.082, 0.062, 0.046), HELD["hips"]), (0.722, 0.003, (0.088, 0.068, 0.050), HELD["hips"]),
         (0.745, 0.003, (0.103, 0.081, 0.082), _both("hips", "spine", 0.4)), (0.775, 0.002, (0.099, 0.077, 0.0785), HELD["spine"]),
         (0.805, 0.000, (0.097, 0.076, 0.077), HELD["spine"]), (0.835, 0.001, (0.102, 0.081, 0.083), _both("spine", "chest")),
         (0.865, 0.004, (0.109, 0.0895, 0.090), HELD["chest"]), (0.895, 0.008, (0.113, 0.096, 0.096), HELD["chest"]),
         (0.925, 0.011, (0.119, 0.097, 0.097), HELD["chest"]), (0.950, 0.012, (0.126, 0.093, 0.092), HELD["chest"]),
         (0.972, 0.010, (0.120, 0.087, 0.085), HELD["chest"]), (0.992, 0.006, (0.100, 0.077, 0.075), HELD["chest"]),
         (1.008, 0.001, (0.074, 0.063, 0.062), _both("chest", "neck", 0.2)),
         (1.022, -0.005, (0.060, 0.050, 0.050), _both("chest", "neck", 0.5)),
         (1.040, -0.011, (0.041, 0.040, 0.041), _both("chest", "neck", 0.8)), (1.065, -0.014, (0.038, 0.037, 0.039), HELD["neck"]),
         (1.090, -0.017, (0.037, 0.036, 0.037), _both("neck", "head", 0.5)), (1.115, -0.021, (0.033, 0.032, 0.033), HELD["head"]),
         (1.135, -0.024, 0.0, HELD["head"])]
COLLAR = 1.034                                   # below it the shirt, above it the neck
# Level rings of the trousers' seat, from the crotch to the waistband: below the hips it narrows fast between the
# legs, so that they come out of it at a clean crease.
SEAT = [(0.538, 0.040, 0.0), (0.546, 0.038, (0.030, 0.030, 0.026)), (0.558, 0.034, (0.050, 0.052, 0.058)),
        (0.575, 0.031, (0.075, 0.072, 0.077)), (0.590, 0.027, (0.098, 0.084, 0.085)), (0.605, 0.025, (0.116, 0.091, 0.091)),
        (0.620, 0.023, (0.135, 0.095, 0.095)), (0.635, 0.022, (0.136, 0.096, 0.096)), (0.650, 0.022, (0.130, 0.096, 0.096)),
        (0.665, 0.021, (0.122, 0.094, 0.094)), (0.685, 0.020, (0.111, 0.089, 0.089)), (0.705, 0.020, (0.100, 0.081, 0.081)),
        (0.724, 0.020, (0.093, 0.075, 0.075)), (0.728, 0.020, 0.0)]
BUTTONS = (0.788, 0.848, 0.908, 0.968)


def _torso(form, sides, step, fine):
    torso = form.stack(TORSO, lambda z, turn, where: PAL["shirt"] if z < COLLAR else PAL["skin"], sides, step)
    seat = form.stack([(z, m, r, HELD["hips"]) for z, m, r in SEAT], PAL["shorts"], sides, step)
    # a band collar standing round the neck
    up = (HEAD - NECK) / np.linalg.norm(HEAD - NECK)
    ring = _on(NECK, HEAD, 0.57)
    neck = _both("chest", "neck", 0.5)
    form.tube([(ring - up * 0.019, 0.043, neck), (ring - up * 0.015, 0.051, neck), (ring + up * 0.004, 0.0495, neck),
               (ring + up * 0.010, 0.047, neck), (ring + up * 0.0115, 0.042, neck), (ring + up * 0.009, 0.038, neck)],
              PAL["collar"], sides, max(0.008, step * 0.5))
    if fine:
        zs = np.linspace(0.73, 1.026, 16)
        holds = [torso.hold(z) for z in zs]
        form.sheet([[torso.front(x, z, 0.0012) for z in zs] for x in (-0.0115, 0.0115)], PAL["placket"], holds, Z * 0.85)
    if fine == 2:
        for z in BUTTONS:
            _button(form, torso.front(0.0, z), torso.normal(torso.turn(0.0, z), z), 0.0055, PAL["bone"], torso.hold(z))
        for x, front in ((0.05, True), (-0.05, True), (0.0, False)):
            p = seat.front(x, 0.709) if front else seat.back(x, 0.709)
            turn = seat.turn(x, 0.709, front)
            _button(form, p, seat.normal(turn, 0.709), 0.0065, PAL["brass"], HELD["hips"])
    return torso, seat


def _button(form, p, out, wide, paint, hold):
    form.tube([(p - out * 0.002, 0.0, hold), (p + out * 0.0008, wide, hold), (p + out * 0.0028, wide * 0.8, hold),
               (p + out * 0.0038, 0.0, hold)], paint, 6, 0.01, across=np.cross(out, Z) if abs(out[2]) < 0.9 else X)


def _inside(stack, p):
    if not stack.heights[0] < p[2] < stack.heights[-1]:
        return False
    middle, r = stack.ring(p[2])
    back = p[1] - middle
    return (p[0] / r[0]) ** 2 + (back / (r[1] if back >= 0.0 else r[2])) ** 2 < 1.0


def _over_shoulder(torso, sleeve, x, lifted, n=9):
    """Points from the front of the shoulder over to its back, `x` to the left, each on whichever stands farther
    out of the sleeve's yoke and the shirt's body, raised `lifted` off it."""
    lo, hi = 0.0, 3.0
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if sleeve.frame(mid)[0][0] < x else (lo, mid)
    t = 0.5 * (lo + hi)
    centre = sleeve.frame(t)[0]
    out = []
    for turn in np.linspace(0.5, 0.0, n):
        yoke = sleeve.at(t, turn) - centre
        way = yoke / np.linalg.norm(yoke)
        a, b = 0.0, 0.15
        for _ in range(40):
            mid = 0.5 * (a + b)
            a, b = (mid, b) if _inside(torso, centre + way * mid) else (a, mid)
        out.append((centre + way * (max(np.linalg.norm(yoke), a) + lifted), sleeve.hold(t)))
    return out


def _braces(form, side, torso, seat, sleeve, step):
    """Straight up the front from the trousers' buttons, over the shoulders, and down the back to meet in a Y
    between the shoulder blades, one strap on down to the waist."""
    band = (0.0125, 0.0016, 0.0016)

    def lay(x, z, front):
        surface = seat if z < 0.724 else torso
        turn = surface.turn(x, z, front)
        return surface.at(turn, z, 0.0034), surface.hold(z)
    path = [lay(0.050 + 0.026 * np.clip((z - 0.70) / 0.32, 0.0, 1.0), z, True) for z in (0.709, 0.735, 0.78, 0.84, 0.90, 0.95, 0.985)]
    path += _over_shoulder(torso, sleeve, 0.0755, 0.0034)
    path += [lay(0.076 * np.clip((z - 0.80) / 0.22, 0.0, 1.0), z, False) for z in (0.975, 0.93, 0.88, 0.84, 0.80)]
    side.tube([(p, band, hold) for p, hold in path], PAL["braces"], 4, step, across=X)
    form.tube([(p, band, hold) for p, hold in (lay(0.0, z, False) for z in (0.815, 0.77, 0.735, 0.709))], PAL["braces"],
              4, step, across=X)


def _trouser_leg(form, sides, step):
    hold = {"thigh_l": 1.0}
    run = (KNEE - HIP) / np.linalg.norm(KNEE - HIP)
    form.tube([(_on(HIP, KNEE, -0.12), 0.040, HELD["hips"]), (HIP, 0.066, _both("hips", "thigh_l", 0.5)),
               (_on(HIP, KNEE, 0.35), 0.066, hold), (_on(HIP, KNEE, 0.62), 0.064, hold), (HEM - run * 0.016, 0.0655, hold),
               (HEM, 0.066, hold), (HEM + run * 0.003, 0.054, hold), (HEM + run * 0.004, 0.044, hold), (HEM + run * 0.005, 0.0, hold)],
              lambda t, turn, where: PAL["shorts"] if t < 5.0 else PAL["hem"], sides, step, across=-X)


# ---------------------------------------------------------------- arms and hands

SLEEVE_HEAD = 0.044                              # the radius of the sleeve's head, a ball round the shoulder


def _arm(form, sides, step, fine, hinged):
    """The shirt's yoke, from the neck out along the shoulder, and the sleeve, cut for a shorter arm so that it ends
    half way down the forearm; the forearm and the hand. The sleeve's head is a ball round the shoulder's joint,
    which the yoke ends inside: the arm turns in it as a doll's does in its socket, and however high it is raised
    nothing of the shoulder is drawn in or folded. Returns where the yoke's skin lies."""
    fore = (WRIST - ELBOW) / np.linalg.norm(WRIST - ELBOW)
    down = (ELBOW - SHOULDER) / np.linalg.norm(ELBOW - SHOULDER)
    chest, upper, lower, hand = HELD["chest"], {"upperarm_l": 1.0}, {"forearm_l": 1.0}, {"hand_l": 1.0}
    # rings (front to back, up, down) while the yoke runs out along the shoulder
    inner = np.array((0.095, 0.003, 0.991))
    out = (SHOULDER - inner) / np.linalg.norm(SHOULDER - inner)
    yoke = form.tube([((0.030, 0.0, 0.995), 0.0, chest), ((0.060, 0.002, 0.995), 0.040, chest), (inner, (0.046, 0.042, 0.042), chest),
                      (SHOULDER - out * 0.008, (0.040, 0.038, 0.038), chest), (SHOULDER + out * 0.012, 0.0, chest)],
                     PAL["shirt"], sides, step, across=Y)
    head = [(SHOULDER - down * SLEEVE_HEAD * far, SLEEVE_HEAD * np.sqrt(1.0 - far * far), upper) for far in (1.0, 0.8, 0.45, 0.0)]
    form.tube(head + [(SHOULDER + down * 0.034, 0.0405, upper),
                      (_on(SHOULDER, ELBOW, 0.35), 0.036, upper), (_on(SHOULDER, ELBOW, 0.72), 0.0345, upper),
                      (ELBOW, 0.0335, _both("upperarm_l", "forearm_l", 0.5)), (_on(ELBOW, CUFF, 0.5), 0.034, lower),
                      (CUFF - fore * 0.016, 0.0355, lower), (CUFF, 0.036, lower), (CUFF + fore * 0.004, 0.030, lower),
                      (CUFF + fore * 0.006, 0.0, lower)],
              lambda t, turn, where: PAL["shirt"] if t < 9.0 else PAL["cuff"], sides, min(step, 0.07), across=Y)
    form.tube([(_on(ELBOW, WRIST, 0.25), 0.0235, lower), (_on(ELBOW, WRIST, 0.45), 0.0232, lower),
               (_on(ELBOW, WRIST, 0.7), 0.0196, lower), (_on(ELBOW, WRIST, 0.9), 0.0180, lower),
               (WRIST, 0.0178, _both("forearm_l", "hand_l", 0.4)), (HAND.w((0.0, 0.0, 0.016)), 0.015, hand),
               (HAND.w((0.0, 0.0, 0.024)), 0.0, hand)], PAL["skin"], sides, step, across=-X)
    _hand(form, sides, step, fine, hinged)
    return yoke


def _digit(form, digit, sides, step, holds, fine):
    """A finger or thumb through its joints, darkening toward its end, and its claw hooked toward the palm."""
    pts = HAND.w(np.array(digit["chain"]))
    r = np.array(digit["flesh"][1])[[0, 2, 4, 5]] * 1.15
    first = (pts[1] - pts[0]) / np.linalg.norm(pts[1] - pts[0])
    last = (pts[3] - pts[2]) / np.linalg.norm(pts[3] - pts[2])
    stations = [(pts[0] - first * 0.008, r[0] * 0.8, holds[0]), (pts[0], r[0], holds[1]), (_on(pts[0], pts[1], 0.5), r[0] * 0.92, holds[2]),
                (pts[1], r[1] * 1.04, holds[3]), (_on(pts[1], pts[2], 0.5), r[1] * 0.94, holds[4]), (pts[2], r[2] * 1.03, holds[4]),
                (pts[3], r[3], holds[4]), (pts[3] + last * r[3] * 0.7, 0.0, holds[4])]
    form.tube(stations, lambda t, turn, where: PAL["skin"] if t < 2.6 else PAL["low"] if t < 4.6 else PAL["dead"],
              sides, step * 0.6, across=HAND.dir(X))
    line, radii = digit["claw"]
    hooked = HAND.w(np.array(line))
    form.tube([(hooked[0] - last * 0.004, 0.0, holds[4])] + [(p, max(rr * 1.15, 0.0006), holds[4]) for p, rr in zip(hooked[:-1], radii[:-1])]
              + [(hooked[-1], 0.0, holds[4])], PAL["claw"], 2 + fine, 0.003 * (4 - fine), across=HAND.dir(X))


def _hand(form, sides, step, fine, hinged):
    """The palm and its fingers and thumb, or far off the fingers as one; a hinged hand's thumb turns on its root."""
    hand, fore = {"hand_l": 1.0}, _both("forearm_l", "hand_l", 0.6)
    across = HAND.dir(Y)
    # the palm, flat, its back toward the outside
    form.tube([(HAND.w((0.0, 0.0, -0.010)), (0.016, 0.011, 0.011), fore), (HAND.w((0.0, 0.0, 0.012)), (0.021, 0.0125, 0.012), hand),
               (HAND.w((-0.001, 0.0, 0.040)), (0.026, 0.0135, 0.011), hand), (HAND.w((-0.001, 0.0005, 0.068)), (0.0285, 0.012, 0.0095), hand),
               (HAND.w((0.0, 0.0005, 0.088)), (0.027, 0.0095, 0.008), hand), (HAND.w((0.0, 0.0005, 0.097)), 0.0, hand)],
              PAL["skin"], sides, step * 0.6, across=across)
    knuckle, curl, bent = _both("hand_l", "claw_l", 0.5), {"claw_l": 1.0}, {"tip_l": 1.0}
    holds = [hand, knuckle, curl, _both("claw_l", "tip_l", 0.5), bent]
    few = max(3, sides // 2)
    if fine:
        for digit in real.FINGERS.values():
            _digit(form, digit, few, step, holds, fine)
        thumb = {"thumb_l": 1.0}
        _digit(form, real.THUMB, few, step, ([hand, _both("hand_l", "thumb_l", 0.5)] + [thumb] * 3) if hinged else [hand] * 5,
               fine)
    else:
        # far off the fingers are one, ending in a claw
        chain = np.array(MIDDLE["chain"])
        pts = HAND.w(chain)
        form.tube([(HAND.w((0.0, 0.0005, 0.080)), (0.024, 0.009, 0.008), hand), (pts[0], (0.025, 0.0095, 0.0095), knuckle),
                   (pts[1], (0.022, 0.0085, 0.0085), holds[3]), (pts[2], (0.017, 0.0075, 0.0075), bent),
                   (pts[3], (0.010, 0.0055, 0.0055), bent), (CLAW, 0.0, bent)],
                  lambda t, turn, where: PAL["low"] if t < 2.5 else PAL["dead"] if t < 3.6 else PAL["claw"], few, step * 0.6,
                  across=across)


# ---------------------------------------------------------------- legs and feet

def _leg(form, sides, step, fine):
    thigh, shin, foot = {"thigh_l": 1.0}, {"shin_l": 1.0}, {"foot_l": 1.0}
    # running down the leg its rings' second radius lies ahead of it, the third behind, over the calf
    stations = [(_on(HIP, KNEE, 0.5), 0.044, thigh), (_on(HIP, KNEE, 0.8), (0.041, 0.040, 0.041), thigh),
                (KNEE, (0.043, 0.044, 0.044), _both("thigh_l", "shin_l", 0.5)),
                (_on(KNEE, ANKLE, 0.15), (0.036, 0.033, 0.041), shin), (_on(KNEE, ANKLE, 0.32), (0.034, 0.026, 0.045), shin),
                (_on(KNEE, ANKLE, 0.52), (0.030, 0.0253, 0.036), shin), (_on(KNEE, ANKLE, 0.72), (0.0253, 0.0253, 0.0255), shin),
                (_on(KNEE, ANKLE, 0.9), (0.0232, 0.023, 0.028), shin), (ANKLE, (0.029, 0.025, 0.038), _both("shin_l", "foot_l", 0.4)),
                (ANKLE + (0.0, 0.010, -0.030), 0.0, foot)]

    def paint(t, turn, where):
        """Skin, scraped raw on the front of the knee in a ragged patch."""
        if not 1.6 < t < 2.4:
            return PAL["skin"]
        return PAL["scraped"] if abs(turn - (0.25 if t < 2.0 else 0.3)) < (0.06 if t < 2.0 else 0.045) else PAL["skin"]
    form.tube(stations, paint, sides, step, across=X)
    _foot(form, sides, step, fine == 2)


def _foot(form, sides, step, small):
    """Long and bare, turned out a little, on five toes with small claws."""
    foot, ankle = {"foot_l": 1.0}, _both("shin_l", "foot_l", 0.8)
    out = real.from_foot((1.0, 0.0, 0.0))[0] - real.from_foot((0.0, 0.0, 0.0))[0]
    # (toward the toes, height of its middle, across, up, down) in the foot's frame
    rows = [(-0.058, 0.025, 0.0), (-0.046, 0.026, (0.019, 0.019, 0.022)), (-0.026, 0.030, (0.025, 0.027, 0.028)),
            (0.0, 0.035, (0.028, 0.033, 0.033)), (0.034, 0.031, (0.031, 0.026, 0.029)), (0.068, 0.022, (0.036, 0.019, 0.020)),
            (0.094, 0.016, (0.040, 0.0145, 0.015))]
    rows += [(0.110, 0.013, (0.036, 0.012, 0.012)), (0.118, 0.012, 0.0)] if small else \
        [(0.118, 0.012, (0.034, 0.011, 0.011)), (0.136, 0.010, (0.020, 0.008, 0.008)), (0.145, 0.009, 0.0)]
    holds = [foot, foot, foot, ankle, foot, foot, foot, foot, foot, foot]
    form.tube([(real.from_foot((0.0, y, z))[0], r, hold) for (y, z, r), hold in zip(rows, holds)], PAL["low"], sides,
              step * 0.8, across=out)
    if not small:
        return
    few = max(4, sides // 2)
    for a, b, r in real.TOES:
        a, b = real.from_foot(a)[0], real.from_foot(b)[0]
        way = (b - a) / np.linalg.norm(b - a)
        form.tube([(a - way * 0.012, r * 0.9, foot), (a, r, foot), (b, r * 0.95, foot), (b + way * r * 0.8, 0.0, foot)],
                  lambda t, turn, where: PAL["low"] if t < 2.0 else PAL["claw"], few, 0.012, across=out)


def build(level, hinged=False):
    """Every form of the figure at a detail level, 0 the finest; `hinged`, the scuttler's, held by its jaw, thumbs
    and toes too."""
    head_sides, sides, limb, step, teeth, fine = DETAIL[level]
    figure, side = Form(), Form()
    teeth = _head(figure, side, head_sides, step, teeth, fine, hinged)
    torso, seat = _torso(figure, sides, step, fine)
    sleeve = _arm(side, limb, step, fine, hinged)
    _braces(figure, side, torso, seat, sleeve, step)
    _trouser_leg(side, max(6, sides * 3 // 4), step)
    _leg(side, limb, step, fine)
    if hinged:
        _hinged(figure, teeth)
        _hinged(side)
        _toed(side)
    figure.add(side)
    figure.add(side.mirrored())
    return figure
