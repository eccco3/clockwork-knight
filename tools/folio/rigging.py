"""Rigs for Folio's engines: rigid transforms in numpy, and on the Blender side a skeleton stood on given joints,
meshes bound to it by their points' holds, and clips keyed from where every bone is carried at each frame.

A pose is every bone's 4x4 carrying its rest into place, in the armature's space, so a bone's pose never depends on
how its parents were keyed: the key is worked out from the two carryings. Angles are degrees. `spoke(a, r)` is the
way round the axles that the towers' engines turn on, square to +X: 0 straight ahead, 90 up, 180 straight back.
"""
import numpy as np


def turn(axis, degrees):
    a = np.radians(degrees)
    c, s = np.cos(a), np.sin(a)
    i, j = [(1, 2), (2, 0), (0, 1)][axis]
    m = np.eye(4)
    m[i, i], m[i, j], m[j, i], m[j, j] = c, -s, s, c
    return m


def rx(d): return turn(0, d)
def ry(d): return turn(1, d)
def rz(d): return turn(2, d)


def shift(v):
    m = np.eye(4)
    m[:3, 3] = v
    return m


def about(point, m):
    return shift(point) @ m @ shift(-np.asarray(point, dtype=np.float64))


def at(m, p):
    return m[:3, :3] @ np.asarray(p, dtype=np.float64) + m[:3, 3]


def spoke(a, r=1.0):
    """The way at `a` degrees round an axle along +X, `r` long: rx(d) carries spoke(a) to spoke(a - d)."""
    a = np.radians(a)
    return np.array((0.0, -np.cos(a), np.sin(a))) * r


def ease(a, b, t):
    x = np.clip((t - a) / (b - a), 0.0, 1.0)
    return x * x * (3.0 - 2.0 * x)


def blend(m0, m1, f):
    """Partway from one rigid carrying to another: the rotation by quaternion, the place straight."""
    q0, q1 = _quat(m0[:3, :3]), _quat(m1[:3, :3])
    if q0 @ q1 < 0.0:
        q1 = -q1
    q = (1.0 - f) * q0 + f * q1
    q /= np.linalg.norm(q)
    m = np.eye(4)
    m[:3, :3] = _matrix(q)
    m[:3, 3] = (1.0 - f) * m0[:3, 3] + f * m1[:3, 3]
    return m


def _quat(r):
    w = np.sqrt(max(1.0 + r[0, 0] + r[1, 1] + r[2, 2], 1e-12)) / 2.0
    if w > 1e-3:
        return np.array((w, (r[2, 1] - r[1, 2]) / (4 * w), (r[0, 2] - r[2, 0]) / (4 * w), (r[1, 0] - r[0, 1]) / (4 * w)))
    k = int(np.argmax(np.diag(r)))
    i, j = (k + 1) % 3, (k + 2) % 3
    v = np.zeros(4)
    v[k + 1] = np.sqrt(max(1.0 + r[k, k] - r[i, i] - r[j, j], 1e-12)) / 2.0
    v[0] = (r[j, i] - r[i, j]) / (4 * v[k + 1])
    v[i + 1] = (r[i, k] + r[k, i]) / (4 * v[k + 1])
    v[j + 1] = (r[j, k] + r[k, j]) / (4 * v[k + 1])
    return v


def _matrix(q):
    w, x, y, z = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


# ---------------------------------------------------------------- Blender

def armature(name, bones):
    """A skeleton of (name, parent, head, tail) bones."""
    import bpy
    ob = bpy.data.objects.new(name, bpy.data.armatures.new(name))
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.mode_set(mode="EDIT")
    for bone, parent, head, tail in bones:
        b = ob.data.edit_bones.new(bone)
        b.head, b.tail = tuple(head), tuple(tail)
        if parent:
            b.parent = ob.data.edit_bones[parent]
    bpy.ops.object.mode_set(mode="OBJECT")
    for pb in ob.pose.bones:
        pb.rotation_mode = "QUATERNION"
    return ob


def bind(ob, rig, holds):
    """Gives a mesh its vertex groups from each point's hold, {bone: share}, and puts it on the rig."""
    groups = {}
    for k, hold in enumerate(holds):
        for bone, weight in hold.items():
            if weight <= 0.0:
                continue
            if bone not in groups:
                groups[bone] = ob.vertex_groups.new(name=bone)
            groups[bone].add([k], float(weight), "REPLACE")
    ob.parent = rig
    ob.modifiers.new("rig", "ARMATURE").object = rig


def strike(ob, carried):
    """Puts the rig in a pose: bone -> 4x4 carrying its rest into place; a bone not named stays as its parent
    carries it."""
    from mathutils import Matrix
    whole = {}
    for pb in ob.pose.bones:           # parents come before their children
        whole[pb.name] = carried.get(pb.name, whole[pb.parent.name] if pb.parent else np.eye(4))
    for pb in ob.pose.bones:
        rest = pb.bone.matrix_local
        posed = Matrix(whole[pb.name].tolist()) @ rest
        if pb.parent:
            parent = Matrix(whole[pb.parent.name].tolist()) @ pb.parent.bone.matrix_local
            pb.matrix_basis = (pb.parent.bone.matrix_local.inverted() @ rest).inverted() @ (parent.inverted() @ posed)
        else:
            pb.matrix_basis = rest.inverted() @ posed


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


def record(ob, name, frames, fps, pose):
    """Keys every bone at every frame of a clip, pose(seconds) -> carryings."""
    import bpy
    action = bpy.data.actions.new(name)
    use(ob, action)
    before = {}
    for frame in range(frames + 1):
        strike(ob, pose(frame / fps))
        for pb in ob.pose.bones:
            q = pb.rotation_quaternion.copy()
            if pb.name in before and before[pb.name].dot(q) < 0:
                q.negate()
            pb.rotation_quaternion = before[pb.name] = q
            pb.keyframe_insert("rotation_quaternion", frame=frame)
            pb.keyframe_insert("location", frame=frame)
            pb.keyframe_insert("scale", frame=frame)
    print("CLIP %-6s %d frames  %.2f s" % (name, frames, frames / fps))
    return action
