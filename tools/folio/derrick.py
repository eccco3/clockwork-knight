"""The Folio lobber tower: an open fighting deck on the folly, railed round with its corners cut back, and on a
turntable in it a counterweight trebuchet, the gallows of the style sketch.

Two A-frames carry the axle of a long arm. Cocked, the arm lies back almost level over the tower's back with a
bomb of green elixir hanging below its tip in a leather sling, held down by a hooked catch, while the counterweight,
a blue box bound in brass, hangs from its short end in front. Loosed, the box drops between the frames, the arm
whips up and over and the sling swings out behind it into line, flinging the bomb at the mark `loose`; the arm
swings on past upright, rocks and settles, and the clockwork winds it back down, a great wheel on the axle spinning
a fly on its pinion. Meanwhile the next bomb rolls down a chute from the hopper at the front and drops into the
sling. The empty sling and the counterweight swing as pendulums hung from the moving arm, worked out step by step.
A red pennant flies from a mast on the right frame.

The game turns `turret` about the upright and tips `cradle` about the axle, and the cradle carries the arm with
its sling and counterweight, the pointer that shows the lob over its quadrant, and `muzzle`, where the bomb is as
arm and sling stand in line. It takes the tip only as the arm throws, coming in from the catch's letting go to the
release and going again as the arm swings on (MARKS, scripts/tower.gd): so the arm lies cocked on its catch
between throws, and lets each bomb go along its lob, which the game aims from the muzzle's head itself. The bomb
thrown rides in the sling on `loaded`; the next, `bomb`, waits at the chute's bottom, rolls down and drops into the
sling, where `loaded` takes it over; the rest, `stack`, wait a place further up. SNAPS names those three, whose
keys the game never blends, and of `loaded` and `bomb` the one not in use is shrunk to nothing.

Places are metres in Blender's space: +X the tower's left, -Y the way it faces, +Z up. Angles about the axle are
rigging.spoke's: 0 straight ahead, 90 up, 180 straight back. The pieces are made as it stands cocked and loaded.
"""
import numpy as np
from sculpt.keys import Curve
from .carpentry import Work, X, Y, Z, unit, detail
from . import folly as F
from .folly import p, DECK
from .rigging import rx, ry, rz, shift, about, at, spoke, ease, blend

FPS = 60
CYCLE = 2.40                                   # seconds a throw takes, as the realistic sling's
WAIT = 2.0
LOOSED = 9.0 / FPS                             # when the bomb leaves, as the realistic sling's
MARKS = {"Loose": {"loose": LOOSED, "tips": 0.03, "tipped": LOOSED - 1.0 / FPS, "untipped": 0.50}}
LOOPS = ["Idle"]
SNAPS = ["loaded", "bomb", "stack"]
CLIPS = {"Idle": round(WAIT * FPS), "Loose": round(CYCLE * FPS)}

V = lambda *a: np.array(a, dtype=np.float64)
ONE = lambda bone: {bone: 1.0}
G = 9.81
PIVOT = V(0.0, 0.0, 3.42)                      # the axle, where the realistic sling's was
LONG, SHORT = 1.36, 0.40                       # the arm from the axle to the sling's pin, and to the counterweight's
SLING = 1.79 - LONG                            # from the pin to the bomb's middle: in line, the bomb is where the realistic one leaves
SIDE = 0.13                                    # the sling hangs this far left of the arm, clear of it
COCKED, LOFT = 188.0, 62.0                     # where the arm lies cocked; degrees above level the bomb leaves at
RELEASE = 90.0 + LOFT                          # where arm and sling stand in line as it goes
MUZZLE = PIVOT + spoke(RELEASE, LONG + SLING) + V(SIDE, 0, 0)
BOMB = 0.115                                   # a bomb's radius: the style's flying bombs are 0.12
WEIGHT = 0.255                                 # from the counterweight's hinge to its middle
FRAME_X, LEG = 0.24, 0.47                      # the A-frames' planes, and how far fore and aft their feet stand of the axle
TOP = DECK + 0.06                              # the turntable's top
CATCH = V(-0.075, 0.56, 3.30)                  # the catch's hinge
PINION = PIVOT + spoke(233.6, 0.25) + V(-0.3025, 0, 0)    # the fly's pinion, on the right frame's back leg
MAST = V(-FRAME_X, 0.0, 3.50)
FLAG = (0.02, 0.21, 0.42, 0.50, 0.62)          # where the pennant's bones bend and its tails begin and end

