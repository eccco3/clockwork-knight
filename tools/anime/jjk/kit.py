"""Cel figures as clean drawn shapes: parts lofted, turned and boxed in numpy, drawing laid on them as decals,
joined into one mesh that carries on its points what dev/styles/anime/jjk/figure.gdshader reads: the lit colour
(linear) and the outline's weight in its colour's alpha, the kind of paint in UV x and how readily a point falls
into shade in UV y, and in UV2 x how hard it shines and in UV2 y how deep its creases sink. Blender space: +X is the
figure's left, -Y forward, +Z up.
"""
import numpy as np

CEL, FACE, INK, GLOW = 0.1, 0.35, 0.6, 0.85     # UV x: toned by the light, toned without a terminator, flat, lit from within
LIFT = 0.0008                                   # metres one layer of drawing stands off the surface under it


def V(*a):
    return np.array(a, dtype=float)


def unit(v):
    v = np.asarray(v, dtype=float)
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def linear(rgb):
    c = np.asarray(rgb, dtype=float)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def hexa(code):
    return linear([int(code[k:k + 2], 16) / 255.0 for k in (0, 2, 4)])


class Part:
    def __init__(self, v, f, n=None, col=(1, 1, 1), kind=CEL, bias=0.0, line=1.0, w="root"):
        self.v = np.asarray(v, dtype=float).reshape(-1, 3)
        self.f = [tuple(int(i) for i in face) for face in f]
        count = len(self.v)
        self.n = smooth(self.v, self.f) if n is None else unit(np.broadcast_to(n, (count, 3)))
        self.col = np.broadcast_to(np.asarray(col, dtype=float), (count, 3)).copy()
        self.kind = np.broadcast_to(np.asarray(kind, dtype=float), (count,)).copy()
        self.bias = np.broadcast_to(np.asarray(bias, dtype=float), (count,)).copy()
        self.line = np.broadcast_to(np.asarray(line, dtype=float), (count,)).copy()
        self.w = w if isinstance(w, list) else [{w: 1.0}] * count if isinstance(w, str) else [dict(w)] * count
        self.shine = np.zeros(count)
        self.crease = np.zeros(count)

    def mirrored(self):
        twin = Part(self.v * V(-1, 1, 1), [face[::-1] for face in self.f], self.n * V(-1, 1, 1), self.col, self.kind,
                    self.bias, self.line, [{_twin(bone): share for bone, share in held.items()} for held in self.w])
        twin.shine, twin.crease = self.shine.copy(), self.crease.copy()
        return twin

    def moved(self, by):
        self.v = self.v + V(*by)
        return self

    def turned(self, basis, about=(0, 0, 0)):
        basis = np.asarray(basis, dtype=float)
        self.v = (self.v - V(*about)) @ basis.T + V(*about)
        self.n = unit(self.n @ np.linalg.inv(basis))
        return self

    def doubled(self, thick=0.002):
        """A sheet and its other face, `thick` behind it."""
        back = Part(self.v - self.n * thick, [face[::-1] for face in self.f], -self.n, self.col, self.kind, self.bias,
                    self.line, self.w)
        back.shine, back.crease = self.shine.copy(), self.crease.copy()
        return [self, back]

    def painted(self, col=None, where=None, kind=None, bias=None, line=None):
        pick = np.ones(len(self.v), bool) if where is None else where(self.v)
        if col is not None:
            self.col[pick] = col
        if kind is not None:
            self.kind[pick] = kind
        if bias is not None:
            self.bias[pick] = bias
        if line is not None:
            self.line[pick] = line
        return self


def _twin(bone):
    return bone[:-1] + "r" if bone.endswith("_l") else bone[:-1] + "l" if bone.endswith("_r") else bone


def both(part):
    return [part, part.mirrored()]


def smooth(v, f):
    n = np.zeros_like(v)
    for face in f:
        p = v[list(face)]
        normal = np.zeros(3)
        for k in range(len(face)):
            a, b = p[k], p[(k + 1) % len(face)]
            normal += V((a[1] - b[1]) * (a[2] + b[2]), (a[2] - b[2]) * (a[0] + b[0]), (a[0] - b[0]) * (a[1] + b[1]))
        n[list(face)] += normal
    return unit(n)


