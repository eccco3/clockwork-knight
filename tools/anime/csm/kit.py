"""A figure of the Chainsaw Man take as pieces of one mesh: tubes lofted through stations and blobs wrapped round
a sculpt, each riding on bones, each with a place in the figure's paint chart (UVMap) and the width of its ink line
(UV2.x, 0 for none). Points are metres in Blender's space: +X the figure's left, -Y forward, +Z up.

A chart is a rectangle (x0, y0, x1, y1) of the paint, 0..1 from the bottom left. A tube lays its turn round (0 at
the back, 0.5 in front along `front`) across the rectangle and its length up it; a blob is laid from the front, or
from the back where it faces away.
"""
import math
import bpy
import numpy as np
from mathutils import Vector

SKIN_MOST = 4


def unit(v):
    v = np.asarray(v, dtype=np.float64)
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


class Piece:
    """Points, faces (tuples of point indices), per-corner chart places, per-point normals, holds (bone -> share,
    or one bone's name for the whole piece) and ink widths."""

    def __init__(self, name, v, faces, uv, n, holds, ink):
        self.name, self.v, self.faces, self.uv, self.n = name, np.asarray(v, float), faces, uv, unit(n)
        self.holds = holds
        self.ink = np.broadcast_to(np.asarray(ink, float), (len(self.v),)).copy()

    def mirrored(self, swap=lambda bone: bone[:-2] + {"_l": "_r", "_r": "_l"}[bone[-2:]] if bone[-2:] in ("_l", "_r") else bone):
        flip = np.array([-1.0, 1.0, 1.0])
        def swapped(h):
            return swap(h) if isinstance(h, str) else {swap(b): w for b, w in h.items()} if isinstance(h, dict) else h
        holds = [swapped(h) for h in self.holds] if isinstance(self.holds, list) else swapped(self.holds)
        return Piece(self.name + "_m", self.v * flip, [f[::-1] for f in self.faces], [u[::-1] for u in self.uv],
                     self.n * flip, holds, self.ink)


def frames(path, front):
    """Each station's run along the path, and a pair square to it with the first as near `front` as it can be."""
    path = np.asarray(path, float)
    run = np.gradient(path, axis=0)
    run = unit(run)
    front = np.broadcast_to(np.asarray(front, float), path.shape)
    across = unit(np.cross(run, front))
    bad = np.linalg.norm(np.cross(run, front), axis=1) < 1e-6
    across[bad] = unit(np.cross(run[bad], [0.0, 0.0, 1.0]))
    toward = unit(np.cross(across, run))
    return run, across, toward


