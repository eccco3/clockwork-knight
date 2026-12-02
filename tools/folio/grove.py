"""Folio's grove: the lumber node's round trees, close kin of the distant ones styles/folio.gd draws, stood in a tight
clump, their crowns drawn in to columns and ovals so that each still shows. Each is a trunk flaring into roots, limbs
reaching up into its crown, and the crown's lobes, each lobe a lumpy ball scalloped with smaller ones, every scallop
its own part so that the lens inks it round (styles/folio/figure.gdshader). Normals lean out from the crown's middle,
so light and shade sweep across the whole crown in two flat tones.

A tree is FORMS[form] of styles/folio.gd, its lobes, trunk and green, made `tall` metres high, its crown `wide` of
that broad, on a trunk `girth` of it thick. `lod` is the detail level, 0 the finest. A lumberyard fells a tree CUT
metres up its trunk: `piece` makes the whole tree, the stump the felling leaves, sawn flat on top, or all that falls,
sawn flat at its foot, each sawn face showing its rings. Points are metres in Blender's space, +Z up, the ground at
z = 0 under the trunk's middle; the roots sink below it, so the tree stands on a slope.
"""
import numpy as np
from sculpt.num import noise3
from .carpentry import paint, ROUND, unit, Y

BARK = (0.48, 0.38, 0.30)                      # styles/folio.gd's TRUNK
SAWN, RING = (0.86, 0.74, 0.55), (0.74, 0.60, 0.42)
BARK_PART, SAWN_PART, CROWN_PART, SCALLOP_PARTS = 1, 3, 6, (7, 8, 9, 10)
CROWN_FLOOR = 2.5                              # no crown hangs lower than this, so she walks under them
SINK = 0.45                                    # how far the roots go below the ground
CUT = 0.32                                     # how high up its trunk a lumberyard fells a tree
PIECES = ("whole", "stump", "felled")

# styles/folio.gd's FORMS, in its units (one metre tall, Godot's +Y up): each lobe's middle and half width and height,
# the trunk's height and the leaves' green.
FORMS = [
    dict(lobes=[((0.0, 0.62, 0.0), (0.36, 0.34))], trunk=0.4, green=(0.50, 0.58, 0.42)),
    dict(lobes=[((0.0, 0.6, 0.0), (0.19, 0.4))], trunk=0.32, green=(0.45, 0.54, 0.40)),
    dict(lobes=[((0.0, 0.52, 0.0), (0.31, 0.26)), ((-0.23, 0.46, 0.06), (0.19, 0.16)), ((0.22, 0.48, -0.07), (0.21, 0.18)),
                ((0.04, 0.68, 0.08), (0.21, 0.16))], trunk=0.34, green=(0.53, 0.60, 0.40)),
    dict(lobes=[((0.0, 0.5, 0.0), (0.31, 0.29)), ((0.08, 0.74, -0.04), (0.2, 0.2))], trunk=0.3, green=(0.48, 0.57, 0.45)),
    dict(lobes=[((0.0, 0.79, 0.0), (0.21, 0.2))], trunk=0.64, green=(0.55, 0.61, 0.44)),
]

# The grove's six, the first in the middle and five round it (scripts/lumber_node.gd's STANDS): which form, how tall
# and how broad, how thick its trunk, the seed of its lumps and the way its trunk leans, out along +X, which the node
# turns away from the clump's middle.
TREES = [
    dict(form=1, tall=7.4, wide=0.5, girth=0.024, seed=1, lean=(0.12, 0.06)),
    dict(form=0, tall=5.2, wide=0.62, girth=0.026, seed=2, lean=(0.30, 0.0)),
    dict(form=3, tall=6.2, wide=0.5, girth=0.025, seed=3, lean=(0.25, 0.05)),
    dict(form=4, tall=5.6, wide=0.78, girth=0.024, seed=4, lean=(0.30, -0.05)),
    dict(form=1, tall=6.5, wide=0.5, girth=0.024, seed=5, lean=(0.22, 0.0)),
    dict(form=2, tall=5.8, wide=0.4, girth=0.026, seed=6, lean=(0.28, 0.05), mirror=True),
]


