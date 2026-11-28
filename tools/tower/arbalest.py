"""The arrow tower's engine: a clockwork repeating arbalest on a turret.

The turret is a turntable in the deck's toothed ring, which its pinion walks round, with two oak cheeks that carry
the arbalest by its trunnion and a pennant in the hall's crimson. The arbalest is a tiller with a bow of steel
leaves across its fore-end. On top slides the magazine, a crimson box of bolts: two brass wheels on the trunnion
crank it forward until the hooks under it take the string, and back to draw it, where the string slips the hooks
and the lowest bolt goes. A toothed sector under the tiller elevates it, a fly on the wheels' teeth checks their
speed, and a small escapement ticks on the butt.

Places below are the cradle's: measured from the trunnion `PIVOT`, x to the tower's left, y back and z up. The
pieces are made as the engine stands braced, its string straight and its magazine drawn back; rig.py names the
bones they ride on and clips.py moves them.
"""
import numpy as np
from sculpt import gen, works as W
from sculpt.sdf import V
from sculpt.gen import Frame
from sculpt.carve import part
from sculpt.num import smoothstep
from . import arrow
from .trestle import DECK, RING
from .joinery import UP, FWD, BACK, LEFT, hung, turned, rod, stud, band, block, side_on, plate, arc_plate, leaf, made

PIVOT = V(0, 0, DECK + 0.78)
STROKE = 0.42                                  # how far the magazine travels, and the string is drawn
CRANK, ROD = 0.5 * STROKE, 0.46                # the crank pins' radius on the wheels, and the rods' length between pins
LUG_Z = 0.085                                  # the height of the magazine's pins, which the rods draw it by
LUG_Y = CRANK - np.sqrt(ROD ** 2 - LUG_Z ** 2)     # and where they are when it is drawn back
TRACK = 0.054                                  # the top of the brass track the bolt lies on
BOLT_Z = TRACK + arrow.SHAFT + 0.001
NOTCH = -0.165                                 # where the magazine's hooks hold the string when it is drawn back
BRACE = NOTCH - STROKE                         # where the string lies at rest, straight between the bow's tips
STRING_Z = 0.060
BOW_Z, SPAN, SWEEP = 0.016, 0.745, 0.18        # the bow's height on the tiller, a limb's length, and how far back its tip is swept
HINGES = 0.08, 0.54                            # where along a limb its two bones begin
BEND = 7.0, 9.0                                # degrees a limb bends at each when the string is fully drawn
MAGAZINE = -0.700, -0.125, 0.055, 0.060, 0.300     # the magazine drawn back: its front, its back, its half-width, its floor and its top
MUZZLE = V(0, -0.695, BOLT_Z)                  # the head of the bolt that lies ready
SPARES = 7                                     # the bolts that show in the magazine above it
WHEEL = 72, 0.270                              # a crank wheel's teeth and its tips' radius
PINION = 18, 0.0675                            # the fly's pinion, which a wheel turns four times a turn
FLY_Y = W.pitch_radius(*WHEEL) + W.pitch_radius(*PINION)
SECTOR = 0.300                                 # the elevating sector's radius
ESCAPE, BALANCE = V(0, 0.405, 0.060), V(0, 0.485, 0.068)


def at(x, y, z):
    return PIVOT + V(x, y, z)


CRADLE = Frame(PIVOT)


def limb(u):
    """The point `u` of the way along the left limb's middle, braced."""
    u = np.asarray(u, dtype=np.float64)
    return np.stack([SPAN * u, BRACE - SWEEP + SWEEP * u * u, np.full(u.shape, BOW_Z)], axis=-1)


def hinge(k):
    """Where the left limb's k-th bone begins, in the cradle."""
    return limb(HINGES[k])


def tip(flex):
    """Where the left limb's tip, which holds the string, stands when the bow is bent `flex` of the way to
    fully drawn: its bones turn about the cradle's z, the tip's as far again."""
    def about(p, c, degrees):
        a = np.radians(degrees)
        d = p - c
        return c + V(d[0] * np.cos(a) - d[1] * np.sin(a), d[0] * np.sin(a) + d[1] * np.cos(a), d[2])
    end = about(limb(1.0), hinge(0), BEND[0] * flex)
    return about(end, about(hinge(1), hinge(0), BEND[0] * flex), BEND[1] * flex)


