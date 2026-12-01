"""Poses the Folio knight from a clip's controls and keys them on her bones.

Controls are degrees and metres in her own terms, all 0 at rest. `travel` moves the root ahead. The pelvis shifts
(hips_x to her left, hips_fwd, hips_up) and every part of her trunk turns about its joint: <part>_pitch forward,
_yaw to her left, _roll onto her left side, for pelvis, spine1, spine2, spine3, neck and head. Her collarbones
shrug up and reach forward (shrug, reach).

Her sword is held where its grip is put, grip_x to her left, grip_fwd and grip_up, in metres from the root, the middle
of her right fist round it; its blade bears blade_yaw to her left of ahead and blade_pitch up from level, on over the
top past 90, and blade_roll turns its edges about it, the upper edge toward her left. Her right arm reaches for it.
Her left fist is put at fist_x outward, fist_fwd and fist_up, and turned from how it hangs by hand_pitch (knuckles
forward), hand_out and hand_yaw; or `grip_l` of the way onto the sword's grip under her right hand. An elbow swings
outward by elbow_out and up by elbow_up from where the wrist would bend least.

Feet are put from where each ankle rests by foot_x outward, foot_fwd and foot_up, and turned by foot_pitch (toes
down), foot_yaw (outward) and foot_roll (onto the outer edge); a knee swings outward by knee_out; `toe` bends the toes
up, as they bend of themselves rather than sink into the ground. Pauldrons and cops follow the joints under them, the
skirt's panels lift out of her thighs' way, and her plume and her panels swing after her (`follow`).

Poses are keyed FPS a second, as often as the game's physics looks where her blade is.
"""
import numpy as np
from .figure import JOINTS, BONES, PANELS, SKIRT_TOP, SKIRT_Y, SWORD, SECOND, GRIP, WRIST, ELBOW, TOE, PLUME, skirt_at

AHEAD, BACK, UP = np.array((0.0, -1.0, 0.0)), np.array((0.0, 1.0, 0.0)), np.array((0.0, 0.0, 1.0))
FPS = 60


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


def _unit(v):
    return v / np.linalg.norm(v)


def spin(axis, radians):
    """The turn by `radians` about `axis`, as a 4x4."""
    axis = _unit(np.asarray(axis, dtype=np.float64))
    k = np.array(((0.0, -axis[2], axis[1]), (axis[2], 0.0, -axis[0]), (-axis[1], axis[0], 0.0)))
    m = np.eye(4)
    m[:3, :3] = np.eye(3) + np.sin(radians) * k + (1.0 - np.cos(radians)) * k @ k
    return m


def onto(a, b):
    """The least turn that lays direction `a` along `b`."""
    a, b = _unit(a), _unit(b)
    axis = np.cross(a, b)
    s = np.linalg.norm(axis)
    if s < 1e-9:
        return np.eye(4)
    return spin(axis, np.arctan2(s, np.dot(a, b)))


def angle_of(m):
    """A 4x4's turn as (axis, radians)."""
    r = m[:3, :3]
    c = np.clip((np.trace(r) - 1.0) * 0.5, -1.0, 1.0)
    axis = np.array((r[2, 1] - r[1, 2], r[0, 2] - r[2, 0], r[1, 0] - r[0, 1]))
    s = np.linalg.norm(axis)
    return (axis / s if s > 1e-9 else np.array((1.0, 0.0, 0.0))), np.arccos(c)


def _frame(along, pole):
    x = along / np.linalg.norm(along)
    z = pole - np.dot(pole, x) * x
    z /= np.linalg.norm(z)
    m = np.eye(4)
    m[:3, :3] = np.stack([x, np.cross(z, x), z], axis=1)
    return m


def _carry(joint, end, hinge, to_joint, to_end, to_hinge):
    """Carries a rigid bone from where it rests, `joint` to `end`, to lie from `to_joint` to `to_end`."""
    return shift(to_joint) @ _frame(to_end - to_joint, to_hinge) @ _frame(end - joint, hinge).T @ shift(-joint)


