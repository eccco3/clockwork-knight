"""Folio's forms: a figure as tubes lofted through stations and flat ribbons, each face one paint, whose alpha is
the number of the part it belongs to, and each corner knowing where it lies round and along its form in metres,
which styles/folio/ink.gdshaderinc's pen hatches along, so that its strokes wrap round a limb as an engraver's do.

A station is (centre, radii, bones): radii one number, (across, along) or (across, up, down) of a ring square to
the tube's run, whose first radius lies along `across`. A tube is cut into rings no farther apart than `step`, of
`sides` points; a station of no radius closes it in a point. The way round a ring is measured so that a whole
number of the pen's strokes go round it, which hides the seam where round meets round; it lies along `across`.
Points are metres in Blender's space: +X the figure's left, -Y forward, +Z up.
"""
import numpy as np

# The pen as styles/folio/ink.gdshaderinc has it: metres between strokes and their slant.
PITCH, SLANT = 0.03, 0.9
ROUND = PITCH / np.sin(SLANT)


def srgb(colour):
    c = np.asarray(colour, dtype=np.float64)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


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
        self.pts, self.holds, self.faces, self.uvs, self.colours = [], [], [], [], []

    def _point(self, p, hold):
        self.pts.append(np.asarray(p, dtype=np.float64))
        self.holds.append(hold)
        return len(self.pts) - 1

    def _face(self, corners, uvs, colour, inside):
        kept = [k for k, c in enumerate(corners) if c != corners[k - 1]]
        corners, uvs = [corners[k] for k in kept], [uvs[k] for k in kept]
        if len(corners) < 3:
            return
        p = np.array([self.pts[c] for c in corners])
        normal = np.cross(p[1] - p[0], p[2] - p[0]) + np.cross(p[-1] - p[-2], p[0] - p[-2])
        if np.linalg.norm(normal) < 1e-14:
            return
        outward = np.dot(normal, p.mean(0) - inside) > 0.0
        self.faces.append(corners if outward else corners[::-1])
        self.uvs.append(uvs if outward else uvs[::-1])
        self.colours.append(np.asarray(colour, dtype=np.float64))

    def tube(self, stations, colour, sides, step, across=(1.0, 0.0, 0.0), phase=0.5, flat=None):
        """Lofts a tube through `stations` and returns where its skin lies. `colour` is one paint (r, g, b, part) or
        is called with (t, turn, where) at a face's middle. A tube whose end faces the eye, as an eye does, has its
        strokes laid straight across the plane of the two axes `flat` instead, lest they whorl round its pole."""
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
                ring, round_ = [self._point(centre, hold)] * sides, ROUND
            else:
                ring = []
                for s in range(sides):
                    _, (x, y), _, _ = tube.offset(t, (s + phase) / sides)
                    ring.append(self._point(centre + x * u + y * v, hold))
                girth = sum(np.linalg.norm(self.pts[ring[s]] - self.pts[ring[s - 1]]) for s in range(sides))
                round_ = max(1.0, np.round(girth / ROUND)) * ROUND
            rings.append((t, centre, ring, round_, along))
        for (t0, c0, lower, r0, a0), (t1, c1, upper, r1, a1) in zip(rings[:-1], rings[1:]):
            for s in range(sides):
                n = (s + 1) % sides
                turn0, turn1 = (s + phase) / sides, (s + 1 + phase) / sides
                where = np.mean([self.pts[c] for c in (lower[s], lower[n], upper[n], upper[s])], axis=0)
                shade = colour(0.5 * (t0 + t1), ((s + 0.5 + phase) / sides) % 1.0, where) if callable(colour) else colour
                corners = [lower[s], lower[n], upper[n], upper[s]]
                uvs = [(turn0 * r0, a0), (turn1 * r0, a0), (turn1 * r1, a1), (turn0 * r1, a1)] if flat is None else \
                    [(np.dot(self.pts[c], flat[0]), np.dot(self.pts[c], flat[1])) for c in corners]
                self._face(corners, uvs, shade, 0.5 * (c0 + c1))
        return tube

    def strip(self, near, far, colour, holds, inside):
        """A ribbon between two lines of as many points, facing away from `inside`."""
        self.sheet([near, far], colour, holds, inside)

    def sheet(self, lines, colour, holds, inside):
        """A ribbon through lines of as many points, each beside the one before, facing away from `inside`."""
        lines = np.asarray(lines, dtype=np.float64)
        holds = holds if isinstance(holds, list) else [holds] * lines.shape[1]
        along = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(lines[0], axis=0), axis=1))])
        across = np.concatenate([np.zeros((1, lines.shape[1])), np.cumsum(np.linalg.norm(np.diff(lines, axis=0), axis=2), axis=0)])
        ids = [[self._point(p, h) for p, h in zip(line, holds)] for line in lines]
        for j in range(len(lines) - 1):
            for k in range(lines.shape[1] - 1):
                self._face([ids[j][k], ids[j][k + 1], ids[j + 1][k + 1], ids[j + 1][k]],
                           [(across[j, k], along[k]), (across[j, k + 1], along[k + 1]), (across[j + 1, k + 1], along[k + 1]),
                            (across[j + 1, k], along[k])], colour, inside)

    def add(self, other):
        base = len(self.pts)
        self.pts += other.pts
        self.holds += other.holds
        self.faces += [[base + c for c in face] for face in other.faces]
        self.uvs += other.uvs
        self.colours += other.colours

    def scaled(self, by, about):
        """This form `by` times its size about the point `about`."""
        self.pts = [about + (p - about) * by for p in self.pts]
        self.uvs = [[(u * by, v * by) for u, v in face] for face in self.uvs]
        return self

    def mirrored(self):
        """This form on the figure's other side."""
        swap = lambda hold: {(b[:-2] + ("_r" if b.endswith("_l") else "_l")) if b[-2:] in ("_l", "_r") else b: w
                             for b, w in hold.items()}
        other = Form()
        other.pts = [p * (-1.0, 1.0, 1.0) for p in self.pts]
        other.holds = [swap(hold) for hold in self.holds]
        other.faces = [face[::-1] for face in self.faces]
        other.uvs = [face[::-1] for face in self.uvs]
        other.colours = list(self.colours)
        return other
