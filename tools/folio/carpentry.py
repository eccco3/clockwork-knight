"""Folio's carpentry: the style's buildings and engines as squared timbers, blocks, boards, turned pieces and cords.
Each face is one paint, whose alpha is the number of the part it belongs to, for the lens to draw a line where one
part meets another (styles/folio/figure.gdshader); each corner knows where it lies on its face in metres, for the
pen to hatch along (styles/folio/ink.gdshaderinc): across a block's face as it lies, round and along a turned piece;
and each point knows the bones it rides on, as {bone: share} or a function of where it stands. Cut faces are flat,
turned ones round but where their profile breaks.

Points are metres in Blender's space: +X the tower's left, -Y the way it faces, +Z up.
"""
import numpy as np

PITCH, SLANT = 0.03, 0.9                       # the pen as styles/folio/ink.gdshaderinc has it: metres between strokes, slant
ROUND = PITCH / np.sin(SLANT)
X, Y, Z = np.eye(3)


def srgb(colour):
    c = np.asarray(colour, dtype=np.float64)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def paint(colour, part, glow=False):
    """Paint of an sRGB `colour` on the part numbered `part` (0 to 12); `glow` paints it lit from within."""
    return np.concatenate([srgb(colour), [0.45 + 0.038 * part, float(glow)]])


def unit(v):
    v = np.asarray(v, dtype=np.float64)
    return v / np.linalg.norm(v)


def across(way):
    """Two directions square to `way` and to each other, the first as level as can be."""
    way = unit(way)
    side = np.cross(Z, way) if abs(way[2]) < 0.95 else np.cross(way, X)
    side = unit(side)
    return side, np.cross(way, side)


