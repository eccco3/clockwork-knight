"""Builds the Pulp style's grinner: lofts its forms, rigs it, keys its clips and exports GLB with four detail
levels, flat colour on its points, each form's grain space in its UVs and which paints may vary in UV2's second.

  blender --background --python build_grinner.py -- [--out grinner.glb] [--shots dir] [--sheets] [--clip Swipe]
          [--pose Swipe@0.4]

--shots writes turnarounds of every detail level, with --sheets a contact sheet of every clip too, or of --clip
alone; --pose adds a turnaround at that moment of a clip, and --face x,y,z,scale one of the finest level framed
there. Rest pose in Blender space: +X is the figure's left, -Y forward, +Z up.
"""
import sys, os, time
import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from sculpt import bl
from sculpt.bl import opt
from grinner.keys import FPS
from pulp import figure, motion, clips

KIND = clips.GRINNER
VIEWS = (0, -40, -90, 180, 140)
FULL = ((0.0, -0.12, 0.55), 1.55, (540, 560))
SHEETS = {"Idle": (16, (-25,), 1.6), "Walk": (12, (-90, -25), 1.8), "Swipe": (16, (-90, -25), 2.6),
          "Pounce": (20, (-90,), 2.8), "Flinch": (8, (-90, -25), 2.0), "Death": (16, (-90, -25), 2.8)}
ACROSS = 8
GROUND, GROUND_HIT, GROUND_SHRUG = (0.62, 0.52, 0.20, 1.0), (0.80, 0.25, 0.20, 1.0), (0.25, 0.40, 0.75, 1.0)


