"""Builds the Crystal dawn style's grinner: cuts its facets, rigs it, keys its clips and exports GLB with four
detail levels, vertex colour only.

  blender --background --python build_grinner.py -- [--out grinner.glb] [--shots dir] [--sheets] [--clip Swipe]
          [--pose Swipe@0.4]

--shots writes turnarounds of every detail level, with --sheets a contact sheet of every clip too, or of --clip
alone; --pose adds a turnaround at that moment of a clip. Rest pose in Blender space: +X is the figure's left, -Y forward, +Z up.
"""
import sys, os, time
import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from sculpt import bl
from sculpt.bl import opt
from grinner.keys import FPS
from crystal_dawn import figure, motion, clips
from crystal_dawn.cut import LEVELS

KIND = clips.GRINNER
THIN = {}                                        # the share of its triangles a level keeps beyond what it drops
VIEWS = (0, -40, -90, 180, 140)
FULL = ((0.0, 0.0, 0.68), 1.5, (520, 600))
SHEETS = {"Idle": (16, (-25,), 1.5), "Waddle": (10, (-90, -25), 1.5), "Swipe": (16, (-90, -25), 2.0),
          "Pounce": (20, (-90,), 2.3), "Flinch": (8, (-90, -25), 1.7), "Death": (16, (-90, -25), 2.3)}
ACROSS = 8
GROUND, GROUND_HIT, GROUND_SHRUG = (0.42, 0.62, 0.52, 1.0), (0.80, 0.25, 0.20, 1.0), (0.25, 0.40, 0.75, 1.0)


def level(cut, colours, n, look):
    pts, faces, cols, holds = cut.mesh(n, colours)
    me = bpy.data.meshes.new("grinner_lod%d" % n)
    me.from_pydata([tuple(p) for p in pts], [], faces)
    me.polygons.foreach_set("use_smooth", [True] * len(faces))
    me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER").data.foreach_set("color", np.c_[np.repeat(cols, 3, axis=0), np.ones(len(faces) * 3)].ravel())
    me.materials.append(look)
    me.update()
    ob = bpy.data.objects.new(me.name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob, holds


def thin(ob, share):
    bpy.context.view_layer.objects.active = ob
    ob.modifiers.new("thin", "DECIMATE").ratio = share
    bpy.ops.object.modifier_move_to_index(modifier="thin", index=0)
    bpy.ops.object.modifier_apply(modifier="thin")


def flat(obs, yes):
    for ob in obs:
        ob.data.polygons.foreach_set("use_smooth", [not yes] * len(ob.data.polygons))
        ob.data.update()


def show(obs, one):
    for ob in obs:
        ob.hide_render = ob is not one


def turnaround(path, views, scale=FULL[1], at=(0.0, 0.0), res=FULL[2], samples=24):
    lights = bl.studio((2.3, 1.0, 2.2), (260, 70, 220), key=(1.0, 0.93, 0.84))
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
    res = (int(260 * scale), 420)
    strips = []
    for k in range(steps):
        frame = round(k * end / (steps if action.name in KIND.loops else steps - 1))
        bpy.context.scene.frame_set(frame)
        colour.default_value = (GROUND_HIT if KIND.within(action.name, frame / FPS, "hit", "recover") else
                                GROUND_SHRUG if KIND.within(action.name, frame / FPS, "shrug", "heed") else GROUND)
        root = skeleton.pose.bones["root"].head
        ground.location = (root.x, root.y, 0.0)
        turnaround(path + ".step.png", views, scale, (root.x, root.y), res, 12)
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
    """How far ahead of its root a claw comes while each attack's hit window is open, for scripts/grinner.gd's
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
    cut = figure.cut()
    colours = cut.tinted(figure.PAL["deep"], figure.DEEPEN, figure.JITTER)
    look = bl.clay("facets", base=(1.0, 1.0, 1.0), rough=0.7)
    skeleton = motion.armature("grinner")
    levels = []
    for n in range(LEVELS):
        ob, holds = level(cut, colours, n, look)
        motion.bind(ob, skeleton, holds)
        if n in THIN:
            thin(ob, THIN[n])
        levels.append(ob)
        print("LOD %s: %d triangles, %d points" % (ob.name, len(ob.data.polygons), len(ob.data.vertices)))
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
        flat(levels, True)
        show(levels, levels[0])
        if opt("--pose"):
            name, seconds = opt("--pose").split("@")
            clip, frames = KIND.clips[name]
            motion.strike(skeleton, clip(float(seconds) * FPS / frames))
            turnaround(os.path.join(shots, "pose_%s.png" % name.lower()), VIEWS, 2.0)
            motion.strike(skeleton, {})
        turnaround(os.path.join(shots, "turnaround.png"), VIEWS)
        motion.strike(skeleton, clips.borne({}))
        turnaround(os.path.join(shots, "turnaround_bearing.png"), VIEWS)
        motion.strike(skeleton, {})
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
