"""Builds Folio's grinner pit (tools/folio/pit.py) and exports it as GLB, painted on its points as the grove is.

One piece, `pit`: the shaft, the curb and the windlass's posts about the mouth's middle, its extras giving, in
Godot's metres, the shaft's radius and depth, `mouth` and `depth`; how far in front of its middle a grinner stands
once it has climbed out, `climbs`; how far out the ground about it lies level, `apron`; and the posts' places, half
thickness and height, `posts`. scripts/grinner_pit.gd lays the ground round it.

  blender --background --python build_pit.py -- [--out folio_pit.glb] [--shots dir]

--shots renders it on a round of ground from about, then down the shaft.
"""
import sys, os, time
import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from sculpt import bl
from sculpt.bl import opt
from folio import pit
from folio.carpentry import Work

GROUND = (0.45, 0.38, 0.31)                    # styles/folio/ground.gdshader's earth


def mesh_object(name, work, look, **extras):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(map(float, q)) for q in work.pts], [], work.faces)
    me.polygons.foreach_set("use_smooth", [True] * len(work.faces))
    corners = np.concatenate([np.tile(np.asarray(c[:4], dtype=np.float64), (len(f), 1)) for f, c in zip(work.faces, work.paints)])
    me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER").data.foreach_set("color", corners.ravel())
    uv = np.concatenate([np.asarray(u, dtype=np.float64) for u in work.uvs])
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.stack([uv[:, 0], 1.0 - uv[:, 1]], axis=1).ravel())
    me.materials.append(look)
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    for key, value in extras.items():
        ob[key] = value
    print("MESH %-7s %5d triangles" % (name, work.triangles()))
    return ob


def ground():
    """A round of earth about the mouth for the shots, as the game lays it."""
    steps = 48
    verts, quads = [], []
    for k, a in enumerate(np.linspace(0.0, 2.0 * np.pi, steps + 1)):
        for r in (pit.MOUTH, pit.APRON + 0.8):
            verts.append((r * np.sin(a), -r * np.cos(a), 0.0))
        if k:
            quads.append((2 * k - 2, 2 * k - 1, 2 * k + 1, 2 * k))
    ob = bl.to_object("ground", verts, quads)
    ob.data.materials.append(bl.clay("ground", base=GROUND, rough=0.9, vertex_color=False))
    return ob


def main():
    t0 = time.time()
    bl.reset_scene()
    look = bl.clay("folio", base=(1.0, 1.0, 1.0), rough=0.9)
    work = Work()
    for part in (pit.shaft(), pit.curb(), pit.windlass()):
        work.add(part)
    made = mesh_object("pit", work, look, mouth=pit.MOUTH, depth=pit.DEPTH, climbs=pit.CLIMBS, apron=pit.APRON,
                       posts=pit.posts())
    print("BUILT t=%.1fs" % (time.time() - t0))

    if opt("--shots"):
        shots = opt("--shots")
        lights = bl.studio((3.0, 1.6, 2.8), (420, 140, 380))
        round_ = ground()
        bl.turnaround(os.path.join(shots, "pit.png"), [(0, 25), (-60, 35), (-150, 30), (120, 45)], (0.0, 0.0, 0.35), 3.0,
                      (900, 900), lights, 32)
        bl.turnaround(os.path.join(shots, "pit_down.png"), [(0, 88), (-30, 70)], (0.0, 0.0, -0.6), 1.6, (900, 900), lights, 32)
        bpy.data.objects.remove(round_, do_unlink=True)
    if opt("--out"):
        bl.export_glb(opt("--out"), [made], export_extras=True, export_tangents=False, export_vertex_color="ACTIVE",
                      export_all_vertex_colors=False, export_active_vertex_color_when_no_material=True)
    print("DONE t=%.1fs" % (time.time() - t0))


main()
