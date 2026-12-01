"""Builds the Folio style's knight: lofts her forms, rigs her, keys her clips and exports GLB with the drawn mesh
Knight and the stand-in KnightShadow that casts her shadow, flat paint and each part's number on their points and
each form's way round and along in their UVs.

  blender --background --python build_knight.py -- [--out folio_knight.glb] [--shots dir] [--sheets]
          [--clip Roll,Walk] [--pose Sword_Regular_A@0.25]

Prints how far each clip asks a limb past its reach (STRAIN) and how far her blade strays from where it is keyed
(BLADE). --shots writes turnarounds of her at rest and standing, and of her shadow's stand-in, with --sheets a
contact sheet of every clip too, or only of those --clip names; --pose adds a turnaround at that moment of a clip.
Rest pose in Blender space: +X is her left, -Y forward, +Z up.
"""
import sys, os, time
import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from sculpt import bl
from sculpt.bl import opt
from folio.knight import figure, motion, clips

VIEWS = (0, -40, -90, 180, 140)
FULL = ((0.0, 0.0, 1.0), 2.25, (560, 1000))
ACROSS = 8
GROUND, GROUND_HIT = (0.55, 0.60, 0.45, 1.0), (0.80, 0.25, 0.20, 1.0)


def mesh(name, kind, look):
    form = figure.build(kind)
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(p) for p in form.pts], [], form.faces)
    me.polygons.foreach_set("use_smooth", [True] * len(form.faces))
    corners = np.concatenate([np.tile(colour, (len(face), 1)) for face, colour in zip(form.faces, form.colours)])
    me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER").data.foreach_set("color", corners.ravel())
    uv = np.concatenate([np.asarray(face_uv, dtype=np.float64) for face_uv in form.uvs])
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.stack([uv[:, 0], 1.0 - uv[:, 1]], axis=1).ravel())
    me.materials.append(look)
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    print("MESH %-12s %d triangles, %d points" % (name, sum(len(p.vertices) - 2 for p in me.polygons), len(me.vertices)))
    return ob, form.holds


def turnaround(path, views, scale=FULL[1], at=(0.0, 0.0, 0.0), res=FULL[2], samples=24):
    lights = bl.studio((2.6, 1.2, 2.4), (300, 100, 260), key=(1.0, 0.97, 0.92))
    bl.turnaround(path, views, tuple(np.add(FULL[0], at)), scale, res, lights, samples)