def tube(name, path, radii, sides, chart, holds, ink=1.0, front=(0, -1, 0), caps=(True, True), shape=None,
         ink_ends=None):
    """A tube through the stations `path`, radii (N,) or (N, 2) across and toward the front, or (N, 3) across,
    front and back. `shape(t, a)` scales the radius at station share t and turn a (0 at the back). `holds` is one
    bone, or a hold per station. Returns the piece."""
    path = np.asarray(path, float)
    m = len(path)
    r = np.asarray(radii, float)
    r = np.stack([r, r, r], 1) if r.ndim == 1 else np.concatenate([r, r[:, 1:2]], 1) if r.shape[1] == 2 else r
    run, across, toward = frames(path, front)
    along = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))])
    t = along / max(along[-1], 1e-9)
    verts, normals, uvs, hold_of, inks = [], [], [], [], []
    x0, y0, x1, y1 = chart
    ring_ids = []
    for i in range(m):
        ids = []
        for s in range(sides + 1):
            a = s / sides
            ang = 2 * math.pi * a
            # turn 0 lies at the back, 0.5 in front
            c, sn = -math.cos(ang), math.sin(ang)
            ry = r[i, 1] if c > 0 else r[i, 2]
            k = shape(t[i], a) if shape else 1.0
            out = across[i] * sn * r[i, 0] * k + toward[i] * c * ry * k
            verts.append(path[i] + out)
            lo, hi = max(i - 1, 0), min(i + 1, m - 1)
            slope = (r[hi, 0] - r[lo, 0]) * k / max(along[hi] - along[lo], 1e-9)
            normals.append(unit(across[i] * sn / max(r[i, 0], 1e-6) + toward[i] * c / max(ry, 1e-6)) - run[i] * slope)
            uvs.append((x0 + (x1 - x0) * a, y0 + (y1 - y0) * t[i]))
            hold_of.append(holds if isinstance(holds, str) or holds is None else holds[i])
            inks.append(ink if ink_ends is None else np.interp(t[i], [0, 1], ink_ends))
            ids.append(len(verts) - 1)
        ring_ids.append(ids)
    faces, fuv = [], []
    for i in range(m - 1):
        for s in range(sides):
            f = (ring_ids[i][s], ring_ids[i + 1][s], ring_ids[i + 1][s + 1], ring_ids[i][s + 1])
            faces.append(f)
            fuv.append([uvs[k] for k in f])
    for end, cap in ((0, caps[0]), (m - 1, caps[1])):
        if not cap or r[end].max() < 1e-6:
            continue
        centre = len(verts)
        verts.append(path[end].copy())
        normals.append(-run[end] if end == 0 else run[end])
        uvs.append((x0 + (x1 - x0) * 0.5, y0 + (y1 - y0) * t[end]))
        hold_of.append(holds if isinstance(holds, str) or holds is None else holds[end])
        inks.append(inks[ring_ids[end][0]])
        for s in range(sides):
            a, b = ring_ids[end][s], ring_ids[end][s + 1]
            f = (b, centre, a) if end == 0 else (a, centre, b)
            faces.append(f)
            fuv.append([uvs[k] for k in f])
    return Piece(name, verts, faces, fuv, normals, holds if isinstance(holds, str) else hold_of, inks)


def blob(name, field, a, b, extent, dims, chart, frame, holds, ink=1.0, subdivide=0):
    """A sculpt `field` wrapped from the inner segment a-b (tools/sculpt/mesher). `frame` is (origin, half width,
    half height, up, front): the box of the figure's space that the chart's rectangle shows, looked at from the
    front; faces that look back are laid on the chart's mirror, its right half. Returns the piece and the faces'
    side (+1 front, -1 back)."""
    from sculpt import mesher
    from sculpt import sdf as S
    v, q, n = mesher.wrap(field, a, b, extent, dims)
    for _ in range(subdivide):
        v, q = mesher.catmull_once(v, q)
        for _ in range(6):
            v = v - S.gradient(field, v) * field(v)[:, None]
        n = S.gradient(field, v)
    origin, hw, hh, up, front = (np.asarray(x, float) if not np.isscalar(x) else x for x in frame)
    side = unit(np.cross(up, front))
    rel = v - origin
    px, py, pz = rel @ side, rel @ up, rel @ front
    x0, y0, x1, y1 = chart
    mid = 0.5 * (x0 + x1)
    faces, fuv, sides = [], [], []
    for f in q:
        looks = pz[list(f)].mean() >= 0.0
        uv = []
        for k in f:
            u = 0.5 + 0.5 * px[k] / hw
            if looks:
                uu = x0 + (mid - x0) * np.clip(u, 0.0, 1.0)
            else:
                uu = mid + (x1 - mid) * np.clip(u, 0.0, 1.0)
            vv = y0 + (y1 - y0) * np.clip(0.5 + 0.5 * py[k] / hh, 0.0, 1.0)
            uv.append((uu, vv))
        faces.append(tuple(int(k) for k in f))
        fuv.append(uv)
        sides.append(1 if looks else -1)
    return Piece(name, v, faces, fuv, n, holds, ink), np.array(sides)