TIP0 = PIVOT + spoke(COCKED, LONG) + V(SIDE, 0, 0)
POUCH0 = TIP0 - V(0, 0, SLING)
HINGE0 = PIVOT + spoke(COCKED + 180.0, SHORT)


def slot(k):
    """The middle of the k-th bomb down the chute's straight from its bottom, the first, toward the hopper."""
    return V(0.42, 0.62 - 0.24 * k, 3.08 + 0.1405 * 0.24 * k)


BEND, END = V(0.42, 0.70, 3.07), V(0.29, 1.08, 3.03)       # the chute's turn toward the sling, and its lip
HOPPER = (0.30, -0.48, TOP), (0.54, 0.02, 3.21)

BONES = [
    ("root", None, V(0, 0, 0), V(0, 0, 0.3)),
    ("turret", "root", V(0, 0, DECK), V(0, 0, DECK + 0.3)),
    ("cradle", "turret", PIVOT, PIVOT + V(0, -0.3, 0)),
    ("muzzle", "cradle", MUZZLE, MUZZLE + spoke(LOFT, 0.2)),
    ("arm", "cradle", PIVOT, PIVOT + spoke(COCKED, 0.4)),
    ("weight", "arm", HINGE0, HINGE0 - V(0, 0, WEIGHT)),
    ("sling", "arm", TIP0, POUCH0),
    ("loaded", "sling", POUCH0, POUCH0 + V(0, 0, 0.12)),
    ("bomb", "turret", POUCH0, POUCH0 + V(0, 0, 0.12)),
    ("stack", "turret", slot(0), slot(0) + V(0, -0.2, 0)),
    ("catch", "turret", CATCH, CATCH + V(0, 0, 0.1)),
    ("fly", "turret", PINION, PINION + V(-0.1, 0, 0)),
    ("pennant_1", "turret", V(-FRAME_X, FLAG[0], 4.47), V(-FRAME_X, FLAG[1], 4.47)),
    ("pennant_2", "pennant_1", V(-FRAME_X, FLAG[1], 4.47), V(-FRAME_X, FLAG[2], 4.47)),
    ("pennant_3", "pennant_2", V(-FRAME_X, FLAG[2], 4.47), V(-FRAME_X, FLAG[4], 4.47)),
]


# ---------------------------------------------------------------- the throw

seconds = lambda *keys: Curve(*keys, loop=False)
# Where the arm points: still while the catch lets go, up to the release, on past upright, rocking, then wound down.
ARM = seconds((0.0, COCKED), (0.03, COCKED), (LOOSED, RELEASE), (0.26, 90.0), (0.36, 58.0), (0.68, 110.0), (0.98, 84.0),
              (1.20, 96.0), (2.12, 190.5), (2.24, COCKED), (CYCLE, COCKED))
CATCHES = seconds((0.0, 0.0), (0.035, -64.0), (0.07, -58.0), (0.10, -62.0), (2.10, -62.0), (2.19, 3.0), (2.24, 0.0), (CYCLE, 0.0))
TRAILS = 0.02, 1.5                             # when the loaded sling begins to swing out, and how sharply it gathers pace
WAITS, ROLLS, LANDS = 1.86, 2.06, 2.22         # the next bomb: when it leaves the chute's bottom, reaches the lip, lands
FOLLOWS = seconds((1.90, 1.0), (2.06, 0.0), (2.10, 0.04), (2.16, 0.0))     # how far up the chute the stack waits, in places


def tip(t):
    return PIVOT + spoke(ARM(t), LONG)


def hinge(t):
    return PIVOT + spoke(ARM(t) + 180.0, SHORT)


def _sling_keyed(t):
    u = np.clip((t - TRAILS[0]) / (LOOSED - TRAILS[0]), 0.0, 1.0)
    return 270.0 - (270.0 - RELEASE) * u ** TRAILS[1]


