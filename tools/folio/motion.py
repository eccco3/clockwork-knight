"""Poses the Folio grinner from a clip's controls and keys them on its bones. The scuttler's clips have a solve of
their own (folio/scuttle.py), which carries its bones as the realistic scuttler's are carried.

Controls are degrees and metres in the figure's own terms, all 0 at rest: `travel` moves the root ahead; the hips
shift (hips_x to its left, hips_fwd, hips_up) and every part of the trunk turns (<part>_pitch forward, _yaw to its
left, _roll onto its left side).

Hands and feet are put where they should be, relative to the root, and the limbs bend to reach them: a hand by
hand_x outward, hand_fwd and hand_up from where its wrist rests, a foot likewise by foot_x, foot_fwd and foot_up.
Elbow and knee bend as they do at rest, the knee the wrong way, backward; elbow_out and knee_out swing them
outward from there, elbow_up and knee_up skyward. A hand hangs fingers down, its palm to the leg, however the arm
lies, turned by hand_pitch (fingers forward), hand_out (fingers outward) and hand_yaw; `claw` curls the fingers
toward the palm at the knuckles and the joints beyond. A foot turns by foot_pitch (toes down) and foot_yaw
(outward).
"""
import numpy as np
from .figure import JOINTS, BONES, HAND

FINGERWARD, THUMBWARD = HAND.dir((0.0, 0.0, 1.0)), HAND.dir((0.0, 1.0, 0.0))
HANG = np.degrees(np.arctan2(FINGERWARD[0], -FINGERWARD[2]))     # how far out along the arm the hand lies at rest


def _turn(axis, degrees):
    a = np.radians(degrees)
    c, s = np.cos(a), np.sin(a)
    i, j = [(1, 2), (2, 0), (0, 1)][axis]
    m = np.eye(4)
    m[i, i], m[i, j], m[j, i], m[j, j] = c, -s, s, c
    return m


def rx(d): return _turn(0, d)
def ry(d): return _turn(1, d)
def rz(d): return _turn(2, d)


def shift(v):
    m = np.eye(4)
    m[:3, 3] = v
    return m


def about(joint, turn):
    return shift(joint) @ turn @ shift(-np.asarray(joint))


def at(m, p):
    return m[:3, :3] @ p + m[:3, 3]


def _frame(along, pole):
    x = along / np.linalg.norm(along)
    z = pole - np.dot(pole, x) * x
    z /= np.linalg.norm(z)
    m = np.eye(4)
    m[:3, :3] = np.stack([x, np.cross(z, x), z], axis=1)
    return m


def _turning(axis, degrees):
    """A turn of `degrees` about `axis`, a unit vector through the origin."""
    k = np.asarray(axis, dtype=np.float64)
    a = np.radians(degrees)
    cross = np.array(((0.0, -k[2], k[1]), (k[2], 0.0, -k[0]), (-k[1], k[0], 0.0)))
    m = np.eye(4)
    m[:3, :3] = np.eye(3) + np.sin(a) * cross + (1.0 - np.cos(a)) * cross @ cross
    return m


def _splay(top, joint, end):
    """Degrees outward from straight back that a limb's middle joint bends at rest."""
    line = end - top
    off = joint - top - np.dot(joint - top, line) / np.dot(line, line) * line
    return np.degrees(np.arctan2(off[0], off[1]))


def _pole(rest, flip, out, up):
    """Which way a limb's middle joint bends: back, turned `rest` + `out` degrees outward and `up` skyward."""
    up = np.radians(up)
    return rz(-flip * (rest + out))[:3, :3] @ np.array((0.0, np.cos(up), np.sin(up)))


ELBOW_SPLAY = _splay(JOINTS["upperarm_l"], JOINTS["forearm_l"], JOINTS["hand_l"])
KNEE_SPLAY = _splay(JOINTS["thigh_l"], JOINTS["shin_l"], JOINTS["foot_l"])


def _carry(joint, end, hinge, to_joint, to_end, to_hinge):
    """Carries a rigid bone from where it rests, `joint` to `end`, to lie from `to_joint` to `to_end`."""
    return shift(to_joint) @ _frame(to_end - to_joint, to_hinge) @ _frame(end - joint, hinge).T @ shift(-joint)


def bend(start, end, first, second, pole):
    """Where a limb of two bones, `first` and `second` long, bends toward `pole` to reach from `start` to `end`,
    and the end it can reach."""
    reach = end - start
    far = float(np.clip(np.linalg.norm(reach), abs(first - second) + 1e-3, (first + second) * 0.999))
    reach *= far / np.linalg.norm(reach)
    pole = pole - np.dot(pole, reach) / far ** 2 * reach
    pole /= np.linalg.norm(pole)
    along = (first ** 2 - second ** 2 + far ** 2) / (2.0 * far)
    return start + reach / far * along + pole * np.sqrt(max(first ** 2 - along ** 2, 0.0)), start + reach, pole