def surface_point(field, origin, way, far=0.3, steps=60):
    """Where the ray from `origin` along `way` last leaves the sculpt, and the outward normal there."""
    from sculpt import sdf as S
    way = unit(way)
    ts = np.linspace(far, 0.0, steps)
    pts = origin + ts[:, None] * way
    d = field(pts)
    inside = np.nonzero(d < 0)[0]
    if not len(inside):
        return origin, way
    k = inside[0]
    lo, hi = ts[k], ts[max(k - 1, 0)]
    for _ in range(30):
        mid = 0.5 * (lo + hi)
        if field((origin + mid * way)[None])[0] < 0:
            lo = mid
        else:
            hi = mid
    p = origin + lo * way
    return p, S.normalize(S.gradient(field, p[None]))[0]


def ellipsoid_piece(name, centre, radii, axes, rings, sides, chart, holds, ink=1.0, front=None):
    """An ellipsoid with radii along the columns of `axes`, its chart laid by latitude and turn: turn 0.5 looks
    along the second axis (or `front`), latitude 0 at the end of the third."""
    centre = np.asarray(centre, float)
    axes = np.asarray(axes, float)
    verts, normals, ids = [], [], []
    x0, y0, x1, y1 = chart
    uvs = []
    for i in range(rings + 1):
        th = math.pi * i / rings
        row = []
        for s in range(sides + 1):
            ph = 2 * math.pi * s / sides
            d = np.array([math.sin(th) * math.sin(ph), math.sin(th) * math.cos(ph), math.cos(th)])
            local = d * radii
            verts.append(centre + axes @ local)
            normals.append(axes @ (d / np.asarray(radii)))
            uvs.append((x0 + (x1 - x0) * s / sides, y1 - (y1 - y0) * i / rings))
            row.append(len(verts) - 1)
        ids.append(row)
    faces, fuv = [], []
    for i in range(rings):
        for s in range(sides):
            f = (ids[i][s], ids[i][s + 1], ids[i + 1][s + 1], ids[i + 1][s])
            if i == 0:
                f = (ids[i][s], ids[i + 1][s + 1], ids[i + 1][s])
            elif i == rings - 1:
                f = (ids[i][s], ids[i][s + 1], ids[i + 1][s])
            faces.append(f)
            fuv.append([uvs[k] for k in f])
    return Piece(name, verts, faces, fuv, normals, holds, ink)


def slab(name, outline, thickness, chart, holds, ink=1.0, normal=None, bevel=0.0):
    """A flat plate: the polygon `outline` (points in order, roughly planar) given `thickness` along its
    normal. Its chart is the outline's bounding box seen from the front face."""
    outline = np.asarray(outline, float)
    c = outline.mean(0)
    if normal is None:
        normal = np.zeros(3)
        for i in range(len(outline)):
            normal += np.cross(outline[i] - c, outline[(i + 1) % len(outline)] - c)
    normal = unit(normal)
    e1 = unit(outline[0] - c - normal * np.dot(outline[0] - c, normal))
    e2 = np.cross(normal, e1)
    xs, ys = (outline - c) @ e1, (outline - c) @ e2
    lo, hi = np.array([xs.min(), ys.min()]), np.array([xs.max(), ys.max()])
    x0, y0, x1, y1 = chart

    def place(p):
        q = ((np.array([(p - c) @ e1, (p - c) @ e2]) - lo) / np.maximum(hi - lo, 1e-9))
        return (x0 + (x1 - x0) * q[0], y0 + (y1 - y0) * q[1])

    n = len(outline)
    shrink = (outline - c) * (1.0 - bevel)
    top = [c + s + normal * thickness * 0.5 for s in shrink]
    bot = [c + s - normal * thickness * 0.5 for s in shrink]
    rim_t = [p + normal * thickness * 0.5 * (1 - bevel) for p in outline]
    rim_b = [p - normal * thickness * 0.5 * (1 - bevel) for p in outline]
    verts = top + bot + rim_t + rim_b + [c + normal * thickness * 0.5, c - normal * thickness * 0.5]
    normals = [normal] * n + [-normal] * n
    for p in outline:
        out = unit(p - c)
        normals.append(unit(out + normal * 0.6))
    for p in outline:
        out = unit(p - c)
        normals.append(unit(out - normal * 0.6))
    normals += [normal, -normal]
    ct, cb = 4 * n, 4 * n + 1
    faces, fuv = [], []
    for i in range(n):
        j = (i + 1) % n
        for f in ((ct, i, j), (cb, n + j, n + i), (i, 2 * n + i, 2 * n + j, j), (2 * n + i, 3 * n + i, 3 * n + j, 2 * n + j),
                  (3 * n + i, n + i, n + j, 3 * n + j)):
            faces.append(f)
            fuv.append([place(verts[k]) for k in f])
    return Piece(name, verts, faces, fuv, normals, holds, ink)