def lug(turn):
    """The crank pin and the magazine's pin, as (y, z), when the wheels have turned `turn` degrees from where
    the magazine is drawn back."""
    a = np.radians(turn)
    pin = V(CRANK * np.cos(a), CRANK * np.sin(a))
    return pin, V(pin[0] - np.sqrt(ROD ** 2 - (LUG_Z - pin[1]) ** 2), LUG_Z)


def _bends(p):
    """How a point of the bow rides on a limb's bones: the cradle holds its root."""
    x = np.abs(p[:, 0])
    near, far = smoothstep(0.07, 0.36, x), smoothstep(0.36, 0.68, x)
    return {"cradle": 1.0 - near, "limb_l": near - far, "tip_l": far}


def _strung(p):
    """The string's ends ride on the limbs' tips and its middle on the bone `string`."""
    return {"tip_l": (p[:, 0] > 0.3) * 1.0, "tip_r": (p[:, 0] < -0.3) * 1.0, "string": (np.abs(p[:, 0]) <= 0.3) * 1.0}


# ---------------------------------------------------------------- turret

def _turret(n):
    flat = Frame(V(0, 0, 0))
    table = RING[0] - 0.015
    out = [part("turntable", "wood_dark", gen.lathe([(DECK + 0.004, 0.0), (DECK + 0.004, table - 0.030), (DECK + 0.034, table),
                                                     (DECK + 0.090, table), (DECK + 0.105, table - 0.030), (DECK + 0.105, 0.0)], n(40)), flat, sharp=20.0),
           band("turntable_hoop", "brass", flat, DECK + 0.046, DECK + 0.080, table, 0.006, n(40))]
    cheek = W.bar((0, DECK + 0.24), (0, PIVOT[2]), 0.14, 0.078, n(6))
    out.append(plate("cheek", "wood", cheek, 0.135, 0.185, side_on(0), True))
    out.append(part("cheek_cap", "brass", gen.lathe([(0.0, 0.054), (0.010, 0.054), (0.017, 0.040), (0.019, 0.0)], n(14)),
                    Frame(V(0.185, 0, PIVOT[2]), LEFT, BACK), True))
    out.append(stud("cheek_cap_boss", "brass", V(0.203, 0, PIVOT[2]), LEFT, 0.018, n(8), True))
    for k, (y, z) in enumerate(((-0.085, 0.27), (0.085, 0.27), (-0.055, 0.50), (0.055, 0.50))):
        out.append(stud("cheek_bolt_%d" % k, "brass", V(0.185, y, DECK + z), LEFT, 0.014, n(6), True))
    for name, y in (("front", -0.10), ("back", 0.10)):
        bead = lambda length: [(0.0, 0.020), (0.5 * length - 0.03, 0.020), (0.5 * length, 0.030), (0.5 * length + 0.03, 0.020),
                               (length, 0.020)]
        out.append(turned("stretcher_" + name, "wood_dark", V(-0.14, y, DECK + 0.20), V(0.14, y, DECK + 0.20), bead, n(8)))

    for k in range(10):
        a = 2 * np.pi * (k + 0.5) / 10
        out.append(stud("turntable_stud_%d" % k, "brass", V((table - 0.055) * np.cos(a), (table - 0.055) * np.sin(a), DECK + 0.104), UP, 0.014, n(6)))

    bore, ring_tip, ring_teeth = RING              # the pinion that walks the deck's ring, out on its arm
    teeth = 6
    pinion_tip = teeth * ring_tip / ring_teeth
    reach = W.pitch_radius(ring_teeth, ring_tip) + W.pitch_radius(teeth, pinion_tip)
    way = V(np.cos(np.radians(150)), np.sin(np.radians(150)), 0)
    out.append(made("walker", "brass", W.wheel(teeth, pinion_tip, 0.032, back=True), Frame(way * reach + UP * (DECK + 0.002), UP, LEFT)))
    arm = W.bar((way * (table - 0.08))[:2], (way * reach)[:2], 0.060, 0.034, n(5))
    out.append(plate("walker_arm", "steel", arm, DECK + 0.040, DECK + 0.052, flat))
    out.append(stud("walker_cap", "brass", way * reach + UP * (DECK + 0.052), UP, 0.022, n(8)))

    height = PIVOT[2] - SECTOR - 0.020             # the pinion that elevates the sector, and its hand wheel
    out.append(rod("elevator_arbor", "steel", V(-0.20, 0, height), V(0.245, 0, height), 0.011, n(8)))
    out.append(made("elevator", "brass", W.wheel(10, 0.032, 0.030, back=True), Frame(V(-0.015, 0, height), LEFT, BACK)))
    out.append(made("elevator_wheel", "brass", W.wheel(20, 0.085, 0.010, kind="plain", spokes=4, back=True),
                    Frame(V(0.215, 0, height), LEFT, BACK)))
    out.append(stud("elevator_knob", "brass", V(0.225, 0.065, height), LEFT, 0.014, n(6)))

    foot = V(0.25, 0.26, DECK + 0.10)              # the pennant on its staff, at the turntable's back
    staff = lambda length: [(0.0, 0.019), (0.05, 0.019), (0.07, 0.014), (length - 0.16, 0.012), (length - 0.15, 0.020),
                            (length - 0.13, 0.020), (length - 0.12, 0.010), (length - 0.09, 0.022), (length, 0.0)]
    out.append(turned("staff", "wood_dark", foot, foot + UP * 1.78, staff, n(8)))
    out.append(band("staff_socket", "brass", Frame(foot, UP, LEFT), -0.004, 0.035, 0.019, 0.007, n(8)))
    long, high, top = 0.62, 0.17, 1.58
    t, s = np.meshgrid(np.linspace(0, 1, n(12)), np.linspace(-1, 1, 5), indexing="ij")
    cloth = foot + BACK * 0.012 + np.stack([0.045 * np.sin(2.9 * np.pi * t) * t, long * t * (0.76 + 0.24 * np.abs(s)),
                                           top - high + high * s * (1 - 0.30 * t) - 0.13 * t * t], axis=-1)
    out.append(part("pennant", "pennant", gen.patch(cloth + LEFT * 0.003, cloth - LEFT * 0.003), flat))

    tub = Frame(V(-0.21, 0.25, DECK + 0.10), UP, LEFT)     # a tub of bolts at hand, their tails up
    out.append(part("tub", "lacquer", gen.lathe([(0.0, 0.0), (0.0, 0.074), (0.02, 0.080), (0.27, 0.094), (0.29, 0.090), (0.29, 0.078),
                                                 (0.06, 0.066), (0.06, 0.0)], n(16)), tub))
    out += [band("tub_hoop_%d" % k, "brass", tub, z - 0.011, z + 0.011, r, 0.005, n(16)) for k, (z, r) in enumerate(((0.045, 0.081), (0.255, 0.093)))]
    low = lambda count: max(3, n(count) - 1)
    for k in range(6):
        a = 2 * np.pi * (k + 0.3 * (k % 2)) / 6
        lean = V(0.26 * np.cos(a), 0.26 * np.sin(a), 1.0)
        out += arrow.bolt("tub_bolt_%d" % k, tub.w((0.036 * np.cos(a) * (k > 0), 0.036 * np.sin(a) * (k > 0), 0.075)), low, lean)
    return hung("turret", out)