def _swing(hung, length, damping, t0, angle, rate, heeds=1.0):
    """A weight hung `length` from the moving point hung(t), let swing from t0 at `angle` degrees and `rate`
    degrees a second: its angle at every 1200th of a second to the clip's end. It `heeds` that share of its
    hanger's jerks: a heavy weight drives what it hangs from as much as it is driven."""
    dt = 1.0 / 1200.0
    times = np.arange(t0, CYCLE + dt, dt)
    a, v = np.radians(angle), np.radians(rate)
    out = np.empty(len(times))
    for k, t in enumerate(times):
        out[k] = np.degrees(a)
        pull = (hung(t + dt) - 2.0 * hung(t) + hung(t - dt))[1:] / dt ** 2
        v += ((-G * np.cos(a) - heeds * pull @ np.array((np.sin(a), np.cos(a)))) / length - damping * v) * dt
        a += v * dt
    return times, out


_EMPTY = _swing(tip, SLING, 4.0, LOOSED, RELEASE,
                (_sling_keyed(LOOSED) - _sling_keyed(LOOSED - 1e-4)) / 1e-4)
_WEIGHT = _swing(hinge, WEIGHT, 3.5, 0.0, 270.0, 0.0, heeds=0.4)


def _rest_near(angle, rest=270.0):
    return rest + 360.0 * np.round((angle - rest) / 360.0)


def sling_angle(t):
    if t <= LOOSED:
        return _sling_keyed(t)
    free = np.interp(t, *_EMPTY)
    settled = _rest_near(free)
    landed = t - LANDS
    bump = -5.0 * np.exp(-landed / 0.07) * np.sin(2 * np.pi * landed / 0.16) * (1.0 - ease(2.32, CYCLE, t)) if landed > 0 else 0.0
    return free + (settled - free) * ease(1.95, LANDS, t) + bump


def weight_angle(t):
    free = np.interp(t, *_WEIGHT)
    return free + (_rest_near(free) - free) * ease(2.12, CYCLE, t)


def gone(carried, centre):
    """A carrying that first shrinks its piece to nothing about `centre`, where the piece is made: out of sight."""
    return carried @ about(centre, np.diag((1e-3, 1e-3, 1e-3, 1.0)))


def _flutter(t):
    return [a * np.sin(2 * np.pi * t / 0.4 - 0.9 * k) for k, a in enumerate((6.0, 10.0, 14.0))]


def _carry(arm, sling, weight, latch, rolled, t, stack=0.0):
    c = {"arm": about(PIVOT, rx(COCKED - arm))}
    c["weight"] = shift(PIVOT + spoke(arm + 180.0, SHORT)) @ rx(270.0 - weight) @ shift(-HINGE0)
    c["sling"] = shift(PIVOT + spoke(arm, LONG) + V(SIDE, 0, 0)) @ rx(270.0 - sling) @ shift(-TIP0)
    c["loaded"] = c["sling"]
    c["bomb"] = gone(c["sling"], POUCH0)
    c["stack"] = shift((slot(1) - slot(0)) * stack)
    c["catch"] = about(CATCH, ry(latch))
    c["fly"] = about(PINION, rx(-4.0 * (COCKED - arm)))
    chain = np.eye(4)
    for k, angle in enumerate(_flutter(t)):
        chain = chain @ about(V(-FRAME_X, FLAG[k], 4.47), rz(angle))
        c["pennant_%d" % (k + 1)] = chain
    return c


def idle(t):
    """Cocked and loaded, waiting: the bomb sways in its sling, the counterweight a little against it."""
    sway = np.sin(2 * np.pi * t / WAIT)
    return _carry(COCKED, 270.0 + 1.2 * sway, 270.0 - 0.5 * sway, 0.0, 0.0, t)