def contact_sheet(path, skeleton, name, action):
    """A clip at even steps, left to right in rows of ACROSS, view after view; the camera keeps pace with the root,
    and the ground reddens while a blow can land (scripts/knight.gd's BLOWS)."""
    steps, views, scale, lift = clips.SHEETS[name]
    ground = bl.to_object("ground", [(x, y, z) for z in (-0.02, 0) for x, y in ((-6, -6), (6, -6), (6, 6), (-6, 6))],
                          [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    ground.data.materials.append(bl.clay("ground", base=GROUND[:3], rough=0.9, vertex_color=False))
    colour = ground.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Base Color"]
    motion.use(skeleton, action)
    end = action.frame_range[1]
    res = (int(250 * scale), 500)
    strips = []
    for k in range(steps):
        frame = round(k * end / (steps if name in clips.LOOPS else steps - 1))
        bpy.context.scene.frame_set(frame)
        colour.default_value = GROUND_HIT if clips.landing(name, frame / motion.FPS) else GROUND
        root = skeleton.pose.bones["root"].head
        ground.location = (root.x, root.y, 0.0)
        turnaround(path + ".step.png", views, scale, (root.x, root.y, lift), res, 8)
        strips.append(bl.read_image(path + ".step.png"))
    os.remove(path + ".step.png")
    blank = np.tile(strips[0][:1, :1], (strips[0].shape[0], res[0], 1))
    rows = [np.concatenate([s[:, v * res[0]:(v + 1) * res[0]] for s in strips[k:k + ACROSS]] + [blank] * (k + ACROSS - steps),
                           axis=1) for v in range(len(views)) for k in range(0, steps, ACROSS)]
    bpy.data.images.remove(bl.save_image(path, np.concatenate(rows[::-1], axis=0)))
    bpy.data.objects.remove(ground, do_unlink=True)
    motion.use(skeleton, None)
    print("SHEET", path)


def report(wanted):
    """Prints how far past its reach each clip asks a limb, and how far her blade strays from where it is keyed."""
    for name, (clip, frames) in wanted.items():
        strain = np.max([clips.strain(c) for c in clip.table], axis=0)
        print("STRAIN %-20s %s" % (name, " ".join("%s %+.3f" % pair for pair in zip(clips.LIMBS, strain))))
        if clip.edges:
            worst = 0.0
            for t, edge in clip.edges.items():
                if float(t * clips.RATE).is_integer():
                    c = clip.table[int(t * clips.RATE)]
                    guard, tip = motion.blade(motion.solve(c))
                    worst = max(worst, *(np.linalg.norm(np.array((p[0], -p[1] - c["travel"], p[2])) - q)
                                         for p, q in zip((guard, tip), edge)))
            print("BLADE  %-20s strays %.3f m at worst" % (name, worst))


def show(obs, one):
    for ob in obs:
        ob.hide_render = ob is not one


def main():
    t0 = time.time()
    bl.reset_scene()
    look = bl.clay("folio", base=(1.0, 1.0, 1.0), rough=0.9)
    skeleton = motion.armature("rig")
    body, holds = mesh("Knight", "knight", look)
    motion.bind(body, skeleton, holds)
    shadow, holds = mesh("KnightShadow", "shadow", look)
    motion.bind(shadow, skeleton, holds)
    print("BONES %d" % len(skeleton.data.bones))
    only = opt("--clip")
    wanted = clips.build(None if opt("--out") or not only else only.split(","))
    clips.check(wanted)
    report(wanted)
    bpy.context.scene.render.fps = motion.FPS
    actions = {name: motion.record(skeleton, name, motion.poses(clip, frames * clips.RATE, name in clips.LOOPS))
               for name, (clip, frames) in wanted.items()}
    motion.use(skeleton, None)
    rest = motion.solve({})

    if opt("--out"):
        motion.shelve(skeleton, actions.values())
        bl.export_glb(opt("--out"), [skeleton, body, shadow], active=skeleton, export_animations=True,
                      export_animation_mode="NLA_TRACKS", export_force_sampling=True, export_optimize_animation_size=False,
                      export_reset_pose_bones=True, export_skins=True, export_tangents=False, export_vertex_color="ACTIVE",
                      export_all_vertex_colors=False, export_active_vertex_color_when_no_material=True)
        for track in list(skeleton.animation_data.nla_tracks):
            skeleton.animation_data.nla_tracks.remove(track)
    motion.strike(skeleton, {bone: np.eye(4) for bone in rest})
    if opt("--shots"):
        shots = opt("--shots")
        show([body, shadow], body)
        if opt("--pose"):
            name, seconds = opt("--pose").split("@")
            clip, frames = wanted[name]
            pose = motion.poses(clip, frames * clips.RATE, name in clips.LOOPS)[round(float(seconds) * motion.FPS)]
            motion.strike(skeleton, pose)
            turnaround(os.path.join(shots, "pose_%s.png" % name.lower()), VIEWS, 3.2, (0.0, pose["root"][1, 3], 0.0))
        if "--sheets" not in bl.argv or not only:
            motion.strike(skeleton, {bone: np.eye(4) for bone in rest})
            turnaround(os.path.join(shots, "turnaround_rest.png"), VIEWS)
            if "Idle" in wanted:
                clip, frames = wanted["Idle"]
                motion.strike(skeleton, motion.poses(clip, frames * clips.RATE, True)[0])
                turnaround(os.path.join(shots, "turnaround.png"), VIEWS)
                show([body, shadow], shadow)
                turnaround(os.path.join(shots, "turnaround_shadow.png"), (0, -90))
                show([body, shadow], body)
        for name, action in actions.items():
            if "--sheets" in bl.argv:
                contact_sheet(os.path.join(shots, "sheet_%s.png" % name.lower()), skeleton, name, action)
    print("DONE t=%.1fs" % (time.time() - t0))


if __name__ == "__main__":
    main()