# ---------------------------------------------------------------- tiller and bow

def _tiller(n):
    outline = [(-0.80, 0.050), (0.50, 0.050), (0.56, 0.035), (0.58, 0.000), (0.56, -0.050), (0.40, -0.065), (0.15, -0.075),
               (-0.05, -0.075), (-0.40, -0.057), (-0.70, -0.038), (-0.80, -0.030)]
    out = [plate("tiller", "wood", [(y, PIVOT[2] + z) for y, z in outline][::-1], -0.045, 0.045, side_on(0)),
           rod("trunnion", "steel", at(-0.215, 0, 0), at(0.215, 0, 0), 0.020, n(10)),
           block("track", "brass", at(0, -0.26, TRACK - 0.002), (0.013, 0.54, 0.002)),
           block("guide", "brass", at(0.039, -0.29, TRACK), (0.006, 0.50, 0.004), True),
           block("bridle", "brass", at(0, BRACE - SWEEP, 0.006), (0.052, 0.024, 0.049)),
           block("fore_band", "brass", at(0, -0.690, 0.004), (0.050, 0.011, 0.047)),
           block("butt_band", "brass", at(0, 0.335, -0.012), (0.050, 0.014, 0.060))]
    for k, (y, z) in enumerate(((BRACE - SWEEP, 0.030), (BRACE - SWEEP, -0.020), (-0.690, 0.005), (0.335, -0.012))):
        out.append(stud("tiller_stud_%d" % k, "brass", at(0.051, y, z), LEFT, 0.010, n(6), True))
    lock = W.bar(V(-0.50, PIVOT[2] - 0.006), V(0.24, PIVOT[2] - 0.010), 0.030, 0.046, n(5))
    out.append(plate("lock_plate", "brass", lock, 0.045, 0.049, side_on(0), True))
    out += [stud("lock_stud_%d" % k, "brass", at(0.049, y, -0.008), LEFT, 0.008, n(6), True) for k, y in enumerate((-0.48, -0.36, -0.24))]
    out.append(part("pommel", "brass", gen.lathe([(0.0, 0.030), (0.012, 0.034), (0.030, 0.020), (0.045, 0.030), (0.066, 0.034), (0.086, 0.022),
                                                  (0.094, 0.0)], n(12)), Frame(at(0, 0.572, -0.004), BACK, LEFT)))
    grip = lambda length: [(0.0, 0.0), (0.004, 0.022), (0.03, 0.026), (0.07, 0.019), (0.10, 0.024), (0.115, 0.013), (length, 0.012)]
    out.append(turned("grip", "wood_dark", at(0.245, 0.50, -0.022), at(0.0, 0.50, -0.022), grip, n(10), True))
    out.append(band("grip_ferrule", "brass", Frame(at(0.047, 0.50, -0.022), LEFT, BACK), 0.0, 0.016, 0.013, 0.007, n(10), True))

    turn = Frame(PIVOT, LEFT, BACK)                # the sector: angles from the back, up
    steps = 2 * n(26)
    out.append(arc_plate("sector", "brass", SECTOR - 0.045, SECTOR, -142, -38, steps, -0.011, 0.011, turn, teeth=0.012))
    for name, a in (("back", -41), ("front", -139)):
        foot = (SECTOR - 0.024) * V(np.cos(np.radians(a)), np.sin(np.radians(a)))
        out.append(plate("sector_strut_" + name, "brass", W.bar(foot + V(0, PIVOT[2]), V(0.88 * foot[0], PIVOT[2] - 0.060), 0.021, 0.021, 3),
                         -0.009, 0.009, side_on(0)))
    return hung("cradle", out)


