"""The trestle a tower's engine stands on, and the spring that drives it.

Four turned legs of oiled oak splay from under a round deck of planks, shod in brass and run on below the ground,
so that it stands on a slope. Three tiers of rails and crossed steel stays hold them, struts carry the deck's
overhang, and a ladder leans on its right side. Between the lower rails lies the mainspring's barrel in the hall's
crimson, wound by a great brass key at the back; a crown wheel on it turns the upright shaft that carries the drive
up through the deck. A toothed ring on the deck is what the turret walks round, and four shields with the hall's
gold cog hang from its rim.

Everything stands still but the barrel, its crown wheel and key, which ride on the bone `key`, and the upright
shaft on `shaft`.
"""
import numpy as np
from sculpt import gen, works as W
from sculpt.sdf import V
from sculpt.gen import Frame
from sculpt.carve import part
from .joinery import UP, BACK, LEFT, hung, along, turned, rod, stud, band, block, plate, made

DECK = 2.50                                    # the top of the deck's planks
SUNK = 0.55                                    # how far the legs run on below the ground
FOOT, HEAD, HEAD_Z = 0.86, 0.42, DECK - 0.16   # how far out a leg stands at the ground and at its head, and its head's height
TIERS = 0.50, 1.20, 1.90                       # the heights of the tiers of rails
PLANK, RIM = 0.08, 0.64                        # the deck's thickness and radius
RING = 0.41, 0.50, 60                          # the toothed ring on it: its bore, its tips' radius and its teeth
BARREL = 0.62                                  # the height of the mainspring's arbor, which lies fore and aft
SHAFT = V(0, -0.055, 0)                        # where the upright shaft stands
CROWN, LANTERN = (40, 0.215), (10, 0.056)      # the crown wheel on the barrel and the shaft's pinion: teeth, tips' radius
GREAT = 48, 0.30                               # the great wheel on the shaft under the deck
RAIL = 0.20                                    # the height of the rail round the deck
SHIELD = 0.48, 0.60                            # a shield's width and height


def leg(turn, z):
    """The point at height z on the axis of the leg that stands `turn` degrees round from the tower's left."""
    r = FOOT + (HEAD - FOOT) * z / HEAD_Z
    return V(r * np.cos(np.radians(turn)), r * np.sin(np.radians(turn)), z)


def _legs(n):
    out = []
    for name, turn in (("back", 45), ("front", -45)):
        foot, head = leg(turn, -SUNK), leg(turn, HEAD_Z)
        frame, length = along(foot, head, LEFT)
        at = lambda z: (z + SUNK) / (HEAD_Z + SUNK) * length
        shape = [(-SUNK, 0.0), (-SUNK + 0.22, 0.052), (-0.02, 0.074), (0.18, 0.082), (0.36, 0.084)]
        for tier in TIERS:                     # a swell where the rails are tenoned in
            shape += [(tier - 0.095, 0.082 - 0.006 * tier), (tier - 0.068, 0.100), (tier + 0.068, 0.100), (tier + 0.095, 0.081 - 0.006 * tier)]
        shape += [(HEAD_Z - 0.24, 0.068), (HEAD_Z - 0.18, 0.066), (HEAD_Z - 0.15, 0.084), (HEAD_Z - 0.12, 0.066), (HEAD_Z - 0.09, 0.086),
                  (HEAD_Z, 0.086)]
        out.append(part("leg_" + name, "wood", gen.lathe([(at(z), r) for z, r in shape], n(20)), frame, True))
        out.append(band("leg_%s_shoe" % name, "brass", frame, at(-0.03), at(0.16), 0.080, 0.011, n(20), True))
        out.append(band("leg_%s_collar" % name, "brass", frame, at(HEAD_Z - 0.065), at(HEAD_Z - 0.025), 0.086, 0.006, n(20), True))
        under = V(np.cos(np.radians(turn)), np.sin(np.radians(turn)), 0) * (RIM - 0.07) + UP * (DECK - PLANK - 0.09)
        strut = lambda length: [(0.0, 0.034), (0.06, 0.034), (0.09, 0.044), (0.5 * length, 0.040), (length - 0.09, 0.044),
                                (length - 0.06, 0.034), (length, 0.034)]
        out.append(turned("strut_" + name, "wood", leg(turn, HEAD_Z - 0.52), under, strut, n(10), True))
    return out


