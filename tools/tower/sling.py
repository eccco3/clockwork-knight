"""The lobber tower's engine: a clockwork staff sling on a turret.

Two raked oak posts on the turntable, each braced fore and aft, carry the axle of a long throwing arm. Coiled
springs either side of it whip the arm up from where a gate holds it cocked, low at the back, against a leather
buffer between the posts; the sling at its tip, a leather cup on two thongs, flings the bomb on over the tower.
Great wheels on the axle turn a fly and wind the arm back down. Bombs hang by their collars from a brass rail down
the tower's left, drawn out of a copper retort with a still on its back; each slides in turn round the rail's end
and drops into the cup while the arm rests on the buffer. On the right are the dial that sets the lob, turned by a
hand wheel, and a clock.

Places below are measured from the axle `PIVOT`: x to the tower's left, y back and z up. Angles turn about it from
straight ahead, up and over to the back, so 90 is up and 180 straight back. The pieces are made as the engine
stands cocked with a bomb in its sling; sling_rig.py names the bones they ride on and sling_clips.py moves them.
"""
import numpy as np
from sculpt import gen, works as W
from sculpt.sdf import V
from sculpt.gen import Frame
from sculpt.carve import part
from sculpt.num import smoothstep
from . import bomb, turret
from .trestle import DECK
from .joinery import UP, FWD, BACK, LEFT, hung, along, turned, rod, stud, band, side_on, plate, arc_plate, made

PIVOT = V(0, 0, DECK + 0.92)
ARM, BUTT = 1.25, 0.18                         # from the axle to the spreader at the arm's tip, and to its butt
THICK = 0.056, 0.027                           # its radius at the axle and at the tip
COCKED, STOP = 205.0, 104.0                    # where the arm lies cocked, and where the buffer stops it
LINK, LINKS = 0.18, 3                          # the sling's bones, from the arm's tip to the middle of the bomb in its cup
SLING = LINK * LINKS
LOFT = 62.0                                    # degrees above level the bomb leaves at while the dial stands as made
WHEEL, PINION = (60, 0.240), (10, 0.040)       # a great wheel and the fly's pinion: teeth, tips' radius
SPRING = 0.055, 0.185, 4                       # a spring's coils: the innermost's radius, the outermost's, and how many whole turns
POST = 0.150, 0.210                            # a post's faces, from the middle of the tower
RAKE, HEAD = 0.07, 1.02                        # how far back a post's head stands of its foot, and the head's height
SIDE = 0.30                                    # how far left the bombs hang
PITCH, SLOPE = 0.165, 14.0                     # from one hanging bomb to the next, and the rail's slope in degrees
DIAL = 0.240                                   # the dial's radius
FOOT = turret.TOP - PIVOT[2]                   # the turntable's top


def spoke(angle, r=1.0):
    """The point `r` from the axle at `angle`."""
    a = np.radians(angle)
    return V(0, -np.cos(a) * r, np.sin(a) * r)


def girth(r):
    """The arm's radius `r` from the axle."""
    return THICK[0] + (THICK[1] - THICK[0]) * np.clip(r / ARM, 0.0, 1.0)


def post(z):
    """How far back a post's middle stands at height z."""
    return RAKE * (z - FOOT) / (HEAD - FOOT)


TIP = spoke(COCKED, ARM)
HUNG = TIP - UP * SLING                        # the bomb in the cup, cocked
MUZZLE = spoke(90.0 + LOFT, ARM + SLING)       # where the bomb leaves, the sling flung out in line with the arm
LOADS = spoke(STOP, ARM) - UP * SLING          # the cup where it hangs to be filled, the arm against the buffer
BUFFER = spoke(STOP, 0.62) + spoke(STOP - 90.0, girth(0.62) + 0.048)
REST = spoke(COCKED, 0.48) + spoke(COCKED + 90.0, girth(0.48) + 0.018)     # the roller the cocked arm lies on
LATCH = REST + spoke(COCKED - 90.0, 2 * girth(0.48) + 0.040)     # the gate over it, hinged at its left end
FLY = spoke(300.0, W.pitch_radius(*WHEEL) + W.pitch_radius(*PINION))
LIP = V(0.10, LOADS[1], LOADS[2] + 0.05)       # a bomb at the rail's end, about to drop into the cup
CORNER = V(SIDE, LOADS[1], LOADS[2] + 0.078)   # and at the rail's turn, the lowest place on its slope
UPHILL = spoke(SLOPE)                          # the way the rail climbs, forward
CLOCK = Frame(PIVOT + V(-POST[1], post(0.30), 0.30), -LEFT, FWD), 1.5      # the clock's face on the right post, and its size
ESCAPE, BALANCE = 0.0, 0.080
GAUGE = 0.031                                  # half the way between the rail's wires


