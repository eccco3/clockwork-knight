"""Builds a Folio tower: its four detail levels and shadow stand-in from tools/folio's carpentry, its rig and clips,
and exports GLB with the missile it throws as the mesh `missile`, the realistic tower's own.

  blender --background --python build_tower.py -- [--kind arrow|lobber] [--out folio_arrow_tower.glb] [--shots dir]
          [--looks full,engine,levels,sheets]

--kind picks the arrow tower's belvedere and crossbow (tools/folio/belvedere.py), by default, or the lobber's deck and
trebuchet (derrick.py). --shots renders turnarounds of the finest level, close on the engine, of every level and the
shadow stand-in, and a sheet of each clip; --looks picks which. Each level is one mesh painted on its points, each
point's colour and its part's number for the lens (styles/folio/figure.gdshader), each corner's place on its face
in metres in its UV; glowing paint, the lobber's bombs, is its mesh's second material `folio_glow`.
tools/tower/import_tower.gd makes the levels, the stand-in and the clips work in Godot, as for the realistic towers.
"""
import sys, os, time
import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from sculpt import bl
from sculpt.bl import opt
from tower import arrow, bomb
from folio import belvedere, derrick, rigging as R

VIEWS = (0, -40, -90, 180, (-35, 25))
KINDS = {
    "arrow": dict(name="folio_arrow_tower", engine=belvedere, missile=arrow.flight,
                  zooms={"full": ((0, 0, 2.55), 6.2, (760, 1000)), "engine": ((0, -0.12, 3.30), 1.9, (900, 760))},
                  views={"engine": (0, -40, -90, (-35, 6))},
                  sheets={"Loose": ((0, 1, 2, 3, 4, 6, 9, 12, 15, 18, 21, 24), ((-90, 4), (-35, 6)), "engine", 6),
                          "Idle": ((0, 6, 12, 18), ((-35, 6),), "engine", 4)}),
    "lobber": dict(name="folio_lobber_tower", engine=derrick, missile=bomb.flight,
                   zooms={"full": ((0, 0.35, 2.3), 6.0, (820, 1000)), "engine": ((0, 0.35, 3.55), 3.0, (900, 760)),
                          "throw": ((0, 0.0, 3.75), 4.0, (760, 760))},
                   views={"engine": (0, -40, -90, (-35, 25))},
                   sheets={"Loose": ((0, 4, 7, 9, 10, 12, 15, 18, 21, 26, 33, 40, 50, 64, 80, 96, 108, 114, 120, 126, 130, 133, 138, 144),
                                     (-90,), "throw", 6),
                           "Idle": ((0, 30, 60, 90), ((-35, 15),), "engine", 4)}),
}
KIND = KINDS[opt("--kind", "arrow")]
ENGINE = KIND["engine"]


def looks():
    """The style's paint as Blender shows it: each point's colour, and the glowing ones lit from within."""
    plain = bl.clay("folio", base=(1.0, 1.0, 1.0), rough=0.9)
    glow = bl.clay("folio_glow", base=(1.0, 1.0, 1.0), rough=0.9)
    nodes = glow.node_tree.nodes
    shader = nodes["Principled BSDF"]
    points = next(n for n in nodes if n.type == "VERTEX_COLOR")
    glow.node_tree.links.new(points.outputs["Color"], shader.inputs["Emission Color"])
    shader.inputs["Emission Strength"].default_value = 0.6
    return [plain, glow]


def level(name, works, paints):
    """One mesh of the forms in `works`, the glowing ones' faces on the second material."""
    pts, holds, faces, uvs, colours = [], [], [], [], []
    for w in works:
        if w is None or not w.faces:
            continue
        base = len(pts)
        pts += w.pts
        holds += w.holds
        faces += [[base + c for c in face] for face in w.faces]
        uvs += w.uvs
        colours += w.paints
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(map(float, q)) for q in pts], [], faces)
    me.polygons.foreach_set("use_smooth", [True] * len(faces))
    corners = np.concatenate([np.tile(np.asarray(c[:4], dtype=np.float64), (len(face), 1)) for face, c in zip(faces, colours)])
    me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER").data.foreach_set("color", corners.ravel())
    uv = np.concatenate([np.asarray(u, dtype=np.float64) for u in uvs])
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.stack([uv[:, 0], 1.0 - uv[:, 1]], axis=1).ravel())
    glowing = [int(c[4] > 0.5) for c in colours]
    for look in paints[:max(glowing) + 1]:
        me.materials.append(look)
    me.polygons.foreach_set("material_index", glowing)
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob, holds


def show(obs, one):
    for ob in obs:
        ob.hide_render = ob is not one


