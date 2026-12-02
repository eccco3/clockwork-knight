"""The Folio arrow tower: an open belvedere on the folly, four posts braced to a plate under a broad blue pyramid
roof with a brass weathervane, a low X-braced balustrade between the posts, and in it a repeating crossbow on a
swivel post.

The crossbow is the chu-ko-nu's: a red magazine of bolts rides along the top of the stock, and each shot it runs
forward to take the string in its notch and back to draw it, while the next bolt drops from it into the groove.
A crank wheel on the clockwork box at the butt drives it by a rod, a fly spins on the box's lid and a balance
ticks beside it; a winding key turns on its right. The gull-winged bow is short and stiff, each limb bending over
two bones; the string is stretched from their tips to the bone `string` at its middle, and never changes length.

The game turns `turret` about the upright and tips `cradle` about the trunnions, and looses along the y of
`muzzle` from its head (scripts/tower.gd). The trunnions stand higher than the realistic arbalest's, and the
balustrade lower than a rail is wont to, so that the steepest bolt it looses clears the top rail at any turn short
of the corner posts: the tower shoots from that much higher. Places are metres in Blender's space: +X the tower's
left, -Y the way it faces, +Z up. The pieces are made as the crossbow rests braced, its magazine forward on the
string.
"""
import numpy as np
from sculpt.keys import Curve
from .carpentry import Work, X, Y, Z, unit, detail
from . import folly as F
from .folly import p, course_parts, on_face, face_box, face_beam, FACES, DECK
from .rigging import rx, rz, shift, about, ease

FPS = 60
CYCLE = 0.40                                   # seconds a shot takes, as the realistic arbalest's
WAIT = 2.0                                     # seconds the Idle loops in
MARKS = {"Loose": {"loose": 0.0}}              # the bolt goes as the string slips the notch, at a shot's start
LOOPS = ["Idle"]
SNAPS = ["bolt"]                               # the ready bolt is the next in the magazine the frame after it goes
CLIPS = {"Idle": round(WAIT * FPS), "Loose": round(CYCLE * FPS)}

V = lambda *a: np.array(a, dtype=np.float64)
ONE = lambda bone: {bone: 1.0}
TRUNNIONS = 3.50                               # their height: 0.22 above the realistic arbalest's
PIVOT = V(0.0, 0.0, TRUNNIONS)                 # the trunnions: where the cradle tips
BOLT_Z = PIVOT[2] + 0.0635                     # the bolts' axis in the groove
MUZZLE = V(0.0, -0.695, BOLT_Z)                # where the bolt's head lies, drawn
BRACE, DRAWN = -0.47, -0.175                   # where the string's middle lies, at rest and drawn
RISE = 0.025                                   # a bolt's rise from the groove to its place in the magazine
LENGTH = 0.52                                  # a bolt's
STOCK = (-0.76, 0.50), 0.042, TRUNNIONS + 0.055                       # the stock: front and butt, half width, top
MAGAZINE = 0.44, 0.03, 0.04, TRUNNIONS + 0.057, TRUNNIONS + 0.195     # ahead of its notch, behind it, half width, bottom, top
CRANK = V(0.145, 0.26, TRUNNIONS + 0.14)                              # the crank wheel's middle
THROW = 0.5 * (DRAWN - BRACE)                  # the crank pin's radius: half the stroke
ROD_X = 0.125                                  # the rod's plane
PIN0 = V(ROD_X, CRANK[1] - THROW, CRANK[2])    # the crank pin as made, at the front
LINK = PIN0[1] - (BRACE - 0.01)                # the rod, from the pin to the magazine's lug
FLY, BALANCE, KEY = V(0.0, 0.16, TRUNNIONS + 0.262), V(0.0, 0.37, TRUNNIONS + 0.262), V(-0.08, 0.30, TRUNNIONS + 0.16)
POSTS = 0.765, 0.06                            # the belvedere's posts: from the middle, half their width
RAILS = (2.54, 2.60), (2.72, 2.78)             # the balustrade's bottom and top rails, low under the steepest bolt
KNEE = 3.62                                    # where the knee braces leave the posts, over the level bolt
PLATE = 3.88, 3.98
EAVES, PITCH, THICK = 1.18, 0.75, 0.07         # the roof: half width at the eaves, rise to run, thickness
APEX = PLATE[1] + THICK + (POSTS[0] + POSTS[1]) * PITCH
VANE = V(0.0, 0.0, APEX + 0.64)
SHARE = 0.4                                    # of a limb's bend, how much is at its root and the rest at its middle
RING, DIES, RINGS = 0.18, 0.045, 1.0 / 15.0    # the bow ringing once loosed: its swing as a share of the draw, its dying, its period