def level(n, look):
    form = figure.build(n)
    me = bpy.data.meshes.new("grinner_lod%d" % n)
    me.from_pydata([tuple(p) for p in form.pts], [], form.faces)
    me.polygons.foreach_set("use_smooth", [True] * len(form.faces))
    corners = np.concatenate([np.tile(paint[:4], (len(face), 1)) for face, paint in zip(form.faces, form.paints)])
    me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER").data.foreach_set("color", corners.ravel())
    grain = np.array(form.grain)[np.concatenate(form.faces)]
    part = np.concatenate([np.full(len(face), paint[4]) for face, paint in zip(form.faces, form.paints)])
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.stack([grain[:, 0], 1.0 - grain[:, 1]], axis=1).ravel())
    me.uv_layers.new(name="UV2").data.foreach_set("uv", np.stack([grain[:, 2], 1.0 - part], axis=1).ravel())
    me.materials.append(look)
    me.update()
    ob = bpy.data.objects.new(me.name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob, form.holds


def show(obs, one):
    for ob in obs:
        ob.hide_render = ob is not one


def turnaround(path, views, scale=FULL[1], at=(0.0, 0.0), res=FULL[2], samples=24):
    lights = bl.studio((2.3, 1.0, 2.2), (260, 90, 240), key=(1.0, 0.86, 0.7))
    bl.turnaround(path, views, (FULL[0][0] + at[0], FULL[0][1] + at[1], FULL[0][2]), scale, res, lights, samples)


def contact_sheet(path, skeleton, action):
    """A clip at even steps, left to right in rows of ACROSS, view after view; the camera keeps pace with the
    root, and the ground reddens while the hit window is open and blues while blows are shrugged off."""
    steps, views, scale = SHEETS[action.name]
    ground = bl.to_object("ground", [(x, y, z) for z in (-0.02, 0) for x, y in ((-5, -5), (5, -5), (5, 5), (-5, 5))],
                          [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    ground.data.materials.append(bl.clay("ground", base=GROUND[:3], rough=0.9, vertex_color=False))
    colour = ground.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Base Color"]
    motion.use(skeleton, action)
    end = action.frame_range[1]
    res = (int(200 * scale), 440)
    strips = []
    for k in range(steps):
        frame = round(k * end / (steps if action.name in KIND.loops else steps - 1))
        bpy.context.scene.frame_set(frame)
        colour.default_value = (GROUND_HIT if KIND.within(action.name, frame / FPS, "hit", "recover") else
                                GROUND_SHRUG if KIND.within(action.name, frame / FPS, "shrug", "heed") else GROUND)
        root = skeleton.pose.bones["root"].head
        ground.location = (root.x, root.y, 0.0)
        turnaround(path + ".step.png", views, scale, (root.x, root.y), res, 8)
        strips.append(bl.read_image(path + ".step.png"))
    os.remove(path + ".step.png")
    blank = np.tile(strips[0][:1, :1], (strips[0].shape[0], res[0], 1))
    rows = [np.concatenate([s[:, v * res[0]:(v + 1) * res[0]] for s in strips[k:k + ACROSS]] + [blank] * (k + ACROSS - steps),
                           axis=1) for v in range(len(views)) for k in range(0, steps, ACROSS)]
    bpy.data.images.remove(bl.save_image(path, np.concatenate(rows[::-1], axis=0)))
    bpy.data.objects.remove(ground, do_unlink=True)
    motion.use(skeleton, None)
    print("SHEET", path)


def reach():
    """How far ahead of its root a knuckle comes while each attack's hit window is open, for scripts/grinner.gd's
    ATTACKS to land on a foe standing in their reach."""
    for name, marks in KIND.marks.items():
        if "hit" not in marks:
            continue
        clip, frames = KIND.clips[name]
        far = 0.0
        for frame in range(frames + 1):
            if marks["hit"] <= frame / FPS <= marks["recover"]:
                carried = motion.solve(clip(frame / frames))
                root = motion.at(carried["root"], figure.JOINTS["root"])
                far = max([far] + [(root - motion.at(carried["claw" + s], figure.JOINTS["claw" + s]))[1] for s in ("_l", "_r")])
        print("REACH %-7s %.2f m" % (name, far))


def main():
    t0 = time.time()
    bl.reset_scene()
    look = bl.clay("pulp", base=(1.0, 1.0, 1.0), rough=0.9)
    skeleton = motion.armature("grinner")
    levels = []
    for n in range(figure.LEVELS):
        ob, holds = level(n, look)
        motion.bind(ob, skeleton, holds)
        levels.append(ob)
        print("LOD %s: %d triangles, %d points" % (ob.name, sum(len(p.vertices) - 2 for p in ob.data.polygons), len(ob.data.vertices)))
    print("BONES %d" % len(skeleton.data.bones))
    reach()
    only = opt("--clip")
    actions = {name: motion.record(skeleton, name, clip, frames) for name, (clip, frames) in KIND.clips.items()
               if opt("--out") or not only or name == only}
    motion.use(skeleton, None)
    motion.strike(skeleton, {})

    if opt("--out"):
        skeleton["marks"], skeleton["gait"] = KIND.marks, KIND.gait
        motion.shelve(skeleton, actions.values())
        bl.export_glb(opt("--out"), [skeleton] + levels, active=skeleton, export_animations=True, export_extras=True,
                      export_animation_mode="NLA_TRACKS", export_force_sampling=True, export_optimize_animation_size=False,
                      export_reset_pose_bones=True, export_skins=True, export_tangents=False, export_vertex_color="ACTIVE",
                      export_all_vertex_colors=False, export_active_vertex_color_when_no_material=True)
        for track in list(skeleton.animation_data.nla_tracks):
            skeleton.animation_data.nla_tracks.remove(track)
        motion.strike(skeleton, {})
    if opt("--shots"):
        shots = opt("--shots")
        show(levels, levels[0])
        if opt("--pose"):
            name, seconds = opt("--pose").split("@")
            clip, frames = KIND.clips[name]
            motion.strike(skeleton, clip(float(seconds) * FPS / frames))
            turnaround(os.path.join(shots, "pose_%s.png" % name.lower()), VIEWS, 2.4)
            motion.strike(skeleton, {})
        if opt("--face"):
            x, y, z, scale = (float(v) for v in opt("--face").split(","))
            lights = bl.studio((2.3, 1.0, 2.2), (260, 90, 240), key=(1.0, 0.86, 0.7))
            bl.turnaround(os.path.join(shots, "face.png"), (0, -35, -90), (x, y, z), scale, (500, 500), lights, 24)
        if "--sheets" not in bl.argv or not only:
            turnaround(os.path.join(shots, "turnaround.png"), VIEWS)
            for ob in levels[1:]:
                show(levels, ob)
                turnaround(os.path.join(shots, "turnaround_%s.png" % ob.name[-4:]), (0, -40))
            show(levels, levels[0])
        for name, action in actions.items():
            if "--sheets" not in bl.argv or (only and name != only):
                continue
            contact_sheet(os.path.join(shots, "sheet_%s.png" % name.lower()), skeleton, action)
    print("DONE t=%.1fs" % (time.time() - t0))


if __name__ == "__main__":
    main()
