"""Folio's forms: a figure as lofts and flat ribbons, each face one paint, whose alpha is the number of the part it
belongs to, and each corner knowing where it lies round and along its form in metres, which
styles/folio/ink.gdshaderinc's pen hatches along, so that its strokes wrap round a limb as an engraver's do.

A loft skins rings of as many points each. A tube lofts rings square to its run through stations (centre, radii,
bones): radii one number, (across, along) or (across, up, down) of a ring, whose first radius lies along `across`,
the second on the side of cross(run, across). A stack lofts level rings through rows (height, middle, radii, bones):
the middle how far behind the figure's middle the ring's centre lies, the radii (across, behind, ahead), and points
on it are found by height and angle, so that paint and straps can be laid on it. A form is cut into rings no
farther apart than `step`, of `sides` points; a ring of no radius closes it in a point. The way round a ring is
measured so that a whole number of the pen's strokes go round it, which hides the seam where round meets round.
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


def _spans(count, far, step):
    """Pairs of the stations or rows a form keeps of `count`, which `far` says how far apart they are: those half a
    step or more on from the last one kept, and the last."""
    kept = [0]
    for k in range(1, count):
        if k == count - 1 or far(kept[-1], k) >= 0.5 * step:
            kept.append(k)
    return list(zip(kept[:-1], kept[1:]))


def _mixed(holds, shares):
    mixed = {}
    for hold, share in zip(holds, shares):
        for bone, w in hold.items():
            mixed[bone] = mixed.get(bone, 0.0) + w * share
    mixed = {bone: w for bone, w in mixed.items() if w > 0.02}
    total = sum(mixed.values())
    return {bone: w / total for bone, w in mixed.items()}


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

    def hold(self, t):
        i = int(min(np.floor(t), len(self.holds) - 2))
        f = t - i
        return _mixed((self.holds[i], self.holds[i + 1]), (1.0 - f, f))

    def stations(self, step):
        """Station numbers no farther apart than `step` metres, through every station half a step on from the one
        before, and the last."""
        far = lambda a, b: max(np.linalg.norm(self.centres[b] - self.centres[a]), np.abs(self.radii[b] - self.radii[a]).max())
        ts = [0.0]
        for a, b in _spans(len(self.centres), far, step):
            n = max(1, int(np.ceil(far(a, b) / step)))
            ts += [a + (b - a) * (m + 1) / n for m in range(n)]
        return ts


class Stack:
    """Level rings through rows (height, middle, (across, behind, ahead), bones), lowest first."""

    def __init__(self, rows):
        self.heights = np.array([row[0] for row in rows], dtype=np.float64)
        self.middles = np.array([row[1] for row in rows], dtype=np.float64)
        self.radii = np.array([_radii(row[2]) for row in rows])
        self.holds = [row[3] for row in rows]

    def _row(self, z):
        return float(np.interp(z, self.heights, np.arange(len(self.heights))))

    def ring(self, z):
        """The middle and radii (across, behind, ahead) of the ring at height `z`."""
        t = self._row(z)
        if t == int(t):
            return self.middles[int(t)], self.radii[int(t)]
        return float(_through(self.middles, t)), np.maximum(_through(self.radii, t), 0.0)

    def at(self, turn, z, lifted=0.0):
        """The point `turn` of the way round from the figure's left toward its back, at height `z`, raised
        `lifted` off the skin."""
        middle, r = self.ring(z)
        a = turn * 2.0 * np.pi
        p = np.array((np.cos(a) * r[0], middle + np.sin(a) * (r[1] if np.sin(a) >= 0.0 else r[2]), z))
        if lifted:
            p = p + self.normal(turn, z) * lifted
        return p

    def normal(self, turn, z):
        e = 1e-4
        across = self.at(turn + e, z) - self.at(turn - e, z)
        up = self.at(turn, z + e) - self.at(turn, z - e)
        return _unit(np.cross(across, up))

    def turn(self, x, z, front=True):
        """The turn round the ring at height `z` that lies `x` to the figure's left, on its front or back."""
        middle, r = self.ring(z)
        a = np.arccos(np.clip(x / max(r[0], 1e-9), -1.0, 1.0))
        return (1.0 - a / (2.0 * np.pi)) if front else a / (2.0 * np.pi)

    def front(self, x, z, lifted=0.0):
        return self.at(self.turn(x, z), z, lifted)

    def back(self, x, z, lifted=0.0):
        return self.at(self.turn(x, z, False), z, lifted)

    def hold(self, z):
        t = self._row(z)
        i = int(min(np.floor(t), len(self.holds) - 2))
        return _mixed((self.holds[i], self.holds[i + 1]), (1.0 - (t - i), t - i))

    def levels(self, step):
        """Heights no farther apart than `step` metres over the skin, through every row half a step on from the
        one before, and the last."""
        far = lambda a, b: max(self.heights[b] - self.heights[a], np.abs(self.radii[b] - self.radii[a]).max())
        zs = [self.heights[0]]
        for a, b in _spans(len(self.heights), far, step):
            n = max(1, int(np.ceil(far(a, b) / step)))
            zs += [self.heights[a] + (self.heights[b] - self.heights[a]) * (m + 1) / n for m in range(n)]
        return zs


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

    def loft(self, rings, colour, holds, ts=None, phase=0.5, flat=None, inside=None):
        """Skins `rings`, each a loop of as many points round as the next or a single point that closes the loft,
        held by `holds`, one per ring. `colour` is one paint (r, g, b, part) or is called with (t, turn, where) at a
        face's middle, t counting rings from 0 or as `ts` numbers them. A loft whose end faces the eye, as an eye
        does, has its strokes laid straight across the plane of the two axes `flat` instead, lest they whorl round
        its pole. Its faces face away from the middle of their two rings, or from `inside` where the rings lie
        flat on a surface, as a patch of paint does."""
        sides = max(len(r) for r in rings if np.ndim(r) == 2)
        ts = list(range(len(rings))) if ts is None else ts
        made, along, before = [], 0.0, None
        for t, ring, hold in zip(ts, rings, holds):
            ring = np.asarray(ring, dtype=np.float64)
            centre = ring.mean(0) if ring.ndim == 2 else ring
            if before is not None:
                was = before if before.ndim == 2 else np.tile(before, (sides, 1))
                now = ring if ring.ndim == 2 else np.tile(ring, (sides, 1))
                along += np.linalg.norm(now - was, axis=1).mean()
            before = ring
            if ring.ndim == 1:
                made.append((t, centre, [self._point(ring, hold)] * sides, ROUND, along))
                continue
            ids = [self._point(p, hold) for p in ring]
            girth = sum(np.linalg.norm(ring[s] - ring[s - 1]) for s in range(sides))
            made.append((t, centre, ids, max(1.0, np.round(girth / ROUND)) * ROUND, along))
        for (t0, c0, lower, r0, a0), (t1, c1, upper, r1, a1) in zip(made[:-1], made[1:]):
            for s in range(sides):
                n = (s + 1) % sides
                turn0, turn1 = (s + phase) / sides, (s + 1 + phase) / sides
                where = np.mean([self.pts[c] for c in (lower[s], lower[n], upper[n], upper[s])], axis=0)
                shade = colour(0.5 * (t0 + t1), ((s + 0.5 + phase) / sides) % 1.0, where) if callable(colour) else colour
                corners = [lower[s], lower[n], upper[n], upper[s]]
                uvs = [(turn0 * r0, a0), (turn1 * r0, a0), (turn1 * r1, a1), (turn0 * r1, a1)] if flat is None else \
                    [(np.dot(self.pts[c], flat[0]), np.dot(self.pts[c], flat[1])) for c in corners]
                self._face(corners, uvs, shade, 0.5 * (c0 + c1) if inside is None else inside)

    def tube(self, stations, colour, sides, step, across=(1.0, 0.0, 0.0), phase=0.5, flat=None):
        """Lofts a tube through `stations` and returns where its skin lies."""
        tube = Tube(stations, across)
        ts = tube.stations(step)
        rings = []
        for t in ts:
            centre, u, v, r = tube.frame(t)
            rings.append(centre if r.max() < 1e-6 else
                         [tube.at(t, (s + phase) / sides) for s in range(sides)])
        self.loft(rings, colour, [tube.hold(t) for t in ts], ts, phase, flat)
        return tube

    def stack(self, rows, colour, sides, step, phase=0.5):
        """Lofts level rings through `rows` and returns where its skin lies; `colour`, if called, has the height
        for t."""
        stack = Stack(rows)
        zs = stack.levels(step)
        rings = []
        for z in zs:
            middle, r = stack.ring(z)
            rings.append(np.array((0.0, middle, z)) if r.max() < 1e-6 else
                         [stack.at((s + phase) / sides, z) for s in range(sides)])
        self.loft(rings, colour, [stack.hold(z) for z in zs], zs, phase)
        return stack

    def strip(self, near, far, colour, holds, inside):
        """A ribbon between two lines of as many points, facing away from `inside`."""
        self.sheet([near, far], colour, holds, inside)

    def sheet(self, lines, colour, holds, inside):
        """A ribbon through lines of as many points, each beside the one before, facing away from `inside`.
        `colour` is one paint or one for each band between two lines."""
        lines = np.asarray(lines, dtype=np.float64)
        holds = holds if isinstance(holds, list) else [holds] * lines.shape[1]
        paints = colour if isinstance(colour, list) else [colour] * (len(lines) - 1)
        along = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(lines[0], axis=0), axis=1))])
        across = np.concatenate([np.zeros((1, lines.shape[1])), np.cumsum(np.linalg.norm(np.diff(lines, axis=0), axis=2), axis=0)])
        ids = [[self._point(p, h) for p, h in zip(line, holds)] for line in lines]
        for j in range(len(lines) - 1):
            for k in range(lines.shape[1] - 1):
                self._face([ids[j][k], ids[j][k + 1], ids[j + 1][k + 1], ids[j + 1][k]],
                           [(across[j, k], along[k]), (across[j, k + 1], along[k + 1]), (across[j + 1, k + 1], along[k + 1]),
                            (across[j + 1, k], along[k])], paints[j], inside)

    def add(self, other):
        base = len(self.pts)
        self.pts += other.pts
        self.holds += other.holds
        self.faces += [[base + c for c in face] for face in other.faces]
        self.uvs += other.uvs
        self.colours += other.colours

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