def _bend(start, end, first, second, pole):
    """Where a limb of two bones, `first` and `second` long, bends toward `pole` to reach from `start` to `end`,
    and the end it can reach."""
    reach = end - start
    far = float(np.clip(np.linalg.norm(reach), abs(first - second) + 1e-3, (first + second) * 0.9995))
    reach = reach * far / np.linalg.norm(reach)
    pole = pole - np.dot(pole, reach) / far ** 2 * reach
    pole /= np.linalg.norm(pole)
    along = (first ** 2 - second ** 2 + far ** 2) / (2.0 * far)
    return start + reach / far * along + pole * np.sqrt(max(first ** 2 - along ** 2, 0.0)), start + reach, pole


def sword_turn(c):
    return rz(c.get("blade_yaw", 0.0)) @ rx(-c.get("blade_pitch", 0.0)) @ ry(c.get("blade_roll", 0.0))


def blade(carried):
    """Where her blade runs from guard to tip as the game measures it (scripts/knight.gd's BLADE)."""
    weapon = carried["weapon_r"]
    return at(weapon, SWORD + AHEAD * 0.06), at(weapon, SWORD + AHEAD * 0.84)


def _half(parent, child, joint, share, limit):
    """`share` of the turn from `parent` to `child` about `joint`, at most `limit` degrees, carried with `parent`."""
    axis, radians = angle_of(np.linalg.inv(parent) @ child)
    return parent @ about(joint, spin(axis, min(radians * share, np.radians(limit))))


def _arm(d, c, side, flip, hand):
    """Lays an arm from its shoulder to the hand carried by `hand`, its elbow where the wrist bends least."""
    s = lambda name: c.get(name + side, 0.0)
    j = lambda name: JOINTS[name + side]
    shoulder = at(d["clavicle" + side], j("upperarm"))
    wrist = at(hand, j("hand"))
    upper, fore = np.linalg.norm(j("lowerarm") - j("upperarm")), np.linalg.norm(j("hand") - j("lowerarm"))
    reach = _unit(wrist - shoulder)
    held = hand[:3, :3] @ _unit(j("hand") - j("lowerarm"))          # the way the forearm must come in, for a straight wrist
    least = -(held - np.dot(held, reach) * reach)
    up = np.radians(s("elbow_up"))
    liked = rz(-flip * s("elbow_out"))[:3, :3] @ np.array((0.0, np.cos(up), np.sin(up))) + np.array((flip * 0.35, 0.0, 0.0))
    liked = liked - np.dot(liked, reach) * reach
    weight = min(np.linalg.norm(least) / 0.35, 1.0) * c.get("straight" + side, 1.6)
    pole = _unit(liked) + (least / max(np.linalg.norm(least), 1e-9)) * weight
    elbow, wrist, pole = _bend(shoulder, wrist, upper, fore, pole)
    d["upperarm" + side] = _carry(j("upperarm"), j("lowerarm"), BACK, shoulder, elbow, pole)
    d["lowerarm" + side] = _carry(j("lowerarm"), j("hand"), BACK, elbow, wrist, pole)
    d["hand" + side] = shift(wrist - at(hand, j("hand"))) @ hand
    d["pauldron" + side] = _half(d["clavicle" + side], d["upperarm" + side], j("upperarm"), 0.45, 55.0)


def _toe_clear(d, side):
    """Bends the toes up as far as keeps the tip of the boot on or above the ground."""
    ball = at(d["foot" + side], JOINTS["ball" + side])
    axis = d["foot" + side][:3, :3] @ np.array((1.0, 0.0, 0.0))
    tip = at(d["ball" + side], TOE * (1.0 if side == "_l" else -1.0, 1.0, 1.0) + (0.0, 0.0, -0.028))
    if tip[2] >= 0.0:
        return
    lo, hi = 0.0, np.radians(80.0)
    for _ in range(24):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if at(about(ball, spin(axis, -mid)), tip)[2] < 0.0 else (lo, mid)
    d["ball" + side] = about(ball, spin(axis, -hi)) @ d["ball" + side]