def loose(t):
    arm, sling = ARM(t), sling_angle(t)
    c = _carry(arm, sling, weight_angle(t), CATCHES(t), 0.0, t)
    if LOOSED + 1e-6 < t < LANDS:
        c["loaded"] = gone(c["sling"], POUCH0)
        if t < WAITS:
            place = slot(0)
        elif t < ROLLS:
            u = ease(WAITS, ROLLS, t)
            along = np.linalg.norm(BEND - slot(0)) + np.linalg.norm(END - BEND)
            d = u * along
            first = np.linalg.norm(BEND - slot(0))
            place = slot(0) + (BEND - slot(0)) * min(d / first, 1.0) if d < first else BEND + (END - BEND) * (d - first) / (along - first)
        else:
            place = None
        if place is not None:
            c["bomb"] = shift(place - POUCH0)
        else:
            u = (t - ROLLS) / (LANDS - ROLLS)
            pouch = at(c["sling"], POUCH0)
            place = END + (pouch - END) * V(u, u, u * u)
            c["bomb"] = blend(shift(place - POUCH0), c["sling"], u)
            c["bomb"][:3, 3] = place - c["bomb"][:3, :3] @ POUCH0
    if t > LOOSED + 1e-6:
        c["stack"] = shift((slot(1) - slot(0)) * FOLLOWS(t)) if t < 2.16 else np.eye(4)
    return c


POSES = {"Idle": idle, "Loose": loose}


# ---------------------------------------------------------------- pieces

def parapet(w, lod, hold):
    """A rail round the deck's edge, its corners cut back to clear the bomb that hangs behind as the turret turns."""
    long, cut = 0.83, 0.58
    corners = [V(cut, -long, 0), V(long, -cut, 0), V(long, cut, 0), V(cut, long, 0), V(-cut, long, 0), V(-long, cut, 0),
               V(-long, -cut, 0), V(-cut, -long, 0)]
    for k, a in enumerate(corners):
        b = corners[(k + 1) % 8]
        w.box(a + V(-0.045, -0.045, DECK), a + V(0.045, 0.045, 2.87), p(F.TIMBER), hold, skip=((2, -1),))
        if lod < 3:
            w.beam(a + V(0, 0, 2.555), b + V(0, 0, 2.555), (0.065, 0.05), p(F.TIMBER), hold, face=Z)
        w.beam(a + V(0, 0, 2.795), b + V(0, 0, 2.795), (0.08, 0.06), p(F.TIMBER), hold, face=Z)
        if lod < 2 and k % 2 == 1:
            way, out = unit(b - a), unit(np.cross(unit(b - a), Z))
            for s, lift in ((1.0, 0.012), (-1.0, -0.012)):
                lo = a + way * 0.06 + V(0, 0, 2.585)
                hi = b - way * 0.06 + V(0, 0, 2.765)
                if s < 0:
                    lo, hi = a + way * 0.06 + V(0, 0, 2.765), b - way * 0.06 + V(0, 0, 2.585)
                w.beam(lo + out * lift, hi + out * lift, (0.05, 0.03), p(F.TIMBER), hold, face=out)


def turntable(w, lod, hold):
    n = [1.0, 0.6, 0.4, 0.25][lod]
    w.lathe([(0.0, 0.0), (0.0, 0.60), (0.045, 0.60), (0.06, 0.58), (0.06, 0.0)], detail(32, n, 8), V(0, 0, DECK), Z, p(F.FLOOR), hold,
            sharp=30.0)
    if lod < 2:
        w.ring([(0.0, 0.600), (0.035, 0.600), (0.035, 0.612), (0.0, 0.612)], detail(32, n, 8), V(0, 0, DECK + 0.005), Z, p(F.IRON), hold)


def frames(w, lod, hold):
    """The two A-frames on their sills, tied across at their feet, with the axle's bearings at their heads."""
    for x in (-FRAME_X, FRAME_X):
        for s in (-1.0, 1.0):
            w.beam(V(x, s * LEG, TOP), V(x, s * 0.035, PIVOT[2] + 0.03), (0.07, 0.075), p(F.TIMBER), hold, face=X)
        w.beam(V(x, -0.58, TOP + 0.03), V(x, 0.58, TOP + 0.03), (0.075, 0.06), p(F.TIMBER), hold, face=Z)
        if lod < 3:
            w.beam(V(x, -0.27, 2.98), V(x, 0.27, 2.98), (0.075, 0.055), p(F.TIMBER), hold, face=Z)
        w.box(V(x - 0.045, -0.065, 3.35), V(x + 0.045, 0.065, 3.50), p(F.IRON), hold)
    for y in (-0.58, 0.58):
        w.beam(V(-0.28, y, TOP + 0.03), V(0.28, y, TOP + 0.03), (0.07, 0.06), p(F.TIMBER), hold, face=Z)