def sheet(name, grid, thickness, chart, holds, ink=1.0, out=None):
    """A thin cloth or plate through `grid` (rows down it, columns across, as seen from the side `out` faces, by
    default the rows' cross product), `thickness` through, its front and back both laid on `chart` as seen from
    the front. `holds(i, j)` gives each grid point's hold."""
    grid = np.asarray(grid, float)
    rows, cols = grid.shape[:2]
    down = np.gradient(grid, axis=0)
    across = np.gradient(grid, axis=1)
    n = unit(np.cross(across, down))
    flip = out is not None and np.dot(n.reshape(-1, 3).mean(0), out) < 0
    if flip:
        n = -n
    x0, y0, x1, y1 = chart
    verts, normals, uvs, hs = [], [], [], []
    for side in (1.0, -1.0):
        for i in range(rows):
            for j in range(cols):
                verts.append(grid[i, j] + n[i, j] * thickness * 0.5 * side)
                normals.append(n[i, j] * side)
                uvs.append((x0 + (x1 - x0) * j / (cols - 1), y1 - (y1 - y0) * i / (rows - 1)))
                hs.append(holds(i, j))
    at = lambda side, i, j: side * rows * cols + i * cols + j
    faces, fuv = [], []
    for i in range(rows - 1):
        for j in range(cols - 1):
            f = (at(0, i, j), at(0, i, j + 1), at(0, i + 1, j + 1), at(0, i + 1, j))
            b = (at(1, i, j), at(1, i + 1, j), at(1, i + 1, j + 1), at(1, i, j + 1))
            for q in (f, b):
                q = q[::-1] if flip else q
                faces.append(q)
                fuv.append([uvs[k] for k in q])
    rim = [(0, j) for j in range(cols)] + [(i, cols - 1) for i in range(1, rows)] + \
          [(rows - 1, j) for j in range(cols - 2, -1, -1)] + [(i, 0) for i in range(rows - 2, 0, -1)]
    for k in range(len(rim)):
        (i0, j0), (i1, j1) = rim[k], rim[(k + 1) % len(rim)]
        q = (at(0, i0, j0), at(1, i0, j0), at(1, i1, j1), at(0, i1, j1))
        q = q[::-1] if flip else q
        faces.append(q)
        fuv.append([uvs[k2] for k2 in q])
    return Piece(name, verts, faces, fuv, normals, hs, ink)


def merged_normals(v, n, digits=5):
    """Points that stand together share one normal, so a chart's seams do not split the ink line."""
    keys = np.round(v, digits)
    _, inv = np.unique(keys, axis=0, return_inverse=True)
    inv = inv.ravel()
    acc = np.zeros((inv.max() + 1, 3))
    np.add.at(acc, inv, n)
    return unit(acc[inv])