def _bow(n):
    """Three leaves of spring steel to a limb, clamped in brass, with a roller at its tip for the string."""
    out = []
    for k, (reach, back, wide, thick) in enumerate(((1.0, 0.0, (0.074, 0.040), (0.018, 0.009)),
                                                    (0.64, 0.0165, (0.068, 0.046), (0.014, 0.008)),
                                                    (0.36, 0.0310, (0.062, 0.050), (0.014, 0.009)))):
        u = np.linspace(0.0, reach, max(4, n(round(15 * reach))) + 1)
        taper = lambda ends: ends[0] + (ends[1] - ends[0]) * u / reach
        out.append(leaf("bow_leaf_%d" % k, "steel", limb(u) + BACK * back, UP, taper(wide), taper(thick), CRADLE, True, skin=_bends))
    for k, u in enumerate((0.20, 0.34, 0.60)):
        pc = block("bow_clamp_%d" % k, "brass", limb(np.array(u)) + BACK * (0.014 if u < 0.5 else 0.006),
                   (0.012, 0.030 if u < 0.5 else 0.018, 0.042 - 0.016 * u), True, CRADLE)
        out.append(dict(pc, skin=_bends))
    end = limb(np.array(1.0))
    roller = [(-0.017, 0.0), (-0.015, 0.021), (-0.005, 0.012), (0.005, 0.012), (0.015, 0.021), (0.017, 0.0)]
    out.append(dict(part("bow_roller", "brass", gen.lathe(roller, n(10)), Frame(PIVOT + V(end[0] + 0.006, end[1] + 0.006, STRING_Z), UP, LEFT), True),
                    bone="tip_l"))
    line = [(SPAN, BRACE, STRING_Z), (0.040, BRACE, STRING_Z), (-0.040, BRACE, STRING_Z), (-SPAN, BRACE, STRING_Z)]
    out.append(dict(made("string", "cord", W.wire(line, 0.0045, max(3, n(5))), CRADLE), skin=_strung))
    return out


# ---------------------------------------------------------------- the works