def limb_line(s, sign=1.0):
    """The middle of a limb from its root (0) to its tip (1): out, swept back, and curled forward at the tip."""
    y = -0.55 + 0.11 * s ** 1.6 - 0.03 * max(0.0, (s - 0.78) / 0.22) ** 2
    return V(sign * (0.075 + 0.475 * s), y, TRUNNIONS + 0.03 + 0.0335 * s)


ROOT, MID, TIP = limb_line(0.0), limb_line(0.5), limb_line(1.0)
HALF_STRING = TIP[0]                           # the string runs straight from tip to tip at rest


def _turned(v, degrees):
    a = np.radians(degrees)
    return V(v[0] * np.cos(a) - v[1] * np.sin(a), v[0] * np.sin(a) + v[1] * np.cos(a), v[2])


def tips(bend):
    """Where the left limb's middle and tip stand, bent `bend` degrees back."""
    mid = ROOT + _turned(MID - ROOT, SHARE * bend)
    return mid, mid + _turned(TIP - MID, bend)


def bend_for(nock):
    """How far the limbs bend when the string's middle is held at `nock`."""
    lo, hi = 0.0, 60.0
    for _ in range(50):
        mid = 0.5 * (lo + hi)
        tip = tips(mid)[1]
        if np.hypot(tip[0], nock - tip[1]) > HALF_STRING:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


DRAWN_BEND = bend_for(DRAWN)


def pin(theta):
    """The crank pin, turned `theta` degrees from the front, over the top to the back and under."""
    a = np.radians(theta)
    return V(ROD_X, CRANK[1] - THROW * np.cos(a), CRANK[2] - THROW * np.sin(a))


def lug(theta):
    """The magazine's lug, which the rod pushes and pulls along the stock."""
    at = pin(theta)
    return V(ROD_X, at[1] - np.sqrt(LINK ** 2 - (at[2] - CRANK[2]) ** 2), CRANK[2])


def travel(theta):
    """How far back of where it is made the magazine stands."""
    return lug(theta)[1] - lug(0.0)[1]


# ---------------------------------------------------------------- bones and clips

BONES = [
    ("root", None, V(0, 0, 0), V(0, 0, 0.3)),
    ("turret", "root", V(0, 0, DECK), V(0, 0, DECK + 0.3)),
    ("cradle", "turret", PIVOT, PIVOT + V(0, -0.3, 0)),
    ("muzzle", "cradle", MUZZLE, MUZZLE + V(0, -0.2, 0)),
    ("stock", "cradle", PIVOT, PIVOT + V(0, 0.25, 0)),
    ("magazine", "stock", V(0, BRACE - 0.01, CRANK[2]), V(0, BRACE - 0.21, CRANK[2])),
    ("bolt", "magazine", V(0, BRACE - LENGTH, BOLT_Z + RISE), V(0, BRACE, BOLT_Z + RISE)),
    ("string", "stock", V(0, BRACE, BOLT_Z), V(0, BRACE + 0.1, BOLT_Z)),
    ("limb_l", "stock", ROOT, MID), ("tip_l", "limb_l", MID, TIP),
    ("limb_r", "stock", ROOT * V(-1, 1, 1), MID * V(-1, 1, 1)), ("tip_r", "limb_r", MID * V(-1, 1, 1), TIP * V(-1, 1, 1)),
    ("crank", "stock", CRANK, CRANK + V(0.1, 0, 0)),
    ("rod", "stock", PIN0, lug(0.0)),
    ("fly", "stock", FLY, FLY + V(0, 0, 0.1)),
    ("balance", "stock", BALANCE, BALANCE + V(0, 0, 0.05)),
    ("key", "stock", KEY, KEY + V(-0.08, 0, 0)),
    ("vane", "root", VANE, VANE + V(0, 0, 0.2)),
]

