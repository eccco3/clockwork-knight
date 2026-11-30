"""The paint chart of a figure, drawn as the show draws: flat fills, thin ink lines and hard shapes. The canvas holds
sRGB colour and, in alpha, how the figure's shader shades each texel: 0.5 as the light falls, less toward its
shade (0.15 and under the deeper tone), 1 never shaded. Rows run from the bottom, as Blender's images do.

A region is a chart's rectangle with its own measure in metres: X along the turn or across the face, as the
figure's +X runs, Y along the tube or up the face. Shapes give a coverage 0..1, anti-aliased over a texel.
"""
import numpy as np
from sculpt import bl

INK = "2a1a14"
INK_DEEP = "160c0a"


def rgb(hexa):
    h = hexa.lstrip("#")
    return np.array([int(h[k:k + 2], 16) / 255.0 for k in (0, 2, 4)])


def mixed(a, b, t):
    return rgb(a) * (1 - t) + rgb(b) * t if isinstance(a, str) else a * (1 - t) + b * t


class Canvas:
    def __init__(self, size, base="808080"):
        self.size = size
        self.px = np.zeros((size, size, 4), dtype=np.float32)
        self.px[..., :3] = rgb(base)
        self.px[..., 3] = 0.5

    def region(self, chart, x_range, y_range):
        return Region(self, chart, x_range, y_range)

    def save(self, path):
        bl.bpy.data.images.remove(bl.save_image(path, np.clip(self.px, 0.0, 1.0), colour=True, alpha=True))