class Mesh:
    """Points with their normals, and faces with each corner's UV and the face's paint."""

    def __init__(self):
        self.pts, self.normals, self.faces, self.uvs, self.paints = [], [], [], [], []

    def point(self, p, n):
        self.pts.append(np.asarray(p, dtype=np.float64))
        self.normals.append(unit(n))
        return len(self.pts) - 1

    def grid(self, rows, normals, colour, along, closed_ends=(False, False)):
        """Quads between rows of points that go round a form, the first and last rows single points if
        `closed_ends`. Strokes go round in whole numbers, so the seam hides, and along it by `along` metres."""
        ids = [[self.point(p, n) for p, n in zip(row, ns)] for row, ns in zip(rows, normals)]
        rounds = []
        for row in rows:
            girth = sum(np.linalg.norm(row[s] - row[s - 1]) for s in range(len(row))) if len(row) > 1 else 0.0
            rounds.append(max(1.0, np.round(girth / ROUND)) * ROUND)
        for k in range(len(rows) - 1):
            lo, hi = ids[k], ids[k + 1]
            count = max(len(lo), len(hi))
            for s in range(count):
                t0, t1 = s / count, (s + 1) / count
                if len(lo) == 1:
                    face = [lo[0], hi[(s + 1) % count], hi[s]]
                    uv = [(0.5 * (t0 + t1) * rounds[k + 1], along[k]), (t1 * rounds[k + 1], along[k + 1]),
                          (t0 * rounds[k + 1], along[k + 1])]
                elif len(hi) == 1:
                    face = [lo[s], lo[(s + 1) % count], hi[0]]
                    uv = [(t0 * rounds[k], along[k]), (t1 * rounds[k], along[k]), (0.5 * (t0 + t1) * rounds[k], along[k + 1])]
                else:
                    face = [lo[s], lo[(s + 1) % count], hi[(s + 1) % count], hi[s]]
                    uv = [(t0 * rounds[k], along[k]), (t1 * rounds[k], along[k]), (t1 * rounds[k + 1], along[k + 1]),
                          (t0 * rounds[k + 1], along[k + 1])]
                self.faces.append(face)
                self.uvs.append(uv)
                self.paints.append(colour)

    def sawn(self, ring, way, bands):
        """A sawn face across the end of a round form, its edge the points of `ring`, facing `way`: rings of
        sapwood and heartwood in turn, `bands` of them, in to a point at the middle."""
        centre = np.mean(ring, axis=0)
        ring = list(ring) if np.dot(np.cross(ring[1] - ring[0], centre - ring[0]), way) > 0.0 else list(ring)[::-1]
        shares = np.linspace(1.0, 0.0, bands + 1)
        for k, (a, b) in enumerate(zip(shares[:-1], shares[1:])):
            rows = [[centre + (p - centre) * a for p in ring], [centre + (p - centre) * b for p in ring] if b > 0.0 else [centre]]
            reach = np.linalg.norm(ring[0] - centre)
            self.grid(rows, [[way] * len(r) for r in rows], paint(SAWN if k % 2 == 0 else RING, SAWN_PART),
                      [(1.0 - a) * reach, (1.0 - b) * reach])

    def triangles(self):
        return sum(len(f) - 2 for f in self.faces)


def tube(mesh, path, radius, sides, colour, end="round", start=None):
    """A round limb through the points of `path`, `radius(k, turn)` thick at its k-th point. Its far end closes
    round, or `end` "open" leaves it open, or "sawn" cuts it flat; `start` "sawn" cuts its near end flat. The way
    round each ring starts from +Y laid square to the path, carried along so that it never twists."""
    path = [np.asarray(p, dtype=np.float64) for p in path]
    ways = [unit(path[min(k + 1, len(path) - 1)] - path[max(k - 1, 0)]) for k in range(len(path))]
    side = unit(Y - (Y @ ways[0]) * ways[0])
    rows, normals, along, run = [], [], [], 0.0
    for k, (p, way) in enumerate(zip(path, ways)):
        side = unit(side - (side @ way) * way)                 # carried along, so it never twists
        up = np.cross(way, side)
        turns = (np.arange(sides) + 0.5) / sides * 2.0 * np.pi
        outs = [np.cos(a) * side + np.sin(a) * up for a in turns]
        rows.append([p + radius(k, a) * o for a, o in zip(turns, outs)])
        normals.append(outs)
        run += np.linalg.norm(p - path[k - 1]) if k else 0.0
        along.append(run)
    ends = rows[0], rows[-1]
    if end == "round":
        rows.append([path[-1] + ways[-1] * radius(len(path) - 1, 0.0) * 0.5])
        normals.append([ways[-1]])
        along.append(run + radius(len(path) - 1, 0.0) * 0.5)
    mesh.grid(rows, normals, colour, along)
    if end == "sawn":
        mesh.sawn(ends[1], ways[-1], 5)
    if start == "sawn":
        mesh.sawn(ends[0], -ways[0], 5)


