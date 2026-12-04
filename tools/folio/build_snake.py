"""Builds the Folio style's snake: lofts her forms, rigs her, keys her clips and exports GLB with four detail levels,
flat paint and each part's number on its points and each form's way round and along in its UVs, and in the
skeleton's extras what scripts/snake.gd asks of the scene besides: each bone's flesh, what a blow jolts and the bone
that missiles aim at.

  blender --background --python build_snake.py -- [--out folio_snake.glb] [--shots dir] [--sheets] [--clip Spit]
          [--pose Spit@0.7]

--shots writes turnarounds of every detail level, as she holds herself in idle, and a close look at her face; with
--sheets a contact sheet of every clip too, or of --clip alone; --pose adds a turnaround at that moment of a clip,
or in one of her poses (--pose rear). Rest pose in Blender space: +X is the figure's left, -Y forward, +Z up.
"""
import sys, os, time
import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from sculpt import bl
from sculpt.bl import opt
from grinner.keys import FPS
from folio import rigging, snake, slither

KIND = slither.SNAKE
VIEWS = (0, -40, -90, 180, 140, (0, 70))
# Where the turnarounds look, how much they take in and how big they are; how high a clip's sheet is, and each
# clip's steps, views and how much they take in.
FULL = ((0.0, -0.05, 0.36), 2.0, (520, 560))
HIGH = 360
SHEETS = {"Idle": (8, ((0, 60), -90), 2.0), "Slither": (12, ((0, 70), -40), 2.2), "Spit": (16, (-90, -35), 2.0),
          "Flinch": (8, (-90, -35), 2.0), "Death": (16, ((0, 55), -90), 2.2)}
ACROSS = 8
GROUND, GROUND_HIT, GROUND_SHRUG = (0.55, 0.60, 0.45, 1.0), (0.80, 0.25, 0.20, 1.0), (0.25, 0.40, 0.75, 1.0)