def turnaround(path, views, zoom, samples=32):
    (x, y, z), scale, res = KIND["zooms"][zoom]
    lights = [("key", (3.0, -7.5, z + 4.0), 1900, 5.0, (1.0, 0.95, 0.88)), ("fill", (-6.2, -5.0, z + 0.8), 520, 7.5, (0.8, 0.88, 1.0)),
              ("rim", (1.2, 7.5, z + 3.8), 1300, 5.0, (1, 1, 1))]
    bl.turnaround(path, views, (x, y, z), scale, res, lights, samples)


def contact_sheet(path, skeleton, action):
    """A clip's chosen frames left to right in rows, view after view."""
    frames, views, zoom, across = KIND["sheets"][action.name]
    R.use(skeleton, action)
    width, strips = KIND["zooms"][zoom][2][0], []
    for frame in frames:
        bpy.context.scene.frame_set(frame)
        turnaround(path + ".step.png", views, zoom, 16)
        strips.append(bl.read_image(path + ".step.png"))
    os.remove(path + ".step.png")
    strips += [np.zeros_like(strips[0])] * (-len(strips) % across)
    rows = [np.concatenate([s[:, v * width:(v + 1) * width] for s in strips[k:k + across]], axis=1)
            for v in range(len(views)) for k in range(0, len(strips), across)]
    bpy.data.images.remove(bl.save_image(path, np.concatenate(rows[::-1], axis=0)))
    R.use(skeleton, None)
    print("SHEET", path)


def main():
    t0 = time.time()
    name = KIND["name"]
    bl.reset_scene()
    bpy.context.scene.render.fps = ENGINE.FPS
    paints = looks()
    skeleton = R.armature(name, ENGINE.BONES)
    levels = []
    for lod in range(4):
        ob, holds = level("%s_lod%d" % (name, lod), ENGINE.build(lod), paints)
        R.bind(ob, skeleton, holds)
        assert all(len(v.groups) for v in ob.data.vertices), "a point rides on no bone"
        levels.append(ob)
        print("LOD %s: %d triangles, %d points, %d materials" % (ob.name, sum(len(f.vertices) - 2 for f in ob.data.polygons),
                                                                 len(ob.data.vertices), len(ob.data.materials)))
    caster, holds = level(name + "_shadow", [ENGINE.shadow()], paints)
    R.bind(caster, skeleton, holds)
    print("SHADOW %s: %d triangles" % (caster.name, sum(len(f.vertices) - 2 for f in caster.data.polygons)))
    actions = {clip: R.record(skeleton, clip, frames, ENGINE.FPS, ENGINE.POSES[clip]) for clip, frames in ENGINE.CLIPS.items()}
    R.use(skeleton, None)
    R.strike(skeleton, ENGINE.idle(0.0))
    models = levels + [caster]
    print("BUILT bones=%d  t=%.1fs" % (len(ENGINE.BONES), time.time() - t0))

    if opt("--shots"):
        shots = opt("--shots")
        chosen = opt("--looks", "full,engine,levels,sheets").split(",")
        show(models, levels[0])
        if "full" in chosen:
            turnaround(os.path.join(shots, "turnaround.png"), VIEWS, "full")
        if "engine" in chosen:
            turnaround(os.path.join(shots, "engine.png"), KIND["views"]["engine"], "engine")
        if "levels" in chosen:
            for ob in levels[1:] + [caster]:
                show(models, ob)
                turnaround(os.path.join(shots, "level_%s.png" % ob.name.rsplit("_", 1)[1]), [0, (-40, 20)], "full", 16)
            show(models, levels[0])
        if "sheets" in chosen:
            for action in actions.values():
                contact_sheet(os.path.join(shots, "sheet_%s.png" % action.name.lower()), skeleton, action)
            R.strike(skeleton, ENGINE.idle(0.0))
        for ob in models:
            ob.hide_render = False
    if opt("--out"):
        skeleton["marks"], skeleton["loops"], skeleton["snaps"] = ENGINE.MARKS, ENGINE.LOOPS, ENGINE.SNAPS
        R.shelve(skeleton, actions.values())
        bl.export_glb(opt("--out"), [skeleton] + models + [KIND["missile"]("missile")], active=skeleton, export_animations=True,
                      export_extras=True, export_animation_mode="NLA_TRACKS", export_force_sampling=True,
                      export_optimize_animation_size=False, export_reset_pose_bones=True, export_skins=True,
                      export_tangents=False, export_vertex_color="ACTIVE", export_all_vertex_colors=False,
                      export_active_vertex_color_when_no_material=True)
    print("DONE t=%.1fs" % (time.time() - t0))


main()