SPIN = Curve((0.0, 0.0), (0.08, 0.05), (0.92, 0.95), (1.0, 1.0), loop=False)   # the crank's turn through a shot, of one whole


def _ticks(t):
    """The balance's swing and the vane's quiver: whole beats in either clip, so one cuts to the other."""
    return 75.0 * np.sin(2 * np.pi * t / 0.4), 1.6 * np.sin(2 * np.pi * t / 0.4) + 0.8 * np.sin(4 * np.pi * t / 0.4 + 1.1)


def _carry(theta, bend, nock, drop, recoil, spun, t):
    balance, vane = _ticks(t)
    c = {}
    stock = c["stock"] = shift(V(0, recoil, 0))
    c["magazine"] = stock @ shift(V(0, travel(theta), 0))
    c["bolt"] = c["magazine"] @ shift(V(0, 0, -drop))
    c["string"] = stock @ shift(V(0, nock - BRACE, 0))
    for side, sign in (("_l", 1.0), ("_r", -1.0)):
        mirror = V(sign, 1, 1)
        limb = c["limb" + side] = stock @ about(ROOT * mirror, rz(sign * SHARE * bend))
        c["tip" + side] = limb @ about(MID * mirror, rz(sign * (1.0 - SHARE) * bend))
    c["crank"] = stock @ about(CRANK, rx(theta))
    way = lug(theta) - pin(theta)
    c["rod"] = stock @ shift(pin(theta)) @ rx(np.degrees(np.arctan2(-way[2], -way[1]))) @ shift(-PIN0)
    c["fly"] = stock @ about(FLY, rz(1080.0 * spun))
    c["key"] = stock @ about(KEY, rx(180.0 * spun))
    c["balance"] = stock @ about(BALANCE, rz(balance))
    c["vane"] = about(VANE, rz(vane))
    return c


def idle(t):
    """Drawn and loaded, waiting: only the balance ticks and the vane quivers."""
    return _carry(180.0, DRAWN_BEND, DRAWN, RISE, 0.0, 0.0, t)


def loose(t):
    """One shot, from drawn to drawn: the string slips the notch and the bolt goes; the bow rings and the stock
    jumps back; the crank runs the magazine forward to take the string and back to draw it, and the next bolt
    drops into the groove."""
    if t <= 0.0:
        return idle(0.0)
    spun = SPIN(t / CYCLE)
    theta = 180.0 + 360.0 * spun
    if theta < 360.0:                          # the string is free and the bow rings
        after = t - 1.0 / FPS
        bend = -RING * DRAWN_BEND * np.exp(-after / DIES) * np.cos(2 * np.pi * after / RINGS)
        nock = tips(bend)[1][1]
    else:                                      # the notch has it
        nock = BRACE + travel(theta)
        bend = bend_for(nock)
    after = t - 1.0 / FPS
    recoil = 0.032 * np.exp(-after / 0.04) * np.cos(2 * np.pi * after / 0.16)
    return _carry(theta, bend, nock, RISE * ease(0.352, 0.385, t), recoil, spun, t)


POSES = {"Idle": idle, "Loose": loose}


# ---------------------------------------------------------------- pieces

