"""The Crystal dawn grinner as it is cut: a wedge of a body hunched under a pointed cap, lank arms ending in
shard claws, a wide jaw of fangs. Its joints, its bones and its facets, at rest.

Limbs are rigid shards that overlap at the joints, so every plane stays the plane it was cut as; only the shirt,
the ears and the cap bend. Detail level 0 holds every facet; coarser levels drop the small ones.
"""
import numpy as np
from .cut import Cut, ring, ngon, srgb

HUNCH = 0.30
HIP = 0.50
BIG_HEAD = 1.15                                  # its head is cut at this size and scaled about the neck

PAL = {name: srgb(c) for name, c in dict(
    skin=(0.63, 0.71, 0.90), skin_low=(0.50, 0.55, 0.84), cap=(0.21, 0.20, 0.44), cap_band=(0.33, 0.30, 0.60),
    shirt=(0.99, 0.91, 0.78), shorts=(0.31, 0.30, 0.58), braces=(1.0, 0.44, 0.38), tongue=(1.0, 0.52, 0.56), patch=(0.46, 0.44, 0.74), teeth=(1.0, 0.98, 0.88),
    mouth=(0.40, 0.08, 0.18), eye=(1.0, 0.84, 0.22), pupil=(0.10, 0.05, 0.13), claw=(0.95, 0.94, 1.0),
    ear=(0.78, 0.60, 0.86), deep=(0.36, 0.30, 0.68)).items()}
DEEPEN, JITTER = 0.34, 0.055


def lean(p):
    p = np.array(p, dtype=np.float64)
    p[1] -= HUNCH * max(p[2] - HIP, 0.0)
    return p


def _left(joints):
    out = dict(joints)
    out.update({name[:-2] + "_r": p * (-1.0, 1.0, 1.0) for name, p in joints.items() if name.endswith("_l")})
    return out


SHOULDER = lean((0.185, 0.0, 0.855))
ELBOW = SHOULDER + (0.035, 0.012, -0.25)
WRIST = ELBOW + (0.018, -0.05, -0.262)
KNUCKLE = WRIST + (0.004, -0.022, -0.06)
CLAW = KNUCKLE + (0.0, -0.05, -0.15)
HEAD = lean((0.0, -0.005, 0.95))
ANKLE = np.array((0.085, 0.03, 0.055))

JOINTS = _left(dict(
    root=np.zeros(3), hips=np.array((0.0, 0.02, HIP)), spine=lean((0.0, 0.02, 0.61)), chest=lean((0.0, 0.015, 0.73)),
    neck=lean((0.0, 0.0, 0.90)), head=HEAD, jaw=HEAD + np.array((0.0, 0.035, 0.03)) * BIG_HEAD,
    cap=HEAD + np.array((0.0, 0.02, 0.265)) * BIG_HEAD, ear_l=HEAD + np.array((0.105, 0.01, 0.105)) * BIG_HEAD, upperarm_l=SHOULDER, forearm_l=ELBOW, hand_l=WRIST, claw_l=CLAW,
    thigh_l=np.array((0.07, 0.02, 0.49)), shin_l=np.array((0.085, -0.035, 0.27)), foot_l=ANKLE))

# bone -> (parent, tail)
BONES = dict(
    root=(None, (0.0, 0.0, 0.12)), hips=("root", JOINTS["spine"]), spine=("hips", JOINTS["chest"]),
    chest=("spine", JOINTS["neck"]), neck=("chest", JOINTS["head"]), head=("neck", HEAD + (0.0, 0.0, 0.22)),
    jaw=("head", HEAD + (0.0, -0.17, 0.0)), cap=("head", HEAD + (0.0, 0.12, 0.47)))
for side, flip in (("_l", 1.0), ("_r", -1.0)):
    at = lambda p: np.asarray(p) * (flip, 1.0, 1.0)
    BONES.update({
        "ear" + side: ("head", at(HEAD + (0.35, 0.08, 0.22))), "upperarm" + side: ("chest", at(ELBOW)),
        "forearm" + side: ("upperarm" + side, at(WRIST)), "hand" + side: ("forearm" + side, at(KNUCKLE)),
        "claw" + side: ("hand" + side, at(CLAW + (0.0, -0.01, -0.03))),
        "thigh" + side: ("hips", JOINTS["shin" + side]), "shin" + side: ("thigh" + side, JOINTS["foot" + side]),
        "foot" + side: ("shin" + side, at((0.095, -0.14, 0.0)))})