def _panels(d):
    """Each panel of the skirt hangs from the pelvis, lifted forward or back as far as its thigh needs."""
    pelvis = d["pelvis"]
    lifts = {}
    for side, flip in (("_l", 1.0), ("_r", -1.0)):
        thigh = np.linalg.inv(pelvis)[:3, :3] @ _unit(at(d["thigh" + side], JOINTS["calf" + side]) - at(d["thigh" + side], JOINTS["thigh" + side]))
        forward = np.degrees(np.arctan2(-thigh[1], -thigh[2]))
        out = np.degrees(np.arctan2(flip * thigh[0], -thigh[2]))
        lifts["skirt_front" + side] = max(0.0, forward - 10.0) * 0.95 + max(0.0, out - 6.0) * 0.35
        lifts["skirt_back" + side] = max(0.0, -forward - 6.0) * 0.9 + max(0.0, out - 6.0) * 0.35
    return lifts


def panel_hinge(name):
    """A panel's hinge: the joint at the middle of its top, and the axis about which a positive turn lifts it out."""
    t0, t1 = PANELS[name[:-2] + "_l"]
    flip = np.array((1.0 if name.endswith("_l") else -1.0, 1.0, 1.0))
    mid = 0.5 * (t0 + t1)
    top = skirt_at(SKIRT_TOP[0], mid) * flip
    axis = _unit(skirt_at(SKIRT_TOP[0], mid + 0.01) * flip - skirt_at(SKIRT_TOP[0], mid - 0.01) * flip)
    out = (top - (0.0, SKIRT_Y, SKIRT_TOP[0])) * (1.0, 1.0, 0.0)
    hem = skirt_at(0.6, mid) * flip - top
    if np.dot(at(spin(axis, 0.3), hem), out) < np.dot(hem, out):
        axis = -axis
    return top, axis


def panel_hem(name):
    return skirt_at(0.6, 0.5 * sum(PANELS[name[:-2] + "_l"])) * (1.0 if name.endswith("_l") else -1.0, 1.0, 1.0)


HINGES = {name[:-2] + side: panel_hinge(name[:-2] + side) for name in PANELS for side in ("_l", "_r")}


