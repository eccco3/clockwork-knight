"""Builds a tower of the Chainsaw Man take, drawn as the show draws the hardware of its streets: a scaffold of
galvanised pipe on scaffold boards, a blue tarp lashed round three sides, tiger rope across its front, sandbags and
a ladder up its back, and on its deck an engine in red-oxide primer. The arrow tower's is an arbalest of leaf
springs with a cable string, cranked by a red valve wheel; the lobber's is a steel arm on coil springs that swings
a sling of chain and throws gas cylinders. They stand on the realistic towers' skeletons and play their clips
(tools/tower), so scripts/tower.gd and tools/tower/import_tower.gd take them as they take those.

  blender --background --python build_tower.py -- [--kind arrow|lobber] [--out dev/styles/anime/csm/models/<kind>_tower.glb]
          [--shots dir]

The paint chart lands beside --out as <kind>_tower_paint.png. Each detail level is built anew with fewer sides and
without the smaller pieces, the shadow stand-in likewise.
"""
import os, sys, time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, HERE)
import bpy
from sculpt import bl, rig as R
from sculpt.bl import opt
from tower import arbalest_rig, arbalest_clips, sling_rig, sling_clips
import kit
import paint as P

KIND = opt("--kind", "arrow")
NAME = KIND + "_tower"
RIG, CLIPS = (arbalest_rig, arbalest_clips) if KIND == "arrow" else (sling_rig, sling_clips)
J = {name: (np.array(head, float), np.array(tail, float)) for name, _, head, tail in RIG.BONES}
# each detail level's share of the finest's sides, nearest first, and the stand-in's
LEVELS, SHADOW = (1.0, 0.55, 0.35, 0.22), 0.25
DECK, POST, FOOT = 2.5, 0.62, -0.55            # the deck's top, the posts' offset from the middle, how deep they sink

PIPE, PIPE_HI, PIPE_GRIME = "b4bab8", "eef1ef", "868b88"
PRIMER, PRIMER_HI, PRIMER_DARK = "8a3a2b", "c0644c", "5a2219"
DARK, DARK_HI = "3c4047", "9ba3ac"
RED, RED_HI = "b32f26", "e97a6a"
TARP, TARP_FOLD, TARP_HI, TARP_HEM = "3f659e", "2b4777", "6189bf", "5274a9"
OLIVE, OLIVE_HI, STENCIL = "66663e", "9a9a66", "d0caa2"
CAN, CAN_HI, CAN_BAND = "b23a2b", "e27f68", "e6e0d2"

# ---------------------------------------------------------------- charts: (x0, y0, x1, y1) of the paint
C_PIPE, C_PRIMER, C_DARK = (0.0, 0.875, 0.25, 1.0), (0.25, 0.875, 0.5, 1.0), (0.5, 0.875, 0.625, 1.0)
C_WHEEL, C_TIGER = (0.625, 0.875, 0.75, 1.0), (0.75, 0.875, 1.0, 1.0)
C_BOARD, C_PLATE, C_STOCK = (0.0, 0.75, 0.5, 0.875), (0.5, 0.75, 0.75, 0.875), (0.75, 0.75, 1.0, 0.875)
C_TARP = ((0.0, 0.25, 0.5, 0.75), (0.5, 0.25, 1.0, 0.75))
C_GAUGE, C_SIGN, C_BAG = (0.0, 0.125, 0.125, 0.25), (0.125, 0.125, 0.25, 0.25), (0.25, 0.125, 0.5, 0.25)
C_CAN, C_BRASS, C_VANE = (0.5, 0.125, 0.75, 0.25), (0.75, 0.125, 0.875, 0.25), (0.875, 0.125, 1.0, 0.25)
C_MAG, C_DRUM, C_CHAIN, C_CUP = (0.0, 0.0, 0.25, 0.125), (0.25, 0.0, 0.5, 0.125), (0.5, 0.0, 0.625, 0.125), (0.625, 0.0, 0.75, 0.125)


# ---------------------------------------------------------------- shapes

def sides(k, fine):
    return max(4, int(round(k * fine)))


def resample(points, n):
    """`n` stations evenly along the polyline `points`."""
    p = np.asarray(points, float)
    along = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    at = np.linspace(0.0, along[-1], n)
    return np.stack([np.interp(at, along, p[:, k]) for k in range(3)], 1)


def pipe(name, a, b, r, chart, holds, fine, k=10, ink=0.8, caps=(True, True), front=(0, -1, 0)):
    return kit.tube(name, [a, b], [r, r], sides(k, fine), chart, holds, ink=ink, front=front, caps=caps)


def plate(name, c, u, v, hu, hv, thick, chart, holds, ink=1.0):
    """A plate `thick` through, 2hu along u by 2hv along v, its chart laid along u and up v."""
    c, u, v = np.asarray(c, float), kit.unit(u), kit.unit(v)
    outline = [c + u * hu, c + u * hu + v * hv, c - u * hu + v * hv, c - u * hu - v * hv, c + u * hu - v * hv]
    return kit.slab(name, outline, thick, chart, holds, ink=ink, normal=np.cross(u, v))


