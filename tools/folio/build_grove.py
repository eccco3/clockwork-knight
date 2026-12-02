"""Builds Folio's grove, the lumber node's trees (tools/folio/grove.py), and exports them as GLB: tree<k>_lod0 and
tree<k>_lod1 for each, painted on their points as the towers are, the finest level's extras giving its trunk's
radius a metre up, `trunk`, and its height, `tall`. scripts/lumber_node.gd stands them.

  blender --background --python build_grove.py -- [--out folio_grove.glb] [--shots dir]

--shots renders the six in a row, finest and coarse.
"""
import sys, os, time
import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from sculpt import bl
from sculpt.bl import opt
from folio import grove

LEVELS = 2


def mesh_object(name, mesh, look):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(map(float, q)) for q in mesh.pts], [], mesh.faces)
    me.polygons.foreach_set("use_smooth", [True] * len(mesh.faces))
    corners = np.concatenate([np.tile(np.asarray(c[:4], dtype=np.float64), (len(f), 1)) for f, c in zip(mesh.faces, mesh.paints)])
    me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER").data.foreach_set("color", corners.ravel())
    uv = np.concatenate([np.asarray(u, dtype=np.float64) for u in mesh.uvs])
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.stack([uv[:, 0], 1.0 - uv[:, 1]], axis=1).ravel())
    me.normals_split_custom_set_from_vertices([tuple(n) for n in mesh.normals])
    me.materials.append(look)
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def main():
    t0 = time.time()
    bl.reset_scene()
    look = bl.clay("folio", base=(1.0, 1.0, 1.0), rough=0.9)
    made = []
    for k, spec in enumerate(grove.TREES):
        for lod in range(LEVELS):
            mesh, size = grove.tree(spec, lod)
            ob = mesh_object("tree%d_lod%d" % (k, lod), mesh, look)
            if lod == 0:
                ob["trunk"], ob["tall"] = size["trunk"], size["tall"]
            made.append(ob)
            print("TREE %s: %d triangles, %d points" % (ob.name, mesh.triangles(), len(mesh.pts)))
    print("BUILT t=%.1fs" % (time.time() - t0))

    if opt("--shots"):
        for lod in range(LEVELS):
            for ob in made:
                k, level = (int(s) for s in ob.name[4:].split("_lod"))
                ob.location = ((k - 2.5) * 7.5, 0.0, 0.0)
                ob.hide_render = level != lod
            lights = [("key", (12.0, -30.0, 24.0), 60000, 12.0, (1.0, 0.95, 0.88)),
                      ("fill", (-25.0, -20.0, 8.0), 15000, 15.0, (0.8, 0.88, 1.0)),
                      ("rim", (5.0, 30.0, 20.0), 30000, 12.0, (1, 1, 1))]
            bl.turnaround(os.path.join(opt("--shots"), "grove_lod%d.png" % lod), [0, (0, 25)], (0.0, 0.0, 3.8), 46.0,
                          (1600, 560), lights, 24)
        for ob in made:
            ob.location = (0.0, 0.0, 0.0)
            ob.hide_render = False
    if opt("--out"):
        bl.export_glb(opt("--out"), made, export_extras=True, export_tangents=False, export_vertex_color="ACTIVE",
                      export_all_vertex_colors=False, export_active_vertex_color_when_no_material=True)
    print("DONE t=%.1fs" % (time.time() - t0))


main()