AHEAD, UP = np.array((0.0, -1.0, 0.0)), np.array((0.0, 0.0, 1.0))


def _on(a, b, share):
    return a + (b - a) * share


def _torso(cut):
    hips, spine, chest = {"hips": 1.0}, {"spine": 1.0}, {"chest": 1.0}
    seat = ring(0.50, [(0, -0.072), (0.088, -0.048), (0.104, 0.02), (0.072, 0.08), (0, 0.09)])
    waist = ring(0.615, [(0, -0.064), (0.07, -0.044), (0.08, 0.015), (0.054, 0.064), (0, 0.074)], lean)
    cut.loft([[(0.0, 0.02, 0.44)], seat, waist], PAL["shorts"], [hips, hips, hips], caps=(None, PAL["shorts"]))
    hem = ring(0.575, [(0, -0.082), (0.086, -0.056), (0.096, 0.015), (0.066, 0.078), (0, 0.09)], lean)
    ribs = ring(0.74, [(0, -0.104), (0.112, -0.072), (0.138, 0.0), (0.102, 0.078), (0, 0.102)], lean)
    yoke = ring(0.865, [(0, -0.102), (0.142, -0.078), (0.188, -0.004), (0.132, 0.088), (0, 0.118)], lean)
    collar = ring(0.915, [(0, -0.07), (0.07, -0.058), (0.10, -0.004), (0.07, 0.07), (0, 0.086)], lean)
    held = [{"hips": 0.6, "spine": 0.4}, {"spine": 0.45, "chest": 0.55}, chest, chest]
    rings = [hem, ribs, yoke, collar]
    cut.loft(rings, PAL["shirt"], held, caps=(PAL["shirt"] * 0.7, PAL["shirt"]))
    # a collar of points round the neck, and a patch on the seat
    for s in range(8):
        a, b = collar[s], collar[(s + 1) % 8]
        out = (_on(a, b, 0.5) - collar.mean(0)) * (1.0, 1.0, 0.0)
        cut.tri([a + (0, 0, 0.004), b + (0, 0, 0.004), _on(a, b, 0.5) + out * 0.55 + (0.0, 0.0, -0.018)], PAL["shirt"] * 1.0,
                [chest] * 3, collar.mean(0) - (0, 0, 0.1), 0)
    patch = [_on(seat[3], waist[3], f) + (0.004, 0.004, 0.0) for f in (0.2, 0.75)] + \
            [_on(seat[4], waist[4], f) + (0.012, 0.005, 0.0) for f in (0.7, 0.25)]
    cut.loft([patch, [np.mean(patch, 0) + (0.0, 0.006, 0.0)]], PAL["patch"], [hips, hips], 0)
    # ragged shirt tails
    for s in range(8):
        a, b = hem[s], hem[(s + 1) % 8]
        tip = _on(a, b, 0.5) + (0.0, 0.0, -0.05) + (_on(a, b, 0.5) - hem.mean(0)) * 0.12
        cut.tri([_on(a, b, 0.12), _on(a, b, 0.88), tip], PAL["shirt"], [held[0]] * 3, hem.mean(0) + (0, 0, 0.05), 1)
    # braces over each shoulder, front hem to back hem
    strap = Cut()
    path = [(r, 0, 1, h) for r, h in zip(rings, held)] + [(r, 4, 3, h) for r, h in zip(rings[::-1], held[::-1])]
    sections, holds = [], []
    for r, a, b, hold in path:
        at = _on(r[a], r[b], 0.56)
        out = (at - r.mean(0)) * (1.0, 1.0, 0.0)
        out = out / np.linalg.norm(out) * 0.011 + (0.0, 0.0, 0.006 if r is collar else 0.0)
        along = (r[b] - r[a]) / np.linalg.norm(r[b] - r[a]) * 0.016
        sections.append([at - along - out * 0.6, at - along + out, at + along + out, at + along - out * 0.6])
        holds.append(hold)
    strap.loft(sections, PAL["braces"], holds, 2, caps=(PAL["braces"], PAL["braces"]))
    cut.add(strap)
    cut.add(strap.mirrored())
    # shards down the back
    for z, tall in ((0.82, 0.07), (0.72, 0.055), (0.63, 0.04)):
        base = lean((0.0, 0.108 if z > 0.7 else 0.088, z))
        cut.spike(ngon(base, (0.0, 1.0, 0.25), UP, (0.034, 0.02), 3, 0.5), base + (0.0, tall, tall * 0.5), PAL["shorts"],
                  chest if z > 0.7 else spine, level=1)