def arm(w, lod, hold):
    n = [1.0, 0.6, 0.4, 0.25][lod]
    d, up = spoke(COCKED), spoke(COCKED - 90.0)
    w.tapered(PIVOT - d * 0.06, PIVOT + d * (LONG + 0.04), (0.075, 0.10), (0.045, 0.05), p(F.WOOD), hold, face=up)
    w.tapered(PIVOT - d * 0.06, PIVOT - d * (SHORT + 0.07), (0.075, 0.10), (0.07, 0.085), p(F.WOOD), hold, face=up, ends=(False, True))
    w.lathe([(0.0, 0.0), (0.0, 0.032), (0.66, 0.032), (0.66, 0.0)], detail(10, n), PIVOT - V(0.33, 0, 0), X, p(F.IRON), hold)
    w.lathe([(0.0, 0.0), (0.0, 0.014), (SIDE + 0.03, 0.014), (SIDE + 0.03, 0.0)], detail(6, n), PIVOT + d * LONG, X, p(F.IRON), hold)
    w.lathe([(0.0, 0.0), (0.0, 0.016), (0.34, 0.016), (0.34, 0.0)], detail(6, n), HINGE0 - V(0.17, 0, 0), X, p(F.IRON), hold)
    if lod < 2:
        for k in (-0.10, 0.10, 0.45, 0.95):
            c = PIVOT + d * k
            size = 0.075 + 0.006 - 0.03 * max(k, 0) / 1.4, 0.10 + 0.006 - 0.05 * max(k, 0) / 1.4
            w.block(c, (X, d, up), (0.5 * size[0], 0.018, 0.5 * size[1]), p(F.IRON), hold)
    # the great wheel on the axle, whose pinion spins the fly
    teeth = 28 if lod == 0 else 0
    if lod < 3:
        if teeth:
            outline = []
            for k in range(teeth):
                for f, r in ((0.0, 0.185), (0.2, 0.185), (0.3, 0.205), (0.7, 0.205), (0.8, 0.185)):
                    a = 2 * np.pi * (k + f) / teeth
                    outline.append((r * np.cos(a), r * np.sin(a)))
        else:
            outline = [(0.195 * np.cos(a), 0.195 * np.sin(a)) for a in np.linspace(0, 2 * np.pi, detail(16, n, 8), endpoint=False)]
        w.board(outline, V(0.0, PIVOT[1], PIVOT[2]), Y, Z, -0.315, -0.29, p(F.BRASS), hold)


def counterweight(w, lod, hold):
    c = HINGE0 - V(0, 0, WEIGHT)
    w.box(c - V(0.16, 0.15, 0.125), c + V(0.16, 0.15, 0.125), p(F.CAP), hold)
    for x in (-0.13, 0.13):
        w.box(V(x - 0.012, HINGE0[1] - 0.03, c[2] + 0.12), V(x + 0.012, HINGE0[1] + 0.03, HINGE0[2] + 0.03), p(F.IRON), hold)
    if lod < 2:
        for z in (c[2] - 0.07, c[2] + 0.06):
            w.box(c * V(1, 1, 0) + V(-0.166, -0.156, z - 0.016), c * V(1, 1, 0) + V(0.166, 0.156, z + 0.016), p(F.BRASS), hold)


def sling(w, lod, hold):
    n = [1.0, 0.6, 0.4, 0.25][lod]
    for s in (-1.0, 1.0) if lod < 3 else (0.0,):
        w.cord([TIP0, POUCH0 + V(s * 0.09, 0, -0.01)], 0.006, 4, p(F.CORD), hold, caps=(False, False))
    bowl = [(0.128, 0.0), (0.11, 0.065), (0.06, 0.112), (0.02, 0.124), (0.02, 0.116), (0.06, 0.104), (0.105, 0.06), (0.12, 0.0)]
    w.lathe(bowl if lod < 2 else [(0.128, 0.0), (0.06, 0.115), (0.02, 0.124), (0.02, 0.0)], detail(12, n, 6), POUCH0, -Z,
            p(F.LEATHER), hold, sharp=50.0)