def slot(k):
    """The middle of the k-th bomb hanging on the rail: the first at its turn, the fifth within the retort."""
    return CORNER + UPHILL * PITCH * (k - 1)


def at(x, y, z):
    return PIVOT + V(x, y, z)


def _slung(p):
    """How a point of the sling rides on its bones, by how far below the arm's tip it hangs."""
    drop = PIVOT[2] + TIP[2] - p[:, 2]
    first, last = 1.0 - smoothstep(LINK - 0.03, LINK + 0.03, drop), smoothstep(2 * LINK - 0.03, 2 * LINK + 0.03, drop)
    return {"sling_1": first, "sling_2": 1.0 - first - last, "sling_3": last}


def _wound(p):
    """A spring's coils: the innermost turn with the arm, the outermost stand, and `spring` turns half as far."""
    inner, outer, _ = SPRING
    t = np.clip((np.hypot(p[:, 1] - PIVOT[1], p[:, 2] - PIVOT[2]) - inner) / (outer - inner), 0.0, 1.0)
    return {"arm": np.clip(1.0 - 2.0 * t, 0.0, 1.0), "spring": 1.0 - np.abs(2.0 * t - 1.0), "turret": np.clip(2.0 * t - 1.0, 0.0, 1.0)}


def _eased(points, steps):
    """A smooth line through the points, `steps` pieces between each and the next."""
    p = np.array([points[0]] + list(points) + [points[-1]])
    out = []
    for k in range(1, len(p) - 2):
        for t in np.arange(steps) / steps:
            out.append(0.5 * (2 * p[k] + (p[k + 1] - p[k - 1]) * t + (2 * p[k - 1] - 5 * p[k] + 4 * p[k + 1] - p[k + 2]) * t * t
                              + (3 * p[k] - p[k - 1] - 3 * p[k + 1] + p[k + 2]) * t ** 3))
    return np.array(out + [p[-1]])


# ---------------------------------------------------------------- frame