def _rails(n):
    """Tiers of turned rails, tenoned through the legs and pinned with brass, and steel stays crossed between."""
    out = []
    spindle = lambda length: [(0.0, 0.040), (0.13, 0.040), (0.15, 0.054), (0.19, 0.054), (0.21, 0.043), (0.5 * length, 0.057),
                              (length - 0.21, 0.043), (length - 0.19, 0.054), (length - 0.15, 0.054), (length - 0.13, 0.040),
                              (length, 0.040)]
    for side, (a, b), mirror in (("front", (-45, -135), False), ("back", (45, 135), False), ("left", (-45, 45), True)):
        for level, tier in enumerate(TIERS):
            ends = leg(a, tier), leg(b, tier)
            way = (ends[1] - ends[0]) / np.linalg.norm(ends[1] - ends[0])
            out.append(turned("rail_%s_%d" % (side, level), "wood", ends[0] - way * 0.12, ends[1] + way * 0.12, spindle, n(14), mirror))
            for end, (at, out_of) in enumerate(((ends[0], -way), (ends[1], way))):
                out.append(stud("rail_%s_%d_pin_%d" % (side, level, end), "brass", at + out_of * 0.118, out_of, 0.030, n(8), mirror))
        face = np.cross(leg(b, 0.9) - leg(a, 0.9), UP)
        face = face / np.linalg.norm(face) * (1 if face @ leg(a, 0.9) > 0 else -1)
        for bay, (below, above) in enumerate(zip(TIERS[:-1], TIERS[1:])):
            low, high = below + 0.11, above - 0.11
            for k, (p, q) in enumerate(((leg(a, low), leg(b, high)), (leg(b, low), leg(a, high)))):
                out.append(rod("stay_%s_%d_%d" % (side, bay, k), "steel", p + face * 0.014 * (2 * k - 1), q + face * 0.014 * (2 * k - 1),
                               0.011, n(6), mirror))
            middle = 0.5 * (leg(a, 0.5 * (low + high)) + leg(b, 0.5 * (low + high)))
            out.append(part("stay_%s_%d_boss" % (side, bay), "brass", gen.lathe([(-0.034, 0.0), (-0.030, 0.030), (0.030, 0.030), (0.034, 0.0)],
                                                                             n(10)), Frame(middle, face), mirror))
    return out