def rot(axis, degrees):
    x, y, z = unit(axis)
    c, s = np.cos(np.radians(degrees)), np.sin(np.radians(degrees))
    return np.array([[c + x * x * (1 - c), x * y * (1 - c) - z * s, x * z * (1 - c) + y * s],
                     [y * x * (1 - c) + z * s, c + y * y * (1 - c), y * z * (1 - c) - x * s],
                     [z * x * (1 - c) - y * s, z * y * (1 - c) + x * s, c + z * z * (1 - c)]])


def frames(pts, up):
    """Along a line of points: each one's tangent, a side and an up square to it, carried without twisting."""
    pts = np.asarray(pts, dtype=float)
    ahead = unit(np.gradient(pts, axis=0))
    ups = []
    lift = unit(V(*up) - ahead[0] * (V(*up) @ ahead[0]))
    for k, t in enumerate(ahead):
        lift = unit(lift - t * (lift @ t))
        ups.append(lift)
    ups = np.array(ups)
    return ahead, np.cross(ups, ahead), ups


def held(s, chain, soft=0.08):
    """Bone shares at `s` along a limb: `chain` is [(bone, starts at)], each handing over across `soft`."""
    out = {}
    for k, (bone, start) in enumerate(chain):
        end = chain[k + 1][1] if k + 1 < len(chain) else np.inf
        rise = 1.0 if k == 0 else np.clip((s - start) / soft + 0.5, 0.0, 1.0)
        fall = 1.0 if k + 1 == len(chain) else 1.0 - np.clip((s - end) / soft + 0.5, 0.0, 1.0)
        if rise * fall > 1e-4:
            out[bone] = float(rise * fall)
    return out


def tube(pts, radii, sides=12, up=(0, -1, 0), caps=(0.5, 0.5), w="root", chain=None, soft=0.08, **paint):
    """A round or oval limb through `pts`; each radius is one number or (across, along up). A cap is how far the
    end bulges, in radii, or None to leave it open. `chain` hands the rings down bones by their share of length."""
    pts = np.asarray(pts, dtype=float)
    radii = np.array([(r, r) if np.isscalar(r) else r for r in radii], dtype=float)
    ahead, side, lift = frames(pts, up)
    turn = np.linspace(0.0, 2.0 * np.pi, sides, endpoint=False)
    far = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])
    far = far / far[-1]
    if chain:
        chain = [(bone, far[start] if isinstance(start, (int, np.integer)) else start) for bone, start in chain]
    rings, weights, faces = [], [], []
    for k in range(len(pts)):
        rings.append(pts[k] + np.outer(np.cos(turn), side[k]) * radii[k, 0] + np.outer(np.sin(turn), lift[k]) * radii[k, 1])
        weights += [held(far[k], chain, soft) if chain else None] * sides
    v = np.concatenate(rings)
    for k in range(len(pts) - 1):
        for s in range(sides):
            a, b = k * sides + s, k * sides + (s + 1) % sides
            faces.append((a, b, b + sides, a + sides))
    for end, cap in ((0, caps[0]), (len(pts) - 1, caps[1])):
        if cap is None:
            continue
        way = -ahead[0] if end == 0 else ahead[-1]
        tip = len(v)
        v = np.vstack([v, pts[end] + way * radii[end].mean() * cap])
        weights.append(weights[end * sides])
        for s in range(sides):
            a, b = end * sides + s, end * sides + (s + 1) % sides
            faces.append((tip, b, a) if end == 0 else (tip, a, b))
    return Part(v, faces, w=weights if chain else w, **paint)