class Region:
    """The texels of `chart` (x0, y0, x1, y1 of the canvas), measured from x_range[0] to x_range[1] metres across
    and y_range up."""

    def __init__(self, canvas, chart, x_range, y_range):
        s = canvas.size
        self.canvas = canvas
        self.i0, self.i1 = int(round(chart[0] * s)), int(round(chart[2] * s))
        self.j0, self.j1 = int(round(chart[1] * s)), int(round(chart[3] * s))
        w, h = self.i1 - self.i0, self.j1 - self.j0
        xs = x_range[0] + (np.arange(w) + 0.5) / w * (x_range[1] - x_range[0])
        ys = y_range[0] + (np.arange(h) + 0.5) / h * (y_range[1] - y_range[0])
        self.X, self.Y = np.meshgrid(xs, ys)
        self.texel = max((x_range[1] - x_range[0]) / w, (y_range[1] - y_range[0]) / h)

    @property
    def view(self):
        return self.canvas.px[self.j0:self.j1, self.i0:self.i1]

    def lay(self, colour, cover=1.0, bias=None):
        """Paints `colour` over what is there, as far as `cover`; with `bias`, sets the shading there too."""
        v = self.view
        cover = np.broadcast_to(np.asarray(cover, np.float32), v.shape[:2])[..., None]
        c = rgb(colour) if isinstance(colour, str) else np.asarray(colour)
        v[..., :3] = v[..., :3] * (1 - cover) + c * cover
        if bias is not None:
            v[..., 3:] = v[..., 3:] * (1 - cover) + bias * cover

    def shade(self, bias, cover=1.0):
        v = self.view
        cover = np.broadcast_to(np.asarray(cover, np.float32), v.shape[:2])
        v[..., 3] = v[..., 3] * (1 - cover) + bias * cover

    def darken(self, by, cover=1.0):
        v = self.view
        cover = np.broadcast_to(np.asarray(cover, np.float32), v.shape[:2])[..., None]
        v[..., :3] *= 1 - by * cover

    # ---------------------------------------------------------------- shapes

    def edge(self, d, soft=1.0):
        """Coverage of where the signed distance `d` (metres, negative inside) is inside."""
        return np.clip(0.5 - d / (self.texel * soft), 0.0, 1.0)

    def segment_distance(self, a, b):
        a, b = np.asarray(a, float), np.asarray(b, float)
        px, py = self.X - a[0], self.Y - a[1]
        bx, by = b[0] - a[0], b[1] - a[1]
        h = np.clip((px * bx + py * by) / max(bx * bx + by * by, 1e-18), 0.0, 1.0)
        return np.hypot(px - bx * h, py - by * h), h

    def line(self, pts, width, taper=(1.0, 1.0)):
        """Coverage of an ink line through `pts`, `width` metres wide, tapering from taper[0] to taper[1] of it."""
        pts = np.asarray(pts, float)
        lengths = np.linalg.norm(np.diff(pts, axis=0), axis=1)
        total = max(lengths.sum(), 1e-12)
        start = np.concatenate([[0.0], np.cumsum(lengths)])
        best = np.full(self.X.shape, 1e9)
        for k in range(len(pts) - 1):
            d, h = self.segment_distance(pts[k], pts[k + 1])
            t = (start[k] + h * lengths[k]) / total
            w = width * 0.5 * (taper[0] + (taper[1] - taper[0]) * t)
            best = np.minimum(best, d - w)
        return self.edge(best)

    def disc(self, centre, r, squash=(1.0, 1.0), turn=0.0):
        x, y = self.X - centre[0], self.Y - centre[1]
        c, s = np.cos(turn), np.sin(turn)
        x, y = (c * x + s * y) / squash[0], (-s * x + c * y) / squash[1]
        return self.edge((np.hypot(x, y) - r) * min(squash))

    def polygon(self, pts):
        pts = np.asarray(pts, float)
        inside = np.zeros(self.X.shape, bool)
        best = np.full(self.X.shape, 1e9)
        n = len(pts)
        for k in range(n):
            a, b = pts[k], pts[(k + 1) % n]
            cross = ((a[1] > self.Y) != (b[1] > self.Y)) & \
                    (self.X < (b[0] - a[0]) * (self.Y - a[1]) / (b[1] - a[1] + 1e-18) + a[0])
            inside ^= cross
            best = np.minimum(best, self.segment_distance(a, b)[0])
        return self.edge(np.where(inside, -best, best))

    def noise(self, scale, seed=0, octaves=3):
        """Smooth value noise 0..1 of features `scale` metres across."""
        rng = np.random.default_rng(seed)
        out = np.zeros(self.X.shape)
        amp, total = 1.0, 0.0
        for o in range(octaves):
            s = scale / 2 ** o
            gx, gy = self.X / s, self.Y / s
            ix, iy = np.floor(gx).astype(int), np.floor(gy).astype(int)
            fx, fy = gx - ix, gy - iy
            fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
            table = rng.random((257, 257))
            def at(i, j):
                return table[i % 257, j % 257]
            v = (at(ix, iy) * (1 - fx) + at(ix + 1, iy) * fx) * (1 - fy) + (at(ix, iy + 1) * (1 - fx) + at(ix + 1, iy + 1) * fx) * fy
            out += v * amp
            total += amp
            amp *= 0.5
        return out / total


def wobble(pts, amount, seed):
    """A hand-drawn line's points nudged by up to `amount` metres."""
    rng = np.random.default_rng(seed)
    pts = np.asarray(pts, float)
    return pts + rng.uniform(-amount, amount, pts.shape)


def arc(centre, r, a0, a1, n=12, squash=(1.0, 1.0)):
    a = np.linspace(a0, a1, n)
    return np.stack([centre[0] + np.cos(a) * r * squash[0], centre[1] + np.sin(a) * r * squash[1]], 1)


def curve(*pts, n=16):
    """A smooth curve through the points (Catmull-Rom)."""
    p = np.asarray(pts, float)
    out = []
    for k in range(len(p) - 1):
        a, b, c, d = p[max(k - 1, 0)], p[k], p[k + 1], p[min(k + 2, len(p) - 1)]
        for t in np.linspace(0, 1, n, endpoint=k == len(p) - 2):
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out)