def _head(cut):
    head, jaw = {"head": 1.0}, {"jaw": 1.0}
    at = lambda z, half: ring(z, half) + HEAD
    base = at(0.0, [(0, -0.05), (0.045, -0.035), (0.06, 0.01), (0.04, 0.055), (0, 0.065)])
    lip = at(0.05, [(0, -0.178), (0.078, -0.126), (0.108, -0.01), (0.072, 0.085), (0, 0.10)])
    cheek = at(0.105, [(0, -0.156), (0.084, -0.11), (0.118, 0.0), (0.078, 0.09), (0, 0.108)])
    brow = at(0.16, [(0, -0.116), (0.078, -0.092), (0.104, 0.0), (0.07, 0.085), (0, 0.10)])
    crown = at(0.195, [(0, -0.07), (0.058, -0.06), (0.08, 0.0), (0.055, 0.068), (0, 0.078)])
    front = (0, 1, 6, 7)
    cut.loft([base, lip, cheek, brow, crown], lambda b, s: PAL["mouth"] if b == 0 and s in front else PAL["skin"],
             [head] * 5, caps=(PAL["skin_low"], PAL["cap"]))
    cut.spike([HEAD + (0.032, -0.150, 0.062), HEAD + (-0.032, -0.150, 0.062), HEAD + (0.0, -0.140, 0.125)],
              HEAD + (0.0, -0.275, 0.066), PAL["skin_low"], head)

    # gem eyes under the brim, tilted into a scowl
    for s, flip in ((0, 1.0), (7, -1.0)):
        quad = [cheek[s], cheek[(s + 1) % 8], brow[(s + 1) % 8], brow[s]]
        middle = np.mean(quad, 0) + (0.004 * flip, 0.0, -0.004)
        across = (quad[1] - quad[0]) / np.linalg.norm(quad[1] - quad[0]) * (1.0 if s == 0 else -1.0)
        out = np.cross(quad[1] - quad[0], quad[3] - quad[0])
        out /= np.linalg.norm(out) * (1.0 if np.dot(out, middle - HEAD - (0, 0, 0.1)) > 0 else -1.0)
        rise = np.cross(out, across)
        rise *= np.sign(rise[2])
        tilt = across * np.cos(0.4) + rise * np.sin(0.4), rise * np.cos(0.4) - across * np.sin(0.4)
        gem = lambda wide, tall: [middle + tilt[0] * wide, middle + tilt[1] * tall, middle - tilt[0] * wide, middle - tilt[1] * tall]
        cut.spike(gem(0.034, 0.021), middle + out * 0.012, PAL["eye"], head)
        cut.spike([p + out * 0.008 for p in gem(0.012, 0.017)], middle + out * 0.017, PAL["pupil"], head, level=1)

    rim = at(0.012, [(0, -0.162), (0.068, -0.116), (0.098, -0.012), (0.066, 0.04), (0, 0.05)])
    keel = at(-0.036, [(0, -0.126), (0.045, -0.085), (0.06, -0.01), (0.04, 0.03), (0, 0.035)])
    cut.loft([[HEAD + (0.0, -0.06, -0.052)], keel, rim], PAL["skin"], [jaw] * 3, caps=(None, PAL["mouth"]))

    cut.loft([[HEAD + (0.0, -0.02, 0.016)], [HEAD + (0.03, -0.07, 0.03), HEAD + (-0.03, -0.07, 0.03), HEAD + (0.0, -0.07, 0.016)],
              [HEAD + (0.0, -0.135, 0.022)]], PAL["tongue"], [jaw] * 3, 0)

    # fangs: the upper row hangs from the lip, the lower stands on the jaw's rim between them
    def fangs(edge, places, long, hold, down, level):
        middle = edge.mean(0)
        line = [edge[k % 8] for k in (6, 7, 0, 1, 2)]
        for place, size in places:
            k = int(place)
            a, b = line[k], line[k + 1]
            at_, wide = _on(a, b, place - k), (b - a) / np.linalg.norm(b - a) * 0.5 * size * 0.03
            inward = (middle - at_) * (1.0, 1.0, 0.0)
            inward *= 0.012 / np.linalg.norm(inward)
            tip = at_ + inward * 0.4 + (0.0, 0.0, down * long * size)
            cut.spike([at_ - wide, at_ + wide, at_ + inward], tip, PAL["teeth"], hold, level=level)
    upper = [(k + f, size) for k in (1, 2) for f, size in ((0.17, 1.0), (0.5, 0.85), (0.83, 1.0))]
    upper += [(0.72, 1.25), (3.28, 1.25), (0.3, 0.8), (3.7, 0.8)]
    fangs(lip, upper, 0.042, head, -1.0, 2)
    lower = [(k + f, 0.8) for k in (1, 2) for f in (0.33, 0.67)] + [(0.95, 1.2), (3.05, 1.2), (0.5, 0.8), (3.5, 0.8)]
    fangs(rim, lower, 0.034, jaw, 1.0, 1)

    # the cap: a brim pulled low over the eyes, drawn up into a spike that flops
    flop = {"cap": 1.0}
    brim = ring([0.146, 0.166, 0.178, 0.184, 0.186], [(0, -0.142), (0.09, -0.104), (0.12, 0.0), (0.082, 0.098), (0, 0.116)]) + HEAD
    band = ring(0.215, [(0, -0.088), (0.068, -0.068), (0.09, 0.004), (0.062, 0.08), (0, 0.092)]) + HEAD
    mid = ring(0.275, [(0, -0.03), (0.038, -0.02), (0.05, 0.022), (0.034, 0.064), (0, 0.072)]) + HEAD
    high = ring(0.345, [(0, 0.036), (0.016, 0.042), (0.021, 0.062), (0.014, 0.08), (0, 0.086)]) + HEAD
    cut.loft([brim, band, mid, high, [HEAD + (0.0, 0.13, 0.405)]], [PAL["cap_band"], PAL["cap"], PAL["cap"], PAL["cap"]],
             [head, head, {"head": 0.4, "cap": 0.6}, flop, flop], caps=(PAL["cap"] * 0.8, None))
    bobble = HEAD + (0.0, 0.14, 0.415)
    gem = ngon(bobble, (0.0, 0.5, 1.0), AHEAD, 0.026, 4)
    cut.loft([[bobble + (0.0, -0.016, -0.03)], gem, [bobble + (0.0, 0.016, 0.03)]], PAL["braces"], [flop] * 3, 2)