def loft(sections, sides=16, steps=2, square=2.0, caps=(True, True), w="root", **paint):
    """Level slices stacked up z, each (z, middle y, half depth, half width), eased between and rounded as
    superellipses of power `square`; the first point of each ring is the front."""
    sections = resample(np.asarray(sections, dtype=float), steps)
    turn = np.linspace(0.0, 2.0 * np.pi, sides, endpoint=False)
    bend = 2.0 / square
    v, faces = [], []
    for z, middle, deep, wide in sections:
        s, c = np.sin(turn), np.cos(turn)
        v += list(np.stack([np.sign(s) * np.abs(s) ** bend * wide, middle - np.sign(c) * np.abs(c) ** bend * deep,
                            np.full_like(turn, z)], axis=1))
    for k in range(len(sections) - 1):
        for i in range(sides):
            a, b = k * sides + i, k * sides + (i + 1) % sides
            faces.append((a, b, b + sides, a + sides))
    for end, closed_ in ((0, caps[0]), (len(sections) - 1, caps[1])):
        if closed_:
            ring = list(range(end * sides, end * sides + sides))
            v.append(np.mean([v[i] for i in ring], axis=0))
            faces += [(len(v) - 1, ring[(i + 1) % sides], ring[i]) if end == 0 else (len(v) - 1, ring[i], ring[(i + 1) % sides])
                      for i in range(sides)]
    return Part(np.array(v), faces, w=w, **paint)


def surf(fn, nu, nv, closed=False, flip=False, w="root", **paint):
    """A sheet of points fn(u, v) over 0..1 each way, joined round u if `closed`."""
    us = np.linspace(0.0, 1.0, nu, endpoint=not closed)
    vs = np.linspace(0.0, 1.0, nv)
    grid = np.array([[fn(u, t) for u in us] for t in vs]).reshape(-1, 3)
    faces = []
    for j in range(nv - 1):
        for i in range(nu if closed else nu - 1):
            a, b = j * nu + i, j * nu + (i + 1) % nu
            faces.append((a, a + nu, b + nu, b) if flip else (a, b, b + nu, a + nu))
    return Part(grid, faces, w=w, **paint)


def facing(out, up=(0, 0, 1)):
    """A basis whose z looks along `out`."""
    out = unit(V(*out))
    side = unit(np.cross(V(*up), out))
    return np.stack([side, np.cross(out, side), out], axis=1)


def ball(centre, radii, segs=(16, 10), w="root", shape=None, **paint):
    """An egg about `centre`; `shape(dirs)` may scale each direction's radius."""
    radii = V(*radii) if not np.isscalar(radii) else V(radii, radii, radii)
    nu, nv = segs
    v, faces = [V(0, 0, 1)], []
    for j in range(1, nv):
        lat = np.pi * j / nv
        for i in range(nu):
            lon = 2.0 * np.pi * i / nu
            v.append(V(np.sin(lat) * np.cos(lon), np.sin(lat) * np.sin(lon), np.cos(lat)))
    v.append(V(0, 0, -1))
    v = np.array(v)
    for i in range(nu):
        faces.append((0, 1 + i, 1 + (i + 1) % nu))
        faces.append((len(v) - 1, 1 + (nv - 2) * nu + (i + 1) % nu, 1 + (nv - 2) * nu + i))
    for j in range(nv - 2):
        for i in range(nu):
            a, b = 1 + j * nu + i, 1 + j * nu + (i + 1) % nu
            faces.append((a, a + nu, b + nu, b))
    scale = shape(v)[:, None] if shape else 1.0
    return Part(v * scale * radii + V(*centre), faces, w=w, **paint)


def lathe(profile, sides=16, centre=(0, 0, 0), axis=(0, 0, 1), w="root", **paint):
    """Turns (radius, height) pairs about `axis` through `centre`; a zero radius closes an end to a point."""
    axis = unit(V(*axis))
    side = unit(np.cross(axis, V(0, 1, 0) if abs(axis[1]) < 0.9 else V(1, 0, 0)))
    other = np.cross(axis, side)
    turn = np.linspace(0.0, 2.0 * np.pi, sides, endpoint=False)
    v, faces, rows = [], [], []
    for r, h in profile:
        if r <= 1e-9:
            rows.append([len(v)] * sides)
            v.append(V(*centre) + axis * h)
        else:
            rows.append(list(range(len(v), len(v) + sides)))
            v += list(V(*centre) + axis * h + (np.outer(np.cos(turn), side) + np.outer(np.sin(turn), other)) * r)
    for a, b in zip(rows, rows[1:]):
        for s in range(sides):
            face = [a[s], a[(s + 1) % sides], b[(s + 1) % sides], b[s]]
            face = [i for k, i in enumerate(face) if i not in face[:k]]
            if len(face) > 2:
                faces.append(tuple(face))
    return Part(np.array(v), faces, w=w, **paint)


