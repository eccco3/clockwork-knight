"""Builds the copperplate style's grinner: meshes its form at four detail levels, rigs and animates it, and exports
GLB with the clips scripts/grinner.gd plays. There is nothing to bake: the style draws it in lines.

  blender --background --python build_grinner.py -- [--out copperplate_grinner.glb] [--shots dir] [--clay a.png]
          [--pose stride] [--clip Pounce] [--level 0] [--views 0,-40,-90,180] [--zoom full|head|hand|feet] [--floor]

--clay alone renders the bare mesh for judging its forms; --pose puts it in one of clips.POSES first, --clip makes
the picture a contact sheet of a clip, and --level picks a coarser detail level. --shots writes turnarounds of
every level, the test poses and a sheet of each clip. --floor alone prints how far the lowest point of the mesh
stands above the ground at every other frame of every clip, in millimetres: below nought it has sunk into it. Rest pose in Blender space: +X is the figure's left, -Y is
forward, +Z up.
"""
import sys, os, time
import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from sculpt import bl, rig as R
from sculpt.bl import argv, opt
from grinner.keys import FPS
from copperplate import form, pose, clips

NAME = "copperplate_grinner"
LEVELS = (0.92, 0.64, 0.45, 0.30)               # each detail level's fineness, and its ceiling in triangles
CEILINGS = (38000, 19000, 9500, 5000)
SHADOW = 0.2                                    # the fineness of the stand-in that casts its shadow
ZOOMS = {"full": ((0, 0.06, 0.66), 1.50, (720, 900)), "head": ((0, -0.26, 1.14), 0.46, (720, 720)),
         "hand": ((0.2, -0.22, 0.28), 0.36, (720, 720)), "feet": ((0, 0.0, 0.2), 0.6, (720, 600)),
         "walk": ((0, 0.05, 0.62), 1.7, (480, 520)), "leap": ((0, 0.0, 0.8), 2.4, (640, 560)),
         "fall": ((0, 0.3, 0.6), 2.6, (720, 520))}
SHEETS = {"Idle": (12, (-30,), "walk"), "Stalk": (12, (-90, -30), "walk"), "Pounce": (16, (-90, -30), "leap"),
          "Swipe": (12, (-30, -90), "leap"), "Flinch": (8, (-30, -90), "walk"), "Death": (16, (-90, -30), "fall")}
ACROSS = 8
GROUND, GROUND_HIT, GROUND_SHRUG = (0.20, 0.20, 0.21, 1.0), (0.60, 0.08, 0.06, 1.0), (0.10, 0.22, 0.50, 1.0)


def level(name, fineness, look, shadow=False):
    """One detail level as an object: UVMap holds each point's lines round and along its part, UV2 how pale it is
    and (upside down, as the exporter turns it) how bare of lines."""
    m = form.figure(fineness, shadow)
    me = bpy.data.meshes.new(name)
    me.from_pydata(m["v"].tolist(), [], m["tris"].tolist())
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    loops = np.empty(len(me.loops), dtype=np.int64)
    me.loops.foreach_get("vertex_index", loops)
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", m["uv"][loops].ravel())
    me.uv_layers.new(name="UV2").data.foreach_set("uv", (m["tone"] * (1, -1) + (0, 1))[loops].ravel())
    me.normals_split_custom_set_from_vertices(m["n"].tolist())
    me.materials.append(look)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    R.weigh(ob, form.NAMES, m["w"])
    return ob


def strike(skeleton, controls):
    turned, moves, strain = pose.solve(controls)
    R.strike(skeleton, turned, moves)
    return strain


def lowest(skeleton, ob):
    """How far the posed mesh's lowest point stands above the ground."""
    bpy.context.view_layer.update()
    shown = ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    co = np.empty(len(shown.data.vertices) * 3)
    shown.data.vertices.foreach_get("co", co)
    return co.reshape(-1, 3)[:, 2].min()


def turnaround(path, views, zoom, samples=40, at=(0.0, 0.0)):
    (x, y, z), scale, res = ZOOMS[zoom]
    lights = bl.studio((z + 1.6, z + 0.3, z + 1.5), (250, 60, 200), key=(1.0, 0.95, 0.90))
    bl.turnaround(path, views, (x + at[0], y + at[1], z), scale, res, lights, samples)