def disc(name, c, normal, r, thick, chart, holds, fine, k=16, ink=1.0):
    n = kit.unit(normal)
    u = kit.unit(np.cross(n, (0, 0, 1)) if abs(n[2]) < 0.9 else np.cross(n, (1, 0, 0)))
    v = np.cross(n, u)
    m = sides(k, fine)
    outline = [np.asarray(c, float) + (u * np.cos(a) + v * np.sin(a)) * r for a in np.linspace(0, 2 * np.pi, m, endpoint=False)]
    return kit.slab(name, outline, thick, chart, holds, ink=ink, normal=n)


def canister(name, middle, fine, holds, up=(0, 0, 1), fat=1.0):
    """A gas cylinder standing on `middle` up `up`: its body, valve and guard ring."""
    m, u = np.asarray(middle, float), kit.unit(up)
    front = kit.unit(np.cross(u, (1, 0, 0))) if abs(u[0]) < 0.9 else (0, -1, 0)
    zs = np.array([-0.135, -0.126, -0.108, 0.07, 0.094, 0.112]) * fat
    rs = np.array([0.072, 0.082, 0.086, 0.086, 0.062, 0.03]) * fat
    return [kit.tube(name, [m + u * z for z in zs], rs, sides(12, fine), C_CAN, holds, front=front),
            kit.tube(name + "_valve", [m + u * 0.11 * fat, m + u * 0.15 * fat], [0.016 * fat] * 2, sides(6, fine), C_BRASS,
                     holds, ink=0.8, front=front),
            kit.tube(name + "_guard", [m + u * 0.118 * fat, m + u * 0.165 * fat], [0.044 * fat] * 2, sides(10, fine), C_DARK,
                     holds, ink=0.8, front=front, caps=(False, False))]


def sandbag(c, turn, fine):
    a = np.array([[np.cos(turn), -np.sin(turn), 0], [np.sin(turn), np.cos(turn), 0], [0, 0, 1]])
    return kit.ellipsoid_piece("sandbag", c, (0.22, 0.13, 0.075), a, sides(7, fine), sides(12, fine), C_BAG, "root", ink=1.0)


# ---------------------------------------------------------------- the scaffold

CORNERS = {"front_left": (POST, -POST), "back_left": (POST, POST), "back_right": (-POST, POST), "front_right": (-POST, -POST)}
SIDES = {"left": ("front_left", "back_left"), "back": ("back_left", "back_right"), "right": ("back_right", "front_right"),
         "front": ("front_right", "front_left")}
OUT = {"left": (1, 0, 0), "back": (0, 1, 0), "right": (-1, 0, 0), "front": (0, -1, 0)}
LEDGERS = (0.3, 1.4, DECK - 0.08)
RAILS = (DECK + 0.22, DECK + 0.45)


def tarp(side, fine, chart, seed):
    """A tarp lashed to the posts of `side` from under the deck nearly to the ground, bellying out below."""
    a, b = (np.array(CORNERS[c], float) for c in SIDES[side])
    out = np.array(OUT[side], float)
    along = (b - a) / np.linalg.norm(b - a)
    a, b = a - along * 0.03, b + along * 0.03
    rows, cols = max(3, round(9 * fine)), max(3, round(11 * fine))
    grid = np.zeros((rows, cols, 3))
    for i in range(rows):
        v = i / (rows - 1)
        for j in range(cols):
            u = j / (cols - 1)
            x, y = a + (b - a) * u
            z = 2.28 - 1.94 * v + 0.025 * np.sin(7.0 * u + seed) * v ** 3
            belly = 0.045 * np.sin(np.pi * u) * v ** 0.7 + 0.012 * np.sin(9.0 * u + 5.0 * v + seed) * v
            grid[i, j] = np.array([x, y, z]) + out * (0.035 + belly)
    return kit.sheet("tarp", grid, 0.008, chart, lambda i, j: "root", ink=1.0, out=out)


