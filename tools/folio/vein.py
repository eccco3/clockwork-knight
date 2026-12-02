"""Folio's vein, the metal node's ores (scripts/metal_node.gd): clumps of angular ore lying in its pit, tan ones and
grey ones, and loose stones about its floor and rim.

An ore is a clump of nuggets, each the hull of points strewn over a squat ball, its every facet flat so that the lens
inks it like a cut stone (styles/folio/lens.gdshader), each nugget on a part of its own so that it is inked round. A
few facets of each glint, lighter. Nuggets sink SUNK of their height into the ground, so a clump sits on a slope.
A stone is one dull nugget.

Points are metres in Blender's space, +Z up, the ground at z = 0 under the clump's middle.
"""
import itertools
import numpy as np
from .carpentry import Work, paint, unit

# Each kind's facets: its body's colours, light to dark, and the glints'.
KINDS = {
    "tan": dict(body=[(0.83, 0.69, 0.47), (0.78, 0.63, 0.42), (0.72, 0.57, 0.38)], glint=(0.90, 0.78, 0.50)),
    "grey": dict(body=[(0.64, 0.66, 0.70), (0.58, 0.60, 0.65), (0.50, 0.52, 0.58)], glint=(0.80, 0.83, 0.88)),
    "stone": dict(body=[(0.57, 0.51, 0.45), (0.52, 0.47, 0.42)], glint=None),
}
PARTS = (2, 5, 7, 9, 11)
GLINTS = 0.14                                  # the share of a nugget's facets that glint
SUNK = 0.3                                     # how much of a nugget's height lies below the ground

# The pit's ores (scripts/metal_node.gd's ORES gives each its place): their kind, how many nuggets, how far they
# spread, how big the biggest, and a seed.
ORES = [
    dict(kind="tan", count=5, spread=0.42, size=0.34, seed=1),
    dict(kind="grey", count=4, spread=0.38, size=0.37, seed=2),
    dict(kind="tan", count=4, spread=0.36, size=0.30, seed=3),
    dict(kind="grey", count=6, spread=0.46, size=0.32, seed=4),
    dict(kind="tan", count=3, spread=0.30, size=0.35, seed=5),
    dict(kind="grey", count=4, spread=0.36, size=0.29, seed=6),
    dict(kind="tan", count=5, spread=0.44, size=0.31, seed=7),
    dict(kind="grey", count=3, spread=0.30, size=0.34, seed=8),
]
STONES = 4                                     # loose stones, each its own shape


def hull(points):
    """The convex hull of a few points in general position: each face a triangle (i, j, k) wound outward."""
    pts = np.asarray(points, dtype=np.float64)
    faces = []
    for i, j, k in itertools.combinations(range(len(pts)), 3):
        n = np.cross(pts[j] - pts[i], pts[k] - pts[i])
        if np.linalg.norm(n) < 1e-10:
            continue
        side = (pts - pts[i]) @ n
        side[[i, j, k]] = 0.0
        if np.all(side <= 1e-9):
            faces.append((i, j, k))
        elif np.all(side >= -1e-9):
            faces.append((i, k, j))
    return faces


def nugget(w, at, radii, turn, kind, part, rng, points=16):
    """A nugget about `at`, `radii` (across, across, up), turned `turn` about +Z, sunk SUNK of its height."""
    look = KINDS[kind]
    ways = rng.normal(size=(points, 3))
    ways /= np.linalg.norm(ways, axis=1)[:, None]
    ways[:, 2] = np.abs(ways[:, 2]) * 0.9 + 0.1 * ways[:, 2]           # more of it above the middle than below
    reach = ways * np.asarray(radii) * rng.uniform(0.9, 1.05, (points, 1))
    c, s = np.cos(turn), np.sin(turn)
    turned = reach @ np.array([[c, s, 0.0], [-s, c, 0.0], [0.0, 0.0, 1.0]])
    low = turned[:, 2].min()
    pts = turned + np.asarray(at) + np.array([0.0, 0.0, -low - SUNK * (turned[:, 2].max() - low)])
    for f in hull(pts):
        corners = [pts[f[0]], pts[f[1]], pts[f[2]]]
        n = unit(np.cross(corners[1] - corners[0], corners[2] - corners[0]))
        if np.mean([q[2] for q in corners]) < -0.02:
            continue                                                    # under the ground, never seen
        glints = look["glint"] is not None and n[2] > -0.2 and rng.uniform() < GLINTS
        colour = look["glint"] if glints else look["body"][rng.integers(len(look["body"]))]
        w.flat(corners, paint(colour, part), {}, u=np.cross(n, (0.0, 0.0, 1.0)) if abs(n[2]) < 0.95 else None, outward=n)
    return pts


def ore(spec):
    """The clump `spec` and what the metal node needs of it: how far it reaches from its middle, and how tall."""
    rng = np.random.default_rng(spec["seed"] * 13 + 5)
    w = Work()
    golden = np.pi * (3.0 - np.sqrt(5.0))
    reach, tall = 0.0, 0.0
    for k in range(spec["count"]):
        size = spec["size"] * (1.0 if k == 0 else rng.uniform(0.5, 0.85))
        r = 0.0 if k == 0 else spec["spread"] * np.sqrt((k + 0.3) / spec["count"]) * rng.uniform(0.75, 1.0)
        a = k * golden + rng.uniform(-0.4, 0.4)
        at = np.array([np.cos(a) * r, np.sin(a) * r, 0.0])
        radii = (size * rng.uniform(0.85, 1.15), size * rng.uniform(0.6, 0.9), size * rng.uniform(0.95, 1.3))
        pts = nugget(w, at, radii, rng.uniform(0.0, 2.0 * np.pi), spec["kind"], PARTS[k % len(PARTS)], rng)
        reach = max(reach, float(np.max(np.linalg.norm(pts[:, :2], axis=1))))
        tall = max(tall, float(pts[:, 2].max()))
    return w, dict(reach=reach, tall=tall)


def stone(k):
    """Loose stone k, a dull nugget half the size of an ore's."""
    rng = np.random.default_rng(100 + k)
    w = Work()
    size = rng.uniform(0.09, 0.15)
    nugget(w, (0.0, 0.0, 0.0), (size, size * rng.uniform(0.6, 0.9), size * 0.6), rng.uniform(0.0, 6.3), "stone",
           PARTS[k % len(PARTS)], rng, points=10)
    return w