def beam(a, b, wide, deep, up=(0, 0, 1), bevel=0.012, w="root", **paint):
    """A squared timber from a to b whose faces keep flat normals; bevels between them carry the outline round."""
    a, b = V(*a), V(*b)
    ahead = unit(b - a)
    lift = unit(V(*up) - ahead * (V(*up) @ ahead))
    side = np.cross(ahead, lift)   # right-handed with ahead and lift, so the faces keep their winding
    long = np.linalg.norm(b - a)
    half = V(wide * 0.5, long * 0.5, deep * 0.5)
    c = min(bevel, half.min() * 0.45)
    v, n, faces = [], [], []
    for axis in range(3):
        for sign in (-1.0, 1.0):
            o1, o2 = (axis + 1) % 3, (axis + 2) % 3
            start = len(v)
            for s1, s2 in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                p = np.zeros(3)
                p[axis], p[o1], p[o2] = sign * half[axis], s1 * (half[o1] - c), s2 * (half[o2] - c)
                normal = np.zeros(3)
                normal[axis] = sign
                v.append(p)
                n.append(normal)
            faces.append(tuple(range(start, start + 4)) if sign > 0 else tuple(range(start + 3, start - 1, -1)))
    v, n = np.array(v), np.array(n)
    index = {}
    for i, (p, normal) in enumerate(zip(v, n)):
        axis = int(np.argmax(np.abs(normal)))
        signs = tuple(int(np.sign(normal[k])) if k == axis else int(np.sign(p[k])) for k in range(3))
        index[(axis, signs)] = i
    for x in (-1, 1):
        for y in (-1, 1):
            for z in (-1, 1):
                tri = [index[(0, (x, y, z))], index[(1, (x, y, z))], index[(2, (x, y, z))]]
                faces.append(tuple(tri) if x * y * z > 0 else tuple(tri[::-1]))
    for axis in range(3):
        o1, o2 = (axis + 1) % 3, (axis + 2) % 3
        for s1 in (-1, 1):
            for s2 in (-1, 1):
                quad = []
                for along, face_axis in ((-1, o1), (1, o1), (1, o2), (-1, o2)):
                    signs = [0, 0, 0]
                    signs[axis], signs[o1], signs[o2] = along, s1, s2
                    quad.append(index[(face_axis, tuple(signs))])
                faces.append(tuple(quad[::-1]) if s1 * s2 > 0 else tuple(quad))
    basis = np.stack([side, ahead, lift], axis=1)
    return Part(v @ basis.T + (a + b) * 0.5, faces, n @ basis.T, w=w, **paint)


def post(a, b, r, sides=10, bevel=0.01, w="root", **paint):
    """A round post from a to b with flat ends."""
    a, b = V(*a), V(*b)
    long = np.linalg.norm(b - a)
    c = min(bevel, r * 0.4)
    part = lathe([(0, 0), (r - c, 0), (r, c), (r, long - c), (r - c, long), (0, long)], sides, a, b - a, w=w, **paint)
    axis = unit(b - a)
    radial = part.v - a - np.outer((part.v - a) @ axis, axis)
    along = (part.v - a) @ axis
    part.n = np.where(((along < c * 0.5) | (along > long - c * 0.5))[:, None],
                      np.where(along[:, None] < long * 0.5, -axis, axis), unit(radial + 1e-9 * axis))
    return part


def flat(points, normal, **paint):
    """A flat shape from its outline, fanned from its middle."""
    points = np.asarray(points, dtype=float)
    v = np.vstack([points.mean(0), points])
    count = len(points)
    return Part(v, [(0, 1 + k, 1 + (k + 1) % count) for k in range(count)], V(*normal), **paint)


# ---------------------------------------------------------------- drawing laid on a surface