def belvedere(w, lod, hold):
    """Posts, balustrade, plate, knee braces and the roof with its finial and the vane's rod."""
    d, h = POSTS
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            w.box(V(sx * d - h, sy * d - h, DECK), V(sx * d + h, sy * d + h, PLATE[0]), p(F.TIMBER), hold, skip=((2, -1), (2, 1)))
    for k, (out, way) in enumerate(FACES):
        span = d + h if k % 2 == 0 else d - h
        face_box(w, out, way, -span, span, PLATE[0], PLATE[1], d - h, d + h, F.TIMBER, hold)
        inner = d - h
        (b0, b1), (t0, t1) = RAILS
        face_box(w, out, way, -inner, inner, b0, b1, d - 0.03, d + 0.03, F.TIMBER, hold, skip=((0, -1), (0, 1)))
        face_box(w, out, way, -inner, inner, t0, t1, d - 0.04, d + 0.04, F.TIMBER, hold, skip=((0, -1), (0, 1)))
        if lod < 3:
            face_box(w, out, way, -0.035, 0.035, b1, t0, d - 0.028, d + 0.028, F.TIMBER, hold, skip=((2, -1), (2, 1)))
        if lod < 2:
            for s in (-1.0, 1.0):
                face_beam(w, out, way, (s * (inner - 0.015), b1 + 0.015), (s * 0.05, t0 - 0.015), d + 0.022, (0.04, 0.03), F.TIMBER, hold)
                face_beam(w, out, way, (s * (inner - 0.015), t0 - 0.015), (s * 0.05, b1 + 0.015), d + 0.006, (0.04, 0.03), F.TIMBER, hold)
        if lod < 3:
            for s in (-1.0, 1.0):
                face_beam(w, out, way, (s * (inner - 0.01), KNEE), (s * 0.40, PLATE[0] + 0.01), d + 0.03, (0.07, 0.06), F.TIMBER, hold)
    # the roof: courses of slate, every other one another part, hips capped, a fascia round the eaves
    top = lambda half: APEX - half * PITCH
    courses = 4 if lod < 2 else 1
    for out, way in FACES:
        for k in range(courses):
            h0, h1 = EAVES * (1.0 - k / courses), EAVES * (1.0 - (k + 1) / courses)
            w.flat([on_face(out, way, h0, -h0, top(h0)), on_face(out, way, h0, h0, top(h0)), on_face(out, way, h1, h1, top(h1)),
                    on_face(out, way, h1, -h1, top(h1))], course_parts(F.ROOF, k), hold, way, out + Z)
        w.flat([on_face(out, way, EAVES, -EAVES, top(EAVES) - THICK), V(0, 0, APEX - THICK), on_face(out, way, EAVES, EAVES, top(EAVES) - THICK)],
               p(F.ROOF), hold, way, -Z)
        if lod < 3:
            w.flat([on_face(out, way, EAVES, -EAVES, top(EAVES) - THICK), on_face(out, way, EAVES, EAVES, top(EAVES) - THICK),
                    on_face(out, way, EAVES, EAVES, top(EAVES)), on_face(out, way, EAVES, -EAVES, top(EAVES))], p(F.CAP), hold, way, out)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            corner = EAVES + 0.015
            w.beam(V(sx * corner, sy * corner, top(corner) + 0.03), V(0, 0, APEX + 0.03), (0.07, 0.05), p(F.CAP), hold, face=Z)
    n = [1.0, 0.6, 0.4, 0.25][lod]
    ball = [(0.17 + 0.06 * np.sin(a), 0.06 * np.cos(a)) for a in np.radians(np.linspace(-70, 70, detail(6, n, 3)))]
    w.lathe([(0.0, 0.0), (0.0, 0.10), (0.05, 0.085), (0.08, 0.035), (0.11, 0.035)] + ball + [(0.24, 0.018), (0.34, 0.0)],
            detail(12, n), V(0, 0, APEX - 0.04), Z, p(F.BRASS), hold, sharp=35.0)
    w.lathe([(0.0, 0.012), (0.52, 0.012), (0.52, 0.0)], detail(6, n), V(0, 0, APEX + 0.28), Z, p(F.IRON), hold)
    if lod < 2:
        for way in (X, Y):
            w.lathe([(-0.16, 0.0), (-0.16, 0.007), (0.16, 0.007), (0.16, 0.0)], 4, V(0, 0, APEX + 0.42), way, p(F.IRON), hold)
            for s in (-1.0, 1.0):
                w.ball(V(0, 0, APEX + 0.42) + s * 0.17 * way, 0.022, 6, p(F.BRASS), hold)


def vane(w, lod, hold):
    """The weathervane: an arrow with a forked tail, flat in the upright through the rod."""
    arrow = [(-0.33, 0.0), (-0.22, 0.065), (-0.22, 0.018), (0.17, 0.018), (0.17, 0.09), (0.33, 0.09), (0.26, 0.0),
             (0.33, -0.09), (0.17, -0.09), (0.17, -0.018), (-0.22, -0.018), (-0.22, -0.065)]
    w.board(arrow, VANE, Y, Z, -0.005, 0.005, p(F.BRASS), hold)