def _frame(n):
    """The posts and their braces, the buffer, the rest and the fly's brackets."""
    out = [plate("post", "wood", W.bar((post(FOOT + 0.05), PIVOT[2] + FOOT + 0.05), (post(HEAD - 0.045), PIVOT[2] + HEAD - 0.045), 0.070, 0.050, n(6)),
                 POST[0], POST[1], side_on(0), True)]
    brace = lambda length: [(0.0, 0.030), (0.05, 0.030), (0.08, 0.040), (0.5 * length, 0.036), (length - 0.10, 0.040), (length - 0.07, 0.030),
                            (length, 0.030)]
    middle = 0.5 * sum(POST)
    for name, y in (("fore", -0.30), ("aft", 0.30)):
        out.append(turned("brace_" + name, "wood_dark", at(middle, y, FOOT - 0.01), at(middle, post(-0.17) + 0.02 * np.sign(y), -0.17), brace, n(10), True))
        out.append(band("brace_%s_shoe" % name, "brass", Frame(at(middle, y, FOOT), UP, LEFT), -0.004, 0.030, 0.034, 0.008, n(6), True))
        bead = lambda length: [(0.0, 0.020), (0.5 * length - 0.03, 0.020), (0.5 * length, 0.030), (0.5 * length + 0.03, 0.020), (length, 0.020)]
        out.append(turned("stretcher_" + name, "wood_dark", at(-POST[0], 0.445 * y, FOOT + 0.40), at(POST[0], 0.445 * y, FOOT + 0.40), bead, n(8)))
    for k, z in enumerate((-0.21, 0.86)):
        for j, y in enumerate((-0.026, 0.026)):
            out.append(stud("post_bolt_%d%d" % (k, j), "brass", at(POST[1], post(z) + y, z), LEFT, 0.012, n(6), True))
    out.append(part("post_finial", "brass", gen.lathe([(0.0, 0.034), (0.012, 0.034), (0.020, 0.018), (0.034, 0.026), (0.052, 0.016), (0.066, 0.0)], n(10)),
                    Frame(at(middle, post(HEAD), HEAD - 0.004), UP, LEFT), True))
    for name, x, out_of in (("bearing", POST[1], LEFT), ("bearing_right", POST[1] + 0.026, -LEFT)):     # the right one stands off, over the dial
        out.append(part(name, "brass", gen.lathe([(0.0, 0.058), (0.010, 0.058), (0.018, 0.042), (0.020, 0.0)], n(14)),
                        Frame(PIVOT + out_of * x, out_of, BACK)))
        out.append(stud(name + "_boss", "brass", PIVOT + out_of * (x + 0.019), out_of, 0.018, n(8)))

    roll = [(0.0, 0.0), (0.002, 0.040), (0.016, 0.040), (0.020, 0.048), (0.5 * 2 * POST[0], 0.052), (2 * POST[0] - 0.020, 0.048),
            (2 * POST[0] - 0.016, 0.040), (2 * POST[0] - 0.002, 0.040), (2 * POST[0], 0.0)]
    across = Frame(PIVOT + BUFFER - LEFT * POST[0], LEFT, BACK)
    out.append(part("buffer", "leather", gen.lathe(gen.turned(roll, 2), n(10)), across))
    out += [band("buffer_strap_%d" % k, "brass", across, x - 0.008, x + 0.008, 0.051, 0.005, n(8)) for k, x in enumerate((0.085, 0.215))]

    out.append(rod("rest", "steel", PIVOT + REST - LEFT * 0.130, PIVOT + REST + LEFT * 0.130, 0.018, n(10)))
    for name, z in (("upper", -0.07), ("lower", -0.50)):
        out.append(rod("rest_stay_" + name, "steel", PIVOT + REST + LEFT * 0.126, at(POST[0] + 0.012, post(z) + 0.03, z), 0.010, n(6), True))
    out.append(stud("rest_cap", "brass", PIVOT + REST + LEFT * 0.130, LEFT, 0.024, n(8), True))

    bracket = W.bar(V(post(-0.20), PIVOT[2] - 0.20), V(FLY[1], PIVOT[2] + FLY[2]), 0.034, 0.024, n(4))
    out.append(plate("fly_bracket", "brass", bracket, POST[0] - 0.014, POST[0] - 0.004, side_on(0), True))
    out.append(stud("fly_bracket_cap", "brass", PIVOT + FLY + LEFT * (POST[0] - 0.004), LEFT, 0.012, n(6), True))
    return hung("turret", out)