def _ear(cut):
    head = {"head": 1.0}
    base = [HEAD + (0.100, -0.036, 0.086), HEAD + (0.096, 0.046, 0.09), HEAD + (0.104, 0.012, 0.146)]
    tip = HEAD + (0.31, 0.075, 0.2)
    cut.loft([base, [tip]], lambda b, s: PAL["ear"] if s == 2 else PAL["skin"], [head, {"ear_l": 1.0}])


def _arm(cut):
    upper, fore, hand = {"upperarm_l": 1.0}, {"forearm_l": 1.0}, {"hand_l": 1.0}
    down = (ELBOW - SHOULDER) / np.linalg.norm(ELBOW - SHOULDER)
    sleeve = [[SHOULDER - down * 0.03 + (0.012, 0.0, 0.012)], ngon(_on(SHOULDER, ELBOW, 0.06), down, AHEAD, 0.05, 4),
              ngon(_on(SHOULDER, ELBOW, 0.36), down, AHEAD, 0.043, 4)]
    cut.loft(sleeve, PAL["shirt"], [upper] * 3, caps=(None, PAL["shirt"] * 0.7))
    cut.loft([ngon(_on(SHOULDER, ELBOW, 0.3), down, AHEAD, 0.031, 4), ngon(_on(SHOULDER, ELBOW, 0.9), down, AHEAD, 0.025, 4),
              [ELBOW + down * 0.03 + (0.0, 0.022, 0.0)]], PAL["skin"], [upper] * 3)
    cut.spike(ngon(ELBOW + (0.0, 0.016, 0.01), (0.0, 1.0, 0.2), UP, (0.022, 0.016), 3), ELBOW + (0.0, 0.085, 0.03), PAL["skin_low"],
              upper, level=0)
    along = (WRIST - ELBOW) / np.linalg.norm(WRIST - ELBOW)
    cut.loft([[ELBOW - along * 0.035 + (0.0, 0.03, 0.0)], ngon(_on(ELBOW, WRIST, 0.2), along, AHEAD, 0.034, 4),
              ngon(_on(ELBOW, WRIST, 0.95), along, AHEAD, 0.021, 4)], PAL["skin"], [fore] * 3)
    reach = (KNUCKLE - WRIST) / np.linalg.norm(KNUCKLE - WRIST)
    across = np.cross(reach, AHEAD)
    across /= np.linalg.norm(across)
    palm = ngon(KNUCKLE, reach, AHEAD, (0.024, 0.044), 4, 0.5)
    cut.loft([ngon(WRIST - reach * 0.012, reach, AHEAD, 0.026, 4, 0.5), palm], PAL["skin_low"], [hand] * 2,
             caps=(PAL["skin_low"], PAL["skin_low"]))
    for off, turn, long in ((-0.03, -0.22, 0.14), (0.0, 0.0, 0.17), (0.03, 0.22, 0.14)):
        root = KNUCKLE + across * off
        way = reach + across * turn + AHEAD * 0.26
        way /= np.linalg.norm(way)
        cut.spike(ngon(root, way, AHEAD, 0.016, 3, 0.5), root + way * long, PAL["claw"], hand)
    thumb = WRIST + reach * 0.03 + AHEAD * 0.02 + across * 0.03
    cut.spike(ngon(thumb, AHEAD + across * 0.6, reach, 0.014, 3), thumb + (AHEAD + across * 0.5 + reach * 0.5) * 0.075, PAL["claw"],
              hand, level=1)