def solve(c):
    """Where every bone is carried from rest: bone -> 4x4, before her plume and panels swing after her."""
    g = lambda name: c.get(name, 0.0)
    trunk = lambda part: rz(g(part + "_yaw")) @ ry(g(part + "_roll")) @ rx(g(part + "_pitch"))
    d = {"root": shift((0.0, -g("travel"), 0.0))}
    d["pelvis"] = d["root"] @ shift((g("hips_x"), -g("hips_fwd"), g("hips_up"))) @ about(JOINTS["pelvis"], trunk("pelvis"))
    for bone, part, parent in (("spine_01", "spine1", "pelvis"), ("spine_02", "spine2", "spine_01"),
                               ("spine_03", "spine3", "spine_02"), ("neck_01", "neck", "spine_03"), ("Head", "head", "neck_01")):
        d[bone] = d[parent] @ about(JOINTS[bone], trunk(part))
    for bone in ("key", "gear_a", "gear_b", "gear_c"):
        d[bone] = d["spine_03"]
    for bone in ("eye_l", "eye_r", "plume", "plume_tip"):
        d[bone] = d["Head"]

    grip = (c.get("grip_x", SWORD[0]), -c.get("grip_fwd", -SWORD[1]), c.get("grip_up", SWORD[2]))
    sword = d["root"] @ shift(grip) @ sword_turn(c) @ shift(-SWORD)
    for side, flip in (("_l", 1.0), ("_r", -1.0)):
        s = lambda name: g(name + side)
        j = lambda name: JOINTS[name + side]
        d["clavicle" + side] = d["spine_03"] @ about(j("clavicle"), rz(-flip * s("reach")) @ ry(-flip * s("shrug")))
        if side == "_r":
            hand = sword
        else:
            fist = at(d["root"], np.array((c.get("fist_x_l", GRIP[0]), -c.get("fist_fwd_l", -GRIP[1]), c.get("fist_up_l", GRIP[2]))))
            hand = free = shift(fist) @ rz(g("hand_yaw_l")) @ ry(-g("hand_out_l")) @ rx(-g("hand_pitch_l")) @ shift(-GRIP)
            share = g("grip_l")
            if share > 0.0:
                held = _on_hilt(sword, at(d["clavicle_l"], j("upperarm")))
                hand = _between(free, held, share)
        _arm(d, c, side, flip, hand)

        up = np.radians(s("knee_up"))
        pole = rz(flip * (s("knee_out") + 0.5 * s("foot_yaw")))[:3, :3] @ np.array((0.0, -np.cos(up), np.sin(up)))
        hip = at(d["pelvis"], j("thigh"))
        ankle = at(d["root"], j("foot") + (flip * s("foot_x"), -s("foot_fwd"), s("foot_up")))
        thigh, shin = np.linalg.norm(j("calf") - j("thigh")), np.linalg.norm(j("foot") - j("calf"))
        knee, ankle, pole = _bend(hip, ankle, thigh, shin, pole)
        d["thigh" + side] = _carry(j("thigh"), j("calf"), AHEAD, hip, knee, pole)
        d["calf" + side] = _carry(j("calf"), j("foot"), AHEAD, knee, ankle, pole)
        d["poleyn" + side] = _half(d["thigh" + side], d["calf" + side], j("calf"), 0.5, 70.0)
        d["foot" + side] = shift(ankle) @ rz(flip * s("foot_yaw")) @ ry(flip * s("foot_roll")) @ rx(s("foot_pitch")) \
            @ shift(-j("foot"))
        d["ball" + side] = d["foot" + side] @ about(j("ball"), rx(-s("toe")))
        _toe_clear(d, side)
    d["weapon_r"] = d["hand_r"]
    for name, lift in _panels(d).items():
        top, axis = HINGES[name]
        d[name] = d["pelvis"] @ about(top, spin(axis, np.radians(lift)))
    return d


def _on_hilt(sword, shoulder):
    """Her left fist round the sword's grip under her right, turned about the grip to come from her shoulder."""
    point = at(sword, SWORD + AHEAD * SECOND)
    way = sword[:3, :3] @ AHEAD
    fore = sword[:3, :3] @ _unit(WRIST - ELBOW)
    to = point - shoulder
    a, b = fore - np.dot(fore, way) * way, to - np.dot(to, way) * way
    turn = spin(way, np.arctan2(np.dot(np.cross(a, b), way), np.dot(a, b)))
    held = np.eye(4)
    held[:3, :3] = turn[:3, :3] @ sword[:3, :3]
    held[:3, 3] = point - held[:3, :3] @ GRIP
    return held


def _between(a, b, share):
    """The carried transform `share` of the way from `a` to `b`, the fist's middle on a straight line, turning the
    shortest way."""
    rel = np.eye(4)
    rel[:3, :3] = b[:3, :3] @ a[:3, :3].T
    axis, radians = angle_of(rel)
    m = np.eye(4)
    m[:3, :3] = spin(axis, radians * share)[:3, :3] @ a[:3, :3]
    m[:3, 3] = at(a, GRIP) * (1.0 - share) + at(b, GRIP) * share - m[:3, :3] @ GRIP
    return m


# ---------------------------------------------------------------- her plume and panels swing after her

