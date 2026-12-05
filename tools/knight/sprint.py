"""The knight's sprint. The downloaded clip swings her arms by twisting her trunk, 25 degrees either way, while her
upper arms hang nearly still at her sides and her forearms pump up and down before her chest, her hands sweeping in
toward her middle and out: they swing from side to side. `pump` keeps TWIST of that twist, swings each upper arm
forward and back from the shoulder instead, SWING of the turn the twist gave that shoulder and FORWARD more, so her
elbow rises behind her no higher than the clip had it but her hand reaches further before her, keeps SPREAD of each
hand's sweep in and out, and leans her trunk LEAN further forward from her hips. Her head keeps the turn the clip gave
it, so she looks where she did; her pelvis, legs and root motion are untouched.

Keys are counted from the clip's first. Angles are radians."""
import math

from mathutils import Quaternion, Vector

from knight.clips import Channel, Posed

SPINE = ("spine_01", "spine_02", "spine_03")
TWIST = 0.65                       # of the clip's twist about her spine, kept
SWING = 1.3                        # an upper arm's swing forward, for each radian the twist turned its shoulder forward
FORWARD = math.radians(30)         # and this much more, all through the swing
SPREAD = 0.75                      # of a hand's sweep in and out before her chest, about its average, kept
LEAN = math.radians(8)
LEFT = Vector((1.0, 0.0, 0.0))     # her left, at rest
SIDES = (("l", 1.0), ("r", -1.0))


def _rotation(pb):
    return pb.matrix.to_quaternion()


def _turn(pb):
    """The bone's turn from rest, in the rig's space."""
    return _rotation(pb) @ pb.bone.matrix_local.to_quaternion().inverted()


def _about(pb, turn):
    """What turns the bone's rotation key as `turn`, in the rig's space, turns the bone about its head in the pose now set."""
    above = _rotation(pb) @ pb.rotation_quaternion.inverted()      # what its parent and its rest make of its key
    return above.inverted() @ turn @ above


def _turned(pb, turn):
    """The bone's rotation key once `turn`, in the rig's space, turns it about its head from the pose now set."""
    return _about(pb, turn) @ pb.rotation_quaternion


def _untwisted(q):
    """A spine bone's rotation key keeping TWIST of its turn about its own length, its y."""
    twist = Quaternion((q.w, 0.0, q.y, 0.0)).normalized()
    return q @ twist.inverted() @ Quaternion((0.0, 1.0, 0.0), 2.0 * math.atan2(twist.y, twist.w) * TWIST)


def _keep(action, keys, found):
    """Sets the keys `found`, rotations by bone and key, each the way round nearest the key before it."""
    for (n, k), q in sorted(found.items(), key=lambda item: item[0][1]):
        if k > 0 and q.dot(Quaternion(keys[n].get(k - 1))) < 0.0:
            q.negate()
        keys[n].set(k, q)
    for curve in action.fcurves:
        curve.update()


def _straighten(arm, action, keys, frames):
    """Untwists and leans her trunk. Returns, for each key, how far the clip's twist carried her left shoulder
    forward, and her head's rotation in the rig's space."""
    P = arm.pose.bones
    ahead, head, found = [], [], {}
    with Posed(arm, action) as posed:
        for k, frame in enumerate(frames):
            posed.at(frame)
            chest_left = _turn(P["spine_03"]) @ LEFT
            ahead.append(math.atan2(-chest_left.y, chest_left.x))
            head.append(_rotation(P["Head"]))
            for n in SPINE:
                found[n, k] = _untwisted(P[n].rotation_quaternion)
            lean = Quaternion(_turn(P["pelvis"]) @ LEFT, LEAN)
            found["spine_01", k] = _about(P["spine_01"], lean) @ found["spine_01", k]
    _keep(action, keys, found)
    return ahead, head


def _swing(arm, action, keys, frames, ahead, head):
    """Swings her upper arms forward and back in time with the twist they had, and turns her head back as it was,
    half at her neck."""
    P = arm.pose.bones
    found = {}
    with Posed(arm, action) as posed:
        for k, frame in enumerate(frames):
            posed.at(frame)
            chest_left = _turn(P["spine_03"]) @ LEFT
            for side, sign in SIDES:
                forward = sign * SWING * ahead[k] + FORWARD
                found["upperarm_" + side, k] = _turned(P["upperarm_" + side], Quaternion(chest_left, -forward))
            back = head[k] @ _rotation(P["Head"]).inverted()
            half = Quaternion().slerp(back if back.w >= 0.0 else -back, 0.5)
            for n in ("neck_01", "Head"):
                found[n, k] = _turned(P[n], half)
    _keep(action, keys, found)


def _narrow(arm, action, keys, frames):
    """Turns each upper arm about its own length, so that its wrist sweeps in and out before her chest SPREAD as far
    about where it is on average."""
    P = arm.pose.bones
    seen, found = {}, {}
    with Posed(arm, action) as posed:
        for k, frame in enumerate(frames):
            posed.at(frame)
            chest_left = _turn(P["spine_03"]) @ LEFT
            for side, sign in SIDES:
                shoulder, elbow, wrist = (P[n + side].head.copy() for n in ("upperarm_", "lowerarm_", "hand_"))
                seen[side, k] = shoulder, elbow, wrist, chest_left * sign
        for side, _ in SIDES:
            outs = [(seen[side, k][2] - seen[side, k][0]).dot(seen[side, k][3]) for k in range(len(frames))]
            middle = sum(outs) / len(outs)
            for k, frame in enumerate(frames):
                posed.at(frame)
                shoulder, elbow, wrist, out = seen[side, k]
                along = (elbow - shoulder).normalized()
                forearm = wrist - elbow
                circling = forearm - along * forearm.dot(along)      # what a turn about `along` carries round
                a, b = circling.dot(out), along.cross(circling).dot(out)
                want = middle + SPREAD * (outs[k] - middle) - (wrist - shoulder - circling).dot(out)
                cos = max(-1.0, min(1.0, want / math.hypot(a, b)))
                turns = [math.remainder(math.atan2(b, a) + way * math.acos(cos), math.tau) for way in (1.0, -1.0)]
                found["upperarm_" + side, k] = _turned(P["upperarm_" + side], Quaternion(along, min(turns, key=abs)))
    _keep(action, keys, found)


def pump(arm, action):
    keys = {n: Channel(action, n, "rotation_quaternion") for n in SPINE + ("neck_01", "Head", "upperarm_l", "upperarm_r")}
    frames = [keys["spine_01"].frame(k) for k in range(keys["spine_01"].count())]
    ahead, head = _straighten(arm, action, keys, frames)
    _swing(arm, action, keys, frames, ahead, head)
    _narrow(arm, action, keys, frames)
