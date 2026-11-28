"""Builds a tower: makes every piece, carves them into one mesh with detail levels and a shadow stand-in, rigs it,
keys its clips, and exports GLB with the missile it throws as the mesh `missile`.

  blender --background --python build_tower.py -- [--kind arrow|lobber] [--out arrow_tower.glb] [--detail 1.0]
          [--shots dir] [--views 0,-40,-90,180] [--zoom full,engine,...] [--looks clay,painted,levels,clips]
          [--only leg,rail]

--kind picks the engine on the trestle: the arrow tower's repeating arbalest, by default, or the lobber's sling;
KINDS says what each is made of. --detail scales the sides of every turned piece and the triangle ceiling of every
level with them: 0.5 halves the tower's cost. --shots renders turnarounds in clay and in Blender's stand-ins for
its materials, as it stands at rest: the full mesh at each of the kind's zooms, every detail level and the shadow
stand-in, and a sheet of each clip; --looks picks which. A view is a yaw in degrees, or yaw/pitch to look down on
it. --only keeps the pieces whose names start so.
Rest pose in Blender space: +X is the tower's left, -Y the way it faces, +Z up, the ground at z = 0.

Its materials carry the game's solid grain space instead of textures, and the game dresses them by name
(scripts/tower.gd and its kinds). tools/tower/import_tower.gd makes the levels, the stand-in and the clips work
in Godot.
"""
import bpy, sys, os, time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from sculpt import bl, build, carve, rig as R, pieces as P
from sculpt.bl import opt
from knight import shadow
from tower import trestle, arbalest, arbalest_rig, arbalest_clips, arrow, sling, sling_rig, sling_clips, bomb

LEVELS = ((36000, 0.0), (18000, 0.012), (9000, 0.035), (4500, 0.07))    # each detail level's triangle ceiling at --detail 1, and the smallest piece it keeps, in metres across
PREVIEWS = {                                    # how Blender shows what the game dresses by name
    "wood": dict(base=(0.52, 0.34, 0.17), rough=0.45, vertex_color=False),
    "wood_dark": dict(base=(0.085, 0.055, 0.035), rough=0.35, vertex_color=False),
    "lacquer": dict(base=(0.42, 0.050, 0.040), rough=0.20, vertex_color=False),
    "brass": dict(base=(0.86, 0.62, 0.26), rough=0.28, metallic=1.0, vertex_color=False),
    "copper": dict(base=(0.82, 0.40, 0.24), rough=0.34, metallic=1.0, vertex_color=False),
    "steel": dict(base=(0.62, 0.64, 0.68), rough=0.30, metallic=1.0, vertex_color=False),
    "cord": dict(base=(0.62, 0.55, 0.42), rough=0.85, vertex_color=False),
    "leather": dict(base=(0.16, 0.085, 0.045), rough=0.6, vertex_color=False),
    "fletch": dict(base=(0.45, 0.04, 0.035), rough=0.7, vertex_color=False),
    "pennant": dict(base=(0.45, 0.045, 0.04), rough=0.8, vertex_color=False),
    "glow": dict(base=(0.16, 0.85, 0.30), rough=0.12, vertex_color=False),
}
BASE = ((0, 0, 1.25), 2.9, (900, 760))
# A kind of tower: its model's name; the modules that make its engine's pieces, bones and clips; its missile; the
# pieces too thin to collapse, kept as made in the two finest levels and left out of the rest; the triangles its
# shadow stand-in aims for, with the fewest any part of it keeps and the smallest part it keeps, in metres; what
# its turnarounds look at, as (middle, metres across, pixels); and its clips' sheets, as (frames, views, zoom, frames to a row).
KINDS = {
    "arrow": dict(
        name="arrow_tower", engine=arbalest, rig=arbalest_rig, clips=arbalest_clips, missile=arrow.flight, cords=("string",),
        shadow=(700, 8, 0.015),
        zooms={"full": ((0, 0, 2.10), 5.0, (760, 1000)), "engine": ((0, -0.12, 3.30), 2.2, (900, 760)),
               "works": ((0, -0.22, 3.36), 1.05, (900, 760)), "base": BASE},
        sheets={"Loose": ((0, 1, 2, 3, 5, 8, 12, 16, 20, 23), (-90, -35), "engine", 10), "Idle": ((0, 6, 12, 18, 24, 30), (-35,), "works", 6)}),
    "lobber": dict(
        name="lobber_tower", engine=sling, rig=sling_rig, clips=sling_clips, missile=bomb.flight, cords=("thong",),
        shadow=(700, 4, 0.30),
        zooms={"full": ((0, 0.25, 2.25), 5.6, (860, 1000)), "engine": ((0, 0.25, 3.50), 3.1, (1000, 860)), "throw": ((0, 0.25, 3.95), 4.2, (860, 860)),
               "works": ((0, 0, 3.42), 1.15, (900, 760)), "rail": ((0.25, -0.08, 4.28), 1.25, (900, 760)), "base": BASE},
        sheets={"Loose": ((0, 3, 6, 9, 11, 13, 16, 20, 26, 34, 40, 48, 54, 58, 72, 100, 126), (-90,), "throw", 6),
                "Idle": ((0, 20, 40, 60, 80, 100), (-90,), "engine", 6)}),
}
KIND = KINDS[opt("--kind", "arrow")]
ZOOMS, SHEETS = KIND["zooms"], KIND["sheets"]


