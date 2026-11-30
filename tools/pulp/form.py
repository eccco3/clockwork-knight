"""Chunky forms printed in flat colours: a figure as tubes drawn through stations, each face one paint, each point
held by bones and knowing where it lies in its own form.

A paint is (r, g, b, a, part): its colour, its alpha (below 1 it glows by itself) and which of a figure's paints
one figure may vary from the next, its part: 0.75 its skin, 0.5 its cloth, 1 neither (styles/pulp/figure.gdshader).

A station is (centre, radii, bones): radii one number, (across, along) or (across, up, down) of a ring square to
the tube's run, whose first radius lies along `across`. A tube is cut into rings no farther apart than `step`, of
`sides` points; a station of no radius closes it in a point. Every point keeps its place in the tube's grain
space, metres across it twice and along it, which the style's shader lays its noise in. Points are metres in
Blender's space: +X the figure's left, -Y forward, +Z up.
"""
import numpy as np

SKIN, CLOTH, OTHER = 0.75, 0.5, 1.0


def srgb(colour):
    c = np.asarray(colour, dtype=np.float64)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def paint(colour, glows=False, part=OTHER):
    return np.concatenate([srgb(colour), [0.0 if glows else 1.0, part]])


def _unit(v):
    return v / np.linalg.norm(v)


def _through(rows, t):
    """A smooth curve through `rows` at `t`, which counts them from 0."""
    n = len(rows)
    i = int(min(np.floor(t), n - 2))
    f = t - i
    a, b, c, d = rows[max(i - 1, 0)], rows[i], rows[i + 1], rows[min(i + 2, n - 1)]
    return 0.5 * (2.0 * b + (c - a) * f + (2.0 * a - 5.0 * b + 4.0 * c - d) * f * f + (3.0 * b - a - 3.0 * c + d) * f ** 3)


def _radii(r):
    r = np.atleast_1d(np.asarray(r, dtype=np.float64))
    return np.array([r[0], r[min(1, len(r) - 1)], r[-1]])


class Tube:
    """Where a tube's skin lies: at(t, turn) for station `t` and `turn` of the way round from `across`."""

    def __init__(self, stations, across):
        self.centres = np.array([s[0] for s in stations], dtype=np.float64)
        self.radii = np.array([_radii(s[1]) for s in stations])
        self.holds = [s[2] for s in stations]
        self.across = np.asarray(across, dtype=np.float64)

    def frame(self, t):
        last = len(self.centres) - 1
        centre = _through(self.centres, t)
        run = _unit(_through(self.centres, min(t + 0.02, last)) - _through(self.centres, max(t - 0.02, 0.0)))
        u = _unit(self.across - np.dot(self.across, run) * run)
        r = self.radii[int(t)] if t == int(t) else np.maximum(_through(self.radii, t), 0.0)
        return centre, u, np.cross(run, u), r

    def offset(self, t, turn):
        centre, u, v, r = self.frame(t)
        a = turn * 2.0 * np.pi
        return centre, np.array((np.cos(a) * r[0], np.sin(a) * (r[1] if np.sin(a) >= 0.0 else r[2]))), u, v

    def at(self, t, turn, lifted=0.0):
        centre, (x, y), u, v = self.offset(t, turn)
        out = x * u + y * v
        return centre + out + (_unit(out) * lifted if lifted else 0.0)

    def out(self, t, turn):
        centre, (x, y), u, v = self.offset(t, turn)
        return _unit(x * u + y * v)

    def hold(self, t):
        i = int(min(np.floor(t), len(self.holds) - 2))
        f = t - i
        mixed = {}
        for hold, share in ((self.holds[i], 1.0 - f), (self.holds[i + 1], f)):
            for bone, w in hold.items():
                mixed[bone] = mixed.get(bone, 0.0) + w * share
        mixed = {bone: w for bone, w in mixed.items() if w > 0.02}
        total = sum(mixed.values())
        return {bone: w / total for bone, w in mixed.items()}