def build(name, pieces, bones, weigh=None, material="paint"):
    """One mesh object of all `pieces`: UVMap the chart, UV2.x the ink width, vertex groups from the holds (or
    from weigh(points) -> (N, len(bones)) for pieces whose holds are None)."""
    vs, ns, faces, fuv, inks, holds = [], [], [], [], [], []
    base = 0
    for pc in pieces:
        vs.append(pc.v)
        ns.append(pc.n)
        inks.append(pc.ink)
        faces += [tuple(k + base for k in f) for f in pc.faces]
        fuv += pc.uv
        h = pc.holds
        holds += [h] * len(pc.v) if isinstance(h, str) or h is None else list(h)
        base += len(pc.v)
    v = np.concatenate(vs)
    n = merged_normals(v, np.concatenate(ns))
    ink = np.concatenate(inks)
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(p) for p in v], [], faces)
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.update()
    uv = me.uv_layers.new(name="UVMap")
    uv2 = me.uv_layers.new(name="UV2")
    # from_pydata keeps the faces' corner order, so the loops run face by face as given
    corner_uv = np.array([c for f in fuv for c in f], dtype=np.float64)
    vi = np.empty(len(me.loops), dtype=np.int64)
    me.loops.foreach_get("vertex_index", vi)
    uv.data.foreach_set("uv", corner_uv.ravel())
    uv2.data.foreach_set("uv", np.stack([ink[vi], np.zeros(len(vi))], 1).ravel())
    me.normals_split_custom_set_from_vertices([tuple(x) for x in n])
    me.materials.append(bpy.data.materials.get(material) or bpy.data.materials.new(material))
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    w = np.zeros((len(v), len(bones)))
    index = {b: k for k, b in enumerate(bones)}
    loose = np.array([h is None for h in holds])
    if loose.any():
        w[loose] = weigh(v[loose])
    for i, h in enumerate(holds):
        if h is None:
            continue
        if isinstance(h, str):
            w[i, index[h]] = 1.0
        else:
            for b, share in h.items():
                w[i, index[b]] += share
    if w.shape[1] > SKIN_MOST:
        w[w < np.sort(w, axis=1)[:, -SKIN_MOST, None]] = 0.0
    w /= np.maximum(w.sum(1, keepdims=True), 1e-12)
    for k, b in enumerate(bones):
        held = np.nonzero(w[:, k] > 1e-4)[0]
        if len(held):
            g = ob.vertex_groups.new(name=b)
            for i in held:
                g.add([int(i)], float(w[i, k]), "REPLACE")
    return ob


def triangles(ob):
    return sum(len(p.vertices) - 2 for p in ob.data.polygons)


def reduce(base, name, ceiling):
    """A copy of `base` collapsed to at most `ceiling` triangles, its normals and ink widths carried over."""
    ob = base.copy()
    ob.data = base.data.copy()
    ob.name = ob.data.name = name
    bpy.context.scene.collection.objects.link(ob)
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.modifier_apply(modifier=ob.modifiers.new("triangles", "TRIANGULATE").name)
    dec = ob.modifiers.new("collapse", "DECIMATE")
    dec.ratio = min(0.98 * ceiling / max(triangles(ob), 1), 1.0)
    dec.use_collapse_triangulate = True
    bpy.ops.object.modifier_apply(modifier=dec.name)
    nrm = ob.modifiers.new("normals", "DATA_TRANSFER")
    nrm.object = base
    nrm.use_loop_data = True
    nrm.data_types_loops = {"CUSTOM_NORMAL"}
    nrm.loop_mapping = "POLYINTERP_NEAREST"
    bpy.ops.object.modifier_apply(modifier=nrm.name)
    return ob


def armature_from(bones, name):
    """An armature of (name, parent, head, tail)."""
    ob = bpy.data.objects.new(name, bpy.data.armatures.new(name))
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.mode_set(mode="EDIT")
    for bone, parent, head, tail in bones:
        b = ob.data.edit_bones.new(bone)
        b.head, b.tail = Vector(head), Vector(tail)
        if parent:
            b.parent = ob.data.edit_bones[parent]
    bpy.ops.object.mode_set(mode="OBJECT")
    return ob


def attach(ob, skeleton):
    ob.parent = skeleton
    ob.modifiers.new("rig", "ARMATURE").object = skeleton