class Canvas:
    """A surface to draw on: shapes drawn flat in a plane are thrown along `aim` onto the parts given and stand
    a few layers off them. The plane's origin is `at`, its x is `right` and its y is `up`."""

    def __init__(self, parts, at, right, up, aim, w="root"):
        from mathutils.bvhtree import BVHTree
        v, f, start = [], [], 0
        for part in parts:
            v += [tuple(p) for p in part.v]
            f += [tuple(i + start for i in face) for face in part.f]
            start += len(part.v)
        self.tree = BVHTree.FromPolygons(v, f)
        self.at, self.right, self.up, self.aim, self.w = V(*at), unit(V(*right)), unit(V(*up)), unit(V(*aim)), w

    def lay(self, flat_points, faces, layer=1, **paint):
        from mathutils import Vector
        flat_points = np.asarray(flat_points, dtype=float)
        v, n = [], []
        for x, y in flat_points:
            start = self.at + self.right * x + self.up * y - self.aim * 0.5
            hit, normal, _, _ = self.tree.ray_cast(Vector(start), Vector(self.aim))
            if hit is None:
                hit, normal, _, _ = self.tree.find_nearest(Vector(start + self.aim * 0.5))
            normal = np.array(normal)
            if normal @ self.aim > 0:
                normal = -normal
            v.append(np.array(hit) + normal * LIFT * layer)
            n.append(normal)
        paint.setdefault("w", self.w)
        paint.setdefault("line", 0.0)
        return Part(np.array(v), faces, np.array(n), **paint)

    def stroke(self, points, widths, layer=2, col=(0.012, 0.01, 0.02), kind=INK, steps=4, **paint):
        """An ink line through `points` whose width follows `widths`, both ends drawn to a point unless given."""
        points = resample(np.asarray(points, dtype=float), steps)
        widths = np.interp(np.linspace(0, 1, len(points)), np.linspace(0, 1, len(widths)), widths)
        ahead = unit(np.gradient(points, axis=0))
        side = np.stack([-ahead[:, 1], ahead[:, 0]], axis=1)
        rim = np.concatenate([points + side * widths[:, None] * 0.5, points - side * widths[:, None] * 0.5])
        count = len(points)
        faces = [(k, count + k, count + k + 1, k + 1) for k in range(count - 1)]
        return self.lay(rim, faces, layer, col=col, kind=kind, **paint)

    def band(self, upper, lower, layer=1, rows=4, **paint):
        """The strip between two lines of as many points, the upper drawn left to right."""
        upper, lower = np.asarray(upper, dtype=float), np.asarray(lower, dtype=float)
        count = len(upper)
        v = np.vstack([upper + (lower - upper) * t for t in np.linspace(0, 1, rows + 1)])
        faces = [(r * count + k, (r + 1) * count + k, (r + 1) * count + k + 1, r * count + k + 1)
                 for r in range(rows) for k in range(count - 1)]
        return self.lay(v, faces, layer, **paint)

    def shape(self, outline, layer=1, steps=1, **paint):
        """A filled shape from its outline, fanned from its middle."""
        outline = np.asarray(outline, dtype=float)
        if steps > 1:
            outline = resample(np.vstack([outline, outline[:1]]), steps)[:-1]
        count = len(outline)
        middle = outline.mean(0)
        rings = [middle[None]] + [middle + (outline - middle) * share for share in (0.5, 1.0)]
        v = np.vstack(rings)
        faces = [(0, 1 + k, 1 + (k + 1) % count) for k in range(count)]
        faces += [(1 + k, 1 + count + k, 1 + count + (k + 1) % count, 1 + (k + 1) % count) for k in range(count)]
        return self.lay(v, faces, layer, **paint)

    def disc(self, centre, radius, layer=1, sides=16, squash=1.0, **paint):
        turn = np.linspace(0, 2 * np.pi, sides, endpoint=False)
        return self.shape(np.stack([centre[0] + np.cos(turn) * radius, centre[1] + np.sin(turn) * radius * squash], axis=1),
                          layer, **paint)


