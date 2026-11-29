"""Poses the Crystal dawn grinner from a clip's controls and keys them on its bones.

Controls are degrees and metres in the figure's own terms, all 0 at rest: `travel` moves the root ahead; the hips
shift (hips_x to its left, hips_fwd, hips_up) and every part of the trunk turns (<part>_pitch forward, _yaw to its
left, _roll onto its left side); `jaw` opens, the cap tips (cap_pitch forward, cap_roll) and the ears sweep
(ear_back, ear_droop). An arm swings from the shoulder (arm_fwd, arm_out, arm_twist inward) and bends (elbow,
wrist). A foot is put where it should stand (foot_x outward, foot_fwd, foot_up from where it rests, relative to
the root) and turned (foot_pitch toes down, foot_yaw outward); the leg bends to reach it, the knee swung outward
by knee_out and toward the sky by knee_up.
"""
import numpy as np
from .figure import JOINTS, BONES

AHEAD = np.array((0.0, -1.0, 0.0))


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


def _bone(joint, end, hinge, to_joint, to_end, to_hinge):
    """Carries a rigid bone from where it rests, `joint` to `end`, to lie from `to_joint` to `to_end`."""
    return shift(to_joint) @ _frame(to_end - to_joint, to_hinge) @ _frame(end - joint, hinge).T @ shift(-joint)


def solve(c):
    """Where every bone is carried from rest: bone -> 4x4."""
    g = lambda name: c.get(name, 0.0)
    trunk = lambda part: rz(g(part + "_yaw")) @ ry(g(part + "_roll")) @ rx(g(part + "_pitch"))
    d = {"root": shift((0.0, -g("travel"), 0.0))}
    d["hips"] = d["root"] @ shift((g("hips_x"), -g("hips_fwd"), g("hips_up"))) @ about(JOINTS["hips"], trunk("hips"))
    for bone in ("spine", "chest", "neck", "head"):
        d[bone] = d[BONES[bone][0]] @ about(JOINTS[bone], trunk(bone))
    d["jaw"] = d["head"] @ about(JOINTS["jaw"], rx(g("jaw")))
    d["cap"] = d["head"] @ about(JOINTS["cap"], ry(g("cap_roll")) @ rx(g("cap_pitch")))
    for side, flip in (("_l", 1.0), ("_r", -1.0)):
        s = lambda name: g(name + side)
        j = lambda name: JOINTS[name + side]
        d["ear" + side] = d["head"] @ about(j("ear"), rz(flip * s("ear_back")) @ ry(flip * s("ear_droop")))
        d["upperarm" + side] = d["chest"] @ about(j("upperarm"), ry(-flip * s("arm_out")) @ rx(-s("arm_fwd"))
                                                  @ rz(-flip * s("arm_twist")))
        d["forearm" + side] = d["upperarm" + side] @ about(j("forearm"), rx(-s("elbow")))
        d["hand" + side] = d["claw" + side] = d["forearm" + side] @ about(j("hand"), rx(-s("wrist")))

        hip = at(d["hips"], j("thigh"))
        ankle = at(d["root"], j("foot") + (flip * s("foot_x"), -s("foot_fwd"), s("foot_up")))
        thigh, shin = np.linalg.norm(j("shin") - j("thigh")), np.linalg.norm(j("foot") - j("shin"))
        reach = ankle - hip
        far = float(np.clip(np.linalg.norm(reach), abs(thigh - shin) + 1e-3, (thigh + shin) * 0.999))
        reach *= far / np.linalg.norm(reach)
        ankle = hip + reach
        swing = rz(flip * (s("knee_out") + 0.5 * s("foot_yaw")))[:3, :3]
        up = np.radians(s("knee_up"))
        pole = swing @ np.array((0.0, -np.cos(up), np.sin(up)))
        pole = pole - np.dot(pole, reach) / far ** 2 * reach
        pole /= np.linalg.norm(pole)
        along = (thigh ** 2 - shin ** 2 + far ** 2) / (2.0 * far)
        knee = hip + reach / far * along + pole * np.sqrt(max(thigh ** 2 - along ** 2, 0.0))
        d["thigh" + side] = _bone(j("thigh"), j("shin"), AHEAD, hip, knee, pole)
        d["shin" + side] = _bone(j("shin"), j("foot"), AHEAD, knee, ankle, pole)
        d["foot" + side] = shift(ankle) @ rz(flip * s("foot_yaw")) @ rx(s("foot_pitch")) @ shift(-j("foot"))
    return d


def armature(name):
    import bpy
    ob = bpy.data.objects.new(name, bpy.data.armatures.new(name))
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.mode_set(mode="EDIT")
    for bone, (parent, tail) in BONES.items():
        b = ob.data.edit_bones.new(bone)
        b.head, b.tail = JOINTS[bone], tail
        if parent:
            b.parent = ob.data.edit_bones[parent]
    bpy.ops.object.mode_set(mode="OBJECT")
    for pb in ob.pose.bones:
        pb.rotation_mode = "QUATERNION"
    return ob


def strike(ob, controls):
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


def use(ob, action):
    ob.animation_data_create().action = action
    if action and action.slots:
        ob.animation_data.action_slot = action.slots[0]


def record(ob, name, clip, frames):
    """Keys every bone at every frame of clip(phase in 0..1) -> controls."""
    import bpy
    action = bpy.data.actions.new(name)
    use(ob, action)
    before = {}
    for frame in range(frames + 1):
        strike(ob, clip(frame / frames))
        for pb in ob.pose.bones:
            q = pb.rotation_quaternion.copy()
            if pb.name in before and before[pb.name].dot(q) < 0:
                q.negate()
            pb.rotation_quaternion = before[pb.name] = q
            pb.keyframe_insert("rotation_quaternion", frame=frame)
            pb.keyframe_insert("location", frame=frame)
    print("CLIP %-7s %d frames  %.2f s" % (name, frames, frames / bpy.context.scene.render.fps))
    return action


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