def lobe(mesh, centre, radii, sides, rings, colour, seed, middle, lumps=0.12, flat=0.75):
    """A lumpy ball about `centre`, `radii` (across, across, up), flatter underneath by `flat`. Its normals lean
    out from the crown's `middle` as much as from its own."""
    centre, radii = np.asarray(centre, dtype=np.float64), np.asarray(radii, dtype=np.float64)
    rows, normals, along = [], [], []
    run, before = 0.0, None
    for r in range(rings + 1):
        up = np.pi * (1.0 - r / rings)                       # from the bottom pole to the top
        count = 1 if r in (0, rings) else sides
        row, ns = [], []
        for s in range(count):
            a = (s + 0.5) / count * 2.0 * np.pi
            way = np.array([np.sin(up) * np.cos(a), np.sin(up) * np.sin(a), np.cos(up)])
            bulge = 1.0 + lumps * (noise3((way * 1.7 + seed * 3.1)[None, :])[0] - 0.5) * 2.0
            p = centre + way * radii * bulge * np.array([1.0, 1.0, flat if way[2] < 0.0 else 1.0])
            row.append(p)
            own = unit(way / np.maximum(radii, 1e-6))
            ns.append(unit(own + unit(p - middle)))
        rows.append(row)
        normals.append(ns)
        run += np.linalg.norm(row[0] - before) if before is not None else 0.0
        before = row[0]
        along.append(run)
    mesh.grid(rows, normals, colour, along)


def _inside(p, lobes, own):
    """Whether `p` lies well inside a lobe other than `own`."""
    for k, (c, r) in enumerate(lobes):
        if k != own and np.sum(((p - c) / r) ** 2) < 0.8:
            return True
    return False