def resample(points, steps):
    """A smooth line through `points`, `steps` pieces to each span (Catmull-Rom)."""
    points = np.asarray(points, dtype=float)
    if len(points) < 3 or steps < 2:
        return points
    padded = np.vstack([points[0] * 2 - points[1], points, points[-1] * 2 - points[-2]])
    out = []
    for k in range(len(points) - 1):
        p0, p1, p2, p3 = padded[k:k + 4]
        for t in np.linspace(0, 1, steps, endpoint=False):
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                              + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(points[-1])
    return np.array(out)


# ---------------------------------------------------------------- into Blender

def join(name, parts, rig=None, material=None):
    """One mesh object of every part, skinned to `rig` by the parts' bones."""
    import bpy
    v, n, col, kind, bias, line, held, faces, start = [], [], [], [], [], [], [], [], 0
    shine, crease = [], []
    for part in parts:
        shine.append(part.shine)
        crease.append(part.crease)
        v.append(part.v)
        n.append(part.n)
        col.append(part.col)
        kind.append(part.kind)
        bias.append(part.bias)
        line.append(part.line)
        held += part.w
        faces += [tuple(i + start for i in face) for face in part.f]
        start += len(part.v)
    v, n, col = np.vstack(v), np.vstack(n), np.vstack(col)
    kind, bias, line = np.concatenate(kind), np.concatenate(bias), np.concatenate(line)
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(p) for p in v], [], faces)
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.normals_split_custom_set_from_vertices([tuple(p) for p in n])
    loops = np.empty(len(me.loops), dtype=np.int32)
    me.loops.foreach_get("vertex_index", loops)
    rgba = np.concatenate([np.sqrt(np.clip(col, 0.0, 1.0)), line[:, None]], axis=1)[loops]   # the square root keeps darks through 8 bits
    me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER").data.foreach_set("color", rgba.ravel())
    uv = np.stack([kind, 1.0 - (bias * 0.5 + 0.5)], axis=1)[loops]
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", uv.ravel())
    uv2 = np.stack([np.concatenate(shine), 1.0 - np.concatenate(crease)], axis=1)[loops]
    me.uv_layers.new(name="UVMap2").data.foreach_set("uv", uv2.ravel())
    if material is None:
        material = bpy.data.materials.get("cel") or bpy.data.materials.new("cel")
    me.materials.append(material)
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    if rig is not None:
        groups = {}
        for i, shares in enumerate(held):
            total = sum(shares.values())
            for bone, share in shares.items():
                if bone not in rig.data.bones:
                    raise KeyError("no bone %s in %s" % (bone, rig.name))
                if bone not in groups:
                    groups[bone] = ob.vertex_groups.new(name=bone)
                groups[bone].add([i], share / total, "REPLACE")
        ob.parent = rig
        ob.modifiers.new("rig", "ARMATURE").object = rig
    return ob


def triangles(ob):
    return sum(len(p.vertices) - 2 for p in ob.data.polygons)


def reskin(source, fps=60, keep=()):
    """Opens a built model and strips it to its rig and clips, for new meshes to be skinned to. Returns the rig."""
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps = fps
    bpy.ops.import_scene.gltf(filepath=source)
    rig = next(ob for ob in bpy.context.scene.objects if ob.type == "ARMATURE")
    for ob in [ob for ob in bpy.context.scene.objects if ob is not rig and ob.name not in keep]:
        bpy.data.objects.remove(ob, do_unlink=True)
    for block in (bpy.data.meshes, bpy.data.materials, bpy.data.images, bpy.data.textures):
        for item in list(block):
            if item.users == 0:
                block.remove(item)
    return rig


def export(path, rig, meshes, loose=()):
    import bpy
    for ob in bpy.context.scene.objects:
        ob.select_set(ob is rig or ob in meshes or ob in loose)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_animations=True,
                              export_extras=True, export_animation_mode="ACTIONS", export_force_sampling=True,
                              export_optimize_animation_size=False, export_reset_pose_bones=True, export_skins=True,
                              export_tangents=False, export_vertex_color="ACTIVE", export_all_vertex_colors=False,
                              export_active_vertex_color_when_no_material=True, export_yup=True)
    print("EXPORTED", path, {ob.name: triangles(ob) for ob in meshes})
