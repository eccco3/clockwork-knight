"""Builds Folio's clockwork lumberjack (tools/folio/lumberjack.py): three detail levels and a shadow stand-in on one
rig, its clips, and exports GLB. tools/folio/import_lumberjack.gd makes the levels, the stand-in and the clips work in
Godot; scripts/lumberjack.gd moves it.

  blender --background --python build_lumberjack.py -- [--out folio_lumberjack.glb] [--shots dir]

--shots renders a turnaround of the finest level, each level and the stand-in, and a sheet of each clip.
"""
import sys, os, time
import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from sculpt import bl
from sculpt.bl import opt
from folio import lumberjack as J, rigging as R

NAME = "folio_lumberjack"
LEVELS = 3
TARGET, SCALE = (0.0, 0.0, 0.46), 1.25
LIGHTS = [("key", (2.0, -5.0, 4.0), 900, 3.0, (1.0, 0.95, 0.88)), ("fill", (-4.0, -3.5, 1.4), 260, 4.0, (0.8, 0.88, 1.0)),
          ("rim", (1.0, 5.0, 3.5), 600, 3.0, (1, 1, 1))]
SHEETS = {"Idle": 8, "Walk": 6, "Chop": 10, "Carry": 6}


def level(name, work, look):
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
    print("MESH %-24s %6d triangles, %6d points" % (name, work.triangles(), len(work.pts)))
    return ob


def show(obs, one):
    for ob in obs:
        ob.hide_render = ob is not one


def sheet(path, skeleton, action, frames, views):
    """A clip's frames left to right, a row for each view."""
    R.use(skeleton, action)
    width, strips = 520, []
    for frame in frames:
        bpy.context.scene.frame_set(frame)
        bl.turnaround(path + ".step.png", views, TARGET, SCALE, (width, 640), LIGHTS, 12)
        strips.append(bl.read_image(path + ".step.png"))
    os.remove(path + ".step.png")
    rows = [np.concatenate([s[:, v * width:(v + 1) * width] for s in strips], axis=1) for v in range(len(views))]
    bpy.data.images.remove(bl.save_image(path, np.concatenate(rows[::-1], axis=0)))
    R.use(skeleton, None)
    print("SHEET", path)


def godot(q):
    return [float(q[0]), float(q[2]), float(-q[1])]


def main():
    t0 = time.time()
    bl.reset_scene()
    bpy.context.scene.render.fps = J.FPS
    look = bl.clay("folio", base=(1.0, 1.0, 1.0), rough=0.9)
    skeleton = R.armature(NAME, J.BONES)
    levels = []
    for lod in range(LEVELS):
        work = J.build(lod)
        ob = level("%s_lod%d" % (NAME, lod), work, look)
        R.bind(ob, skeleton, work.holds)
        assert all(len(v.groups) for v in ob.data.vertices), "a point rides on no bone"
        levels.append(ob)
    work = J.shadow()
    caster = level(NAME + "_shadow", work, look)
    R.bind(caster, skeleton, work.holds)
    actions = {clip: R.record(skeleton, clip, frames, J.FPS, J.POSES[clip]) for clip, frames in J.CLIPS.items()}
    R.use(skeleton, None)
    R.strike(skeleton, J.idle(0.0))
    models = levels + [caster]
    for (clip, side), miss in sorted(J.misses().items()):
        if miss > 0.01:
            print("WARNING %s: the %s mitten falls %.3f m short" % (clip, side, miss))
    print("BUILT t=%.1fs" % (time.time() - t0))

    if opt("--shots"):
        shots = opt("--shots")
        show(models, levels[0])
        R.use(skeleton, actions["Idle"])
        bpy.context.scene.frame_set(0)
        bl.turnaround(os.path.join(shots, "turnaround.png"), (0, -40, -90, 180, (-35, 25)), TARGET, SCALE, (640, 760), LIGHTS, 32)
        for ob in levels[1:] + [caster]:
            show(models, ob)
            bl.turnaround(os.path.join(shots, "level_%s.png" % ob.name.rsplit("_", 1)[1]), (0, (-40, 20)), TARGET, SCALE,
                          (640, 760), LIGHTS, 16)
        R.use(skeleton, None)
        show(models, levels[0])
        for clip, action in actions.items():
            count = J.CLIPS[clip]
            frames = [round(k * count / SHEETS[clip]) for k in range(SHEETS[clip])]
            if clip == "Chop":
                frames = sorted(set(frames + [round(J.HIT * J.FPS)]))
            sheet(os.path.join(shots, "sheet_%s.png" % clip.lower()), skeleton, action, frames, ((-90, 5), (-30, 15)))
        R.strike(skeleton, J.idle(0.0))
        for ob in models:
            ob.hide_render = False
    if opt("--out"):
        edge_at, edge = J.strike()
        skeleton["marks"], skeleton["loops"] = J.MARKS, J.LOOPS
        skeleton["strike"], skeleton["edge"] = godot(edge_at), godot(edge)
        skeleton["speed"] = 2.0 * J.STRIDE / J.WALK
        R.shelve(skeleton, actions.values())
        bl.export_glb(opt("--out"), [skeleton] + models, active=skeleton, export_animations=True, export_extras=True,
                      export_animation_mode="NLA_TRACKS", export_force_sampling=True, export_optimize_animation_size=False,
                      export_reset_pose_bones=True, export_skins=True, export_tangents=False, export_vertex_color="ACTIVE",
                      export_all_vertex_colors=False, export_active_vertex_color_when_no_material=True)
    print("DONE t=%.1fs" % (time.time() - t0))


main()