def level(n, look):
    form = snake.build(n)
    me = bpy.data.meshes.new("%s_lod%d" % (KIND.name, n))
    me.from_pydata([tuple(p) for p in form.pts], [], form.faces)
    me.polygons.foreach_set("use_smooth", [True] * len(form.faces))
    corners = np.concatenate([np.tile(colour, (len(face), 1)) for face, colour in zip(form.faces, form.colours)])
    me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER").data.foreach_set("color", corners.ravel())
    uv = np.concatenate([np.asarray(face_uv, dtype=np.float64) for face_uv in form.uvs])
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.stack([uv[:, 0], 1.0 - uv[:, 1]], axis=1).ravel())
    me.materials.append(look)
    me.update()
    ob = bpy.data.objects.new(me.name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob, form.holds


def show(obs, one):
    for ob in obs:
        ob.hide_render = ob is not one


def turnaround(path, views, scale=FULL[1], at=FULL[0], res=FULL[2], samples=24):
    lights = bl.studio((2.3, 1.0, 2.2), (260, 90, 240), key=(1.0, 0.97, 0.92))
    bl.turnaround(path, views, at, scale, res, lights, samples)


def contact_sheet(path, skeleton, action):
    """A clip at even steps, left to right in rows of ACROSS, view after view; the camera keeps pace with the
    root, and the ground reddens while needles fly and blues while blows are shrugged off."""
    steps, views, scale = SHEETS[action.name]
    ground = bl.to_object("ground", [(x, y, z) for z in (-0.02, 0) for x, y in ((-5, -5), (5, -5), (5, 5), (-5, 5))],
                          [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    ground.data.materials.append(bl.clay("ground", base=GROUND[:3], rough=0.9, vertex_color=False))
    colour = ground.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Base Color"]
    rigging.use(skeleton, action)
    end = action.frame_range[1]
    res = (int(200 * scale), HIGH)
    strips = []
    for k in range(steps):
        frame = round(k * end / (steps if action.name in KIND.loops else steps - 1))
        bpy.context.scene.frame_set(frame)
        colour.default_value = (GROUND_HIT if KIND.within(action.name, frame / FPS, "hit", "recover") else
                                GROUND_SHRUG if KIND.within(action.name, frame / FPS, "shrug", "heed") else GROUND)
        root = skeleton.pose.bones["root"].head
        ground.location = (root.x, root.y, 0.0)
        turnaround(path + ".step.png", views, scale, (FULL[0][0] + root.x, FULL[0][1] + root.y, FULL[0][2]), res, 8)
        strips.append(bl.read_image(path + ".step.png"))
    os.remove(path + ".step.png")
    blank = np.tile(strips[0][:1, :1], (strips[0].shape[0], res[0], 1))
    rows = [np.concatenate([s[:, v * res[0]:(v + 1) * res[0]] for s in strips[k:k + ACROSS]] + [blank] * (k + ACROSS - steps),
                           axis=1) for v in range(len(views)) for k in range(0, steps, ACROSS)]
    bpy.data.images.remove(bl.save_image(path, np.concatenate(rows[::-1], axis=0)))
    bpy.data.objects.remove(ground, do_unlink=True)
    rigging.use(skeleton, None)
    print("SHEET", path)


def measure():
    """Where her lips are while needles fly, for scripts/snake.gd, and how much ground she covers slithering."""
    clip, frames = KIND.clips["Spit"]
    marks = KIND.marks["Spit"]
    for frame in range(frames + 1):
        if marks["hit"] <= frame / FPS <= marks["recover"]:
            lips = rigging.at(snake.carried(clip(frame / frames))["mouth"], snake.grown(snake.LIPS))
            print("LIPS %.2f s  ahead %.2f m  up %.2f m" % (frame / FPS, -lips[1], lips[2]))
    clip, frames = KIND.clips["Slither"]
    spans = []
    for frame in range(frames):
        joints = snake.pose(clip(frame / frames))[0]
        spans.append((-joints[:, 1].min(), -joints[:, 1].max(), np.abs(joints[:, 0]).max()))
    spans = np.array(spans)
    print("SLITHER ahead %.2f..%.2f m behind %.2f..%.2f m aside %.2f m, %.2f m a second" % (
        spans[:, 0].min(), spans[:, 0].max(), -spans[:, 1].max(), -spans[:, 1].min(), spans[:, 2].max(),
        slither._WAY.drift * snake.WAVE * FPS / frames))


def main():
    t0 = time.time()
    bl.reset_scene()
    look = bl.clay("folio", base=(1.0, 1.0, 1.0), rough=0.9)
    skeleton = rigging.armature(KIND.name, [(bone, parent, head, tail) for bone, (parent, head, tail) in snake.BONES.items()])
    levels = []
    for n in range(snake.LEVELS):
        ob, holds = level(n, look)
        rigging.bind(ob, skeleton, holds)
        levels.append(ob)
        print("LOD %s: %d triangles, %d points" % (ob.name, sum(len(p.vertices) - 2 for p in ob.data.polygons), len(ob.data.vertices)))
    print("BONES %d" % len(skeleton.data.bones))
    measure()
    only = opt("--clip")
    actions = {name: rigging.record(skeleton, name, frames, FPS, lambda s, clip=clip, frames=frames: snake.carried(clip(s * FPS / frames)))
               for name, (clip, frames) in KIND.clips.items() if opt("--out") or not only or name == only}
    rigging.use(skeleton, None)
    rigging.strike(skeleton, {})

    if opt("--out"):
        skeleton["marks"], skeleton["gait"] = KIND.marks, KIND.gait
        skeleton["flesh"], skeleton["jolted"], skeleton["aimed"] = snake.flesh(), snake.JOLTED, snake.AIMED
        rigging.shelve(skeleton, actions.values())
        bl.export_glb(opt("--out"), [skeleton] + levels, active=skeleton, export_animations=True, export_extras=True,
                      export_animation_mode="NLA_TRACKS", export_force_sampling=True, export_optimize_animation_size=False,
                      export_reset_pose_bones=True, export_skins=True, export_tangents=False, export_vertex_color="ACTIVE",
                      export_all_vertex_colors=False, export_active_vertex_color_when_no_material=True)
        for track in list(skeleton.animation_data.nla_tracks):
            skeleton.animation_data.nla_tracks.remove(track)
        rigging.strike(skeleton, {})
    if opt("--shots"):
        shots = opt("--shots")
        show(levels, levels[0])
        if opt("--pose"):
            name, _, seconds = opt("--pose").partition("@")
            if seconds:
                clip, frames = KIND.clips[name]
                rigging.strike(skeleton, snake.carried(clip(float(seconds) * FPS / frames)))
            else:
                rigging.strike(skeleton, snake.carried(KIND.poses[name]))
            turnaround(os.path.join(shots, "pose_%s.png" % name.lower()), VIEWS)
        if "--sheets" not in bl.argv or not only:
            standing = snake.carried(slither.idle(0.0))
            rigging.strike(skeleton, standing)
            turnaround(os.path.join(shots, "turnaround.png"), VIEWS)
            face = rigging.at(standing["head"], snake.grown(snake.HEAD_AT + (0.0, -0.02, 0.11)))
            turnaround(os.path.join(shots, "face.png"), (0, -35, -90, 150), 0.34 * snake.SIZE, face, (440, 440), 48)
            for ob in levels[1:]:
                show(levels, ob)
                turnaround(os.path.join(shots, "turnaround_%s.png" % ob.name[-4:]), (0, -40, (0, 70)))
            show(levels, levels[0])
            rigging.strike(skeleton, {})
            turnaround(os.path.join(shots, "rest.png"), (0, -90), 3.6, (0.0, 1.1, 0.3), (900, 340))
        for name, action in actions.items():
            if "--sheets" not in bl.argv or (only and name != only):
                continue
            contact_sheet(os.path.join(shots, "sheet_%s.png" % name.lower()), skeleton, action)
    print("DONE t=%.1fs" % (time.time() - t0))


if __name__ == "__main__":
    main()