def bomb(w, glow, lod, centre, hold):
    """A round flask of glowing elixir with a brass neck sealed in red wax, its neck up."""
    n = [1.0, 0.6, 0.4, 0.25][lod]
    glow.ball(centre, BOMB, detail(14, n, 6), p(F.ELIXIR, glow=True), hold)
    if lod < 3:
        neck = [(0.098, 0.0), (0.098, 0.034), (0.126, 0.028), (0.132, 0.042), (0.148, 0.042), (0.153, 0.026), (0.172, 0.022), (0.184, 0.0)]
        shade = lambda k, turn: p(F.BRASS) if k < 5 else p(F.RED)
        w.lathe(neck if lod < 2 else [(0.098, 0.0), (0.098, 0.04), (0.17, 0.03), (0.18, 0.0)], detail(10, n, 5), centre, Z, shade, hold,
                sharp=40.0)


def chute(w, lod, hold):
    """The chute the bombs roll down from the hopper, along the turret's left and in toward the sling."""
    run = [slot(3) + V(0, -0.05, 0), BEND]
    for a, b in (run, (BEND, END)):
        way = unit(b - a)
        out = unit(np.cross(Z, way))
        for s in (-1.0, 1.0):
            w.beam(a + out * s * 0.065 - V(0, 0, 0.115), b + out * s * 0.065 - V(0, 0, 0.115), (0.03, 0.04), p(F.WOOD), hold, face=Z)
    if lod < 3:
        out = unit(np.cross(Z, unit(END - BEND)))
        w.beam(END + out * 0.09 - V(0, 0, 0.10), END - out * 0.09 - V(0, 0, 0.10), (0.03, 0.05), p(F.TIMBER), hold, face=Z)
    if lod < 2:
        for y in (-0.20, 0.30):
            z = slot(0)[2] + 0.1405 * (0.62 - y) - 0.155
            w.beam(V(FRAME_X, y, z), V(0.50, y, z), (0.05, 0.04), p(F.TIMBER), hold, face=Z)
        w.beam(V(FRAME_X + 0.01, LEG, TOP + 0.04), END + V(0, -0.02, -0.15), (0.05, 0.05), p(F.TIMBER), hold, face=X)


def hopper(w, glow, lod, hold):
    """The hopper the chute comes out of: an open bin of planks between corner posts, open at the back over the
    chute, two bombs waiting in it."""
    lo, hi = (V(*c) for c in HOPPER)
    post, wall, bed = 0.03, 0.018, hi[2] - 0.13
    for x in (lo[0], hi[0]):
        for y in (lo[1], hi[1]):
            w.box(V(x - post, y - post, lo[2]), V(x + post, y + post, hi[2] + 0.02), p(F.TIMBER), hold, skip=((2, -1),))
    sides = [((lo[0] + post, lo[1] - wall / 2, lo[2] + 0.04), (hi[0] - post, lo[1] + wall / 2, hi[2]))]
    sides += [((x - wall / 2, lo[1] + post, lo[2] + 0.04), (x + wall / 2, hi[1] - post, hi[2])) for x in (lo[0], hi[0])]
    planks = 3 if lod < 2 else 1
    for a, b in sides:
        rows = np.linspace(a[2], b[2], planks + 1)
        for k in range(planks):
            w.box(V(a[0], a[1], rows[k]), V(b[0], b[1], rows[k + 1]), F.course_parts(F.WOOD, k), hold,
                  skip=() if planks == 1 else ((2, -1),) * (k > 0) + ((2, 1),) * (k < planks - 1))
        if lod < 2:
            w.box(V(*a) + V(-0.004, -0.004, 0.05), V(*b) * V(1, 1, 0) + V(0.004, 0.004, lo[2] + 0.14), p(F.IRON), hold)
        if lod < 3:
            w.box(V(*a) * V(1, 1, 0) + V(-0.012, -0.012, hi[2] - 0.035), V(*b) + V(0.012, 0.012, 0.01), p(F.TIMBER), hold)
    w.flat([V(lo[0], hi[1], bed), V(hi[0], hi[1], bed), V(hi[0], lo[1], bed), V(lo[0], lo[1], bed)], p(F.DARK), hold, X, Z)
    for k, y in enumerate((lo[1] + 0.125, lo[1] + 0.355)):
        if lod < 3 or k == 0:
            bomb(w, glow, lod, V(0.5 * (lo[0] + hi[0]), y, bed + BOMB), hold)