class Work:
    """The forms of a figure as they are made: points and their bones, faces, each face's corners' UVs and paint."""

    def __init__(self):
        self.pts, self.holds, self.faces, self.uvs, self.paints = [], [], [], [], []

    def point(self, p, hold):
        p = np.asarray(p, dtype=np.float64)
        self.pts.append(p)
        self.holds.append(hold(p) if callable(hold) else hold)
        return len(self.pts) - 1

    def add(self, other):
        base = len(self.pts)
        self.pts += other.pts
        self.holds += other.holds
        self.faces += [[base + c for c in face] for face in other.faces]
        self.uvs += other.uvs
        self.paints += other.paints

    def triangles(self):
        return sum(len(face) - 2 for face in self.faces)

    # ------------------------------------------------------------------ flat faces

    def flat(self, corners, colour, hold, u=None, outward=None):
        """A flat face through `corners`, in order round it, facing `outward` if given; its strokes run square to
        nothing in particular but lie along `u` (projected into it), or its first edge."""
        p = [np.asarray(c, dtype=np.float64) for c in corners]
        kept = [q for k, q in enumerate(p) if np.linalg.norm(q - p[k - 1]) > 1e-7]
        if len(kept) < 3:
            return
        p = kept
        n = np.zeros(3)
        for a, b in zip(p, p[1:] + p[:1]):
            n += np.cross(a, b)
        if np.linalg.norm(n) < 1e-12:
            return
        n = unit(n)
        if outward is not None and n @ outward < 0.0:
            p, n = p[::-1], -n
        way = (p[1] - p[0]) if u is None else np.asarray(u, dtype=np.float64)
        way = way - (way @ n) * n
        if np.linalg.norm(way) < 1e-9:
            way = p[1] - p[0]
        way = unit(way)
        up = np.cross(n, way)
        self.faces.append([self.point(q, hold) for q in p])
        self.uvs.append([(q @ way, q @ up) for q in p])
        self.paints.append(colour)

    def block(self, centre, axes, half, colour, hold, grain=None, skip=()):
        """A block about `centre` along its three `axes`, `half` its size along each. Its strokes lie along the
        axis `grain` (by default its longest) where a face holds it, and else level. `skip` leaves out faces, as
        (axis, -1 or 1)."""
        c = np.asarray(centre, dtype=np.float64)
        ax = [unit(a) for a in axes]
        half = np.asarray(half, dtype=np.float64)
        grain = int(np.argmax(half)) if grain is None else grain
        for k in range(3):
            i, j = (k + 1) % 3, (k + 2) % 3
            for s in (-1.0, 1.0):
                if (k, int(s)) in skip:
                    continue
                o = c + s * half[k] * ax[k]
                quad = [o + a * half[i] * ax[i] + b * half[j] * ax[j] for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                u = ax[grain] if grain != k else (ax[i] if abs(ax[i][2]) < abs(ax[j][2]) else ax[j])
                self.flat(quad, colour, hold, u, s * ax[k])

    def box(self, lo, hi, colour, hold, skip=()):
        """A block square to the axes, from corner `lo` to corner `hi`."""
        lo, hi = np.asarray(lo, dtype=np.float64), np.asarray(hi, dtype=np.float64)
        self.block(0.5 * (lo + hi), np.eye(3), 0.5 * (hi - lo), colour, hold, skip=skip)

    def beam(self, a, b, size, colour, hold, face=Z, ends=True):
        """A squared timber from `a` to `b`, size[0] across and size[1] deep, its depth along `face` (projected
        square to it): for a timber in a wall, the wall's outward way."""
        a, b = np.asarray(a, dtype=np.float64), np.asarray(b, dtype=np.float64)
        way = unit(b - a)
        deep = np.asarray(face, dtype=np.float64) - (np.asarray(face) @ way) * way
        if np.linalg.norm(deep) < 1e-6:
            deep = across(way)[1]
        deep = unit(deep)
        side = np.cross(deep, way)
        skip = () if ends else ((2, -1), (2, 1))
        self.block(0.5 * (a + b), (side, deep, way), (0.5 * size[0], 0.5 * size[1], 0.5 * np.linalg.norm(b - a)), colour,
                   hold, grain=2, skip=skip)

    def tapered(self, a, b, size_a, size_b, colour, hold, face=Z, ends=(True, True)):
        """A squared timber from `a` to `b` whose section, across and deep (along `face`), goes from size_a to size_b."""
        a, b = np.asarray(a, dtype=np.float64), np.asarray(b, dtype=np.float64)
        way = unit(b - a)
        deep = np.asarray(face, dtype=np.float64) - (np.asarray(face) @ way) * way
        deep = unit(deep if np.linalg.norm(deep) > 1e-6 else across(way)[1])
        side = np.cross(deep, way)
        ring = lambda c, s: [c + side * i * 0.5 * s[0] + deep * j * 0.5 * s[1] for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        lo, hi = ring(a, size_a), ring(b, size_b)
        for k in range(4):
            n = (k + 1) % 4
            mid = 0.5 * (lo[k] + lo[n]) - a
            self.flat([lo[k], lo[n], hi[n], hi[k]], colour, hold, way, mid)
        if ends[0]:
            self.flat(lo[::-1], colour, hold, side, -way)
        if ends[1]:
            self.flat(hi, colour, hold, side, way)

    def board(self, outline, o, ex, ey, z0, z1, colour, hold, u=None, back=True, sides=True):
        """A board cut to `outline`, (x, y) about `o` along `ex` and `ey`, from z0 to z1 along their cross."""
        o, ex, ey = (np.asarray(v, dtype=np.float64) for v in (o, ex, ey))
        ez = np.cross(ex, ey)
        at = lambda x, y, z: o + x * ex + y * ey + z * ez
        ring = [np.asarray(q, dtype=np.float64) for q in outline]
        area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(ring, ring[1:] + ring[:1]))
        if area < 0.0:
            ring = ring[::-1]
        u = ex if u is None else u
        self.flat([at(x, y, z1) for x, y in ring], colour, hold, u, ez)
        if back:
            self.flat([at(x, y, z0) for x, y in ring[::-1]], colour, hold, u, -ez)
        if sides:
            for a, b in zip(ring, ring[1:] + ring[:1]):
                edge = b - a
                out = unit(edge[1] * ex - edge[0] * ey)
                self.flat([at(*a, z0), at(*b, z0), at(*b, z1), at(*a, z1)], colour, hold, at(*b, 0) - at(*a, 0), out)

    # ------------------------------------------------------------------ round faces

    def loft(self, rings, colour, hold, sharp=40.0, closed=False, caps=(True, True), lengthwise=None):
        """A round form through `rings`, each (centre, side, up, radius across, radius up, sides[, hold]) and square
        to the run: rings[k] may give its radii as 0 to close the form in a point, and its own hold for the bones its
        points ride on, which is otherwise `hold`. Smooth across a ring
        unless the form turns there by more than `sharp` degrees. `colour` may be a function of (ring, turn).
        Strokes go round it in whole numbers, so its seam hides, and along it in metres; `lengthwise` turns them to
        run along it instead."""
        rows, along, before = [], 0.0, None
        held = [ring[6] if len(ring) > 6 else hold for ring in rings]
        for k, ring in enumerate(rings):
            centre, side, up, rx, ry, count = ring[:6]
            centre = np.asarray(centre, dtype=np.float64)
            if before is not None:
                along += np.linalg.norm(centre - before)
            before = centre
            turns = (np.arange(count) + 0.5) / count * 2.0 * np.pi
            pts = [centre + rx * np.cos(a) * side + ry * np.sin(a) * up for a in turns]
            girth = sum(np.linalg.norm(pts[s] - pts[s - 1]) for s in range(count)) if max(rx, ry) > 1e-7 else 0.0
            rows.append(dict(centre=centre, pts=pts, point=max(rx, ry) <= 1e-7, round=max(1.0, np.round(girth / ROUND)) * ROUND,
                             along=along, count=count))
        # whether to share each ring's points with the band before it: not where the form breaks
        def bend(k):
            if k == 0 or k == len(rows) - 1:
                return 180.0
            a = rows[k]["centre"] - rows[k - 1]["centre"]
            b = rows[k + 1]["centre"] - rows[k]["centre"]
            ra = np.array([rings[k][3] - rings[k - 1][3], np.linalg.norm(a)])
            rb = np.array([rings[k + 1][3] - rings[k][3], np.linalg.norm(b)])
            if np.linalg.norm(ra) < 1e-9 or np.linalg.norm(rb) < 1e-9:
                return 0.0
            return np.degrees(np.arccos(np.clip(ra @ rb / np.linalg.norm(ra) / np.linalg.norm(rb), -1.0, 1.0)))
        ids = {}

        def index(k, s, band):
            key = (k, s % rows[k]["count"], band if bend(k) > sharp else 0) if not rows[k]["point"] else (k, 0, band if bend(k) > sharp else 0)
            if key not in ids:
                p = rows[k]["centre"] if rows[k]["point"] else rows[k]["pts"][s % rows[k]["count"]]
                ids[key] = self.point(p, held[k])
            return ids[key]

        count = rows[0]["count"]
        for k in range(len(rows) - 1):
            lo, hi = rows[k], rows[k + 1]
            if lo["point"] and hi["point"]:
                continue
            for s in range(count):
                t0, t1 = s / count, (s + 1) / count
                corners = [index(k, s, k), index(k, s + 1, k), index(k + 1, s + 1, k), index(k + 1, s, k)]
                uv = [(t0 * lo["round"], lo["along"]), (t1 * lo["round"], lo["along"]), (t1 * hi["round"], hi["along"]),
                      (t0 * hi["round"], hi["along"])]
                if lengthwise is not None:
                    uv = [(v, u) for u, v in uv]
                if lo["point"]:
                    corners, uv = [corners[0], corners[2], corners[3]], [uv[0], uv[2], uv[3]]
                elif hi["point"]:
                    corners, uv = corners[:3], uv[:3]
                shade = colour(k, (s + 0.5) / count) if callable(colour) else colour
                self.faces.append(corners)
                self.uvs.append(uv)
                self.paints.append(shade)
        for end, k in ((0, 0), (1, len(rows) - 1)):
            if caps[end] and not rows[k]["point"]:
                ring = rows[k]["pts"]
                run = (rows[-1]["centre"] - rows[0]["centre"])
                self.flat(ring if end else ring[::-1], colour(k, 0.0) if callable(colour) else colour, held[k],
                          rings[k][1], (1.0 if end else -1.0) * (run if np.linalg.norm(run) > 1e-9 else rings[k][2]))
        return rows

    def lathe(self, profile, sides, o, axis, colour, hold, sharp=40.0, start=None, caps=(True, True)):
        """A piece turned about `axis` through `o`: `profile` is (along, radius) from one end to the other."""
        axis = unit(axis)
        side, up = across(axis) if start is None else (unit(start), np.cross(axis, unit(start)))
        o = np.asarray(o, dtype=np.float64)
        return self.loft([(o + z * axis, side, up, r, r, sides) for z, r in profile], colour, hold, sharp, caps=caps)

    def ring(self, section, sides, o, axis, colour, hold, steps=None):
        """A hoop turned about `axis` through `o`, its section a closed (along, radius) outline."""
        axis = unit(axis)
        side, up = across(axis)
        o = np.asarray(o, dtype=np.float64)
        steps = steps or sides
        area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(section, list(section[1:]) + list(section[:1])))
        section = list(section) if area > 0.0 else list(section)[::-1]
        pts = [[o + z * axis + r * (np.cos(a) * side + np.sin(a) * up) for z, r in section]
               for a in (np.arange(steps) + 0.5) / steps * 2.0 * np.pi]
        for s in range(steps):
            n = (s + 1) % steps
            for j in range(len(section)):
                i = (j + 1) % len(section)
                mid = 0.5 * (pts[s][j] + pts[n][i])
                out = mid - o - ((mid - o) @ axis) * axis
                (z0, r0), (z1, r1) = section[j], section[i]
                normal_2d = np.array([r1 - r0, -(z1 - z0)])   # outward in (along, radius)
                way = normal_2d[0] * axis + normal_2d[1] * unit(out)
                self.flat([pts[s][j], pts[n][j], pts[n][i], pts[s][i]], colour, hold,
                          np.cross(axis, unit(out)), way)

    def cord(self, path, radius, sides, colour, hold, caps=(True, True)):
        """A round cord through the points of `path`, `radius` thick (one, or one at each point)."""
        path = [np.asarray(p, dtype=np.float64) for p in path]
        radii = np.broadcast_to(np.asarray(radius, dtype=np.float64), (len(path),))
        ways = [unit(path[min(k + 1, len(path) - 1)] - path[max(k - 1, 0)]) for k in range(len(path))]
        side, _ = across(ways[0])
        rings = []
        for k, (p, way) in enumerate(zip(path, ways)):
            side = unit(side - (side @ way) * way)                 # carried along, so it never twists
            rings.append((p, side, np.cross(way, side), radii[k], radii[k], sides))
        holds = hold if not isinstance(hold, (list, tuple)) else None
        if holds is None:
            # one hold to each point of the path: a ring rides as its point does
            out = Work()
            rows = out.loft(rings, colour, lambda q: None, sharp=180.0, caps=caps)
            for i, q in enumerate(out.pts):
                k = int(np.argmin([np.linalg.norm(q - r[0]) for r in rings]))
                out.holds[i] = hold[k]
            self.add(out)
            return rows
        return self.loft(rings, colour, hold, sharp=180.0, caps=caps)

    def ball(self, centre, radius, sides, colour, hold, squash=1.0):
        rows = max(3, sides // 2)
        profile = [(-radius * squash * np.cos(np.pi * k / rows), radius * np.sin(np.pi * k / rows)) for k in range(rows + 1)]
        return self.lathe(profile, sides, centre, Z, colour, hold, sharp=180.0)


def detail(sides, factor, least=4):
    """How many sides a round piece keeps at a level that keeps `factor` of them."""
    return max(least, int(round(sides * factor)))