class Form:
    def __init__(self):
        self.pts, self.grain, self.holds, self.faces, self.paints = [], [], [], [], []

    def _point(self, p, grain, hold):
        self.pts.append(np.asarray(p, dtype=np.float64))
        self.grain.append(np.asarray(grain, dtype=np.float64))
        self.holds.append(hold)
        return len(self.pts) - 1

    def _face(self, corners, colour, inside):
        corners = [c for k, c in enumerate(corners) if c != corners[k - 1]]
        if len(corners) < 3:
            return
        p = np.array([self.pts[c] for c in corners])
        normal = np.cross(p[1] - p[0], p[2] - p[0]) + np.cross(p[-1] - p[-2], p[0] - p[-2])
        if np.linalg.norm(normal) < 1e-14:
            return
        self.faces.append(corners if np.dot(normal, p.mean(0) - inside) > 0.0 else corners[::-1])
        self.paints.append(np.asarray(colour, dtype=np.float64))

    def tube(self, stations, colour, sides, step, across=(1.0, 0.0, 0.0), seed=0.0, phase=0.5):
        """Lofts a tube through `stations` and returns where its skin lies. `colour` is one paint or is called
        with (t, turn) at a face's middle; `seed` sets its noise apart from other forms'."""
        tube = Tube(stations, across)
        ts = [0.0]
        for k in range(len(stations) - 1):
            n = max(1, int(np.ceil(np.linalg.norm(tube.centres[k + 1] - tube.centres[k]) / step)))
            ts += [k + (m + 1) / n for m in range(n)]
        rings, along, before = [], 0.0, tube.centres[0]
        for t in ts:
            centre, u, v, r = tube.frame(t)
            along += np.linalg.norm(centre - before)
            before = centre
            hold = tube.hold(t)
            if r.max() < 1e-6:
                ring = [self._point(centre, (seed, 0.0, along), hold)] * sides
            else:
                ring = []
                for s in range(sides):
                    _, (x, y), _, _ = tube.offset(t, (s + phase) / sides)
                    ring.append(self._point(centre + x * u + y * v, (x + seed, y, along), hold))
            rings.append((t, centre, ring))
        for (t0, c0, lower), (t1, c1, upper) in zip(rings[:-1], rings[1:]):
            for s in range(sides):
                n = (s + 1) % sides
                shade = colour(0.5 * (t0 + t1), ((s + 0.5 + phase) / sides) % 1.0) if callable(colour) else colour
                self._face([lower[s], lower[n], upper[n], upper[s]], shade, 0.5 * (c0 + c1))
        return tube

    def strip(self, near, far, colour, holds, inside, seed=0.0):
        """A ribbon between two lines of as many points, facing away from `inside`."""
        holds = holds if isinstance(holds, list) else [holds] * len(near)
        along = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(np.asarray(near), axis=0), axis=1))])
        wide = float(np.mean(np.linalg.norm(np.asarray(far) - np.asarray(near), axis=1)))
        a = [self._point(p, (seed, 0.0, d), h) for p, d, h in zip(near, along, holds)]
        b = [self._point(p, (seed + wide, 0.0, d), h) for p, d, h in zip(far, along, holds)]
        for k in range(len(a) - 1):
            self._face([a[k], a[k + 1], b[k + 1], b[k]], colour, inside)

    def add(self, other):
        base = len(self.pts)
        self.pts += other.pts
        self.grain += other.grain
        self.holds += other.holds
        self.faces += [[base + c for c in face] for face in other.faces]
        self.paints += other.paints

    def scaled(self, by, about):
        """This form `by` times its size about the point `about`."""
        self.pts = [about + (p - about) * by for p in self.pts]
        self.grain = [g * by for g in self.grain]
        return self

    def mirrored(self):
        """This form on the figure's other side."""
        swap = lambda hold: {(b[:-2] + ("_r" if b.endswith("_l") else "_l")) if b[-2:] in ("_l", "_r") else b: w
                             for b, w in hold.items()}
        other = Form()
        other.pts = [p * (-1.0, 1.0, 1.0) for p in self.pts]
        other.grain = [g * (-1.0, 1.0, 1.0) for g in self.grain]
        other.holds = [swap(hold) for hold in self.holds]
        other.faces = [face[::-1] for face in self.faces]
        other.paints = list(self.paints)
        return other