def catch(w, lod, hold_turret, hold_catch):
    w.box(V(CATCH[0] - 0.03, CATCH[1] - 0.03, TOP), V(CATCH[0] + 0.03, CATCH[1] + 0.03, CATCH[2] - 0.01), p(F.TIMBER), hold_turret,
          skip=((2, -1),))
    hook = [(-0.10, 3.28), (-0.05, 3.28), (-0.05, 3.39), (0.0, 3.39), (0.0, 3.375), (0.03, 3.375), (0.03, 3.42), (-0.10, 3.42)]
    w.board(hook, V(0.0, CATCH[1] - 0.02, 0.0), X, Z, -0.04, 0.0, p(F.IRON), hold_catch)


def fly(w, lod, hold):
    if lod > 1:
        return
    teeth = [(r * np.cos(a + d), r * np.sin(a + d)) for a in np.linspace(0, 2 * np.pi, 8, endpoint=False)
             for d, r in ((-0.21, 0.042), (-0.09, 0.056), (0.09, 0.056), (0.21, 0.042))]
    if lod > 0:
        teeth = [(0.05 * np.cos(a), 0.05 * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 8, endpoint=False)]
    w.board(teeth, V(0.0, PINION[1], PINION[2]), Y, Z, -0.315, -0.29, p(F.BRASS), hold)
    w.lathe([(0.0, 0.0), (0.0, 0.011), (0.14, 0.011), (0.14, 0.0)], 6, V(-0.265, PINION[1], PINION[2]), -X, p(F.IRON), hold)
    blade = [(-0.15, -0.028), (0.15, -0.028), (0.15, 0.028), (-0.15, 0.028)]
    w.board(blade, V(0.0, PINION[1], PINION[2]), Y, Z, -0.395, -0.385, p(F.RED), hold)


def mast(w, lod, hold):
    n = [1.0, 0.6, 0.4, 0.25][lod]
    w.lathe([(0.0, 0.0), (0.0, 0.024), (1.12, 0.018), (1.12, 0.0)], detail(8, n, 4), MAST, Z, p(F.WOOD), hold)
    w.ball(MAST + V(0, 0, 1.15), 0.035, detail(8, n, 4), p(F.BRASS), hold)


def pennant(w, lod):
    """A swallow-tailed pennant streaming back from the mast's head, bending over three bones."""
    top = lambda y: 4.56 - 0.0667 * (y - FLAG[0])
    low = lambda y: 4.38 + 0.0583 * (y - FLAG[0])

    def hold(q):
        y = q[1]
        a, b = ease(FLAG[1] - 0.05, FLAG[1] + 0.05, y), ease(FLAG[2] - 0.05, FLAG[2] + 0.05, y)
        return {"pennant_1": 1.0 - a, "pennant_2": a - b, "pennant_3": b}

    x0, x1 = -FRAME_X - 0.003, -FRAME_X + 0.003
    columns = FLAG[:4] if lod < 2 else (FLAG[0], FLAG[3])
    pieces = [[(y0, low(y0), top(y0)), (y1, low(y1), top(y1))] for y0, y1 in zip(columns[:-1], columns[1:])]
    notch = 4.468
    pieces += [[(FLAG[3], notch, top(FLAG[3])), (FLAG[4], 4.485, top(FLAG[4]))], [(FLAG[3], low(FLAG[3]), notch), (FLAG[4], low(FLAG[4]), 4.45)]]
    for (y0, a0, b0), (y1, a1, b1) in pieces:
        quad = [V(0, y0, a0), V(0, y1, a1), V(0, y1, b1), V(0, y0, b0)]
        w.flat([q + V(x1, 0, 0) for q in quad], p(F.RED), hold, Y, X)
        w.flat([q + V(x0, 0, 0) for q in quad[::-1]], p(F.RED), hold, Y, -X)


