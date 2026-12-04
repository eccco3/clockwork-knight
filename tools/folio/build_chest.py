"""Builds Folio's chest (tools/folio/chest.py) and exports it as GLB, painted on its points as the grove is.

Its pieces: `chest`, the box about its foot, its extras giving, in Godot's metres, half the size of the box it is
solid as, `half`; `lid`, about its hinge, its extras giving where the hinge lies on the box, `hinge`; and `lumber`,
the bundle of logs inside, about its middle, its extras giving where that lies in the box, `middle`.
scripts/chest.gd stands it and opens it.

  blender --background --python build_chest.py -- [--out folio_chest.glb] [--shots dir]

--shots renders it shut from about, then open, then its lock and handle close to.
"""
import sys, os, time
import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from sculpt import bl
from sculpt.bl import opt
from folio import chest

OPENS = 105.0                                  # degrees the lid swings up (scripts/chest.gd)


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


def stand(pieces, opened):
    """Stands the pieces as the game does, the lid swung up `opened` degrees."""
    pieces["lid"].location = chest.HINGE
    pieces["lid"].rotation_euler = (np.radians(-opened), 0.0, 0.0)
    pieces["lumber"].location = chest.MIDDLE


def main():
    t0 = time.time()
    bl.reset_scene()
    look = bl.clay("folio", base=(1.0, 1.0, 1.0), rough=0.9)
    pieces = {
        "chest": mesh_object("chest", chest.box(), look, half=chest.size()),
        "lid": mesh_object("lid", chest.lid(), look, hinge=chest.godot(chest.HINGE)),
        "lumber": mesh_object("lumber", chest.lumber(), look, middle=chest.godot(chest.MIDDLE)),
    }
    made = list(pieces.values())
    print("BUILT t=%.1fs" % (time.time() - t0))

    if opt("--shots"):
        shots = opt("--shots")
        lights = bl.studio((1.6, 0.8, 1.5), (300, 100, 260))
        stand(pieces, 0.0)
        bl.turnaround(os.path.join(shots, "chest.png"), [(0, 10), (-40, 30), (-100, 15), (150, 25)], (0.0, 0.0, 0.3), 1.25,
                      (900, 900), lights, 32)
        stand(pieces, OPENS)
        bl.turnaround(os.path.join(shots, "chest_open.png"), [(-30, 40), (40, 25), (180, 30)], (0.0, 0.05, 0.42), 1.5,
                      (900, 900), lights, 32)
        stand(pieces, 0.0)
        bl.turnaround(os.path.join(shots, "chest_close.png"), [(0, 5), (-90, 10)], (0.0, -0.1, 0.33), 0.55,
                      (800, 800), lights, 32)
        for ob in made:
            ob.location = (0.0, 0.0, 0.0)
            ob.rotation_euler = (0.0, 0.0, 0.0)
    if opt("--out"):
        bl.export_glb(opt("--out"), made, export_extras=True, export_tangents=False, export_vertex_color="ACTIVE",
                      export_all_vertex_colors=False, export_active_vertex_color_when_no_material=True)
    print("DONE t=%.1fs" % (time.time() - t0))


main()
