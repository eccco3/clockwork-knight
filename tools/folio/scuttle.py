"""The Folio scuttler's moves: the realistic scuttler's own (tools/grinner/scuttler.py), its crouch on toes and
finger pads, its looping clips, its moves with their marks and its poses, carried from the realistic rig onto the
Folio figure's bones, so that it gallops, pounces, bites, flinches and dies as that one does, at its pace and reach.

The trunk, legs, toes and jaw turn as the realistic bones do. The Folio figure has no collarbone, so each arm is
drawn anew from its shoulder on the chest to the realistic wrist, bent toward the realistic elbow, each bone
keeping its twist, and the hand stands and turns as the realistic one does. Its fingers bend as the realistic
middle finger, whose last two joints are one bone here, turned half way between the two, and its thumb as the
realistic thumb's root, which the ground pushes back.
"""
import numpy as np
from grinner import pose, rig, scuttler
from .figure import JOINTS
from .motion import at, bend
from .rigging import blend

SCUTTLER = scuttler.SCUTTLER
BONES = rig.BONES + [rig.JAW]
REST = {name: np.asarray(head, dtype=np.float64) for name, parent, head, tail in BONES}
TURNED_AS = ("root", "hips", "spine", "chest", "neck", "head", "jaw") + \
    tuple(bone + side for bone in ("thigh", "shin", "foot", "toe") for side in ("_l", "_r"))
UPPER = np.linalg.norm(JOINTS["forearm_l"] - JOINTS["upperarm_l"])
FORE = np.linalg.norm(JOINTS["hand_l"] - JOINTS["forearm_l"])


def _carry(turn, head, rest):
    """The 4x4 that turns a bone by `turn` and carries its head from `rest` to `head`."""
    m = np.eye(4)
    m[:3, :3] = turn
    m[:3, 3] = head - turn @ rest
    return m


def _between(a, b):
    """The least turn that carries the way of `a` onto the way of `b`."""
    a, b = a / np.linalg.norm(a), b / np.linalg.norm(b)
    v, c = np.cross(a, b), float(a @ b)
    if np.linalg.norm(v) < 1e-12:
        return np.eye(3)
    k = np.array(((0.0, -v[2], v[1]), (v[2], 0.0, -v[0]), (-v[1], v[0], 0.0)))
    return np.eye(3) + k + k @ k / (1.0 + c)


def _halfway(a, b):
    """The turn half way from `a` to `b`."""
    return blend(_carry(a, np.zeros(3), np.zeros(3)), _carry(b, np.zeros(3), np.zeros(3)), 0.5)[:3, :3]


def carried(controls):
    """Every bone of the Folio scuttler carried from rest, bone -> 4x4, in the realistic pose of `controls`."""
    turned, moves, _ = pose.solve(controls)
    heads = {}
    for name, parent, head, tail in BONES:                # parents come first
        heads[name] = (heads[parent] + turned[parent] @ (head - REST[parent]) if parent else head) + moves.get(name, 0.0)
    out = {name: _carry(turned[name], heads[name], REST[name]) for name in TURNED_AS}
    for side in ("_l", "_r"):
        j = lambda bone: JOINTS[bone + side]
        shoulder, elbow, wrist = at(out["chest"], j("upperarm")), heads["forearm" + side], heads["hand" + side]
        bent, reached, _ = bend(shoulder, wrist, UPPER, FORE, elbow - shoulder)
        upper = _between(elbow - heads["upperarm" + side], bent - shoulder) @ turned["upperarm" + side]
        fore = _between(wrist - elbow, reached - bent) @ turned["forearm" + side]
        out["upperarm" + side] = _carry(upper, shoulder, j("upperarm"))
        out["forearm" + side] = _carry(fore, bent, j("forearm"))
        out["hand" + side] = _carry(turned["hand" + side], reached, j("hand"))
        out["claw" + side] = _carry(turned["middle_1" + side], at(out["hand" + side], j("claw")), j("claw"))
        out["tip" + side] = _carry(_halfway(turned["middle_2" + side], turned["middle_3" + side]),
                                   at(out["claw" + side], j("tip")), j("tip"))
        out["thumb" + side] = _carry(turned["thumb_1" + side], at(out["hand" + side], j("thumb")), j("thumb"))
    return out