def scaffold(fine, keep):
    out = []
    for x, y in CORNERS.values():
        out.append(pipe("post", (x, y, FOOT), (x, y, DECK + 0.47), 0.024, C_PIPE, "root", fine))
    for side, (a, b) in SIDES.items():
        for z in LEDGERS:
            out.append(pipe("ledger", (*CORNERS[a], z), (*CORNERS[b], z), 0.021, C_PIPE, "root", fine))
        if side != "front":
            for z in RAILS:
                out.append(pipe("rail", (*CORNERS[a], z), (*CORNERS[b], z), 0.02, C_PIPE, "root", fine))
    for a, b in (((POST, -POST, LEDGERS[0]), (POST, POST, LEDGERS[2])), ((-POST, POST, LEDGERS[0]), (-POST, -POST, LEDGERS[2])),
                 ((-POST, -POST, LEDGERS[0]), (POST, -POST, LEDGERS[1]))):
        out.append(pipe("brace", a, b, 0.019, C_PIPE, "root", fine))
    if keep("tiny"):
        for x, y in CORNERS.values():
            for z in LEDGERS + RAILS:
                out.append(kit.ellipsoid_piece("coupler", (x, y, z), (0.036, 0.036, 0.03), np.eye(3), 4, sides(8, fine), C_DARK,
                                               "root", ink=0.6))
    for k in range(5):
        out.append(plate("board", (0.0, -0.52 + 0.26 * k, DECK - 0.02), (1, 0, 0), (0, 1, 0), 0.7, 0.123, 0.04, C_BOARD, "root"))
    for side in ("left", "back", "right"):
        a, b = (np.array(CORNERS[c], float) for c in SIDES[side])
        centre = np.array([*((a + b) / 2 - np.array(OUT[side][:2]) * 0.035), DECK + 0.065])
        out.append(plate("toe_board", centre, (*(b - a), 0), (0, 0, 1), POST, 0.065, 0.025, C_BOARD, "root"))
    for side, seed in (("left", 0.0), ("back", 2.0), ("right", 4.0)):
        out.append(tarp(side, fine, C_TARP[int(seed) // 2 % 2], seed))
    # tiger rope across the open front
    rope = [np.array([x, -POST - 0.03, DECK + 0.36 - 0.08 * 4 * t * (1 - t)]) for t, x in
            zip(np.linspace(0, 1, 13), np.linspace(-POST, POST, 13))]
    out.append(kit.tube("rope", rope, [0.011] * 13, sides(6, fine), C_TIGER, "root", ink=0.6, caps=(False, False)))
    # a ladder up the back, outside the tarp
    if keep("small"):
        for x in (-0.2, 0.2):
            out.append(pipe("ladder", (x, POST + 0.12, -0.1), (x, POST + 0.12, DECK + 0.5), 0.017, C_PIPE, "root", fine, k=8))
        for k in range(8):
            z = 0.25 + 0.3 * k
            out.append(pipe("rung", (-0.2, POST + 0.12, z), (0.2, POST + 0.12, z), 0.012, C_PIPE, "root", fine, k=6, caps=(False, False)))
        out += [sandbag((0.25, -POST - 0.2, 0.05), 0.1, fine), sandbag((-0.2, -POST - 0.22, 0.05), -0.08, fine),
                sandbag((0.02, -POST - 0.21, 0.17), 0.04, fine), sandbag((0.55, POST + 0.3, 0.05), 1.3, fine)]
        out.append(plate("sign", (-0.43, POST + 0.11, 1.55), (-1, 0, 1), (1, 0, 1), 0.13, 0.13, 0.006, C_SIGN, "root", ink=0.8))
    return out


def turntable(fine):
    return [kit.tube("turntable", [(0, 0, DECK), (0, 0, DECK + 0.11)], [0.34, 0.34], sides(28, fine), C_DRUM, "turret")]


# ---------------------------------------------------------------- the arrow tower's arbalest

def leaf_holds(path, side, mid):
    """Each station of a leaf on its limb's bone, or its tip's past the joint at `mid` metres out."""
    holds = []
    for p in path:
        t = np.clip((abs(p[0]) - (mid - 0.04)) / 0.08, 0.0, 1.0)
        holds.append({"limb_" + side: 1.0 - t, "tip_" + side: t} if 0.0 < t < 1.0 else "tip_" + side if t >= 1.0 else "limb_" + side)
    return holds


def arbalest(fine, keep):
    out = turntable(fine)
    pivot = J["cradle"][0]
    for sx in (-1, 1):
        x = sx * 0.13
        cheek = [(x, -0.24, DECK + 0.11), (x, 0.24, DECK + 0.11), (x, 0.09, pivot[2] + 0.02), (x, 0.0, pivot[2] + 0.075),
                 (x, -0.09, pivot[2] + 0.02)]
        out.append(kit.slab("cheek", cheek, 0.022, C_PLATE, "turret"))
        out.append(pipe("boss", (sx * 0.12, 0, pivot[2]), (sx * 0.165, 0, pivot[2]), 0.05, C_DARK, "turret", fine, k=14, front=(0, 0, 1)))
    out.append(pipe("axle", (-0.19, 0, pivot[2]), (0.19, 0, pivot[2]), 0.026, C_PIPE, "cradle", fine, front=(0, 0, 1)))
    stock = [(0, 0.52, 3.215), (0, 0.52, 3.325), (0, -0.2, 3.325), (0, -0.8, 3.325), (0, -0.8, 3.245), (0, -0.32, 3.225),
             (0, -0.06, 3.19), (0, 0.22, 3.19)]
    out.append(kit.slab("stock", stock, 0.08, C_STOCK, "cradle"))
    out.append(plate("prod_box", (0, -0.79, 3.296), (1, 0, 0), (0, 0, 1), 0.075, 0.05, 0.07, C_PLATE, "cradle"))
    # the prod: three leaves a side, clamped at the middle, bending at the joint of limb and tip
    for sx, side in ((1, "l"), (-1, "r")):
        hinge, mid, tip = J["limb_" + side][0], J["tip_" + side][0], J["tip_" + side][1]
        line = resample(P.curve(hinge * (0, 1, 1), mid, tip, n=12), 40)
        for k in range(3):
            reach = int(round(len(line) * (1.0 - 0.24 * k)))
            path = resample(line[:reach], sides(11, fine)) + np.array([0.0, 0.013 * k, 0.0])
            r = np.stack([np.full(len(path), 0.03 - 0.004 * k), np.full(len(path), 0.0075)], 1)
            out.append(kit.tube("leaf", path, r, sides(8, fine), C_DARK, leaf_holds(path, side, mid[0] * sx), ink=0.8))
        if keep("tiny"):
            out.append(kit.ellipsoid_piece("nock", tip, (0.016, 0.02, 0.03), np.eye(3), 4, sides(8, fine), C_DARK, "tip_" + side, ink=0.7))
    # the cable string from tip to tip through `string`
    tl, tr = J["tip_l"][1], J["tip_r"][1]
    path = resample([tr, (0.0, tr[1], 3.33), tl], 17)
    holds = []
    for p in path:
        t = min(abs(p[0]) / abs(tl[0]), 1.0)
        holds.append({("tip_l" if p[0] > 0 else "tip_r"): t, "string": 1.0 - t} if p[0] != 0 else "string")
    out.append(kit.tube("string", path, [0.0055] * len(path), sides(5, fine), C_DARK, holds, ink=0.6, caps=(False, False)))
    out.append(plate("magazine", (0, -0.46, 3.41), (0, -1, 0), (0, 0, 1), 0.16, 0.05, 0.11, C_MAG, "slide"))
    out += arrow_parts((0, -0.72, 3.343), (0, 1, 0), fine, "bolt", keep)
    # the valve wheel that cranks it, on the left
    c = np.array([0.25, 0.0, pivot[2]])
    ring = [c + (0, 0.12 * np.cos(a), 0.12 * np.sin(a)) for a in np.linspace(0, 2 * np.pi, sides(24, fine) + 1)]
    out.append(kit.tube("wheel", ring, [0.013] * len(ring), sides(6, fine), C_WHEEL, "wheel", ink=0.8, caps=(False, False),
                        front=(1, 0, 0)))
    out.append(pipe("hub", (0.18, 0, pivot[2]), (0.265, 0, pivot[2]), 0.022, C_WHEEL, "wheel", fine, front=(0, 0, 1)))
    if keep("small"):
        for a in np.radians((90, 210, 330)):
            out.append(pipe("spoke", c, c + (0, 0.12 * np.cos(a), 0.12 * np.sin(a)), 0.008, C_WHEEL, "wheel", fine, k=5,
                            caps=(False, False), front=(1, 0, 0)))
        out.append(pipe("rod", (0.06, 0.21, pivot[2]), (0.06, -0.242, 3.365), 0.009, C_PIPE, "rod", fine, k=6))
        out.append(plate("fly", (-0.075, J["fly"][0][1], pivot[2]), (0, 0.6, 0.8), (0, -0.8, 0.6), 0.085, 0.018, 0.006, C_PLATE, "fly", ink=0.7))
    if keep("tiny"):
        gauge = J["balance"][0]
        out.append(pipe("gauge", gauge - (0, 0, 0.022), gauge + (0, 0, 0.004), 0.046, C_DARK, "cradle", fine, k=14))
        out.append(disc("dial", gauge + (0, 0, 0.005), (0, 0, 1), 0.04, 0.003, C_GAUGE, "cradle", fine, ink=0.0))
        out.append(plate("needle", gauge + (0, -0.016, 0.009), (0, -1, 0), (1, 0, 0), 0.02, 0.003, 0.002, C_WHEEL, "balance", ink=0.0))
    return out


def arrow_parts(tip, back, fine, holds, keep, fat=1.0):
    """A bolt with its point at `tip`, its shaft running `back`: steel shaft and head, orange vanes."""
    tip, back = np.asarray(tip, float), kit.unit(back)
    side = kit.unit(np.cross(back, (0, 0, 1)) if abs(back[2]) < 0.9 else np.cross(back, (1, 0, 0)))
    up = np.cross(side, back)
    out = [kit.tube("shaft", [tip + back * 0.055, tip + back * 0.52], [0.0095 * fat] * 2, sides(6, fine), C_DARK, holds, ink=0.7, front=up),
           kit.tube("head", [tip, tip + back * 0.03, tip + back * 0.065], [0.0, 0.015 * fat, 0.011 * fat], sides(6, fine), C_PIPE, holds,
                    ink=0.7, front=up)]
    if keep("small"):
        for a in np.radians((90, 210, 330)):
            w = side * np.cos(a) + up * np.sin(a)
            vane = [tip + back * 0.4 + w * 0.009, tip + back * 0.425 + w * 0.04 * fat, tip + back * 0.515 + w * 0.04 * fat,
                    tip + back * 0.52 + w * 0.009]
            out.append(kit.slab("vane", vane, 0.003, C_VANE, holds, ink=0.5))
    return out


# ---------------------------------------------------------------- the lobber's sling

def chain_holds(path, top):
    """Each station of the chain on its link's bone by its depth below `top`, blended over each joint."""
    holds = []
    for p in path:
        d = (top[2] - p[2]) / 0.18
        k = min(int(d), 2)
        f = d - k
        if 0 < k < 3 and f < 0.15:
            t = 0.5 + f / 0.3
            holds.append({"sling_%d" % k: 1.0 - t, "sling_%d" % (k + 1): t})
        elif k < 2 and f > 0.85:
            t = (f - 0.85) / 0.3
            holds.append({"sling_%d" % (k + 1): 1.0 - t, "sling_%d" % (k + 2): t})
        else:
            holds.append("sling_%d" % (k + 1))
    return holds


def sling(fine, keep):
    out = turntable(fine)
    pivot, tip = J["arm"][0], J["sling_1"][0]
    for sx in (-1, 1):
        x = sx * 0.2
        for sy in (-1, 1):
            out.append(pipe("frame", (x, sy * 0.36, DECK + 0.1), (x, 0, pivot[2] + 0.03), 0.028, C_PRIMER, "turret", fine))
        out.append(pipe("tie", (x, -0.25, DECK + 0.35), (x, 0.25, DECK + 0.35), 0.018, C_PRIMER, "turret", fine))
        out.append(kit.ellipsoid_piece("bearing", (x, 0, pivot[2]), (0.05, 0.062, 0.062), np.eye(3), 5, sides(12, fine), C_DARK, "turret"))
    out.append(pipe("axle", (-0.26, 0, pivot[2]), (0.26, 0, pivot[2]), 0.03, C_PIPE, "turret", fine, front=(0, 0, 1)))
    run = tip - pivot
    way = run / np.linalg.norm(run)
    out.append(kit.tube("arm", [pivot - way * 0.24, pivot, pivot + run * 0.5, tip], [0.034, 0.042, 0.034, 0.026], sides(12, fine),
                        C_PRIMER, "arm", front=(1, 0, 0)))
    out.append(pipe("hub", (-0.075, 0, pivot[2]), (0.075, 0, pivot[2]), 0.062, C_DARK, "arm", fine, k=14, front=(0, 0, 1)))
    out.append(kit.ellipsoid_piece("eye", tip, (0.03, 0.03, 0.03), np.eye(3), 5, sides(10, fine), C_DARK, "arm"))
    turns = 3
    for sx in (-1, 1):
        t = np.linspace(0, 2 * np.pi * turns, turns * sides(10, fine) + 1)
        helix = np.stack([sx * (0.085 + 0.055 * t / t[-1]), 0.086 * np.cos(t), pivot[2] + 0.086 * np.sin(t)], 1)
        out.append(kit.tube("coil", helix, [0.011] * len(helix), sides(6, fine), C_DARK, "spring", ink=0.7, caps=(False, False),
                            front=(1, 0, 0)))
    end = J["sling_3"][1]
    chain = resample([tip, end], 15)
    out.append(kit.tube("chain", chain, [0.0095] * 15, sides(6, fine), C_CHAIN, chain_holds(chain, tip), ink=0.6,
                        caps=(False, False)))
    bomb = J["bomb"][0]
    middle = bomb + (0, 0, -0.17)
    out += canister("cylinder", middle, fine, "bomb")
    out.append(kit.tube("cup", [middle + (0, 0, -0.16), middle + (0, 0, -0.13), middle + (0, 0, -0.04)], [0.05, 0.094, 0.098],
                        sides(12, fine), C_CUP, "bomb", caps=(True, False)))
    if keep("small"):
        for a in np.radians((0, 120, 240)):
            out.append(pipe("strap", middle + (0.097 * np.cos(a), 0.097 * np.sin(a), -0.04), bomb, 0.006, C_CUP, "bomb", fine, k=4,
                            caps=(False, False)))
    stack = J["stack"][0]
    out.append(plate("rack", stack + (0, 0.2, -0.15), (0, 1, 0), (1, 0, 0), 0.36, 0.085, 0.02, C_PLATE, "turret"))
    out.append(pipe("mast", (stack[0], stack[1] + 0.2, DECK + 0.1), stack + (0, 0.2, -0.16), 0.03, C_PRIMER, "turret", fine))
    for k in range(3):
        out += canister("waiting", stack + (0, 0.2 * k, 0.0), fine, "stack")
    if keep("small"):
        fly = J["fly"][0]
        out.append(plate("fly", fly, (0, 0.6, 0.8), (0, -0.8, 0.6), 0.075, 0.016, 0.006, C_PLATE, "fly", ink=0.7))
        h, t = J["catch"]
        out.append(plate("catch", (h + t) / 2, t - h, (1, 0, 0), 0.05, 0.012, 0.014, C_DARK, "catch", ink=0.7))
    if keep("tiny"):
        g = J["balance"][0]
        out.append(pipe("gauge_post", (-0.2, g[1], pivot[2] + 0.05), (-0.2, g[1], g[2] + 0.07), 0.016, C_PRIMER, "turret", fine, k=6))
        out.append(pipe("gauge", (-0.205, g[1], g[2]), (-0.255, g[1], g[2]), 0.062, C_DARK, "turret", fine, k=14, front=(0, 0, 1)))
        out.append(disc("dial", (-0.257, g[1], g[2]), (-1, 0, 0), 0.055, 0.003, C_GAUGE, "turret", fine, ink=0.0))
        out.append(plate("needle", (-0.262, g[1], g[2] + 0.02), (0, 0, 1), (0, 1, 0), 0.024, 0.004, 0.002, C_WHEEL, "balance", ink=0.0))
    return out


def parts(fine, keep):
    return scaffold(fine, keep) + (arbalest(fine, keep) if KIND == "arrow" else sling(fine, keep))


def missile_parts():
    """The missile the game draws by the hundred, as tools/tower's: the arrow's point at its origin and its shaft
    back along +Y, the cylinder's middle at its origin and its valve up."""
    if KIND == "arrow":
        return arrow_parts((0, 0, 0), (0, 1, 0), 0.8, "root", lambda size: size != "tiny", fat=1.15)
    return canister("missile", (0, 0, 0), 0.6, "root", fat=1.15)


# ---------------------------------------------------------------- paint

def ink(r, pts, width, taper=(1.0, 1.0), colour=P.INK):
    r.lay(colour, r.line(pts, width, taper))


def metal(cv, chart, base, hi, grime=None, seed=0, stripe=0.62):
    """A tube's flat paint with a hard highlight down it and a little grime."""
    r = cv.region(chart, (0, 1), (0, 1))
    r.lay(base)
    if grime:
        r.lay(grime, np.clip((r.noise(0.07, seed) - 0.63) * 9, 0, 1) * 0.8)
    r.lay(hi, r.edge(np.abs(r.X - stripe) - 0.035), bias=0.9)
    return r


def paint_tarp(cv, chart, seed):
    w, h = 2 * POST + 0.06, 1.94
    r = cv.region(chart, (0, w), (0, h))
    rng = np.random.default_rng(seed)
    r.lay(TARP)
    r.lay(TARP_HEM, r.edge(np.abs(r.Y - (h - 0.03)) - 0.03))
    ink(r, [(0, h - 0.062), (w, h - 0.062)], 0.004, colour=TARP_FOLD)
    # folds hanging from the ties at its top corners and middle, a shadow down one side of each, a sheen on the other
    for x0 in (0.04, w / 2, w - 0.04):
        for k in range(3):
            x1 = x0 + rng.uniform(-0.35, 0.35)
            y1 = h - rng.uniform(0.6, 1.5)
            pts = P.curve((x0, h - 0.07), ((x0 + x1) / 2 + rng.uniform(-0.05, 0.05), (h + y1) / 2), (x1, y1))
            r.lay(TARP_FOLD, r.line(pts, 0.03, (0.9, 0.0)), bias=0.2)
            r.lay(TARP_HI, r.line(pts + np.array([0.035, 0.0]), 0.014, (0.8, 0.0)), bias=0.95)
    # a sag across its belly and dust up its hem
    for k in range(2):
        y = rng.uniform(0.35, 0.8)
        pts = P.curve((0.1, y + 0.08), (w / 2, y - 0.05), (w - 0.1, y + 0.07))
        r.lay(TARP_FOLD, r.line(pts, 0.022, (0.2, 0.2)), bias=0.2)
    r.lay("8d8a7c", np.clip((0.28 - r.Y) / 0.28, 0, 1) * np.clip((r.noise(0.12, seed) - 0.35) * 3, 0, 1) * 0.55)
    for x in np.linspace(0.05, w - 0.05, 7):
        r.lay("dedcd4", r.disc((x, h - 0.03), 0.012))
        r.lay("2d2b29", r.disc((x, h - 0.03), 0.006))


def paint(path):
    cv = P.Canvas(1024, PRIMER)
    metal(cv, C_PIPE, PIPE, PIPE_HI, PIPE_GRIME, 1)
    r = metal(cv, C_PRIMER, PRIMER, PRIMER_HI, PRIMER_DARK, 2)
    r.lay("7a7670", np.clip((r.noise(0.05, 9) - 0.72) * 12, 0, 1))
    metal(cv, C_DARK, DARK, DARK_HI)
    metal(cv, C_WHEEL, RED, RED_HI)
    r = cv.region(C_TIGER, (0, 1), (0, 1))
    r.lay("e0b22a")
    r.lay("1f1c1a", r.edge((np.abs(np.mod(r.X * 0.6 + r.Y * 14.0, 1.0) - 0.5) - 0.25) / 14.0))
    r.lay("fff2b0", r.edge(np.abs(r.X - 0.62) - 0.03), bias=0.9)
    # scaffold boards: grain along them, steel bands at the ends
    r = cv.region(C_BOARD, (-0.8, 0.8), (-0.13, 0.13))
    r.lay("c6a068")
    rng = np.random.default_rng(4)
    for k in range(7):
        y = rng.uniform(-0.11, 0.11)
        pts = P.curve((-0.8, y), (-0.3, y + rng.uniform(-0.01, 0.01)), (0.3, y + rng.uniform(-0.01, 0.01)), (0.8, y))
        r.lay("a07c4c", r.line(pts, 0.004, (0.3, 1.0)))
    r.lay("8d9294", r.edge(0.72 - np.abs(r.X)))
    ink(r, [(0.72, -0.13), (0.72, 0.13)], 0.006)
    ink(r, [(-0.72, -0.13), (-0.72, 0.13)], 0.006)
    r.lay("6b4a2c", r.disc((0.2, 0.03), 0.012, (1.6, 1.0)))
    # primer plates: a lit top edge and bolts at the corners
    r = cv.region(C_PLATE, (0, 1), (0, 1))
    r.lay(PRIMER)
    r.lay(PRIMER_HI, r.edge(0.88 - r.Y), bias=0.9)
    for x in (0.1, 0.9):
        for y in (0.15, 0.75):
            r.lay(DARK, r.disc((x, y), 0.045, (0.5, 1.0)))
    # the stock's side: primer, a stencilled plate and rivets along both edges
    r = cv.region(C_STOCK, (0, 1), (0, 1))
    r.lay(PRIMER)
    r.lay(PRIMER_HI, r.edge(0.9 - r.Y), bias=0.9)
    r.lay(PRIMER_DARK, np.clip((r.noise(0.06, 3) - 0.66) * 9, 0, 1) * 0.8)
    r.lay(STENCIL, r.edge(np.maximum(np.abs(r.X - 0.6) - 0.12, np.abs(r.Y - 0.55) - 0.12)))
    for y in (0.5, 0.58, 0.66):
        ink(r, [(0.5, y - 0.04), (0.7, y - 0.04)], 0.03, colour=PRIMER_DARK)
    for x in np.arange(0.04, 1.0, 0.06):
        for y in (0.12, 0.84):
            r.lay(DARK, r.disc((x, y), 0.012, (0.4, 1.0)))
    # the tarps, each folded its own way
    paint_tarp(cv, C_TARP[0], 5)
    paint_tarp(cv, C_TARP[1], 6)
    # a gauge's face: white, a black bezel, ticks and a red sector
    r = cv.region(C_GAUGE, (-1, 1), (-1, 1))
    rad, ang = np.hypot(r.X, r.Y), np.arctan2(r.Y, r.X)
    r.lay("ece8dc")
    r.lay("b02a20", r.edge(np.abs(rad - 0.72) - 0.07) * (np.abs(ang - np.radians(-20)) < np.radians(25)))
    for a in np.radians(np.linspace(-135, 135, 9) + 90):
        ink(r, [(np.cos(a) * 0.6, np.sin(a) * 0.6), (np.cos(a) * 0.78, np.sin(a) * 0.78)], 0.05, colour="1d1b1a")
    r.lay("1d1b1a", r.edge(0.86 - rad))
    # the warning sign: a yellow diamond with an exclamation mark
    r = cv.region(C_SIGN, (-1, 1), (-1, 1))
    r.lay("e6c02a")
    r.lay("1d1b1a", r.edge(0.8 - np.maximum(np.abs(r.X), np.abs(r.Y))))
    ink(r, [(-0.08, -0.08), (0.42, 0.42)], 0.16, (1.0, 0.7), "1d1b1a")
    r.lay("1d1b1a", r.disc((-0.3, -0.3), 0.1))
    # sandbags: woven tan, a seam round the middle, darker below
    r = cv.region(C_BAG, (0, 1), (0, 1))
    r.lay("b29e70")
    r.lay("8a7752", np.clip((0.42 - r.Y) * 8, 0, 1), bias=0.3)
    ink(r, [(0, 0.5), (1, 0.5)], 0.01, colour="5b4c32")
    for x in np.arange(0.0, 1.0, 0.025):
        r.lay("9d8a60", r.edge(np.abs(r.X - x) - 0.002) * 0.6)
    # gas cylinders: red, a white band, a lit stripe, a dark foot
    r = metal(cv, C_CAN, CAN, CAN_HI)
    r.lay(CAN_BAND, r.edge(np.abs(r.Y - 0.5) - 0.09))
    for y in (0.41, 0.59):
        ink(r, [(0, y), (1, y)], 0.008)
    r.lay("3a3533", r.edge(r.Y - 0.12))
    r.lay("8e8f8c", r.edge(0.86 - r.Y))
    metal(cv, C_BRASS, "c39c4c", "f0dca0")
    r = cv.region(C_VANE, (0, 1), (0, 1))
    r.lay("e07028")
    r.lay("f6b07a", r.edge(0.85 - r.Y), bias=0.9)
    # the magazine: olive, stencilled
    r = cv.region(C_MAG, (0, 1), (0, 1))
    r.lay(OLIVE)
    r.lay(OLIVE_HI, r.edge(0.86 - r.Y), bias=0.9)
    r.lay(STENCIL, r.edge(np.maximum(np.abs(r.X - 0.35) - 0.2, np.abs(r.Y - 0.5) - 0.05)))
    r.lay(STENCIL, r.edge(np.maximum(np.abs(r.X - 0.75) - 0.08, np.abs(r.Y - 0.5) - 0.05)))
    # the turntable: primer with a ring of bolts
    r = metal(cv, C_DRUM, PRIMER, PRIMER_HI, PRIMER_DARK, 7)
    for x in np.arange(0.0, 1.0, 1.0 / 24):
        r.lay(DARK, r.disc((x, 0.7), 0.01, (0.4, 1.0)))
    # chain: links along it, face on and edge on by turns
    r = cv.region(C_CHAIN, (0, 1), (0, 1))
    r.lay("2a2d31")
    for k in range(12):
        y = (k + 0.5) / 12
        if k % 2:
            r.lay("8e959c", r.edge(np.abs(r.X - 0.5) - 0.06) * r.edge(np.abs(r.Y - y) - 0.045))
        else:
            ring = r.disc((0.5, y), 0.18, (1.0, 0.3)) * (1.0 - r.disc((0.5, y), 0.09, (1.0, 0.3)))
            r.lay("8e959c", ring)
    r = cv.region(C_CUP, (0, 1), (0, 1))
    r.lay("4d3a2b")
    for y in (0.2, 0.8):
        ink(r, [(0, y), (1, y)], 0.012, colour="8a6a4a")
    cv.save(path)
    return path


# ---------------------------------------------------------------- build

def preview(path, ob, texture, views=(0, 45, 180, 270)):
    """Workbench renders of the paint on the mesh, flat lit, side by side."""
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.display.shading.light = "FLAT"
    sc.display.shading.color_type = "TEXTURE"
    m = ob.data.materials[0]
    m.use_nodes = True
    tex = m.node_tree.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(texture)
    m.node_tree.nodes.active = tex
    shown = {o.name: o.hide_render for o in sc.objects}
    for o in sc.objects:
        o.hide_render = o is not ob
    tiles = []
    for yaw in views:
        pivot = bpy.data.objects.new("pivot", None)
        sc.collection.objects.link(pivot)
        pivot.location = (0, 0, 2.0)
        cam = bl.camera_ortho((0, -8, 0), (0, 0, 0), 4.8, (640, 760))
        cam.parent = pivot
        cam.location = (0, -8, 0)
        pivot.rotation_euler = (np.radians(8), 0, np.radians(yaw))
        bl.render(path + ".tmp.png")
        tiles.append(bl.read_image(path + ".tmp.png"))
        bpy.data.objects.remove(cam, do_unlink=True)
        bpy.data.objects.remove(pivot, do_unlink=True)
    os.remove(path + ".tmp.png")
    bpy.data.images.remove(bl.save_image(path, np.concatenate(tiles, axis=1)))
    for o in sc.objects:
        o.hide_render = shown.get(o.name, False)
    m.use_nodes = False
    print("SHOT", path)


def main():
    t0 = time.time()
    bl.reset_scene()
    bpy.context.scene.render.fps = CLIPS.FPS
    out = os.path.abspath(opt("--out", os.path.join(HERE, "..", "..", "..", "dev", "styles", "anime", "csm", "models", NAME + ".glb")))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    texture = paint(os.path.join(os.path.dirname(out), NAME + "_paint.png"))
    print("PAINTED t=%.1fs" % (time.time() - t0))
    material = NAME + "_paint"
    levels = []
    for k, fine in enumerate(LEVELS):
        keep = lambda size, k=k: {"tiny": k < 1, "small": k < 2}.get(size, True)
        levels.append(kit.build("%s_lod%d" % (NAME, k), parts(fine, keep), RIG.NAMES, material=material))
        print("LOD %s: %d triangles, %d points" % (levels[-1].name, kit.triangles(levels[-1]), len(levels[-1].data.vertices)))
    caster = kit.build(NAME + "_shadow", parts(SHADOW, lambda size: size not in ("tiny", "small")), RIG.NAMES, material=material)
    print("SHADOW %s: %d triangles" % (caster.name, kit.triangles(caster)))
    assert kit.triangles(levels[0]) <= 35000 and kit.triangles(caster) <= 2000
    missile = kit.build("missile", missile_parts(), ["root"], material=material)
    print("MISSILE %d triangles" % kit.triangles(missile))
    if opt("--shots"):
        preview(os.path.join(os.path.abspath(opt("--shots")), NAME + "_preview.png"), levels[0], texture)
    skeleton = RIG.armature(NAME)
    for ob in levels + [caster]:
        kit.attach(ob, skeleton)
    actions = CLIPS.record(skeleton)
    R.use(skeleton, None)
    CLIPS.idle(skeleton, 0.0)
    skeleton["marks"], skeleton["loops"], skeleton["snaps"] = CLIPS.MARKS, CLIPS.LOOPS, CLIPS.SNAPS
    R.shelve(skeleton, actions.values())
    bl.export_glb(out, [skeleton] + levels + [caster, missile], active=skeleton, export_animations=True, export_extras=True,
                  export_animation_mode="NLA_TRACKS", export_force_sampling=True, export_optimize_animation_size=False,
                  export_reset_pose_bones=True, export_skins=True, export_tangents=False)
    print("DONE t=%.1fs" % (time.time() - t0))


main()