def contact_sheet(path, skeleton, ob, action, kind):
    """A clip at even steps from its start, left to right in rows of ACROSS, view after view. The camera keeps
    pace with the root, and the ground reddens while a hit window is open and blues while blows are shrugged off."""
    steps, views, zoom = SHEETS[action.name]
    ground = bl.to_object("ground", [(x, y, z) for z in (-0.02, 0) for x, y in ((-4, -4), (4, -4), (4, 4), (-4, 4))],
                          [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    ground.data.materials.append(bl.clay("ground", base=GROUND[:3], rough=0.9, vertex_color=False))
    colour = ground.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Base Color"]
    R.use(skeleton, action)
    end = action.frame_range[1]
    width, strips, low = ZOOMS[zoom][2][0], [], []
    for k in range(steps):
        frame = round(k * end / (steps if action.name in kind.loops else steps - 1))
        bpy.context.scene.frame_set(frame)
        low.append(lowest(skeleton, ob))
        colour.default_value = (GROUND_HIT if kind.within(action.name, frame / FPS, "hit", "recover") else
                                GROUND_SHRUG if kind.within(action.name, frame / FPS, "shrug", "heed") else GROUND)
        root = skeleton.pose.bones["root"].head
        ground.location = (root.x, root.y, 0.0)
        turnaround(path + ".step.png", views, zoom, 24, (root.x, root.y))
        strips.append(bl.read_image(path + ".step.png"))
    os.remove(path + ".step.png")
    blank = np.tile(strips[0][:1, :1], (strips[0].shape[0], width, 1))
    rows = [np.concatenate([s[:, v * width:(v + 1) * width] for s in strips[k:k + ACROSS]] + [blank] * (k + ACROSS - steps),
                           axis=1) for v in range(len(views)) for k in range(0, steps, ACROSS)]
    bpy.data.images.remove(bl.save_image(path, np.concatenate(rows[::-1], axis=0)))
    bpy.data.objects.remove(ground, do_unlink=True)
    R.use(skeleton, None)
    print("SHEET", path, "lowest mm:", " ".join("%.0f" % (z * 1e3) for z in low))


def main():
    t0 = time.time()
    bl.reset_scene()
    kind = clips.KIND
    views = [float(a) for a in opt("--views", "0,-40,-90,180").split(",")]
    whole = bool(opt("--out") or opt("--shots"))
    look = bl.clay("clay", base=(0.80, 0.76, 0.66), rough=0.6, vertex_color=False)
    wanted = range(len(LEVELS)) if whole else [int(opt("--level", "0"))]
    levels = [level("%s_lod%d" % (NAME, k), LEVELS[k], look) for k in wanted]
    for ob, k in zip(levels, wanted):
        print("LOD %s: %d triangles (ceiling %d), %d points" % (ob.name, len(ob.data.polygons), CEILINGS[k], len(ob.data.vertices)))
        assert len(ob.data.polygons) <= CEILINGS[k], "over the triangle budget"
    skeleton = R.armature(NAME, form.BONES)
    for ob in levels:
        R.attach(ob, skeleton)
    if whole:                                   # a coarser stand-in still, which import_grinner.gd has cast the shadow
        caster = level(NAME + "_cast", SHADOW, look, True)
        caster.hide_render = True
        R.attach(caster, skeleton)
        print("SHADOW %d triangles" % len(caster.data.polygons))
    print("MESHED t=%.1fs" % (time.time() - t0))

    def record(name):
        clip, frames = kind.clips[name]
        return R.record(skeleton, name, frames, lambda phase: strike(skeleton, clip(phase)), pose.MOVED)

    if not whole:
        if "--floor" in argv:
            for name, (clip, frames) in kind.clips.items():
                low = []
                for frame in range(0, frames + 1, 2):
                    strike(skeleton, clip(frame / frames))
                    low.append(lowest(skeleton, levels[0]))
                    if low[-1] < -0.03:
                        shown = levels[0].evaluated_get(bpy.context.evaluated_depsgraph_get())
                        v = min(shown.data.vertices, key=lambda v: v.co.z)
                        g = max(levels[0].data.vertices[v.index].groups, key=lambda g: g.weight)
                        print("  ", name, frame, levels[0].vertex_groups[g.group].name, tuple(round(c, 2) for c in v.co))
                print("FLOOR %-7s mm: %s" % (name, " ".join("%.0f" % (z * 1e3) for z in low)))
        elif opt("--clip"):
            contact_sheet(opt("--clay"), skeleton, levels[0], record(opt("--clip")), kind)
        elif opt("--clay"):
            if opt("--pose"):
                strike(skeleton, kind.poses[opt("--pose")])
                print("LOWEST %.0f mm" % (lowest(skeleton, levels[0]) * 1e3))
            turnaround(opt("--clay"), views, opt("--zoom", "full"))
        return

    actions = {name: record(name) for name in kind.clips}
    R.use(skeleton, None)
    strike(skeleton, {})
    if opt("--shots"):
        shots = opt("--shots")

        def show(ob):
            for other in levels:
                other.hide_render = other is not ob
        show(levels[0])
        for zoom in ("full", "head", "hand", "feet"):
            turnaround(os.path.join(shots, "clay_%s.png" % zoom), views, zoom)
        for ob in levels[1:]:
            show(ob)
            turnaround(os.path.join(shots, "clay_%s.png" % ob.name[-4:]), [0, -40], "full")
        show(levels[0])
        for name in kind.poses:
            strike(skeleton, kind.poses[name])
            turnaround(os.path.join(shots, "pose_%s.png" % name), views, "leap")
        strike(skeleton, {})
        for name in SHEETS:
            contact_sheet(os.path.join(shots, "sheet_%s.png" % name.lower()), skeleton, levels[0], actions[name], kind)
    if opt("--out"):
        for ob in levels:
            ob.hide_render = False
        skeleton["marks"], skeleton["gait"] = kind.marks, kind.gait
        R.shelve(skeleton, actions.values())
        bl.export_glb(opt("--out"), [skeleton] + levels + [caster], active=skeleton, export_animations=True, export_extras=True,
                      export_animation_mode="NLA_TRACKS", export_force_sampling=True, export_optimize_animation_size=False,
                      export_reset_pose_bones=True, export_skins=True, export_tangents=False)
    print("DONE t=%.1fs" % (time.time() - t0))


if __name__ == "__main__":
    main()