def _arm(n):
    """The arm on its axle, banded in brass and wrapped in crimson, with the spreader its sling is tied to; the
    great wheels and the fly they turn; the springs; and the gate that holds it cocked."""
    reach = spoke(COCKED)
    beam, length = along(PIVOT - reach * BUTT, PIVOT + reach * (ARM + 0.045))
    out_from = lambda r: BUTT + r
    shape = [(0.0, 0.0), (0.004, 0.034), (0.030, 0.046), (0.060, 0.036), (0.085, 0.052), (out_from(-0.03), 0.058), (out_from(0.03), 0.058)]
    shape += [(out_from(r), girth(r)) for r in (0.08, 0.30, 0.60, 0.90, ARM - 0.05)]
    shape += [(length - 0.070, 0.032), (length - 0.022, 0.032), (length - 0.014, 0.020), (length - 0.004, 0.024), (length, 0.0)]
    out = [part("arm", "wood", gen.lathe(shape, n(16)), beam),
           part("arm_wrap", "lacquer", gen.lathe([(out_from(0.56), girth(0.56) + 0.001), (out_from(0.57), girth(0.57) + 0.006),
                                                  (out_from(0.83), girth(0.83) + 0.006), (out_from(0.84), girth(0.84) + 0.001)], n(16)), beam)]
    for k, r in enumerate((0.11, 0.55, 0.85)):
        out.append(band("arm_band_%d" % k, "brass", beam, out_from(r) - 0.011, out_from(r) + 0.011, girth(r), 0.006, n(12)))
    out.append(part("arm_hub", "brass", gen.lathe([(-0.050, 0.0), (-0.048, 0.060), (-0.036, 0.076), (0.036, 0.076), (0.048, 0.060), (0.050, 0.0)], n(18)),
                    Frame(PIVOT, LEFT, BACK)))
    tip = PIVOT + TIP
    out += [rod("spreader", "steel", tip - LEFT * 0.052, tip + LEFT * 0.052, 0.008, n(6)),
            part("spreader_knob", "brass", gen.lathe([(0.0, 0.010), (0.006, 0.015), (0.016, 0.012), (0.020, 0.0)], n(8)), Frame(tip + LEFT * 0.050, LEFT, BACK), True)]
    out.append(rod("axle", "steel", at(-POST[1] - 0.030, 0, 0), at(POST[1] + 0.008, 0, 0), 0.022, n(10)))
    teeth, tip_r = WHEEL
    out.append(made("wheel", "brass", W.wheel(teeth, tip_r, 0.014, spokes=6, back=True), Frame(at(0.098, 0, 0), LEFT, BACK), True))
    out.append(part("wheel_hub", "brass", gen.lathe([(0.0, 0.050), (0.008, 0.050), (0.014, 0.032), (0.015, 0.0)], n(12)), Frame(at(0.112, 0, 0), LEFT, BACK), True))
    out = hung("arm", out)

    inner, outer, turns = SPRING
    turns += (COCKED - 90.0) / 360.0             # its outer end comes up to the post
    count = int(round(turns * n(10)))
    t = np.linspace(0.0, 1.0, count + 1)
    a, r = np.radians(COCKED) - 2 * np.pi * turns * t, inner + (outer - inner) * t
    coil = lambda rad, x: np.column_stack([np.full(len(t), x), -np.cos(a) * rad, np.sin(a) * rad])
    way = np.column_stack([np.zeros(len(t)), -np.cos(a), np.sin(a)])
    s = W.Solid()
    s.band(coil(r + 0.003, 0.054), coil(r + 0.003, 0.090), way)
    s.band(coil(r - 0.003, 0.054), coil(r - 0.003, 0.090), -way)
    s.band(coil(r - 0.003, 0.090), coil(r + 0.003, 0.090), [LEFT] * len(t))
    s.band(coil(r - 0.003, 0.054), coil(r + 0.003, 0.054), [-LEFT] * len(t))
    out.append(dict(made("spring", "steel", s.made(), Frame(PIVOT), True), skin=_wound))
    end = PIVOT + coil(np.full(len(t), outer), 0.072)[-1]
    out += hung("turret", [rod("spring_stud", "brass", end, V(POST[0], end[1], end[2]), 0.011, n(6), True)])

    teeth, tip_r = PINION
    spin = [made("fly_pinion", "brass", W.wheel(teeth, tip_r, 0.014, back=True), Frame(PIVOT + FLY + LEFT * 0.098, LEFT, BACK), True),
            rod("fly_arbor", "steel", PIVOT + FLY - LEFT * (POST[0] - 0.004), PIVOT + FLY + LEFT * (POST[0] - 0.004), 0.009, n(8))]
    for k, lift in enumerate((0.040, -0.040)):
        spin.append(plate("fly_vane_%d" % k, "brass", [(-0.045, lift - 0.026), (0.045, lift - 0.026), (0.045, lift + 0.026), (-0.045, lift + 0.026)],
                          -0.001, 0.001, Frame(PIVOT + FLY, spoke(30.0), LEFT)))
    out += hung("fly", spin)

    out += hung("turret", [rod("catch_post", "steel", PIVOT + REST + LEFT * 0.066, PIVOT + LATCH + LEFT * 0.066, 0.009, n(6), True)])
    out += hung("catch", [rod("catch", "steel", PIVOT + LATCH + LEFT * 0.078, PIVOT + LATCH - LEFT * 0.078, 0.009, n(6)),
                          stud("catch_knob", "brass", PIVOT + LATCH + LEFT * 0.066 + spoke(COCKED - 90.0, 0.008), spoke(COCKED - 90.0), 0.016, n(6))])
    return out