def solve(c):
    """Where every bone is carried from rest: bone -> 4x4."""
    g = lambda name: c.get(name, 0.0)
    trunk = lambda part: rz(g(part + "_yaw")) @ ry(g(part + "_roll")) @ rx(g(part + "_pitch"))
    d = {"root": shift((0.0, -g("travel"), 0.0))}
    d["hips"] = d["root"] @ shift((g("hips_x"), -g("hips_fwd"), g("hips_up"))) @ about(JOINTS["hips"], trunk("hips"))
    for bone in ("spine", "chest", "neck", "head"):
        d[bone] = d[BONES[bone][0]] @ about(JOINTS[bone], trunk(bone))
    for side, flip in (("_l", 1.0), ("_r", -1.0)):
        s = lambda name: g(name + side)
        j = lambda name: JOINTS[name + side]
        long = lambda a, b: np.linalg.norm(j(b) - j(a))
        mirror = np.array((flip, 1.0, 1.0))

        pole = _pole(ELBOW_SPLAY, flip, s("elbow_out"), s("elbow_up"))
        shoulder = at(d["chest"], j("upperarm"))
        wrist = at(d["root"], j("hand") + (flip * s("hand_x"), -s("hand_fwd"), s("hand_up")))
        elbow, wrist, pole = bend(shoulder, wrist, long("upperarm", "forearm"), long("forearm", "hand"), pole)
        rest = _pole(ELBOW_SPLAY, flip, 0.0, 0.0)
        d["upperarm" + side] = _carry(j("upperarm"), j("forearm"), rest, shoulder, elbow, pole)
        d["forearm" + side] = _carry(j("forearm"), j("hand"), rest, elbow, wrist, pole)
        d["hand" + side] = shift(wrist) @ rz(flip * s("hand_yaw")) @ ry(-flip * s("hand_out")) @ rx(-s("hand_pitch")) \
            @ ry(flip * HANG) @ shift(-j("hand"))
        curl = s("claw")
        d["claw" + side] = d["hand" + side] @ about(j("claw"), _turning(THUMBWARD * mirror, -flip * curl))
        d["tip" + side] = d["claw" + side] @ about(j("tip"), _turning(THUMBWARD * mirror, -flip * (0.9 * max(curl, 0.0) + 0.2 * min(curl, 0.0))))

        pole = _pole(KNEE_SPLAY, flip, s("knee_out") - 0.5 * s("foot_yaw"), s("knee_up"))
        hip = at(d["hips"], j("thigh"))
        ankle = at(d["root"], j("foot") + (flip * s("foot_x"), -s("foot_fwd"), s("foot_up")))
        knee, ankle, pole = bend(hip, ankle, long("thigh", "shin"), long("shin", "foot"), pole)
        rest = _pole(KNEE_SPLAY, flip, 0.0, 0.0)
        d["thigh" + side] = _carry(j("thigh"), j("shin"), rest, hip, knee, pole)
        d["shin" + side] = _carry(j("shin"), j("foot"), rest, knee, ankle, pole)
        d["foot" + side] = shift(ankle) @ rz(flip * s("foot_yaw")) @ rx(s("foot_pitch")) @ shift(-j("foot"))
    return d


def armature(name, more=None):
    """The figure's skeleton, with `more` bones, as figure.HINGED gives the scuttler's: bone -> (parent, tail)."""
    import bpy
    ob = bpy.data.objects.new(name, bpy.data.armatures.new(name))
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.mode_set(mode="EDIT")
    for bone, (parent, tail) in dict(BONES, **(more or {})).items():
        b = ob.data.edit_bones.new(bone)
        b.head, b.tail = JOINTS[bone], tail
        if parent:
            b.parent = ob.data.edit_bones[parent]
    bpy.ops.object.mode_set(mode="OBJECT")
    for pb in ob.pose.bones:
        pb.rotation_mode = "QUATERNION"
    return ob


def strike(ob, controls, solve=solve):
    """Puts the figure in the pose of `controls`, which `solve` carries every bone by."""
    from mathutils import Matrix
    carried = solve(controls)
    for pb in ob.pose.bones:
        rest = pb.bone.matrix_local
        posed = Matrix(carried[pb.name].tolist()) @ rest
        if pb.parent:
            parent = Matrix(carried[pb.parent.name].tolist()) @ pb.parent.bone.matrix_local
            pb.matrix_basis = (pb.parent.bone.matrix_local.inverted() @ rest).inverted() @ (parent.inverted() @ posed)
        else:
            pb.matrix_basis = rest.inverted() @ posed


def unposed(ob):
    """Stands the figure as it was built, its arms out along its sides."""
    from mathutils import Matrix
    for pb in ob.pose.bones:
        pb.matrix_basis = Matrix.Identity(4)


def use(ob, action):
    ob.animation_data_create().action = action
    if action and action.slots:
        ob.animation_data.action_slot = action.slots[0]


def shelve(ob, actions):
    """Lays each clip on a track of its own, which is how the GLB exporter tells clips apart."""
    use(ob, None)
    for action in actions:
        track = ob.animation_data.nla_tracks.new()
        track.name = action.name
        track.strips.new(action.name, 0, action).action_slot = action.slots[0]


def bind(ob, rig, holds):
    for k, hold in enumerate(holds):
        for bone, weight in hold.items():
            group = ob.vertex_groups.get(bone) or ob.vertex_groups.new(name=bone)
            group.add([k], weight, "REPLACE")
    ob.parent = rig
    ob.modifiers.new("rig", "ARMATURE").object = rig


def record(ob, name, clip, frames, solve=solve):
    """Keys every bone at every frame of clip(phase in 0..1) -> controls, which `solve` carries every bone by."""
    import bpy
    action = bpy.data.actions.new(name)
    use(ob, action)
    before = {}
    for frame in range(frames + 1):
        strike(ob, clip(frame / frames), solve)
        for pb in ob.pose.bones:
            q = pb.rotation_quaternion.copy()
            if pb.name in before and before[pb.name].dot(q) < 0:
                q.negate()
            pb.rotation_quaternion = before[pb.name] = q
            pb.keyframe_insert("rotation_quaternion", frame=frame)
            pb.keyframe_insert("location", frame=frame)
    print("CLIP %-7s %d frames  %.2f s" % (name, frames, frames / bpy.context.scene.render.fps))
    return action