def _wheels(n):
    """The crank wheels on the trunnion, the rods to the magazine, and the fly they turn."""
    teeth, tip_r = WHEEL
    face = Frame(at(0.098, 0, 0), LEFT, BACK)
    out = hung("wheel", [made("wheel", "brass", W.wheel(teeth, tip_r, 0.018, spokes=6, back=True), face, True),
                         part("wheel_hub", "brass", gen.lathe([(0.0, 0.052), (0.008, 0.052), (0.015, 0.034), (0.016, 0.0)], n(12)),
                              Frame(at(0.116, 0, 0), LEFT, BACK), True),
                         rod("wheel_pin", "steel", at(0.070, CRANK, 0), at(0.100, CRANK, 0), 0.014, n(8), True)])
    pin, far = lug(0.0)
    link = W.bar(pin + V(0, PIVOT[2]), far + V(0, PIVOT[2]), 0.026, 0.021, n(5))
    out += hung("rod", [plate("rod", "steel", link, 0.074, 0.086, side_on(0), True)])
    teeth, tip_r = PINION
    spin = [made("fly_pinion", "brass", W.wheel(teeth, tip_r, 0.018, back=True), Frame(at(0.098, FLY_Y, 0), LEFT, BACK), True),
            rod("fly_arbor", "steel", at(-0.205, FLY_Y, 0), at(0.205, FLY_Y, 0), 0.010, n(8))]
    for k, z in enumerate((0.047, -0.047)):
        spin.append(block("fly_vane_%d" % k, "brass", at(0.162, FLY_Y, z), (0.036, 0.0016, 0.033), True))
    return out + hung("fly", spin)


def _magazine(n):
    """The box of bolts, drawn back: crimson walls with a window each side, brass at its corners, the hall's cog on
    its face, the hooks that take the string, the bolt that lies ready and the spare ones above it."""
    front, back, half, floor, top = MAGAZINE
    wall, sill, lintel, jamb = 0.008, 0.105, 0.255, (front + 0.085, back - 0.115)
    rect = lambda y0, y1, z0, z1: [(y0, PIVOT[2] + z0), (y1, PIVOT[2] + z0), (y1, PIVOT[2] + z1), (y0, PIVOT[2] + z1)]
    out = []
    for name, shape in (("sill", rect(front, back, floor, sill)), ("lintel", rect(front, back, lintel, top)),
                        ("fore", rect(front, jamb[0], sill, lintel)), ("aft", rect(jamb[1], back, sill, lintel))):
        out.append(plate("magazine_" + name, "lacquer", shape, half - wall, half, side_on(0), True))
    middle, tall, span = 0.5 * (front + back), 0.5 * (lintel - sill), 0.5 * (jamb[1] - jamb[0])
    for name, y, z, size in (("sill", jamb[0] + span, sill, (span + 0.007, 0.0045)), ("lintel", jamb[0] + span, lintel, (span + 0.007, 0.0045)),
                             ("fore", jamb[0], sill + tall, (0.0045, tall)), ("aft", jamb[1], sill + tall, (0.0045, tall))):
        out.append(block("magazine_frame_" + name, "brass", at(half + 0.001, y, z), (0.003, *size), True))
    out.append(block("magazine_face", "lacquer", at(0, front + 0.004, 0.5 * (top + 0.094)), (half, 0.004, 0.5 * (top - 0.094))))
    out.append(block("magazine_heel", "lacquer", at(0, back - 0.004, 0.5 * (top + floor) + 0.006), (half, 0.004, 0.5 * (top - floor) - 0.006)))
    out.append(block("magazine_lid", "wood_dark", at(0, middle, top + 0.007), (half + 0.008, 0.5 * (back - front) + 0.010, 0.007)))
    for name, y in (("fore", front + 0.12), ("aft", back - 0.12)):
        out.append(block("magazine_strap_" + name, "brass", at(0, y, top + 0.004), (half + 0.011, 0.013, 0.0125)))
    badge = Frame(at(half + 0.001, 0.5 * (jamb[1] + back), sill + tall), LEFT, BACK)
    out.append(part("magazine_badge", "brass", gen.gear(8, 0.026, 0.035), badge, True, thickness=-0.006))
    out.append(stud("magazine_badge_boss", "brass", badge.o, LEFT, 0.012, n(6), True))
    grip = [(0, middle - 0.090, top + 0.012), (0, middle - 0.068, top + 0.046), (0, middle + 0.068, top + 0.046), (0, middle + 0.090, top + 0.012)]
    out.append(made("magazine_grip", "brass", W.wire(grip, 0.0065, n(6)), CRADLE))
    for name, y in (("fore", front + 0.006), ("aft", back - 0.006)):
        out.append(block("magazine_post_" + name, "brass", at(half + 0.001, y, 0.5 * (top + floor)), (0.0055, 0.0075, 0.5 * (top - floor) + 0.001), True))
    out.append(block("magazine_runner", "brass", at(half - 0.005, middle, floor + 0.001), (0.008, 0.5 * (back - front) + 0.004, 0.005), True))
    for k, (y, z) in enumerate(((front + 0.04, top + 0.014), (back - 0.04, top + 0.014))):
        out.append(stud("magazine_lid_stud_%d" % k, "brass", at(0.040, y, z), UP, 0.009, n(6), True))
    crest = Frame(at(0, front - 0.001, 0.205), FWD, LEFT)
    out.append(part("magazine_cog", "brass", gen.gear(10, 0.030, 0.040), crest, thickness=-0.009))
    out.append(stud("magazine_cog_boss", "brass", crest.o, FWD, 0.014, n(8)))
    out.append(rod("magazine_pin", "brass", at(half - 0.002, LUG_Y, LUG_Z), at(0.091, LUG_Y, LUG_Z), 0.012, n(8), True))
    out.append(stud("magazine_pin_cap", "brass", at(0.091, LUG_Y, LUG_Z), LEFT, 0.017, n(8), True))
    out.append(block("magazine_hook", "brass", at(0.030, NOTCH - 0.011, floor + 0.002), (0.011, 0.006, 0.008), True))
    low = lambda count: max(3, n(count) - 1)
    for k in range(1, SPARES + 1):
        out += arrow.bolt("spare_%d" % k, at(0, MUZZLE[1] + 0.012 - 0.006 * (k % 2), BOLT_Z + 0.0245 * k), low)
    return hung("slide", out) + hung("bolt", arrow.bolt("bolt", PIVOT + MUZZLE, n))