def _sling(n):
    """Two thongs from the spreader to the cup, and the bomb that hangs in it."""
    thong = [at(0.046 + 0.042 * u, HUNG[1], TIP[2] - (SLING - 0.01) * u) for u in np.linspace(0.0, 1.0, n(8) + 1)]
    out = [dict(made("thong", "leather", W.wire(thong, 0.0055, max(3, n(5))), Frame(V(0, 0, 0)), True), skin=_slung)]
    cup = Frame(PIVOT + HUNG, UP, LEFT)
    shell = [(-0.091, 0.0), (-0.087, 0.030), (-0.072, 0.058), (-0.046, 0.078), (-0.014, 0.088), (0.0, 0.088), (0.0, 0.081), (-0.014, 0.081),
             (-0.046, 0.071), (-0.068, 0.052), (-0.080, 0.027), (-0.083, 0.0)]
    out += hung("sling_3", [part("cup", "leather", gen.lathe(shell, n(12)), cup),
                            band("cup_rim", "brass", cup, -0.016, -0.002, 0.088, 0.004, n(12)),
                            stud("cup_rivet", "brass", at(0.091, HUNG[1], HUNG[2] - 0.009), LEFT, 0.011, n(6), True)])
    return out + hung("bomb", bomb.flask("bomb", PIVOT + HUNG, n))


# ---------------------------------------------------------------- the rail

def _rail(n):
    """The rail the bombs hang from by their collars: two wires down the slope from the retort, round the turn
    and in to its end beside the cup, hung in stirrups from the left post."""
    hangs = UP * (bomb.COLLAR[0] - 0.0045)
    climb = np.tan(np.radians(SLOPE))
    sloping = lambda x, y: V(x, y, CORNER[2] + (CORNER[1] - y) * climb)
    crossing = lambda x, y: V(x, y, LIP[2] + (x - LIP[0]) * (CORNER[2] - LIP[2]) / (SIDE - LIP[0]))
    for k, gap in enumerate((GAUGE, -GAUGE)):     # the outer wire, then the inner
        x, y = SIDE + gap, CORNER[1] + gap
        before, after, turn = sloping(x, y - 0.06), crossing(x - 0.06, y), 0.5 * (sloping(x, y) + crossing(x, y))
        bend = [(1 - u) ** 2 * before + 2 * u * (1 - u) * turn + u * u * after for u in np.linspace(0.0, 1.0, n(6))]
        line = [sloping(x, slot(5.6)[1])] + bend + [crossing(LIP[0], y), crossing(LIP[0], y) - LEFT * 0.03 - UP * 0.012]
        yield made("rail_%d" % k, "brass", W.wire([PIVOT + p + hangs for p in line], 0.0045, n(5)), Frame(V(0, 0, 0)))

    def stirrup(name, middle, across, anchor):
        """A stirrup under both wires where the rail's middle passes `middle`, tied back to `anchor` on the post."""
        low, top = middle + hangs - UP * 0.004, middle + UP * (bomb.SEAL + 0.035)
        loop = [low + across * GAUGE, low + across * 0.060, top + across * 0.060, top - across * 0.060, low - across * 0.060, low - across * GAUGE]
        yield made(name, "brass", W.wire([PIVOT + p for p in loop], 0.005, n(5)), Frame(V(0, 0, 0)))
        yield rod(name + "_tie", "brass", PIVOT + top - across * 0.060 * np.sign(across @ (top - anchor)), PIVOT + anchor, 0.007, n(6))
        yield stud(name + "_boss", "brass", PIVOT + anchor, LEFT, 0.014, n(6))

    yield from stirrup("stirrup_post", slot(1) + UPHILL * (CORNER[1] - post(0.95)) / np.cos(np.radians(SLOPE)), LEFT, V(POST[1], post(0.95), 0.95))
    yield from stirrup("stirrup_turn", CORNER + UPHILL * 0.09, LEFT, V(POST[1], post(0.80) + 0.03, 0.80))
    yield from stirrup("stirrup_end", V(LIP[0] + 0.075, LIP[1], LIP[2] + 0.012), BACK, V(POST[1], post(0.70) + 0.035, 0.70))


