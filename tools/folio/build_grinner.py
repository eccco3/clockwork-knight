"""Builds the Folio style's grinner, or with --kind scuttler its scuttler: lofts its forms, rigs it, keys its clips
and exports GLB with four detail levels, flat paint and each part's number on its points and each form's way round
and along in its UVs.

  blender --background --python build_grinner.py -- [--kind scuttler] [--out grinner.glb] [--shots dir] [--sheets]
          [--clip Swipe] [--pose Swipe@0.4]

--shots writes turnarounds of every detail level, the scuttler's crouched as it prowls, with --sheets a contact
sheet of every clip too, or of --clip alone; --pose adds a turnaround at that moment of a clip, or in one of the
kind's poses (--pose gape). Rest pose in Blender space: +X is the figure's left, -Y forward, +Z up.
"""
import sys, os, time
import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from sculpt import bl
from sculpt.bl import opt
from grinner.keys import FPS
from folio import figure, motion, clips, scuttle, pit

SCUTTLING = opt("--kind", "grinner") == "scuttler"
KIND, SOLVE = (scuttle.SCUTTLER, scuttle.carried) if SCUTTLING else (clips.GRINNER, motion.solve)
VIEWS = (0, -40, -90, 180, 140)
# Where the turnarounds look, how much they take in and the pose they stand in; how high a clip's sheet is, and
# each clip's steps, views and how much they take in.
if SCUTTLING:
    FULL, STANCE, HIGH = ((0.0, -0.05, 0.38), 1.5, (640, 480)), KIND.poses["prowl"], 320
    SHEETS = {"Idle": (16, (-25,), 1.7), "Run": (14, (-90, -25), 2.0), "Bite": (16, (-90, -25), 2.0),
              "Pounce": (20, (-90,), 2.8), "Flinch": (8, (-90, -25), 1.8), "Death": (16, (-90, -25), 2.2)}
else:
    FULL, STANCE, HIGH = ((0.0, -0.05, 0.64), 1.45, (520, 600)), None, 400
    SHEETS = {"Idle": (16, (-25,), 1.5), "Waddle": (12, (-90, -25), 1.5), "Swipe": (16, (-90, -25), 2.4),
              "Pounce": (20, (-90,), 2.6), "Flinch": (8, (-90, -25), 1.8), "Death": (16, (-90, -25), 2.6),
              "Climb": (16, (-90, -25), 2.2)}
# A clip played in a pit's shaft (tools/folio/pit.py): its sheet cuts the mouth in the ground and reaches down to
# the shaft's floor.
SHAFTS = {"Climb": (pit.MOUTH, pit.DEPTH, pit.CLIMBS)}
ACROSS = 8
GROUND, GROUND_HIT, GROUND_SHRUG = (0.55, 0.60, 0.45, 1.0), (0.80, 0.25, 0.20, 1.0), (0.25, 0.40, 0.75, 1.0)


def level(n, look):
    form = figure.build(n, SCUTTLING)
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


def turnaround(path, views, scale=FULL[1], at=(0.0, 0.0, 0.0), res=FULL[2], samples=24):
    lights = bl.studio((2.3, 1.0, 2.2), (260, 90, 240), key=(1.0, 0.97, 0.92))
    bl.turnaround(path, views, np.add(FULL[0], at), scale, res, lights, samples)