def dial(w, lod, hold_turret, hold_cradle):
    """The pointer that shows the lob, on the cradle, over a quadrant on the left frame."""
    if lod > 1:
        return
    lob, across = spoke(LOFT)[1:], spoke(LOFT - 90.0)[1:]
    needle = [across * 0.012, -across * 0.012, lob * 0.25 - across * 0.004, lob * 0.25 + across * 0.004]
    w.board(needle, V(0.0, PIVOT[1], PIVOT[2]), Y, Z, 0.30, 0.31, p(F.BRASS), hold_cradle)
    if lod == 0:
        arc = [spoke(a, 0.20)[1:] for a in np.linspace(38, 102, 9)] + [spoke(a, 0.265)[1:] for a in np.linspace(102, 38, 9)]
        w.board(arc, V(0.0, PIVOT[1], PIVOT[2]), Y, Z, 0.28, 0.295, p(F.WOOD), hold_turret)


def build(lod):
    """The lobber tower at detail level `lod`: its pieces, and its bombs, which glow."""
    w, glow = Work(), Work()
    root, turret = ONE("root"), ONE("turret")
    F.build(w, lod, root)
    parapet(w, lod, root)
    turntable(w, lod, turret)
    frames(w, lod, turret)
    arm(w, lod, ONE("arm"))
    counterweight(w, lod, ONE("weight"))
    sling(w, lod, ONE("sling"))
    for hold in ("loaded", "bomb"):
        bomb(w, glow, lod, POUCH0, ONE(hold))
    for k in range(3):
        bomb(w, glow, lod, slot(k), ONE("stack"))
    chute(w, lod, turret)
    hopper(w, glow, lod, turret)
    catch(w, lod, turret, ONE("catch"))
    fly(w, lod, ONE("fly"))
    mast(w, lod, turret)
    pennant(w, lod)
    dial(w, lod, turret, ONE("cradle"))
    return w, glow


def shadow():
    """What casts the tower's shadow: the folly, the frames, the arm, the counterweight and the hanging bomb."""
    w = Work()
    root, turret = ONE("root"), ONE("turret")
    F.shadow(w, root)
    for x in (-FRAME_X, FRAME_X):
        w.flat([V(x, -LEG, TOP), V(x, LEG, TOP), V(x, 0.0, PIVOT[2] + 0.03)], p(F.TIMBER), turret, Y, X)
        w.flat([V(x, LEG, TOP), V(x, -LEG, TOP), V(x, 0.0, PIVOT[2] + 0.03)], p(F.TIMBER), turret, Y, -X)
    d, up = spoke(COCKED), spoke(COCKED - 90.0)
    w.tapered(PIVOT - d * (SHORT + 0.07), PIVOT + d * (LONG + 0.04), (0.07, 0.09), (0.045, 0.05), p(F.WOOD), ONE("arm"), face=up)
    c = HINGE0 - V(0, 0, WEIGHT)
    w.box(c - V(0.16, 0.15, 0.125), c + V(0.16, 0.15, 0.125), p(F.CAP), ONE("weight"))
    w.box(POUCH0 - V(0.10, 0.10, 0.12), POUCH0 + V(0.10, 0.10, 0.12), p(F.ELIXIR), ONE("loaded"))
    w.box(V(*HOPPER[0]), V(*HOPPER[1]), p(F.WOOD), turret, skip=((2, -1),))
    w.lathe([(0.0, 0.03), (1.12, 0.03), (1.12, 0.0)], 4, MAST, Z, p(F.WOOD), turret)
    w.flat([V(-FRAME_X, FLAG[0], 4.38), V(-FRAME_X, FLAG[4], 4.43), V(-FRAME_X, FLAG[4], 4.51), V(-FRAME_X, FLAG[0], 4.56)], p(F.RED),
           ONE("pennant_2"), Y, X)
    return w