def _leg(cut):
    thigh, shin, foot = {"thigh_l": 1.0}, {"shin_l": 1.0}, {"foot_l": 1.0}
    hip, knee = JOINTS["thigh_l"], JOINTS["shin_l"]
    down = (knee - hip) / np.linalg.norm(knee - hip)
    cut.loft([ngon(hip - down * 0.02, down, AHEAD, 0.062, 4, 0.5), ngon(_on(hip, knee, 0.62), down, AHEAD, 0.054, 4, 0.5)],
             PAL["shorts"], [thigh] * 2, caps=(None, PAL["shorts"] * 0.7))
    cut.loft([ngon(_on(hip, knee, 0.5), down, AHEAD, 0.036, 4), ngon(_on(hip, knee, 0.92), down, AHEAD, 0.03, 4),
              [knee + down * 0.02 - (0.0, 0.035, 0.0)]], PAL["skin"], [thigh] * 3)
    cut.spike(ngon(knee + (0.0, -0.02, 0.0), (0.0, -1.0, 0.3), UP, (0.02, 0.016), 3), knee + (0.0, -0.075, 0.025), PAL["skin_low"],
              thigh, level=0)
    cuff = _on(hip, knee, 0.62)
    cut.loft([ngon(cuff - down * 0.022, down, AHEAD, 0.058, 4, 0.5), ngon(cuff + down * 0.004, down, AHEAD, 0.06, 4, 0.5)],
             PAL["patch"], [thigh] * 2, 0)
    along = (ANKLE - knee) / np.linalg.norm(ANKLE - knee)
    cut.loft([[knee - along * 0.03 - (0.0, 0.03, 0.0)], ngon(_on(knee, ANKLE, 0.22), along, AHEAD, 0.036, 4),
              ngon(_on(knee, ANKLE, 0.98), along, AHEAD, 0.022, 4)], PAL["skin"], [shin] * 3, caps=(None, PAL["skin"]))
    box = lambda y, wide, tall: [ANKLE + (-wide, y, -0.055), ANKLE + (wide, y, -0.055), ANKLE + (wide * 0.7, y, tall - 0.055),
                                 ANKLE + (-wide * 0.7, y, tall - 0.055)]
    cut.loft([box(0.048, 0.026, 0.04), box(-0.012, 0.036, 0.085), box(-0.13, 0.05, 0.024)], PAL["skin_low"], [foot] * 3,
             caps=(PAL["skin_low"], PAL["skin_low"]))
    for off in (-0.028, 0.028):
        root = ANKLE + (off, -0.125, -0.043)
        cut.spike(ngon(root, AHEAD, UP, (0.012, 0.016), 3), root + (off * 0.5, -0.075, -0.012), PAL["claw"], foot, level=1)


def cut():
    """Every facet of the figure."""
    figure, side, head, ear = Cut(), Cut(), Cut(), Cut()
    _torso(figure)
    _head(head)
    _ear(ear)
    figure.add(head.scaled(BIG_HEAD, HEAD))
    side.add(ear.scaled(BIG_HEAD, HEAD))
    _arm(side)
    _leg(side)
    figure.add(side)
    figure.add(side.mirrored())
    return figure
