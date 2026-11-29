"""The siege's towers redrawn in the show's school-grounds manner, on the realistic towers' rigs: a battered stone
footing, vermilion posts tied by dark through-beams, a plank deck, a paper lantern and a crimson banner; on the
turret the clockwork keeps its brass. The arrow tower's arbalest rides under a tiled roof with upswept eaves, hung
with a straw rope and paper streamers; the lobber is a bare throwing arm between two cheeks, weighted with a
roped stone, with flasks racked above it.
"""
import numpy as np
from . import kit
from .kit import V, CEL, INK, GLOW, tube, ball, surf, loft, lathe, beam, post, Canvas, linear
from .knight import gear

STONE = linear((0.56, 0.56, 0.68))
STONE_LOW = linear((0.44, 0.44, 0.58))
RED = linear((0.86, 0.24, 0.18))
WOOD = linear((0.34, 0.25, 0.27))
PLANK = linear((0.62, 0.48, 0.38))
TILE = linear((0.22, 0.23, 0.36))
TILE_LOW = linear((0.15, 0.16, 0.27))
BRASS = linear((0.95, 0.70, 0.26))
PAPER = linear((0.96, 0.94, 0.86))
ROPE = linear((0.80, 0.67, 0.40))
LAMP = linear((1.0, 0.66, 0.30))
BANNER = linear((0.74, 0.10, 0.15))
STEEL = linear((0.84, 0.90, 0.98))
ELIXIR = linear((0.35, 1.0, 0.85))
INKED = linear((0.03, 0.025, 0.05))
DECK = 2.42


def trestle(d):
    """What both towers stand on, down to under the ground for a slope: footing, posts, ties, deck, key, lantern, banner."""
    round_ = max(8, round(20 * d))
    parts = [loft([(-0.56, 0, 1.10, 1.10), (0.20, 0, 0.98, 0.98), (0.52, 0, 0.92, 0.92), (0.56, 0, 0.86, 0.86)], round_, 1,
                  square=7.0, caps=(False, True), col=STONE, bias=-0.1)]
    parts[0].painted(STONE_LOW, lambda p: p[:, 2] < 0.12)
    if d >= 0.5:
        for turn in (0, 90, 180, 270):
            wall = Canvas(parts[:1], kit.rot((0, 0, 1), turn) @ V(0, -3, 0), kit.rot((0, 0, 1), turn) @ V(1, 0, 0), (0, 0, 1),
                          kit.rot((0, 0, 1), turn) @ V(0, 1, 0))
            for z, cuts in ((0.34, (-0.55, 0.05, 0.6)), (0.14, (-0.25, 0.4)), (-0.06, (-0.6, 0.0, 0.55))):
                parts.append(wall.stroke([[-0.86, z], [-0.3, z + 0.012], [0.3, z - 0.008], [0.86, z + 0.004]], [0.006, 0.012, 0.010, 0.006], 3))
                for x in cuts:
                    parts.append(wall.stroke([[x, z + 0.004], [x + 0.03, z + 0.19]], [0.011, 0.005], 3, steps=1))
    for sx in (-1, 1):
        for sy in (-1, 1):
            parts.append(beam(V(sx * 0.70, sy * 0.70, 0.54), V(sx * 0.56, sy * 0.56, DECK), 0.15, 0.15, up=(0, 1, 0), col=RED, bias=-0.1))
            if d >= 0.3:
                parts.append(beam(V(sx * 0.70, sy * 0.70, 0.54), V(sx * 0.695, sy * 0.695, 0.68), 0.20, 0.20, up=(0, 1, 0), col=WOOD, bias=-0.3))
    for z, reach in ((1.05, 0.92), (1.85, 0.84)) if d >= 0.2 else ():
        inset = 0.70 - (z - 0.54) / (DECK - 0.54) * 0.14
        for s in (-1, 1):
            parts.append(beam(V(-reach, s * inset, z), V(reach, s * inset, z), 0.09, 0.14, col=WOOD, bias=-0.3))
            parts.append(beam(V(s * inset, -reach, z + 0.16), V(s * inset, reach, z + 0.16), 0.09, 0.14, col=WOOD, bias=-0.3))
    parts.append(beam(V(-0.82, 0, DECK), V(0.82, 0, DECK), 1.64, 0.10, up=(0, 0, 1), col=PLANK, bias=-0.1))
    if d >= 0.5:
        top = Canvas(parts[-1:], (0, 0, 4), (1, 0, 0), (0, 1, 0), (0, 0, -1))
        for y in (-0.5, -0.17, 0.17, 0.5):
            parts.append(top.stroke([[-0.78, y], [0.78, y + 0.01]], [0.008, 0.008], 2, steps=1))
    parts.append(tube([V(0, 0.0, 0.62), V(0, 1.04, 0.62)], [0.03, 0.03], max(5, round(8 * d)), up=(0, 0, 1), w="key", col=BRASS, line=0.7))
    for side in (-1, 1):
        ring = np.linspace(0, 2 * np.pi, max(8, round(14 * d)) + 1)
        bow = np.stack([side * (0.15 + np.cos(ring) * 0.11), np.full_like(ring, 1.04), 0.62 + np.sin(ring) * 0.13], 1)
        parts.append(tube(bow, [(0.026, 0.02)] * len(bow), max(4, round(6 * d)), up=(0, 1, 0), caps=(None, None), w="key", col=BRASS, line=0.7))
    if d >= 0.2:
        parts.append(beam(V(0.74, -0.74, DECK + 0.05), V(1.10, -1.10, DECK + 0.30), 0.05, 0.05, col=WOOD))
        parts.append(tube([V(1.08, -1.08, DECK + 0.28), V(1.08, -1.08, DECK + 0.10)], [0.008, 0.008], 4, w="root", col=INKED, line=0.5))
        parts.append(lathe([(0.0, -0.26), (0.07, -0.25), (0.115, -0.18), (0.125, -0.08), (0.10, 0.0), (0.06, 0.02), (0.0, 0.03)],
                           max(6, round(12 * d)), V(1.08, -1.08, DECK + 0.10), col=LAMP, kind=GLOW, line=0.8))
        pole = V(-0.80, 0.80, 0)
        parts.append(post(pole + V(0, 0, DECK), pole + V(0, 0, 4.36), 0.028, max(5, round(8 * d)), col=WOOD))
        parts.append(beam(pole + V(-0.02, 0, 4.28), pole + V(0.44, 0, 4.28), 0.03, 0.03, col=WOOD))

        def flag(u, t):
            return V(pole[0] + 0.04 + u * 0.36, pole[1] + 0.02 * np.sin(t * 7.0 + u * 2.0) * t, 4.25 - t * 1.45)

        cloth = surf(flag, 3, max(4, round(9 * d)), col=BANNER, bias=-0.1)
        cloth.painted(PAPER, lambda p: (p[:, 2] > 4.02) & (p[:, 2] < 4.12))
        parts += cloth.doubled()
    return parts