def tree(spec, lod, piece="whole"):
    """The mesh of the tree `spec`, or of the `piece` of it a felling makes, at detail level `lod`, and what the
    lumberyard needs to know of it: its trunk's widest radius a metre up, its height, where on its trunk it is
    felled (`cut`), and the reach and half width of all that falls."""
    form = FORMS[spec["form"]]
    tall, wide = spec["tall"], spec["tall"] * spec["wide"]
    rng = np.random.default_rng(spec["seed"])
    flip = -1.0 if spec.get("mirror") else 1.0
    lobes = [(np.array([flip * c[0] * wide, -c[2] * wide, c[1] * tall]), np.array([s[0] * wide, s[0] * wide, s[1] * tall]))
             for c, s in form["lobes"]]
    lift = max(0.0, CROWN_FLOOR - min(c[2] - r[2] * 0.75 for c, r in lobes))
    lobes = [(c + np.array([0.0, 0.0, lift]), r) for c, r in lobes]
    middle = np.mean([c for c, _ in lobes], axis=0)
    green = np.asarray(form["green"])
    fine = lod == 0
    mesh = Mesh()

    # the trunk, leaning as `lean` has it, flaring into roots below
    top = lobes[0][0]
    base = np.array([0.0, 0.0, -SINK])
    bend = np.array([spec["lean"][0], spec["lean"][1], 0.0])
    r0 = spec.get("girth", 0.03) * tall
    count = 14 if fine else 7
    trunk_at = lambda t: base + (top - base) * t + bend * np.sin(np.pi * t)
    path = [trunk_at(t) for t in (np.linspace(0.0, 1.0, count) ** 1.35)]
    roots, twist = 5, rng.uniform(0.0, 2.0 * np.pi)
    sawn = (CUT + SINK) / (top[2] + SINK)                  # the share of the way up its trunk it is felled at

    def thick(z, a):
        t = (z + SINK) / (top[2] + SINK)
        r = r0 * (1.0 - 0.55 * t)
        flare = np.exp(-max(z, 0.0) / 0.45) * (0.35 + 0.45 * max(0.0, np.cos(roots * a + twist)) ** 2)
        return r * (1.0 + flare)

    sides = 14 if fine else 7
    if piece == "stump":
        below = [trunk_at(t) for t in np.linspace(0.0, sawn, 4 if fine else 3)]
        tube(mesh, below, lambda k, a: thick(below[k][2], a), sides, paint(BARK, BARK_PART), end="sawn")
    else:
        trunk = path if piece == "whole" else [trunk_at(sawn)] + [p for p in path if p[2] > CUT + 0.15]
        tube(mesh, trunk, lambda k, a: thick(trunk[k][2], a), sides, paint(BARK, BARK_PART),
             start="sawn" if piece == "felled" else None)

    # limbs from the trunk up into each lobe, and two more into a lone lobe, so its underside shows them fork
    ends = [c - np.array([0.0, 0.0, 0.35 * r[2]]) for c, r in lobes[1:]]
    if len(lobes) == 1:
        c, r = lobes[0]
        for k in range(3):
            a = twist + k * 2.0 * np.pi / 3.0
            ends.append(c + np.array([np.cos(a) * 0.45 * r[0], np.sin(a) * 0.45 * r[1], -0.2 * r[2]]))
    fork = path[int(count * 0.6)]
    if piece != "stump":
        for end in ends:
            reach = np.linalg.norm(end - fork)
            limb = [fork + (end - fork) * t + np.array([0.0, 0.0, 0.15 * reach * np.sin(np.pi * t)]) for t in np.linspace(0.0, 1.0, 5)]
            girth = r0 * 0.5
            tube(mesh, limb, lambda k, a: girth * (1.0 - 0.13 * k), 8 if fine else 5, paint(BARK, BARK_PART))

    # the crown: each lobe and the scallops on it, each scallop's part differing from those it touches; a scallop
    # is as big as its lobe is broad, so a tall narrow crown is lumped all the way up
    rings = (20, 12) if fine else (10, 6)
    if piece != "stump":
        for k, (c, r) in enumerate(lobes):
            lobe(mesh, c, r, rings[0], rings[1], paint(green, CROWN_PART), spec["seed"] * 7 + k, middle)
    scallops = []
    golden = np.pi * (3.0 - np.sqrt(5.0))
    for k, (c, r) in enumerate(lobes):
        many = int(round(5 + 5.5 * (r[0] + r[2]) / 2.0))
        for j in range(many):
            z = 1.0 - (j + 0.5) / many * 1.3                    # from the top down to a little under the middle
            if z < -0.45:
                continue
            a = j * golden + rng.uniform(-0.3, 0.3)
            way = np.array([np.sqrt(max(0.0, 1.0 - z * z)) * np.cos(a), np.sqrt(max(0.0, 1.0 - z * z)) * np.sin(a), z])
            at = c + way * r * 0.8
            if _inside(at, lobes, k):
                continue
            size = 0.42 * min(np.mean(r), 1.25 * r[0]) * rng.uniform(0.75, 1.15)
            scallops.append((at, np.array([size, size, size * 0.85])))
    parts = []
    for j, (at, size) in enumerate(scallops):
        touching = {parts[i] for i in range(j) if np.linalg.norm(at - scallops[i][0]) < (size[0] + scallops[i][1][0]) * 1.05}
        parts.append(next((p for p in SCALLOP_PARTS if p not in touching), SCALLOP_PARTS[j % len(SCALLOP_PARTS)]))
        shade = np.clip(green * rng.uniform(0.95, 1.06) + rng.uniform(-0.015, 0.015, 3), 0.0, 1.0)
        if piece != "stump":
            lobe(mesh, at, size, 16 if fine else 8, 9 if fine else 5, paint(shade, parts[-1]), spec["seed"] * 31 + j, middle,
                 lumps=0.08)
    at_knee = int(np.searchsorted([p[2] for p in path], 1.0))
    trunk_r = max(thick(path[at_knee][2], a) for a in np.linspace(0.0, 2.0 * np.pi, 24))
    cut = trunk_at(sawn)
    crown = max(np.linalg.norm((c - cut)[:2]) + r[0] for c, r in lobes)
    return mesh, dict(trunk=float(trunk_r), tall=float(tall + lift), cut=[float(v) for v in cut],
                      reach=float(max(np.linalg.norm(c - cut) + r[2] for c, r in lobes)), crown=float(crown))
