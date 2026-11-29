"""Facets cut by hand: a figure as triangles, each one flat colour, each corner held by bones.

A Cut gathers triangles from rings of points: loft() joins ring to ring, spike() draws a ring to a tip. Every
triangle is turned to face away from the middle of what it was cut from, and carries the coarsest detail level
that still shows it. Points are metres in Blender's space: +X the figure's left, -Y forward, +Z up.
"""
import numpy as np

LEVELS = 4


def srgb(colour):
    c = np.asarray(colour, dtype=np.float64)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def ring(z, half, lean=None):
    """A ring symmetric about X=0 at height `z` (one height, or one for each point of the half) from its left
    half, front to back: (x, y) pairs whose first and last lie on the middle."""
    zs = np.broadcast_to(np.asarray(z, dtype=np.float64), (len(half),))
    left = [(x, y, h) for (x, y), h in zip(half, zs)]
    pts = np.array(left + [(-x, y, h) for x, y, h in left[-2:0:-1]], dtype=np.float64)
    return np.array([lean(p) for p in pts]) if lean else pts


def ngon(centre, axis, ahead, radii, sides, phase=0.0):
    """A ring of `sides` points about `centre`, square to `axis`, its first point turned `phase` of a side from
    `ahead`; `radii` are its half widths along `ahead` and across it."""
    axis = np.asarray(axis, dtype=np.float64) / np.linalg.norm(axis)
    u = np.asarray(ahead, dtype=np.float64) - np.dot(ahead, axis) * axis
    u /= np.linalg.norm(u)
    v = np.cross(axis, u)
    a = (np.arange(sides) + phase) * 2.0 * np.pi / sides
    r = np.broadcast_to(np.asarray(radii, dtype=np.float64), (2,))
    return np.asarray(centre) + np.outer(np.cos(a) * r[0], u) + np.outer(np.sin(a) * r[1], v)


class Cut:
    def __init__(self):
        self.pts, self.colours, self.holds, self.levels = [], [], [], []

    def tri(self, pts, colour, holds, inside, level=LEVELS - 1):
        pts = np.asarray(pts, dtype=np.float64)
        normal = np.cross(pts[1] - pts[0], pts[2] - pts[0])
        if np.linalg.norm(normal) < 1e-12:
            return
        order = [0, 1, 2] if np.dot(normal, pts.mean(0) - inside) > 0 else [0, 2, 1]
        self.pts.append(pts[order])
        self.colours.append(np.asarray(colour, dtype=np.float64))
        self.holds.append([holds[k] for k in order])
        self.levels.append(level)

    def loft(self, rings, colours, holds, level=LEVELS - 1, caps=(None, None)):
        """Joins each ring to the next. A ring of one point is an apex. `colours` gives a band's colour, or is
        called with (band, side) for it; `holds` gives each ring's bones, or each point's. A cap closes an end
        ring in its colour."""
        rings = [np.atleast_2d(np.asarray(r, dtype=np.float64)) for r in rings]
        middles = [r.mean(0) for r in rings]
        held = [h if isinstance(h, list) else [h] * len(r) for h, r in zip(holds, rings)]
        for b, (lower, upper) in enumerate(zip(rings[:-1], rings[1:])):
            inside = 0.5 * (middles[b] + middles[b + 1])
            n = max(len(lower), len(upper))
            for s in range(n):
                colour = colours(b, s) if callable(colours) else colours[b] if isinstance(colours, list) else colours
                t = (s + 1) % n
                a0, a1 = (lower[s % len(lower)], held[b][s % len(lower)]), (lower[t % len(lower)], held[b][t % len(lower)])
                b0, b1 = (upper[s % len(upper)], held[b + 1][s % len(upper)]), (upper[t % len(upper)], held[b + 1][t % len(upper)])
                if len(lower) == 1:
                    faces = [(a0, b0, b1)]
                elif len(upper) == 1:
                    faces = [(a0, a1, b0)]
                elif np.linalg.norm(a0[0] - b1[0]) <= np.linalg.norm(a1[0] - b0[0]):
                    faces = [(a0, a1, b1), (a0, b1, b0)]
                else:
                    faces = [(a0, a1, b0), (a1, b1, b0)]
                for face in faces:
                    self.tri([p for p, _ in face], colour, [h for _, h in face], inside, level)
        for end, cap in zip((0, -1), caps):
            if cap is None or len(rings[end]) < 3:
                continue
            inside = middles[1 if end == 0 else -2]
            middle, hold = middles[end], _mean_hold(held[end])
            n = len(rings[end])
            for s in range(n):
                t = (s + 1) % n
                self.tri([rings[end][s], rings[end][t], middle], cap, [held[end][s], held[end][t], hold], inside, level)

    def spike(self, base, tip, colours, holds, tip_hold=None, level=LEVELS - 1, cap=None):
        base = np.asarray(base, dtype=np.float64)
        self.loft([base, [tip]], colours, [holds, tip_hold or (holds if not isinstance(holds, list) else holds[0])], level,
                  caps=(cap, None))

    def add(self, other):
        for name in ("pts", "colours", "holds", "levels"):
            getattr(self, name).extend(getattr(other, name))

    def scaled(self, by, about):
        """This cut `by` times its size about the point `about`."""
        self.pts = [about + (pts - about) * by for pts in self.pts]
        return self

    def mirrored(self):
        """This cut on the figure's other side."""
        other = Cut()
        swap = lambda hold: {(b[:-2] + ("_r" if b.endswith("_l") else "_l")) if b[-2:] in ("_l", "_r") else b: w
                             for b, w in hold.items()}
        for pts, colour, holds, level in zip(self.pts, self.colours, self.holds, self.levels):
            other.pts.append((pts * (-1.0, 1.0, 1.0))[[0, 2, 1]])
            other.colours.append(colour)
            other.holds.append([swap(holds[k]) for k in (0, 2, 1)])
            other.levels.append(level)
        return other

    def tinted(self, deep, deepen, jitter, seed=7):
        """Each facet's colour as it is cut: turned toward `deep` as it faces the ground, and a little lighter or
        darker than its neighbours, so that every plane reads even in flat light."""
        rng = np.random.default_rng(seed)
        out = []
        for pts, colour in zip(self.pts, self.colours):
            normal = np.cross(pts[1] - pts[0], pts[2] - pts[0])
            down = 0.5 - 0.5 * normal[2] / np.linalg.norm(normal)
            c = colour + (np.asarray(deep) - colour) * deepen * down ** 1.5
            out.append(np.clip(c * (1.0 + jitter * rng.uniform(-1.0, 1.0)), 0.0, 1.0))
        return out

    def mesh(self, level, colours):
        """The triangles of detail level `level`, points that share a place and their bones welded: points,
        faces, a colour for each face's corners, and each point's bones."""
        index, pts, holds, faces, cols = {}, [], [], [], []
        for tri, colour, held, shown in zip(self.pts, colours, self.holds, self.levels):
            if shown < level:
                continue
            face = []
            for p, hold in zip(tri, held):
                key = (tuple(np.round(p, 5)), tuple(sorted(hold.items())))
                if key not in index:
                    index[key] = len(pts)
                    pts.append(p)
                    holds.append(hold)
                face.append(index[key])
            faces.append(face)
            cols.append(colour)
        return np.array(pts), faces, np.array(cols), holds


def _mean_hold(holds):
    out = {}
    for hold in holds:
        for bone, w in hold.items():
            out[bone] = out.get(bone, 0.0) + w / len(holds)
    return out