def drum(d):
    return [lathe([(0.0, 0.0), (0.44, 0.0), (0.46, 0.04), (0.46, 0.16), (0.40, 0.22), (0.0, 0.22)], max(8, round(18 * d)),
                  V(0, 0, 2.50), w="turret", col=WOOD, bias=-0.2),
            lathe([(0.465, 0.06), (0.475, 0.08), (0.475, 0.12), (0.465, 0.14)], max(8, round(18 * d)), V(0, 0, 2.50), w="turret", col=BRASS, line=0.5)]


def roof(d):
    across, along = max(7, round(15 * d)), max(5, round(9 * d))

    def tiles(u, t):
        x = (u * 2.0 - 1.0)
        y = (t * 2.0 - 1.0)
        z = 4.36 - 0.50 * abs(x) ** 1.35 + 0.16 * x ** 4 + 0.10 * y * y * (0.4 + abs(x))
        return V(x * 1.02, -0.10 + y * (0.92 + 0.06 * abs(x)), z)

    slab = surf(tiles, across, along, w="turret", col=TILE, bias=-0.35)
    slab.col[(np.arange(len(slab.v)) // across) % 2 == 1] = TILE_LOW
    parts = slab.doubled(0.05)
    ridge = np.array([tiles(0.5, t) + V(0, 0, 0.035) for t in np.linspace(-0.04, 1.04, 7)])
    parts.append(tube(ridge, [(0.07, 0.06)] * len(ridge), max(5, round(8 * d)), up=(0, 0, 1), w="turret", col=TILE_LOW, bias=-0.35))
    for end in (ridge[0], ridge[-1]):
        parts.append(ball(end + V(0, 0, 0.02), (0.06, 0.05, 0.09), (8, 6), w="turret", col=BRASS))
    for sx in (-1, 1):
        parts.append(beam(V(sx * 0.52, 0.40, 2.70), V(sx * 0.52, 0.40, 3.98), 0.10, 0.10, up=(0, 1, 0), w="turret", col=RED, bias=-0.1))
        parts.append(beam(V(sx * 0.52, 0.46, 3.74), V(sx * 0.52, -0.62, 3.86), 0.08, 0.12, w="turret", col=WOOD, bias=-0.3))
    parts.append(beam(V(-0.70, 0.40, 3.60), V(0.70, 0.40, 3.60), 0.08, 0.12, w="turret", col=WOOD, bias=-0.3))
    if d >= 0.3:
        eave = np.array([tiles(u, 0.0) + V(0, -0.02, -0.07) for u in np.linspace(0.06, 0.94, 9)])
        eave[:, 2] -= 0.05 * np.sin(np.linspace(0, np.pi, 9))
        parts.append(tube(eave, [0.03] * 9, max(4, round(6 * d)), up=(0, 0, 1), w="turret", col=ROPE, line=0.7))
        for k in (1, 3, 5, 7):
            at = eave[k] + V(0, 0, -0.03)
            zig = [at, at + V(0.05, 0, -0.07), at + V(-0.03, 0, -0.14), at + V(0.05, 0, -0.21), at + V(-0.02, 0, -0.30)]
            for a, b in zip(zig, zig[1:]):
                parts += kit.Part([a + V(-0.035, 0, 0), a + V(0.035, 0, 0), b + V(0.035, 0, 0), b + V(-0.035, 0, 0)], [(0, 1, 2, 3)],
                                  V(0, -1, 0), col=PAPER, kind=CEL, line=0.7, w="turret").doubled(0.004)
    return parts


def arbalest(d):
    sides = max(5, round(8 * d))
    parts = [beam(V(0, 0.48, 3.30), V(0, -0.82, 3.30), 0.10, 0.12, w="cradle", col=WOOD, bias=-0.3),
             beam(V(0, 0.30, 3.375), V(0, -0.80, 3.375), 0.05, 0.03, w="cradle", col=BRASS)]
    for sx in (-1, 1):
        parts.append(beam(V(sx * 0.17, 0.0, 2.70), V(sx * 0.17, 0.0, 3.36), 0.07, 0.16, up=(0, 1, 0), w="turret", col=RED, bias=-0.1))
    parts.append(tube([V(-0.22, 0, 3.28), V(0.22, 0, 3.28)], [0.03, 0.03], sides, up=(0, 0, 1), w="cradle", col=BRASS, line=0.6))
    limb = [V(0.0, -0.780, 3.296), V(0.060, -0.764, 3.296), V(0.402, -0.713, 3.296), V(0.727, -0.592, 3.296)]
    bow = tube(limb, [(0.030, 0.040), (0.030, 0.040), (0.022, 0.030), (0.010, 0.014)], sides, up=(0, 0, 1), caps=(None, 0.5),
               col=STEEL, bias=0.2, chain=[("cradle", 0.0), ("limb_l", 1), ("tip_l", 2)], soft=0.05)
    cord = tube([limb[-1], V(0.0, -0.585, 3.34)], [0.006, 0.006], 4, up=(0, 0, 1), caps=(None, None), col=INKED, kind=INK, line=0.0,
                chain=[("tip_l", 0.0), ("string", 0.98)], soft=0.02)
    for part in (bow, cord):
        parts += kit.both(part)
    parts.append(tube([V(0, -0.40, 3.40), V(0, -0.88, 3.40)], [0.010, 0.010], 4, up=(0, 0, 1), w="bolt", col=PAPER, line=0.6))
    parts.append(tube([V(0, -0.86, 3.40), V(0, -0.90, 3.40), V(0, -0.98, 3.40)], [0.010, 0.024, 0.001], 4, up=(0, 0, 1), caps=(None, None),
                      w="bolt", col=STEEL, line=0.6))
    if d >= 0.3:
        parts.append(gear(V(0.235, 0, 3.28), V(1, 0, 0), 0.13, 10, "wheel", thick=0.03))
        parts.append(gear(V(0.07, 0.328, 3.28), V(1, 0, 0), 0.10, 8, "fly", thick=0.025))
    return parts


def thrower(d):
    sides = max(5, round(8 * d))
    parts = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            parts.append(beam(V(sx * 0.27, sy * 0.36, 2.70), V(sx * 0.27, sy * 0.03, 3.56), 0.09, 0.11, up=(1, 0, 0), w="turret", col=RED, bias=-0.1))
        parts.append(beam(V(sx * 0.27, -0.30, 3.02), V(sx * 0.27, 0.30, 3.02), 0.07, 0.09, w="turret", col=WOOD, bias=-0.3))
    parts.append(tube([V(-0.36, 0, 3.42), V(0.36, 0, 3.42)], [0.035, 0.035], sides, up=(0, 0, 1), w="turret", col=BRASS, line=0.6))
    tip = V(0, 1.133, 2.892)
    back = kit.unit(tip - V(0, 0, 3.42))
    parts.append(beam(V(0, 0, 3.42) - back * 0.62, tip, 0.09, 0.11, up=(1, 0, 0), w="arm", col=WOOD, bias=-0.3))
    weight = V(0, 0, 3.42) - back * 0.62
    parts.append(loft([(weight[2] - 0.30, weight[1], 0.20, 0.20), (weight[2] - 0.10, weight[1], 0.24, 0.24), (weight[2] + 0.04, weight[1], 0.20, 0.20)],
                      max(8, round(14 * d)), 1, square=5.0, w="arm", col=STONE, bias=-0.1))
    if d >= 0.3:
        ring = np.linspace(0, 2 * np.pi, 13)
        for z in (-0.20, -0.06):
            loop = np.stack([np.sin(ring) * 0.245, weight[1] + np.cos(ring) * 0.245, np.full_like(ring, weight[2] + z)], 1)
            parts.append(tube(loop, [0.02] * 13, 4, up=(0, 0, 1), caps=(None, None), w="arm", col=ROPE, line=0.6))
        a = weight + V(0, -0.25, -0.10)
        zig = [a, a + V(0.05, 0, -0.07), a + V(-0.03, 0, -0.14), a + V(0.05, 0, -0.21), a + V(-0.02, 0, -0.30)]
        for p, q in zip(zig, zig[1:]):
            parts += kit.Part([p + V(-0.035, 0, 0), p + V(0.035, 0, 0), q + V(0.035, 0, 0), q + V(-0.035, 0, 0)], [(0, 1, 2, 3)],
                              V(0, -1, 0), col=PAPER, line=0.7, w="arm").doubled(0.004)
    parts.append(tube([tip, V(0, 1.133, 2.712), V(0, 1.133, 2.532), V(0, 1.133, 2.40)], [0.012] * 4, 4, up=(1, 0, 0), caps=(None, None),
                      col=ROPE, line=0.6, chain=[("arm", 0.0), ("sling_1", 0.02), ("sling_2", 1), ("sling_3", 2)], soft=0.05))
    parts.append(lathe([(0.0, -0.10), (0.07, -0.085), (0.11, -0.03), (0.115, 0.03)], max(6, round(10 * d)), V(0, 1.133, 2.352),
                       w="sling_3", col=WOOD, bias=-0.3).doubled(0.006)[0])
    parts += flask(d, V(0, 1.133, 2.352), "bomb")
    parts.append(beam(V(0.30, 0.302, 2.70), V(0.30, 0.302, 4.12), 0.07, 0.07, up=(0, 1, 0), w="turret", col=RED, bias=-0.1))
    parts.append(beam(V(0.14, 0.302, 4.10), V(0.46, 0.302, 4.10), 0.30, 0.04, up=(0, 0, 1), w="turret", col=WOOD, bias=-0.3))
    for k in range(3 if d >= 0.2 else 0):
        parts += flask(d, V(0.30, 0.302, 4.21 + 0.19 * k), "stack")
    return parts


def flask(d, at, bone):
    parts = [ball(at, 0.088, (max(6, round(10 * d)), max(4, round(7 * d))), w=bone, col=ELIXIR, kind=GLOW, line=0.8)]
    if d >= 0.3:
        parts.append(lathe([(0.03, 0.075), (0.03, 0.12), (0.0, 0.125)], 6, at, w=bone, col=WOOD))
    return parts


def arrow(d):
    return trestle(d) + drum(d) + roof(d) + arbalest(d)


def lobber(d):
    return trestle(d) + drum(d) + thrower(d)