def _escapement(n):
    """A small clock on the tiller's butt: an escape wheel, and the balance that lets it tick round."""
    table = Frame(at(0, 0, TRACK - 0.004), UP, LEFT)
    plan = lambda p: V(p[0], p[1])
    out = hung("cradle", [plate("clock_plate", "brass", W.bar(plan(ESCAPE) - V(0, 0.022), plan(BALANCE) + V(0, 0.025), 0.044, 0.046, n(5)),
                                0.0, 0.004, table),
                          plate("clock_bridge", "steel", W.bar(V(-0.043, BALANCE[1]), V(0.043, BALANCE[1]), 0.007, 0.007, 3), 0.031, 0.034, table)])
    for sx in (1, -1):
        out += hung("cradle", [rod("clock_pillar_%d" % sx, "brass", at(sx * 0.043, BALANCE[1], TRACK), at(sx * 0.043, BALANCE[1], TRACK + 0.028),
                                   0.0045, n(6))])
    out += hung("escape", [made("escape", "steel", W.wheel(15, 0.028, 0.004, kind="clock", lean=0.3, spokes=4, back=True),
                                Frame(PIVOT + ESCAPE, UP, LEFT)),
                           made("escape_cap", "brass", W.stud(0.006, 0.004), Frame(PIVOT + ESCAPE + UP * 0.004, UP, LEFT))])
    rim = Frame(PIVOT + BALANCE, UP, LEFT)
    out += hung("balance", [part("balance", "brass", gen.lathe_ring([(-0.003, 0.030), (0.0, 0.034), (0.003, 0.030), (0.0, 0.026)], n(16)), rim),
                            plate("balance_arm", "brass", W.bar(V(-0.028, 0), V(0.028, 0), 0.004, 0.004, 3), -0.0015, 0.0015, rim),
                            made("balance_spring", "steel", W.spiral(0.005, 0.019, 4, 0.0016, -0.007, n(10), back=True), rim),
                            rod("balance_staff", "steel", PIVOT + BALANCE - UP * 0.012, PIVOT + BALANCE + UP * 0.010, 0.003, n(5))])
    return out


def parts(n):
    """Every piece of the turret and the arbalest; n scales its turned pieces' sides (sculpt.carve.counts)."""
    return _turret(n) + _tiller(n) + _bow(n) + _wheels(n) + _magazine(n) + _escapement(n)
