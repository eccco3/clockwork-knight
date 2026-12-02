"""Builds Folio's vein, the metal node's ores and loose stones (tools/folio/vein.py), and exports them as GLB,
painted on their points as the grove is.

Each ore k is ore<k>, its extras giving its kind, `kind`, how far it reaches from its middle, `reach`, and how tall it
stands, `tall`; each stone k is stone<k>. scripts/metal_node.gd lays them in its pit.

  blender --background --python build_vein.py -- [--out folio_vein.glb] [--shots dir]

--shots renders the ores in a row, then the stones.
"""
import sys, os, time
import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from sculpt import bl
from sculpt.bl import opt
from folio import vein


def mesh_object(name, work, look):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(map(float, q)) for q in work.pts], [], work.faces)
    corners = np.concatenate([np.tile(np.asarray(c[:4], dtype=np.float64), (len(f), 1)) for f, c in zip(work.faces, work.paints)])
    me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER").data.foreach_set("color", corners.ravel())
    uv = np.concatenate([np.asarray(u, dtype=np.float64) for u in work.uvs])
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.stack([uv[:, 0], 1.0 - uv[:, 1]], axis=1).ravel())
    me.materials.append(look)
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    print("MESH %-8s %5d triangles" % (name, work.triangles()))
    return ob


def main():
    t0 = time.time()
    bl.reset_scene()
    look = bl.clay("folio", base=(1.0, 1.0, 1.0), rough=0.9)
    ores, stones = [], []
    for k, spec in enumerate(vein.ORES):
        work, size = vein.ore(spec)
        ob = mesh_object("ore%d" % k, work, look)
        ob["kind"], ob["reach"], ob["tall"] = spec["kind"], size["reach"], size["tall"]
        ores.append(ob)
    for k in range(vein.STONES):
        stones.append(mesh_object("stone%d" % k, vein.stone(k), look))
    made = ores + stones
    print("BUILT t=%.1fs" % (time.time() - t0))

    if opt("--shots"):
        for k, ob in enumerate(ores):
            ob.location = ((k - 3.5) * 0.95, 0.0, 0.0)
        for k, ob in enumerate(stones):
            ob.location = ((k - 1.5) * 0.5, -1.2, 0.0)
        bl.turnaround(os.path.join(opt("--shots"), "vein.png"), [(0, 15), (-40, 35)], (0.0, -0.4, 0.15), 8.4,
                      (1600, 760), bl.studio((2.6, 1.2, 2.4), (300, 100, 260)), 24)
        for ob in made:
            ob.location = (0.0, 0.0, 0.0)
    if opt("--out"):
        bl.export_glb(opt("--out"), made, export_extras=True, export_tangents=False, export_vertex_color="ACTIVE",
                      export_all_vertex_colors=False, export_active_vertex_color_when_no_material=True)
    print("DONE t=%.1fs" % (time.time() - t0))


main()