def swivel(w, lod, hold_root, hold_turret, hold_cradle):
    n = [1.0, 0.6, 0.4, 0.25][lod]
    w.box(V(-0.15, -0.15, DECK), V(0.15, 0.15, DECK + 0.05), p(F.IRON), hold_root, skip=((2, -1),))
    tall = TRUNNIONS - 0.28 - (DECK + 0.05)    # the post, from its foot's iron to the cheeks' plate
    profile = [(0.0, 0.0), (0.0, 0.10), (0.04, 0.10), (0.05, 0.075), (0.08, 0.06), (tall - 0.09, 0.06), (tall - 0.08, 0.075),
               (tall - 0.04, 0.075), (tall - 0.03, 0.06), (tall, 0.06), (tall, 0.0)]
    w.lathe(profile if lod < 2 else [(0.0, 0.0), (0.0, 0.09), (tall, 0.06), (tall, 0.0)], detail(14, n), V(0, 0, DECK + 0.05), Z,
            p(F.WOOD), hold_turret, sharp=30.0)
    w.box(V(-0.10, -0.045, TRUNNIONS - 0.28), V(0.10, 0.045, TRUNNIONS - 0.235), p(F.IRON), hold_turret)
    for s in (-1.0, 1.0):
        x0, x1 = sorted((s * 0.062, s * 0.098))
        w.box(V(x0, -0.045, TRUNNIONS - 0.235), V(x1, 0.045, TRUNNIONS), p(F.IRON), hold_turret, skip=((2, -1), (2, 1)))
        w.lathe([(0.0, 0.0), (0.0, 0.05), (0.036, 0.05), (0.036, 0.0)], detail(12, n), V(x0, 0, PIVOT[2]), X, p(F.IRON), hold_turret)
    w.lathe([(0.0, 0.0), (0.0, 0.026), (0.21, 0.026), (0.21, 0.0)], detail(8, n), V(-0.105, 0, PIVOT[2]), X, p(F.BRASS), hold_cradle)