def _retort(n):
    """The copper retort the bombs are drawn from, lying on the rail's slope, with a still on its back whose swan
    neck runs down through a worm into a vial of the elixir."""
    mouth = slot(4.5) + UP * 0.03
    lie = Frame(PIVOT + mouth, UPHILL, LEFT)
    shell = [(0.285, 0.0), (0.276, 0.052), (0.250, 0.092), (0.205, 0.115), (0.024, 0.115), (0.016, 0.121), (0.004, 0.121), (0.0, 0.115), (0.0, 0.107),
             (0.200, 0.107), (0.240, 0.086), (0.264, 0.048), (0.272, 0.0)]
    out = [part("retort", "copper", gen.lathe(shell, n(16)), lie, sharp=30.0)]
    out += [band("retort_hoop_%d" % k, "brass", lie, z - 0.010, z + 0.010, 0.115, 0.005, n(12)) for k, z in enumerate((0.060, 0.170))]
    crown = mouth + UPHILL * 0.115 + UP * 0.108
    out.append(part("still", "copper", gen.lathe(gen.turned([(0.0, 0.050), (0.030, 0.064), (0.072, 0.050), (0.100, 0.022), (0.124, 0.016), (0.132, 0.0)], 2),
                                                 n(12)), Frame(PIVOT + crown, UP, LEFT)))
    out.append(band("still_collar", "brass", Frame(PIVOT + crown, UP, LEFT), -0.004, 0.012, 0.050, 0.006, n(12)))
    top, worm = crown + UP * 0.126, crown + V(0.060, -0.215, -0.020)
    neck = [top, top + V(0.004, -0.012, 0.040), top + V(0.022, -0.075, 0.062), top + V(0.046, -0.160, 0.040), worm + UP * 0.04, worm]
    out.append(made("still_neck", "copper", W.wire(PIVOT + _eased(neck, n(4)), 0.010, n(6)), Frame(V(0, 0, 0))))
    out.append(made("still_worm", "copper", W.coil(0.130, 0.026, 5, 0.012, n(6), 3), Frame(PIVOT + worm, -UP, LEFT)))
    vial = Frame(PIVOT + worm - UP * 0.185, UP, LEFT)
    out.append(part("vial", "glow", gen.lathe([(-0.040, 0.0)] + gen.arc(0.0, 0.040, 150.0, 40.0, n(5)) + [(0.050, 0.016), (0.062, 0.016)], n(10)), vial))
    out.append(part("vial_lip", "brass", gen.lathe([(0.056, 0.017), (0.060, 0.024), (0.066, 0.024), (0.068, 0.012)], n(8)), vial))
    for name, z, anchor in (("fore", 0.170, V(POST[1], post(0.50) - 0.02, 0.50)), ("aft", 0.060, V(POST[1], post(0.62), 0.62))):
        under = mouth + UPHILL * z - UP * 0.119
        out.append(rod("retort_strut_" + name, "brass", PIVOT + under - LEFT * 0.03, PIVOT + anchor, 0.008, n(6)))
        out.append(stud("retort_strut_%s_boss" % name, "brass", PIVOT + anchor, LEFT, 0.014, n(6)))
    return out


def _stack(n):
    low = lambda count: max(3, n(count) - 2)
    return [pc for k in range(1, 5) for pc in bomb.flask("spare_%d" % k, PIVOT + slot(k), low, girdled=False)]


# ---------------------------------------------------------------- the dial