def turnaround(path, views, zoom, samples=40):
    (x, y, z), scale, res = ZOOMS[zoom]
    lights = [("key", (3.0, -7.5, z + 4.0), 1700, 5.0, (1.0, 0.93, 0.85)), ("fill", (-6.2, -5.0, z + 0.8), 420, 7.5, (0.8, 0.88, 1.0)),
              ("rim", (1.2, 7.5, z + 3.8), 1300, 5.0, (1, 1, 1))]
    bl.turnaround(path, views, (x, y, z), scale, res, lights, samples)


def contact_sheet(path, skeleton, action):
    """A clip's chosen frames left to right in rows, view after view."""
    frames, views, zoom, across = SHEETS[action.name]
    R.use(skeleton, action)
    width, strips = ZOOMS[zoom][2][0], []
    for frame in frames:
        bpy.context.scene.frame_set(frame)
        turnaround(path + ".step.png", views, zoom, 24)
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
    name, engine, rig, clips, cords = (KIND[key] for key in ("name", "engine", "rig", "clips", "cords"))
    bl.reset_scene()
    bpy.context.scene.render.fps = clips.FPS
    detail = float(opt("--detail", "1.0"))
    n = carve.counts(detail)
    pieces = [pc for pc in trestle.parts(n) + engine.parts(n) if pc["name"].startswith(tuple(opt("--only", "").split(",")))]
    print("PIECES %d: %d triangles before the levels' ceilings" % (len(pieces), P.triangles(pieces)))
    levels = [carve.level("%s_lod%d" % (name, k), [pc for pc in pieces if k < 2 or pc["name"] not in cords], int(ceiling * detail),
                          smallest, PREVIEWS, cords) for k, (ceiling, smallest) in enumerate(LEVELS)]
    for ob, (ceiling, smallest) in zip(levels, LEVELS):
        print("LOD %s: %d triangles (ceiling %d)" % (ob.name, len(ob.data.polygons), int(ceiling * detail)))
        assert not ob.data.validate(), "a piece collapsed flat"
        assert all(len(v.groups) for v in ob.data.vertices), "a piece rides on no bone"
    aim, fewest, smallest = KIND["shadow"]
    caster = shadow.shadow_mesh(levels[-1], aim, smallest, fewest, name + "_shadow")
    caster.data.validate()
    print("SHADOW %s: %d triangles" % (caster.name, len(caster.data.polygons)))

    skeleton = rig.armature(name)
    models = levels + [caster]
    for ob in models:
        R.attach(ob, skeleton)
    actions = clips.record(skeleton)
    R.use(skeleton, None)
    clips.idle(skeleton, 0.0)
    top = max(pc["v"][:, 2].max() for pc in pieces)
    print("BUILT height %.2f m  bones=%d  t=%.1fs" % (top, len(rig.BONES), time.time() - t0))

    if opt("--shots"):
        shots = opt("--shots")
        views = [tuple(map(float, view.split("/"))) for view in opt("--views", "0,-40,-90,180").split(",")]
        painted = list(levels[0].data.materials)
        clay = [bl.clay("clay", base=(0.62, 0.60, 0.58), rough=0.55, vertex_color=False)] * len(painted)
        caster.data.materials.append(clay[0])
        looks = opt("--looks", "clay,painted,levels,clips").split(",")
        for zoom in opt("--zoom", ",".join(ZOOMS)).split(","):
            for look, mats in (("clay", clay), ("painted", painted)):
                if look in looks:
                    build.show(models, levels[0], mats)
                    turnaround(os.path.join(shots, "%s_%s.png" % (look, zoom)), views, zoom)
        if "levels" in looks:
            for ob in levels[1:]:
                build.show(models, ob, list(ob.data.materials))
                turnaround(os.path.join(shots, "painted_%s.png" % ob.name[-4:]), [0, -40], "full")
            build.show(models, caster, clay[:1])
            turnaround(os.path.join(shots, "clay_shadow.png"), [0, -40], "full")
        if "clips" in looks:
            build.show(models, levels[0], painted)
            for action in actions.values():
                contact_sheet(os.path.join(shots, "sheet_%s.png" % action.name.lower()), skeleton, action)
            clips.idle(skeleton, 0.0)
        caster.data.materials.clear()
        for ob in models:
            ob.hide_render = False
    if opt("--out"):
        skeleton["marks"], skeleton["loops"], skeleton["snaps"] = clips.MARKS, clips.LOOPS, clips.SNAPS
        R.shelve(skeleton, actions.values())
        bl.export_glb(opt("--out"), [skeleton] + models + [KIND["missile"]("missile")], active=skeleton, export_animations=True,
                      export_extras=True, export_animation_mode="NLA_TRACKS", export_force_sampling=True,
                      export_optimize_animation_size=False, export_reset_pose_bones=True, export_skins=True,
                      export_tangents=False, export_vertex_color="MATERIAL")
    print("DONE t=%.1fs" % (time.time() - t0))


main()