def ground_for(shaft):
    """The ground a contact sheet stands the figure on: a slab, with `shaft`'s mouth cut in it and its floor under it
    if it has one, (radius, depth, how far behind the root its middle lies)."""
    def slab(x0, x1, y0, y1, z):
        return [(x, y, z + dz) for dz in (-0.02, 0.0) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    pieces = [slab(-5, 5, -5, 5, 0.0)]
    if shaft:
        r, depth, behind = shaft
        pieces = [slab(-5, 5, -5, behind - r, 0.0), slab(-5, 5, behind + r, 5, 0.0), slab(-5, -r, behind - r, behind + r, 0.0),
                  slab(r, 5, behind - r, behind + r, 0.0), slab(-r, r, behind - r, behind + r, -depth)]
    box = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return bl.to_object("ground", [p for piece in pieces for p in piece],
                        [tuple(8 * k + i for i in quad) for k in range(len(pieces)) for quad in box])


def stand(skeleton):
    """Stands the figure as the turnarounds show it: the grinner as built, the scuttler crouched."""
    if STANCE:
        motion.strike(skeleton, STANCE, SOLVE)
    else:
        motion.unposed(skeleton)


def contact_sheet(path, skeleton, action):
    """A clip at even steps, left to right in rows of ACROSS, view after view; the camera keeps pace with the
    root, and the ground reddens while the hit window is open and blues while blows are shrugged off."""
    steps, views, scale = SHEETS[action.name]
    shaft = SHAFTS.get(action.name)
    ground = ground_for(shaft)
    ground.data.materials.append(bl.clay("ground", base=GROUND[:3], rough=0.9, vertex_color=False))
    colour = ground.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Base Color"]
    motion.use(skeleton, action)
    end = action.frame_range[1]
    sunk = shaft[1] if shaft else 0.0
    res = (int(200 * scale), HIGH + int(200 * sunk))
    framed = max(scale, res[1] / 200.0)
    strips = []
    for k in range(steps):
        frame = round(k * end / (steps if action.name in KIND.loops else steps - 1))
        bpy.context.scene.frame_set(frame)
        colour.default_value = (GROUND_HIT if KIND.within(action.name, frame / FPS, "hit", "recover") else
                                GROUND_SHRUG if KIND.within(action.name, frame / FPS, "shrug", "heed") else GROUND)
        root = skeleton.pose.bones["root"].head
        ground.location = (root.x, root.y, 0.0)
        turnaround(path + ".step.png", views, framed, (root.x, root.y, -sunk / 2.0), res, 8)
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
    """How far ahead of its root the end of a striking edge, a middle finger's middle joint or the jaw's hinge,
    comes while each attack's hit window is open, for scripts/grinner.gd's ATTACKS to land on a foe standing in
    their reach."""
    ends = ("tip_l", "tip_r") + (("jaw",) if SCUTTLING else ())
    for name, marks in KIND.marks.items():
        if "hit" not in marks:
            continue
        clip, frames = KIND.clips[name]
        far = 0.0
        for frame in range(frames + 1):
            if marks["hit"] <= frame / FPS <= marks["recover"]:
                carried = SOLVE(clip(frame / frames))
                root = motion.at(carried["root"], figure.JOINTS["root"])
                far = max([far] + [(root - motion.at(carried[end], figure.JOINTS[end]))[1] for end in ends])
        print("REACH %-7s %.2f m" % (name, far))


def main():
    t0 = time.time()
    bl.reset_scene()
    look = bl.clay("folio", base=(1.0, 1.0, 1.0), rough=0.9)
    skeleton = motion.armature(KIND.name, figure.HINGED if SCUTTLING else None)
    levels = []
    for n in range(figure.LEVELS):
        ob, holds = level(n, look)
        motion.bind(ob, skeleton, holds)
        levels.append(ob)
        print("LOD %s: %d triangles, %d points" % (ob.name, sum(len(p.vertices) - 2 for p in ob.data.polygons), len(ob.data.vertices)))
    print("BONES %d" % len(skeleton.data.bones))
    reach()
    only = opt("--clip")
    actions = {name: motion.record(skeleton, name, clip, frames, SOLVE) for name, (clip, frames) in KIND.clips.items()
               if opt("--out") or not only or name == only}
    motion.use(skeleton, None)
    motion.unposed(skeleton)

    if opt("--out"):
        skeleton["marks"], skeleton["gait"] = KIND.marks, KIND.gait
        motion.shelve(skeleton, actions.values())
        bl.export_glb(opt("--out"), [skeleton] + levels, active=skeleton, export_animations=True, export_extras=True,
                      export_animation_mode="NLA_TRACKS", export_force_sampling=True, export_optimize_animation_size=False,
                      export_reset_pose_bones=True, export_skins=True, export_tangents=False, export_vertex_color="ACTIVE",
                      export_all_vertex_colors=False, export_active_vertex_color_when_no_material=True)
        for track in list(skeleton.animation_data.nla_tracks):
            skeleton.animation_data.nla_tracks.remove(track)
        motion.unposed(skeleton)
    if opt("--shots"):
        shots = opt("--shots")
        show(levels, levels[0])
        if opt("--pose"):
            name, _, seconds = opt("--pose").partition("@")
            if seconds:
                clip, frames = KIND.clips[name]
                motion.strike(skeleton, clip(float(seconds) * FPS / frames), SOLVE)
            else:
                motion.strike(skeleton, KIND.poses[name], SOLVE)
            turnaround(os.path.join(shots, "pose_%s.png" % name.lower()), VIEWS, 2.4)
            motion.unposed(skeleton)
        if "--sheets" not in bl.argv or not only:
            stand(skeleton)
            turnaround(os.path.join(shots, "turnaround.png"), VIEWS)
            for ob in levels[1:]:
                show(levels, ob)
                turnaround(os.path.join(shots, "turnaround_%s.png" % ob.name[-4:]), (0, -40))
            show(levels, levels[0])
            motion.unposed(skeleton)
        for name, action in actions.items():
            if "--sheets" not in bl.argv or (only and name != only):
                continue
            contact_sheet(os.path.join(shots, "sheet_%s.png" % name.lower()), skeleton, action)
    print("DONE t=%.1fs" % (time.time() - t0))


if __name__ == "__main__":
    main()