def _dial(n):
    """The dial on the right post: a toothed arc that a hand wheel turns, and the hand that shows the lob."""
    x0, x1 = -POST[1] - 0.016, -POST[1] - 0.006
    turn = Frame(PIVOT, LEFT, BACK)
    out = [arc_plate("dial", "brass", DIAL - 0.040, DIAL, -150, -30, 2 * n(24), x0, x1, turn, teeth=0.010),
           part("dial_hub", "brass", gen.lathe_ring([(x0, 0.030), (x0, 0.070), (x1, 0.070), (x1, 0.030)], n(16)), turn)]
    for name, a in (("back", -36), ("front", -144)):
        foot = (DIAL - 0.022) * V(np.cos(np.radians(a)), np.sin(np.radians(a)))
        out.append(plate("dial_spoke_" + name, "brass", W.bar(V(0.06 * np.cos(np.radians(a)), PIVOT[2] + 0.06 * np.sin(np.radians(a))),
                                                              foot + V(0, PIVOT[2]), 0.016, 0.016, 3), x0 + 0.001, x1 - 0.001, side_on(0)))
    lob = spoke(LOFT)
    hand = W.bar(V(0, PIVOT[2]) + lob[1:] * 0.05, V(0, PIVOT[2]) + lob[1:] * 0.33, 0.017, 0.005, n(4))
    out.append(plate("hand", "steel", hand, x0 - 0.008, x0 - 0.004, side_on(0)))
    out.append(part("hand_eye", "steel", gen.lathe_ring([(x0 - 0.008, 0.012), (x0 - 0.008, 0.026), (x0 - 0.004, 0.026), (x0 - 0.004, 0.012)], n(10)),
                    Frame(PIVOT + lob * 0.24, LEFT, BACK)))
    out = hung("cradle", out)

    height = -DIAL - W.pitch_radius(10, 0.032) + 0.010     # the pinion that turns the dial, and its hand wheel
    fixed = [rod("dial_arbor", "steel", at(-POST[0] - 0.01, 0, height), at(x0 - 0.062, 0, height), 0.010, n(8)),
             made("dial_pinion", "brass", W.wheel(10, 0.032, 0.022, back=True), Frame(at(x0 - 0.006, 0, height), LEFT, BACK)),
             made("dial_wheel", "brass", W.wheel(20, 0.085, 0.010, kind="plain", spokes=4, back=True), Frame(at(x0 - 0.050, 0, height), LEFT, BACK)),
             stud("dial_knob", "brass", at(x0 - 0.050, 0.065, height), -LEFT, 0.014, n(6))]
    return out + hung("turret", fixed)


def _carboy(n):
    """A carboy of the elixir in a brass cradle, standing on the turntable."""
    stand = Frame(at(0.0, 0.255, FOOT), UP, LEFT)
    glass = [(0.012, 0.0), (0.014, 0.070), (0.050, 0.098), (0.150, 0.104), (0.215, 0.080), (0.250, 0.036), (0.292, 0.030)]
    out = [part("carboy", "glow", gen.lathe(gen.turned(glass, 2), n(12)), stand),
           part("carboy_cork", "lacquer", gen.lathe([(0.286, 0.032), (0.300, 0.034), (0.318, 0.026), (0.322, 0.0)], n(10)), stand),
           band("carboy_foot", "brass", stand, 0.0, 0.026, 0.092, 0.008, n(12))]
    for k in range(4):
        a = np.pi * (k + 0.5) / 2
        way = V(np.cos(a), np.sin(a), 0)
        out.append(rod("carboy_stave_%d" % k, "brass", stand.w(way * 0.100 + UP * 0.012), stand.w(way * 0.108 + UP * 0.160), 0.006, n(5)))
    return out


def parts(n):
    """Every piece of the turret and the sling; n scales its turned pieces' sides (sculpt.carve.counts)."""
    fixed = list(_rail(n)) + _retort(n) + _carboy(n)
    clock = turret.clock(n, CLOCK[0], ESCAPE, BALANCE, "turret", CLOCK[1])
    return turret.table(n) + _frame(n) + hung("turret", fixed) + turret.pennant(n, at(-0.30, -0.18, FOOT - 0.005)) + _arm(n) + _sling(n) \
        + hung("stack", _stack(n)) + _dial(n) + clock
