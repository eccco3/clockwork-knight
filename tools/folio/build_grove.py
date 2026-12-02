"""Builds Folio's grove, the lumber node's trees (tools/folio/grove.py), and the woodshed a lumberyard puts up beside
them (tools/folio/woodshed.py), and exports them as GLB, painted on their points as the towers are.

Each tree k is tree<k>_lod0 and tree<k>_lod1 standing, tree<k>_stump, and tree<k>_felled_lod0 and _lod1, all that a
felling brings down. The finest standing level's extras give its trunk's radius a metre up, `trunk`, and its height,
`tall`; the finest felled level's give where it is cut through, `cut` (Godot's metres, from the tree's foot), how far
its crown reaches from there, `reach`, and how far out from its trunk, `crown`. The woodshed is `shed`, its woodpile
`pile0` and up, a tier each, and its chopping block `block`. scripts/lumber_node.gd stands the trees, fells them and
grows them again; scripts/lumberyard.gd puts up the rest.

  blender --background --python build_grove.py -- [--out folio_grove.glb] [--shots dir]

--shots renders the six in a row, finest and coarse, then stumps before their felled tops, and the woodshed.
"""
import sys, os, time
import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from sculpt import bl
from sculpt.bl import opt
from folio import grove, woodshed

LEVELS = 2


def mesh_object(name, mesh, look):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(map(float, q)) for q in mesh.pts], [], mesh.faces)
    me.polygons.foreach_set("use_smooth", [True] * len(mesh.faces))
    corners = np.concatenate([np.tile(np.asarray(c[:4], dtype=np.float64), (len(f), 1)) for f, c in zip(mesh.faces, mesh.paints)])
    me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER").data.foreach_set("color", corners.ravel())
    uv = np.concatenate([np.asarray(u, dtype=np.float64) for u in mesh.uvs])
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.stack([uv[:, 0], 1.0 - uv[:, 1]], axis=1).ravel())
    if hasattr(mesh, "normals"):
        me.normals_split_custom_set_from_vertices([tuple(n) for n in mesh.normals])
    me.materials.append(look)
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    print("MESH %-16s %6d triangles, %6d points" % (name, sum(len(f) - 2 for f in mesh.faces), len(mesh.pts)))
    return ob


def godot(p):
    """A point of Blender's space in Godot's: +Y up, +Z toward Blender's -Y."""
    return [float(p[0]), float(p[2]), float(-p[1])]


def main():
    t0 = time.time()
    bl.reset_scene()
    look = bl.clay("folio", base=(1.0, 1.0, 1.0), rough=0.9)
    trees, stumps, felled, yard = [], [], [], []
    for k, spec in enumerate(grove.TREES):
        for lod in range(LEVELS):
            mesh, size = grove.tree(spec, lod)
            ob = mesh_object("tree%d_lod%d" % (k, lod), mesh, look)
            if lod == 0:
                ob["trunk"], ob["tall"] = size["trunk"], size["tall"]
            trees.append(ob)
            mesh, size = grove.tree(spec, lod, "felled")
            ob = mesh_object("tree%d_felled_lod%d" % (k, lod), mesh, look)
            if lod == 0:
                ob["cut"], ob["reach"], ob["crown"] = godot(size["cut"]), size["reach"], size["crown"]
            felled.append(ob)
        mesh, _ = grove.tree(spec, 0, "stump")
        stumps.append(mesh_object("tree%d_stump" % k, mesh, look))
    yard.append(mesh_object("shed", woodshed.shed(), look))
    yard.append(mesh_object("block", woodshed.block(), look))
    for k in range(woodshed.TIERS):
        yard.append(mesh_object("pile%d" % k, woodshed.tier(k), look))
    made = trees + felled + stumps + yard
    print("BUILT t=%.1fs" % (time.time() - t0))

    if opt("--shots"):
        lights = [("key", (12.0, -30.0, 24.0), 60000, 12.0, (1.0, 0.95, 0.88)),
                  ("fill", (-25.0, -20.0, 8.0), 15000, 15.0, (0.8, 0.88, 1.0)),
                  ("rim", (5.0, 30.0, 20.0), 30000, 12.0, (1, 1, 1))]

        def only(shown):
            for ob in made:
                ob.hide_render = ob not in shown

        for lod in range(LEVELS):
            row = [ob for ob in trees if ob.name.endswith("_lod%d" % lod)]
            for k, ob in enumerate(row):
                ob.location = ((k - 2.5) * 3.2, 0.0, 0.0)
            only(row)
            bl.turnaround(os.path.join(opt("--shots"), "grove_lod%d.png" % lod), [0, (0, 25)], (0.0, 0.0, 3.8), 21.0,
                          (1600, 860), lights, 24)
        row = [ob for ob in felled if ob.name.endswith("_lod0")]
        for k, (stump, top) in enumerate(zip(stumps, row)):
            stump.location = ((k - 2.5) * 3.2, -3.0, 0.0)
            top.location = ((k - 2.5) * 3.2, 0.0, 0.0)
        only(stumps + row)
        bl.turnaround(os.path.join(opt("--shots"), "grove_felled.png"), [(0, 20), (-60, 35)], (0.0, -1.0, 3.2), 22.0,
                      (1600, 860), lights, 24)
        for ob in yard:
            ob.location = (-1.45, -0.75, 0.0) if ob.name == "block" else (0.0, 0.0, 0.0)
        only(yard)
        bl.turnaround(os.path.join(opt("--shots"), "woodshed.png"), [0, (-35, 20), (-120, 15)], (0.0, -0.3, 1.0), 3.6,
                      (900, 820), bl.studio((2.6, 1.2, 2.4), (300, 100, 260)), 24)
        for ob in made:
            ob.location = (0.0, 0.0, 0.0)
            ob.hide_render = False
    if opt("--out"):
        bl.export_glb(opt("--out"), made, export_extras=True, export_tangents=False, export_vertex_color="ACTIVE",
                      export_all_vertex_colors=False, export_active_vertex_color_when_no_material=True)
    print("DONE t=%.1fs" % (time.time() - t0))


main()