def _deck(n):
    """Planks cut to a round, on a square of beams over the legs' heads, tyred in steel; and the toothed ring."""
    out = []
    for side, (a, b), mirror in (("front", (-45, -135), False), ("back", (45, 135), False), ("left", (-45, 45), True)):
        ends = leg(a, HEAD_Z + 0.035), leg(b, HEAD_Z + 0.035)
        frame, length = along(ends[0], ends[1], UP)
        out.append(block("beam_" + side, "wood_dark", (0, 0, 0.5 * length), (0.045, 0.050, 0.5 * length + 0.15), mirror, frame))
    out.append(block("joist_fore", "wood_dark", (0, 0, HEAD_Z + 0.035), (0.045, RIM - 0.06, 0.045)))
    out.append(block("joist_across", "wood_dark", (0, 0, HEAD_Z + 0.035), (RIM - 0.06, 0.045, 0.044)))
    flat = Frame(V(0, 0, 0))
    planks, gap = 7, 0.004
    wide = 2 * RIM / planks
    for k in range(planks // 2 + 1):
        x0, x1 = (k - 0.5) * wide + gap, (k + 0.5) * wide - gap
        xs = np.linspace(x0, min(x1, RIM - 1e-4), 5)
        ys = np.sqrt(RIM ** 2 - xs ** 2)
        outline = np.concatenate([np.column_stack([xs, -ys]), np.column_stack([xs[::-1], ys[::-1]])])
        out.append(plate("plank_%d" % k, "wood", outline, DECK - PLANK, DECK, flat, mirror=k > 0))
    out.append(band("deck_tyre", "steel", flat, DECK - PLANK - 0.008, DECK + 0.004, RIM, 0.010, n(48)))
    for k in range(12):
        a = 2 * np.pi * (k + 0.5) / 12
        way = V(np.cos(a), np.sin(a), 0)
        out.append(stud("deck_tyre_stud_%d" % k, "brass", way * (RIM + 0.009) + UP * (DECK - 0.5 * PLANK), way, 0.016, n(8)))
    bore, tip, teeth = RING
    out.append(made("deck_ring", "brass", W.wheel(teeth, tip, 0.030, bore=bore), Frame(V(0, 0, DECK))))
    posts, reach, high = 12, RIM - 0.035, RAIL
    baluster = [(0.0, 0.016), (0.02, 0.016), (0.03, 0.011), (0.07, 0.019), (0.11, 0.011), (high - 0.03, 0.010), (high - 0.02, 0.015), (high, 0.015)]
    for k in range(posts):
        a = 2 * np.pi * (k + 0.5) / posts
        out.append(part("deck_baluster_%d" % k, "wood_dark", gen.lathe(baluster, n(8)), Frame(V(reach * np.cos(a), reach * np.sin(a), DECK))))
    out.append(part("deck_rail", "brass", gen.lathe_ring([(DECK + high - 0.012, reach), (DECK + high, reach + 0.012), (DECK + high + 0.012, reach), (DECK + high, reach - 0.012)],
                                                         n(48)), flat))
    return out


def _shield(name, turn, n, mirror=False):
    """A heater shield in the hall's crimson, hung from the deck's rim, with the hall's gold cog."""
    wide, tall = SHIELD
    r = RIM + 0.026
    half = 0.5 * wide / r
    u, v = np.meshgrid(np.linspace(-1, 1, n(9)), np.linspace(0, 1, n(7)), indexing="ij")
    taper = np.cos(np.clip((v - 0.42) / 0.58, 0.0, 1.0) * np.pi / 2).clip(0.0) ** 0.85
    a = np.radians(turn) + half * u * taper
    face = lambda rad: np.stack([rad * np.cos(a), rad * np.sin(a), DECK - 0.02 - tall * v], axis=-1)
    out = [part(name, "lacquer", gen.patch(face(r), face(r - 0.012)), Frame(V(0, 0, 0)), mirror)]
    way = V(np.cos(np.radians(turn)), np.sin(np.radians(turn)), 0)
    boss = Frame(way * (r + 0.001) + UP * (DECK - 0.02 - 0.36 * tall), way, UP)
    out.append(part(name + "_cog", "brass", gen.gear(10, 0.074, 0.096), boss, mirror, thickness=-0.012))
    out.append(stud(name + "_boss", "brass", boss.o, way, 0.034, n(8), mirror))
    for k, (du, dv) in enumerate(((-0.8, 0.06), (0.8, 0.06))):
        at = np.radians(turn) + half * du
        out.append(stud("%s_nail_%d" % (name, k), "brass", V(r * np.cos(at), r * np.sin(at), DECK - 0.02 - tall * dv),
                        V(np.cos(at), np.sin(at), 0), 0.011, n(6), mirror))
    return out


def _drive(n):
    """The mainspring's barrel on its arbor, the crown wheel and the key, which turn together; and the shaft."""
    arbor = Frame(V(0, 0, BARREL), BACK, LEFT)
    barrel = [(0.020, 0.0), (0.022, 0.235), (0.034, 0.252), (0.215, 0.258), (0.400, 0.252), (0.412, 0.235), (0.414, 0.0)]
    rail = leg(45, TIERS[0])[1]                 # how far fore and aft the lower rails lie
    turning = [rod("arbor", "steel", V(0, -rail - 0.07, BARREL), V(0, rail + 0.20, BARREL), 0.022, n(10)),
               part("barrel", "lacquer", gen.lathe(barrel, n(36)), arbor)]
    turning += [band("barrel_hoop_%d" % k, "brass", arbor, y - 0.016, y + 0.016, 0.253, 0.007, n(36)) for k, y in enumerate((0.060, 0.376))]
    for k in range(6):
        a = 2 * np.pi * k / 6
        turning.append(stud("barrel_stud_%d" % k, "brass", arbor.w((0.17 * np.cos(a), 0.17 * np.sin(a), 0.413)), BACK, 0.016, n(6)))
    teeth, tip = CROWN
    turning.append(made("crown", "brass", W.wheel(teeth, tip, 0.028, spokes=5, back=True), Frame(V(0, -0.012, BARREL), BACK, LEFT)))
    turning.append(part("crown_hub", "brass", gen.lathe([(-0.060, 0.0), (-0.058, 0.040), (-0.020, 0.046), (0.0, 0.060), (0.002, 0.0)],
                                                        n(12)), arbor))
    grip = Frame(V(0, rail + 0.20, BARREL), BACK, LEFT)
    turning.append(part("key_stem", "brass", gen.lathe([(-0.10, 0.0), (-0.098, 0.036), (-0.070, 0.036), (-0.060, 0.026),
                                                        (0.0, 0.024), (0.024, 0.034), (0.028, 0.0)], n(10)), grip))
    for k, sx in enumerate((1, -1)):           # the key's two bows, a butterfly
        bow = Frame(V(sx * 0.150, rail + 0.20, BARREL), BACK, LEFT)
        turning.append(part("key_bow_%d" % k, "brass", gen.lathe_ring([(-0.014, 0.100), (0.0, 0.134), (0.014, 0.100), (0.0, 0.066)],
                                                                      n(20)), bow))
    out = hung("key", turning)

    for side, y in (("front", -1), ("back", 1)):   # the plummer blocks that carry the arbor on the lower rails
        at = V(0, y * rail, 0)
        out.append(block("plummer_" + side, "brass", at + UP * (TIERS[0] + 0.085), (0.050, 0.030, 0.070)))

    teeth, tip = LANTERN
    foot = SHAFT + UP * (BARREL + W.pitch_radius(*CROWN) - 0.020)
    spinning = [rod("shaft", "steel", foot - UP * 0.03, SHAFT + UP * (DECK - PLANK - 0.01), 0.018, n(10)),
                made("lantern", "brass", W.wheel(teeth, tip, 0.060, back=True), Frame(foot, UP, LEFT))]
    spinning += [band("shaft_collar_%d" % k, "brass", Frame(SHAFT, UP, LEFT), z - 0.02, z + 0.02, 0.018, 0.012, n(10))
                 for k, z in enumerate(tier + 0.05 for tier in TIERS[1:])]
    teeth, tip = GREAT                          # the great wheel under the deck, the last of the drive that shows
    spinning.append(made("great_wheel", "brass", W.wheel(teeth, tip, 0.022, spokes=6, back=True), Frame(SHAFT + UP * (HEAD_Z - 0.10), UP, LEFT)))
    out += hung("shaft", spinning)
    for k, tier in enumerate(TIERS[1:]):        # the straps that steady the shaft, from the front rail to the back
        out.append(block("shaft_strap_%d" % k, "steel", (0, 0, tier), (0.020, leg(45, tier)[1], 0.007)))
        out.append(part("shaft_bearing_%d" % k, "brass", gen.lathe([(-0.022, 0.0), (-0.020, 0.040), (0.020, 0.040), (0.022, 0.0)], n(10)),
                        Frame(SHAFT + UP * tier, UP, LEFT)))
    return out


def _ladder(n):
    """A ladder leant on the tower's right side, from the ground to the deck's rim."""
    out = []
    foot, head = V(-(FOOT + 0.30), 0, -0.10), V(-(RIM + 0.035), 0, DECK + 0.10)
    for side, y in (("fore", -0.19), ("aft", 0.19)):
        out.append(turned("ladder_stile_" + side, "wood_dark", foot + V(0, y, 0), head + V(0, y, 0),
                          lambda length: [(0.0, 0.0), (0.10, 0.024), (length - 0.03, 0.022), (length, 0.012)], n(8)))
    rungs = 9
    for k in range(rungs):
        at = foot + (head - foot) * (0.14 + 0.82 * k / (rungs - 1))
        out.append(turned("ladder_rung_%d" % k, "wood", at - V(0, 0.215, 0), at + V(0, 0.215, 0),
                          lambda length: [(0.0, 0.012), (0.03, 0.015), (0.5 * length, 0.018), (length - 0.03, 0.015), (length, 0.012)], n(6)))
    return out


def parts(n):
    """Every piece of the trestle; n scales its turned pieces' sides (sculpt.carve.counts)."""
    shields = _shield("shield_front", -90, n) + _shield("shield_back", 90, n) + _shield("shield_left", 0, n, True)
    pieces = _legs(n) + _rails(n) + _deck(n) + shields + _drive(n) + _ladder(n)
    for pc in pieces:
        pc.setdefault("bone", "root")
    return pieces
