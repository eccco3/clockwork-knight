"""Carved pieces: the parts of a figure that the game dresses by material name (scripts/looks.gd). They carry
its solid grain space in place of texture coordinates, so rings and brushing run through each as through its block.

A carved piece gives name, mat, v, q, mirror and grain, the frame whose z its fibres run along. A sculpted one
brings its normals as n. One made by formula has n None: it is welded, creased where its faces turn by more than
`sharp` degrees, and given `thickness` if it is a plate. tint (points -> colours) paints a sculpted piece.
On a rigged figure a piece rides whole on its `bone`, or point by point as its `skin` (points -> bone -> shares)
says; a mirror image rides on their twins.
"""
import bpy, zlib
import numpy as np
from . import bl, build, rig, pieces as P
from .sdf import V


def part(name, mat, made, frame, mirror=False, **finish):
    """A piece made by formula in `frame`, which its grain runs along."""
    return dict(name=name, mat=mat, v=frame.w(made[0]), q=made[1], n=None, grain=frame, mirror=mirror, **finish)


def counts(detail):
    """How many sides or lattice cells `detail` leaves of a count, or of each of several."""
    one = lambda count: max(3, int(round(count * detail)))
    return lambda *given: one(*given) if len(given) == 1 else tuple(map(one, given))


def _hang(ob, pc, rest, flipped):
    shares = pc["skin"](rest) if "skin" in pc else {pc["bone"]: np.ones(len(rest))} if "bone" in pc else {}
    for bone, share in shares.items():
        group = ob.vertex_groups.new(name=rig.twin(bone) if flipped else bone)
        for i in np.nonzero(share)[0]:
            group.add([int(i)], float(share[i]), "REPLACE")


def carve(name, pieces, previews):
    """The pieces and their mirror images as one object of triangles called `name`, with a slot per material.
    Each is cut from its own block, whose place in the tree is the piece's `grain_offset` or else drawn from
    its name, so a piece keeps its grain whatever else is built.
    previews: material name -> how Blender shows it, as bl.clay's arguments."""
    objs = []
    for pc in pieces:
        rng = np.random.default_rng(zlib.crc32(pc["name"].encode()))
        for side, (v, faces, n) in enumerate(P.sides(pc)):
            ob = bl.mesh_object(pc["name"], v, faces, n, pc["tint"](v) if "tint" in pc else None, hard=n is None,
                                thickness=pc.get("thickness", 0.0), sharp=pc.get("sharp", 38.0))
            me = ob.data
            me.materials.append(bpy.data.materials.get(pc["mat"]) or bl.clay(pc["mat"], **previews[pc["mat"]]))
            co = np.empty(len(me.vertices) * 3)
            me.vertices.foreach_get("co", co)
            turn = rng.uniform(0, 2 * np.pi)
            offset = V(np.cos(turn), np.sin(turn), 0) * rng.uniform(0.05, 0.16) + V(0, 0, rng.uniform(-2, 2))
            rest = co.reshape(-1, 3) * (P.MIRROR if side else 1.0)
            bl.grain_layers(me, pc["grain"].l(rest) + pc.get("grain_offset", offset), rng.uniform(0, 1))
            _hang(ob, pc, rest, bool(side))
            objs.append(ob)
    ob = bl.join(objs, name)
    cut = ob.modifiers.new("triangles", "TRIANGULATE")
    cut.keep_custom_normals = True
    bpy.ops.object.modifier_apply(modifier=cut.name)
    return ob


def level(name, pieces, ceiling, smallest, previews, spared=()):
    """A detail level: the pieces at least `smallest` metres across as one mesh of at most `ceiling` triangles.
    The pieces named in `spared` are kept as made: collapsing would spoil a thing as thin as a cord that the rig
    then stretches."""
    kept = [pc for pc in pieces if np.ptp(pc["v"], axis=0).max() >= smallest]
    fine = [pc for pc in kept if pc["name"] in spared]
    whole = carve(name, [pc for pc in kept if pc["name"] not in spared], previews)
    ceiling -= P.triangles(fine)
    if len(whole.data.polygons) > ceiling:
        whole.name = whole.data.name = name + "_whole"
        cut = build.reduce(whole, name, ceiling, creased=True)
        bpy.data.meshes.remove(whole.data)
        cut.data.validate()                     # collapsing a small closed piece can leave two faces on the same corners
        whole = cut
    return bl.join([whole, carve(name + "_spared", fine, previews)], name) if fine else whole