def crossbow(w, lod, hold):
    """The stock and all it carries. `hold(bone)` is the hold of a piece riding whole on that bone."""
    n = [1.0, 0.6, 0.4, 0.25][lod]
    (front, butt), half, top = STOCK
    keel = [(butt, -0.12), (0.30, -0.105), (0.10, -0.055), (-0.12, -0.055), (-0.40, -0.035), (front, -0.02)]
    outline = [(front, top), (butt, top)] + [(y, TRUNNIONS + z) for y, z in keel]
    w.board(outline, V(0, 0, 0), Y, Z, -half, half, p(F.WOOD), hold("stock"))
    if lod < 2:
        w.box(V(-half - 0.003, butt, TRUNNIONS - 0.12), V(half + 0.003, butt + 0.012, top), p(F.BRASS), hold("stock"))
        w.box(V(-half - 0.004, front - 0.004, TRUNNIONS - 0.025), V(half + 0.004, front + 0.03, top + 0.004), p(F.BRASS), hold("stock"))
    # the bow's riser through the stock, its two limbs and the string
    w.box(V(-0.075, -0.585, TRUNNIONS + 0.005), V(0.075, -0.515, TRUNNIONS + 0.052), p(F.IRON), hold("stock"))
    stations = [1.0 * k / (8 if lod < 2 else 4 if lod < 3 else 2) for k in range((8 if lod < 2 else 4 if lod < 3 else 2) + 1)]
    for side, sign in (("_l", 1.0), ("_r", -1.0)):
        rings = []
        for s in stations:
            centre = limb_line(s, sign)
            run = unit(limb_line(min(s + 0.02, 1.0), sign) - limb_line(max(s - 0.02, 0.0), sign))
            across = unit(np.cross(Z, run))
            share = ease(0.3, 0.7, s)
            rings.append((centre, across, np.cross(run, across), 0.5 * (0.026 - 0.010 * s), 0.5 * (0.056 - 0.030 * s),
                          detail(6, max(n, 0.67)), {"limb" + side: 1.0 - share, "tip" + side: share}))
        w.loft(rings, p(F.WOOD), None, sharp=60.0)
        if lod < 2:
            w.ball(TIP * V(sign, 1, 1), 0.016, 6, p(F.BRASS), hold("tip" + side))
        if lod < 1:
            path = [TIP * V(sign, 1, 1) + (V(0, BRACE, BOLT_Z) - TIP * V(sign, 1, 1)) * f for f in np.linspace(0.0, 1.0, 5)]
            w.cord(path, 0.0045, 4, p(F.CORD), [{"tip" + side: 1.0 - f, "string": f} for f in np.linspace(0.0, 1.0, 5)],
                   caps=(False, False))
    # the magazine, banded in brass, with its lug for the rod
    ahead, behind, mh, bottom, lid = MAGAZINE
    w.box(V(-mh, BRACE - ahead, bottom), V(mh, BRACE + behind, lid), p(F.RED), hold("magazine"))
    if lod < 2:
        for y in (BRACE - 0.40, BRACE - 0.14):
            w.box(V(-mh - 0.006, y, bottom - 0.004), V(mh + 0.006, y + 0.025, lid + 0.006), p(F.BRASS), hold("magazine"))
        w.box(V(-0.018, BRACE - 0.36, lid), V(0.018, BRACE - 0.08, lid + 0.003), p(F.DARK), hold("magazine"))
    if lod < 3:
        w.box(V(mh, BRACE - 0.025, CRANK[2] - 0.016), V(ROD_X + 0.006, BRACE + 0.005, CRANK[2] + 0.016), p(F.BRASS), hold("magazine"))
    # the ready bolt: its iron head shows ahead of the magazine
    if lod < 2:
        shade = lambda k, turn: p(F.IRON) if k < 2 else p(F.WOOD)
        w.lathe([(0.0, 0.0), (0.05, 0.013), (0.062, 0.0075), (LENGTH, 0.0075), (LENGTH, 0.0)], 5, V(0, BRACE - LENGTH, BOLT_Z + RISE), Y,
                shade, hold("bolt"), sharp=30.0)
    # the clockwork box at the butt, its crank wheel and rod, fly, balance and key
    lid = TRUNNIONS + 0.25
    w.box(V(-0.08, 0.10, top + 0.002), V(0.08, 0.46, lid), p(F.BLUE), hold("stock"))
    w.box(V(-0.086, 0.094, lid), V(0.086, 0.466, FLY[2]), p(F.BRASS), hold("stock"))
    if lod < 1:
        for sx in (-1.0, 1.0):
            for y in (0.10, 0.46):
                w.box(V(sx * 0.08 - 0.006, y - 0.006, top + 0.002), V(sx * 0.08 + 0.006, y + 0.006, lid), p(F.BRASS), hold("stock"),
                      skip=((2, -1), (2, 1)))
    if lod < 3:
        w.lathe([(0.0, 0.0), (0.0, 0.014), (0.055, 0.014), (0.055, 0.0)], detail(6, n), V(0.08, CRANK[1], CRANK[2]), X, p(F.IRON),
                hold("stock"))
        o = V(0.135, CRANK[1], CRANK[2])
        if lod < 2:
            w.ring([(0.0, 0.150), (0.017, 0.150), (0.017, 0.172), (0.0, 0.172)], detail(20, n), o, X, p(F.BRASS), hold("crank"))
            w.lathe([(0.0, 0.0), (0.0, 0.036), (0.02, 0.036), (0.02, 0.0)], detail(10, n), o, X, p(F.BRASS), hold("crank"))
            for k in range(4):
                way = np.array((0.0, -np.cos(k * np.pi / 2), -np.sin(k * np.pi / 2)))
                w.beam(o + V(0.0085, 0, 0) + way * 0.03, o + V(0.0085, 0, 0) + way * 0.152, (0.02, 0.012), p(F.BRASS), hold("crank"), face=X)
        else:
            w.lathe([(0.0, 0.0), (0.0, 0.172), (0.017, 0.172), (0.017, 0.0)], detail(16, n), o, X, p(F.BRASS), hold("crank"))
        w.lathe([(0.0, 0.0), (0.0, 0.009), (0.135 - ROD_X + 0.008, 0.009), (0.135 - ROD_X + 0.008, 0.0)], 5, PIN0 + V(-0.008, 0, 0), X,
                p(F.IRON), hold("crank"))
        w.beam(PIN0 + V(0, 0.012, 0), lug(0.0) - V(0, 0.012, 0), (0.024, 0.010), p(F.IRON), hold("rod"), face=X)
        if lod < 2:
            for end in (PIN0, lug(0.0)):
                w.lathe([(0.0, 0.0), (0.0, 0.019), (0.011, 0.019), (0.011, 0.0)], 8, end + V(-0.0055, 0, 0), X, p(F.IRON), hold("rod"))
    if lod < 2:
        w.lathe([(0.0, 0.008), (0.09, 0.008), (0.09, 0.0)], 5, FLY, Z, p(F.IRON), hold("fly"))
        for s in (-1.0, 1.0):
            x0, x1 = sorted((s * 0.01, s * 0.08))
            w.box(V(x0, FLY[1] - 0.003, FLY[2] + 0.04), V(x1, FLY[1] + 0.003, FLY[2] + 0.085), p(F.RED), hold("fly"))
    if lod < 1:
        w.ring([(0.0, 0.040), (0.008, 0.040), (0.008, 0.049), (0.0, 0.049)], 14, BALANCE + V(0, 0, 0.004), Z, p(F.BRASS), hold("balance"))
        w.box(V(-0.042, -0.004, 0.0) + BALANCE + V(0, 0, 0.005), V(0.042, 0.004, 0.011) + BALANCE, p(F.BRASS), hold("balance"))
        w.lathe([(0.0, 0.0), (0.0, 0.01), (0.04, 0.01), (0.04, 0.0)], 5, KEY, -X, p(F.BRASS), hold("key"))
        bow = [(-0.045, 0.0), (-0.032, 0.024), (0.032, 0.024), (0.045, 0.0), (0.032, -0.024), (-0.032, -0.024)]
        w.board(bow, KEY + V(-0.035, 0, 0), Y, Z, -0.014, 0.0, p(F.BRASS), hold("key"))


