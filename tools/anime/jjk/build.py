"""Builds the JJK sketch's figures: each takes the rig and clips of the realistic model of its kind, which must be
built first, and wears new meshes drawn by this folder, so the game's scripts move it unchanged.

  blender --background --python tools/anime/jjk/build.py -- --kind grinner|knight|arrow_tower|lobber_tower

Reads assets/models/<kind>.glb and writes dev/styles/anime/jjk/models/jjk_<kind>.glb, which git ignores.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.dirname(HERE))
from jjk import kit, grinner  # noqa: E402

LEVELS = (1.0, 0.6, 0.38, 0.22)


def opt(name, default=None):
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    return args[args.index(name) + 1] if name in args else default


def main():
    kind = opt("--kind", "grinner")
    rig = kit.reskin(os.path.join(ROOT, "assets", "models", kind + ".glb"), keep=("missile",))
    loose = [ob for ob in rig.users_scene[0].objects if ob.name == "missile"]
    if kind == "grinner":
        joints = grinner.joints(rig)
        meshes = [kit.join("grinner_lod%d" % n, grinner.build(d, joints), rig) for n, d in enumerate(LEVELS)]
    elif kind == "knight":
        from jjk import knight
        joints = grinner.joints(rig)
        meshes = [kit.join("Knight", knight.build(1.0, joints), rig), kit.join("KnightShadow", knight.build(0.25, joints), rig)]
    else:
        from jjk import towers
        build = towers.arrow if kind == "arrow_tower" else towers.lobber
        meshes = [kit.join("%s_lod%d" % (kind, n), build(d), rig) for n, d in enumerate(LEVELS)]
        meshes.append(kit.join(kind + "_shadow", build(0.0), rig))
    out = os.path.join(ROOT, "dev", "styles", "anime", "jjk", "models")
    os.makedirs(out, exist_ok=True)
    kit.export(os.path.join(out, "jjk_%s.glb" % kind), rig, meshes, loose)


if __name__ == "__main__":
    main()
