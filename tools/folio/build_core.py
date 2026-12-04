"""Builds Folio's clockwork core: the tower's four detail levels and shadow stand-in (tools/folio/core.py), which
stand still, and the four levels of all that moves (core_works.py), on a skeleton of one bone to a moving piece, and
exports them as GLB.

  blender --background --python build_core.py -- [--out folio_core.glb] [--shots dir] [--looks full,close,levels]
          [--at seconds]

Each level is one mesh painted on its points, each point's colour and its part's number for the lens
(styles/folio/figure.gdshader), each corner's place on its face in metres in its UV; glowing paint, the heart, the
lamps, the oculi and the armillary's orb, is its mesh's second material `folio_glow`. The skeleton's extras say how
the game moves each bone about its own length: `spins`, radians a second; `swings`, degrees either way and the seconds
a swing takes; `ticks`, degrees a tick and the seconds between ticks; and `tick_takes`, the seconds a tick moves in;
and its size: `court`, how far its flagstones reach, `tall`, `solids`, the boxes of its body about its middle, each
its half width, foot and top, and `posts`, the works' four posts, as core.posts() gives them.
tools/folio/import_core.gd makes the levels and the stand-in work in Godot; scripts/clockwork_core.gd moves it.

--shots renders turnarounds of the finest level whole, close on each storey and each face of the stone storey, and
of every coarser level and the stand-in, the works as they stand --at seconds on (by default 415); --looks picks which.
"""
import sys, os, time
import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from sculpt import bl
from sculpt.bl import opt
from folio import core, core_works as works, rigging as R

NAME = "folio_core"
# each close look: the views, what it looks at, how wide and the picture's size
CLOSE = {
    "base": ((0, 90, 180, -90), (0, 0, 1.6), 5.6, (900, 760)),
    "ground": (((-30, 8), (60, 8), (150, 8), (-120, 8)), (0, 0, 1.5), 6.4, (900, 700)),
    "works": ((0, -40, (-90, -12), (140, 20)), (0, 0, 4.05), 4.4, (900, 700)),
    "clock": ((0, (-40, 10), (-135, -15)), (0, 0, 6.2), 5.2, (900, 760)),
    "top": ((0, (-40, 25), (30, -20)), (0, 0, 9.9), 4.4, (800, 1000)),
}


def looks():
    """The style's paint as Blender shows it: each point's colour, and the glowing ones lit from within."""
    plain = bl.clay("folio", base=(1.0, 1.0, 1.0), rough=0.9)
    glow = bl.clay("folio_glow", base=(1.0, 1.0, 1.0), rough=0.9)
    nodes = glow.node_tree.nodes
    shader = nodes["Principled BSDF"]
    points = next(n for n in nodes if n.type == "VERTEX_COLOR")
    glow.node_tree.links.new(points.outputs["Color"], shader.inputs["Emission Color"])
    shader.inputs["Emission Strength"].default_value = 0.8
    return [plain, glow]


def level(name, work, paints):
    """One mesh of the forms in `work`, the glowing ones' faces on the second material."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(map(float, q)) for q in work.pts], [], work.faces)
    me.polygons.foreach_set("use_smooth", [True] * len(work.faces))
    corners = np.concatenate([np.tile(np.asarray(c[:4], dtype=np.float64), (len(face), 1)) for face, c in zip(work.faces, work.paints)])
    me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER").data.foreach_set("color", corners.ravel())
    uv = np.concatenate([np.asarray(u, dtype=np.float64) for u in work.uvs])
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.stack([uv[:, 0], 1.0 - uv[:, 1]], axis=1).ravel())
    glowing = [int(c[4] > 0.5) for c in work.paints]
    for look in paints[:max(glowing) + 1]:
        me.materials.append(look)
    me.polygons.foreach_set("material_index", glowing)
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    print("MESH %-22s %6d triangles, %6d points, %d materials" % (name, work.triangles(), len(work.pts), len(me.materials)))
    return ob


def show(obs, shown):
    for ob in obs:
        ob.hide_render = ob not in shown


def turnaround(path, views, target, scale, res, samples=32):
    x, y, z = target
    lights = [("key", (7.0, -17.0, z + 9.0), 9000 * (scale / 13.0) ** 2, 9.0, (1.0, 0.95, 0.88)),
              ("fill", (-14.0, -11.0, z + 2.0), 2600 * (scale / 13.0) ** 2, 14.0, (0.8, 0.88, 1.0)),
              ("rim", (3.0, 17.0, z + 8.0), 6000 * (scale / 13.0) ** 2, 9.0, (1, 1, 1))]
    bl.turnaround(path, views, target, scale, res, lights, samples)


def main():
    t0 = time.time()
    bl.reset_scene()
    paints = looks()
    skeleton = R.armature(NAME, works.BONES)
    still, moving = [], []
    for lod in range(4):
        still.append(level("%s_lod%d" % (NAME, lod), core.build(lod), paints))
        work = works.build(lod)
        ob = level("%s_works_lod%d" % (NAME, lod), work, paints)
        R.bind(ob, skeleton, work.holds)
        assert all(len(v.groups) for v in ob.data.vertices), "a moving point rides on no bone"
        moving.append(ob)
    caster = level(NAME + "_shadow", core.shadow(), paints)
    models = still + moving + [caster]
    print("BUILT bones=%d  t=%.1fs" % (len(works.BONES), time.time() - t0))

    if opt("--shots"):
        shots = opt("--shots")
        chosen = opt("--looks", "full,close,levels").split(",")
        R.strike(skeleton, works.pose(float(opt("--at", "415"))))
        show(models, (still[0], moving[0]))
        if "full" in chosen:
            turnaround(os.path.join(shots, "turnaround.png"), (0, -40, -90, 180, 90, (-35, 30)), (0, 0, 5.7), 13.2, (760, 1200))
        if "close" in chosen:
            for named, (views, target, scale, res) in CLOSE.items():
                turnaround(os.path.join(shots, "close_%s.png" % named), views, target, scale, res)
        if "levels" in chosen:
            for lod in range(1, 4):
                show(models, (still[lod], moving[lod]))
                turnaround(os.path.join(shots, "level_lod%d.png" % lod), (0, (-40, 20)), (0, 0, 5.7), 13.2, (760, 1200), 16)
            show(models, (caster,))
            turnaround(os.path.join(shots, "level_shadow.png"), (0, (-40, 20)), (0, 0, 5.7), 13.2, (760, 1200), 16)
        for ob in models:
            ob.hide_render = False
        R.strike(skeleton, works.pose(0.0))
    if opt("--out"):
        skeleton["spins"] = {bone: float(rate) for bone, rate in works.SPINS.items()}
        skeleton["swings"] = {bone: [float(v) for v in swing] for bone, swing in works.SWINGS.items()}
        skeleton["ticks"] = {bone: [float(v) for v in tick] for bone, tick in works.TICKS.items()}
        skeleton["tick_takes"] = works.TICK_TAKES
        skeleton["court"] = float(core.COURT)
        skeleton["tall"] = float(works.ORB[2] + works.RINGS[0])
        skeleton["solids"] = [[float(v) for v in box] for box in core.solids()]
        skeleton["posts"] = [float(v) for v in core.posts()]
        bl.export_glb(opt("--out"), [skeleton] + models, active=skeleton, export_animations=False, export_extras=True, export_skins=True,
                      export_tangents=False, export_vertex_color="ACTIVE", export_all_vertex_colors=False,
                      export_active_vertex_color_when_no_material=True)
    print("DONE t=%.1fs" % (time.time() - t0))


main()