def build(lod):
    """The arrow tower at detail level `lod`: its pieces and its glowing pieces (it has none)."""
    w = Work()
    root = ONE("root")
    F.build(w, lod, root)
    belvedere(w, lod, root)
    vane(w, lod, ONE("vane"))
    swivel(w, lod, root, ONE("turret"), ONE("cradle"))
    crossbow(w, lod, ONE)
    return w, None


def shadow():
    """What casts the tower's shadow: the folly, the posts, the roof and the crossbow's masses."""
    w = Work()
    root = ONE("root")
    F.shadow(w, root)
    d, h = POSTS
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            w.box(V(sx * d - h, sy * d - h, DECK), V(sx * d + h, sy * d + h, PLATE[1]), p(F.TIMBER), root, skip=((2, -1), (2, 1)))
    top = lambda half: APEX - half * PITCH
    for out, way in FACES:
        w.flat([on_face(out, way, EAVES, -EAVES, top(EAVES)), on_face(out, way, EAVES, EAVES, top(EAVES)), V(0, 0, APEX)], p(F.ROOF), root,
               way, out + Z)
        w.flat([on_face(out, way, EAVES, -EAVES, top(EAVES) - THICK), V(0, 0, APEX - THICK), on_face(out, way, EAVES, EAVES, top(EAVES) - THICK)],
               p(F.ROOF), root, way, -Z)
    (front, butt), half, top = STOCK
    w.box(V(-0.06, -0.06, DECK), V(0.06, 0.06, TRUNNIONS - 0.28), p(F.WOOD), ONE("turret"), skip=((2, -1),))
    w.box(V(-half, front, TRUNNIONS - 0.08), V(half, butt, top), p(F.WOOD), ONE("stock"))
    w.box(V(-0.08, 0.10, top), V(0.08, 0.46, FLY[2]), p(F.BLUE), ONE("stock"))
    w.box(V(-0.04, BRACE - 0.44, MAGAZINE[3]), V(0.04, BRACE + 0.03, MAGAZINE[4]), p(F.RED), ONE("magazine"))
    for side, sign in (("_l", 1.0), ("_r", -1.0)):
        w.beam(ROOT * V(sign, 1, 1), MID * V(sign, 1, 1), (0.03, 0.05), p(F.WOOD), ONE("limb" + side), face=Z)
        w.beam(MID * V(sign, 1, 1), TIP * V(sign, 1, 1), (0.025, 0.035), p(F.WOOD), ONE("tip" + side), face=Z)
    return w