def follow(poses, loop):
    """Adds to every frame the swing of her plume and her skirt's panels: each hangs on a damped spring after where
    her body would carry it, a panel never further in than her thigh lets it. A loop is swung round three times, each
    round carried back over the ground the loop covers, and keeps its last round, which ends as it begins."""
    dt, sub = 1.0 / FPS, 6
    springs = {"plume": (2.6, 0.32), "plume_tip": (2.0, 0.28)}
    links = [("plume", PLUME[0], PLUME[3]), ("plume_tip", PLUME[3], PLUME[-1])]
    frames = range(len(poses) - 1) if loop else range(len(poses))
    state, out = {}, [dict(p) for p in poses]

    def swing(name, goal, f, z, pull=np.zeros(3)):
        p, v = state.get(name, (goal.copy(), np.zeros(3)))
        w = 2.0 * np.pi * f
        for _ in range(sub):
            v = v + (w * w * (goal - p) - 2.0 * z * w * v + pull) * dt / sub
            p = p + v * dt / sub
        state[name] = (p, v)
        return p

    for round_ in range(3 if loop else 1):
        if round_:
            seam = poses[0]["root"][:3, 3] - poses[-1]["root"][:3, 3]
            state = {name: (p + seam, v) for name, (p, v) in state.items()}
        for k in frames:
            pose, swung = poses[k], {}
            base = pose["Head"]
            for name, start, end in links:
                root, goal = at(base, start), at(base, end)
                p = swing(name, goal, *springs[name])
                p = root + _unit(p - root) * np.linalg.norm(goal - root)
                state[name] = (p, state[name][1])
                base = swung[name] = about(root, onto(goal - root, p - root)) @ base
            for name, (top, axis) in HINGES.items():
                hold = pose[name]
                hinge, way, hem = at(hold, top), hold[:3, :3] @ axis, at(hold, panel_hem(name))
                p = swing(name, hem, 2.2, 0.4, np.array((0.0, 0.0, -1.5)))
                rest, now = hem - hinge, p - hinge
                rest, now = rest - np.dot(rest, way) * way, now - np.dot(now, way) * way
                turn = np.arctan2(np.dot(np.cross(rest, now), way), np.dot(rest, now))
                swung[name] = about(hinge, spin(way, max(turn, -np.radians(4.0)))) @ hold
            out[k].update(swung)
    if loop:
        out[-1].update({name: out[0][name] for name in ["plume", "plume_tip", *HINGES]})
    return out


# ---------------------------------------------------------------- the rig in Blender

def armature(name):
    import bpy
    ob = bpy.data.objects.new(name, bpy.data.armatures.new(name))
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.mode_set(mode="EDIT")
    for bone, (parent, tail) in BONES.items():
        b = ob.data.edit_bones.new(bone)
        b.head, b.tail = JOINTS[bone], tail
    for bone, (parent, tail) in BONES.items():
        if parent:
            ob.data.edit_bones[bone].parent = ob.data.edit_bones[parent]
    bpy.ops.object.mode_set(mode="OBJECT")
    for pb in ob.pose.bones:
        pb.rotation_mode = "QUATERNION"
    return ob


def strike(ob, carried):
    from mathutils import Matrix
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


def poses(clip, frames, loop):
    """Every frame's carried bones of clip(phase in 0..1) -> controls, her plume and panels swung after her."""
    return follow([solve(clip(frame / frames)) for frame in range(frames + 1)], loop)


def record(ob, name, carried):
    """Keys every bone at every frame of a clip's carried poses."""
    import bpy
    action = bpy.data.actions.new(name)
    use(ob, action)
    before = {}
    for frame, pose in enumerate(carried):
        strike(ob, pose)
        for pb in ob.pose.bones:
            q = pb.rotation_quaternion.copy()
            if pb.name in before and before[pb.name].dot(q) < 0:
                q.negate()
            pb.rotation_quaternion = before[pb.name] = q
            pb.keyframe_insert("rotation_quaternion", frame=frame)
            pb.keyframe_insert("location", frame=frame)
    print("CLIP %-22s %3d poses  %.2f s" % (name, len(carried) - 1, (len(carried) - 1) / FPS))
    return action
