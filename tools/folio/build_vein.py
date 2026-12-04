"""Builds Folio's vein, the metal node's ores and loose stones (tools/folio/vein.py), and the pithead a mine puts up
on its rim (tools/folio/pithead.py), and exports them as GLB, painted on their points as the grove is.

Each ore k is ore<k>, its extras giving its kind, `kind`, how far it reaches from its middle, `reach`, and how tall it
stands, `tall`; each stone k is stone<k>. scripts/metal_node.gd lays them in its pit. The pithead's pieces are
plinth, crane, drum, sheave, rope, kibble, bail, lump_tan, lump_grey, bin and the heap's tiers heap0 and up; their
extras give, in Godot's metres, the plinth's half width and top, `half` and `top`; where on the crane the drum's and
the sheave's axles are, `drum` and `sheave`, their radii at the rope, `drum_radius` and `sheave_radius`, and where
the rope leaves the sheave, `hang`; the hook's height over the kibble's pivots, `hook`, its bottom's depth under
them, `bottom`, its mouth's height, `mouth`, and its radius, `radius`; a lump's size, `radius`; and the bin's outer
half width, `half`, its walls' and floor's tops, `top` and `floor`, and how much each tier raises the heap, `tier`.
scripts/mine.gd puts the pithead up.

  blender --background --python build_vein.py -- [--out folio_vein.glb] [--shots dir]

--shots renders the ores in a row, then the stones, then the pithead as it stands, the kibble let down, and its kibble
and bin close to.
"""
import sys, os, time
import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from sculpt import bl
from sculpt.bl import opt
from folio import vein, pithead as P

SWING = 100.0                                  # degrees the crane turns from the pit to the bin (scripts/mine.gd)
RIM = 0.14                                     # how much higher the plinth stands than the bin, on the pit's lip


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
    print("MESH %-9s %5d triangles" % (name, work.triangles()))
    return ob


def pithead(look):
    """The pithead's pieces by name, each about its own origin."""
    made = {
        "plinth": mesh_object("plinth", P.plinth(), look, half=P.CAP, top=P.TOP),
        "crane": mesh_object("crane", P.crane(), look, drum=P.godot(P.DRUM), drum_radius=P.DRUM_R,
                             sheave=P.godot(P.AXLE), sheave_radius=P.SHEAVE, hang=P.godot(P.HANG)),
        "drum": mesh_object("drum", P.drum(), look),
        "sheave": mesh_object("sheave", P.sheave(), look),
        "rope": mesh_object("rope", P.rope(), look),
        "kibble": mesh_object("kibble", P.kibble(), look, hook=P.HOOK, bottom=-P.TUB[0][0], mouth=P.TUB[1][0],
                              radius=P.TUB[1][1]),
        "bail": mesh_object("bail", P.bail(), look),
        "bin": mesh_object("bin", P.bin_(), look, half=P.BIN + 0.035, top=P.WALL, floor=P.FLOOR, tier=P.TIER),
    }
    for kind in ("tan", "grey"):
        made["lump_" + kind] = mesh_object("lump_" + kind, P.loose(kind), look, radius=P.LUMP)
    for k in range(P.TIERS):
        made["heap%d" % k] = mesh_object("heap%d" % k, P.tier(k), look)
    return made


def stand(head, rope, lumps):
    """Stands the pithead's pieces as the game does, the kibble `rope` metres under the sheave holding `lumps`."""
    for named in ("drum", "sheave"):
        head[named].location = (P.DRUM if named == "drum" else P.AXLE)
    head["rope"].location = P.HANG
    head["rope"].scale = (1.0, 1.0, rope)
    for named in ("kibble", "bail"):
        head[named].location = P.HANG - np.array((0.0, 0.0, rope + P.HOOK))
    a = np.radians(SWING)
    at = P.REACH * np.array((np.sin(a), -np.cos(a), 0.0)) + np.array((0.0, 0.0, -RIM))
    for named in ["bin"] + ["heap%d" % k for k in range(P.TIERS)]:
        head[named].location = at
        head[named].rotation_euler = (0.0, 0.0, a)
    floor = P.HANG[2] - rope - P.HOOK + P.TUB[0][0]
    for k, named in enumerate(lumps):
        head[named].location = P.HANG + np.array((0.32 - 0.16 * k, -0.3 - 0.08 * k, floor - P.HANG[2] + 0.04))


def main():
    t0 = time.time()
    bl.reset_scene()
    look = bl.clay("folio", base=(1.0, 1.0, 1.0), rough=0.9)
    ores, stones = [], []
    for k, spec in enumerate(vein.ORES):
        work, size = vein.ore(spec)
        ob = mesh_object("ore%d" % k, work, look)
        ob["kind"], ob["reach"], ob["tall"] = spec["kind"], size["reach"], size["tall"]
        ores.append(ob)
    for k in range(vein.STONES):
        stones.append(mesh_object("stone%d" % k, vein.stone(k), look))
    head = pithead(look)
    made = ores + stones + list(head.values())
    print("BUILT t=%.1fs" % (time.time() - t0))

    if opt("--shots"):
        shots = opt("--shots")
        for ob in head.values():
            ob.hide_render = True
        for k, ob in enumerate(ores):
            ob.location = ((k - 3.5) * 0.95, 0.0, 0.0)
        for k, ob in enumerate(stones):
            ob.location = ((k - 1.5) * 0.5, -1.2, 0.0)
        bl.turnaround(os.path.join(shots, "vein.png"), [(0, 15), (-40, 35)], (0.0, -0.4, 0.15), 8.4,
                      (1600, 760), bl.studio((2.6, 1.2, 2.4), (300, 100, 260)), 24)
        for ob in ores + stones:
            ob.hide_render = True
        for ob in head.values():
            ob.hide_render = False
        stand(head, 2.0, ["lump_tan", "lump_grey"])
        bl.turnaround(os.path.join(shots, "pithead.png"), [(0, 8), (-45, 25), (-120, 15), (150, 45)], (0.7, -0.7, 0.75),
                      3.9, (1000, 1000), bl.studio((4.0, 2.0, 3.6), (700, 220, 520)), 32)
        stand(head, 0.4, [])
        bl.turnaround(os.path.join(shots, "pithead_up.png"), [(-30, 30), (60, 45)], (0.6, -0.5, 0.9), 3.6,
                      (1000, 1000), bl.studio((4.0, 2.0, 3.6), (700, 220, 520)), 32)
        for ob in made:
            ob.location = (0.0, 0.0, 0.0)
            ob.rotation_euler = (0.0, 0.0, 0.0)
            ob.scale = (1.0, 1.0, 1.0)
            ob.hide_render = False
    if opt("--out"):
        bl.export_glb(opt("--out"), made, export_extras=True, export_tangents=False, export_vertex_color="ACTIVE",
                      export_all_vertex_colors=False, export_active_vertex_color_when_no_material=True)
    print("DONE t=%.1fs" % (time.time() - t0))


main()
