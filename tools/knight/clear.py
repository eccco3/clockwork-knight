"""How the knight keeps her arms from before her face.

The clips swing an arm close across her face: her rising backhand (Sword_Regular_B) sweeps her elbow up over her
mouth and her forearm across her eyes, a hand's breadth from them, and her forehand (Sword_Regular_A) lifts her
forearm past her cheek, before her face seen a little from her left. `keep` swings such an arm down at the shoulder,
about her chest's line from side to side, the least that takes it out of a box before her face, and eases that in
and out over EASE frames. The box widens with the distance before her face as far as a camera SIDE to either side of
her or ABOVE her sees across it. Elbow, wrist and sword go with the arm, so the blade passes below the clip's path.

Lengths are metres and angles radians."""
import math

import numpy as np
from mathutils import Matrix, Quaternion, Vector

from knight.clips import Channel, Posed, eased

# The box, in her head sculpt's frame (x to her right, y forward, z up, from between her eyes): a finger wider than
# her cheeks, from below her chin to her helm's brow, and from her face to an arm's length before it.
WIDE, CHIN, BROW, NEAR, FAR = 0.075, -0.145, 0.09, 0.05, 0.45
SIDE, ABOVE = math.radians(30), math.radians(20)
FURTHEST, STEP = math.radians(50), math.radians(1)
EASE = 3.0
ALONG = np.linspace(0.0, 1.0, 9)[:, None]


def _arm(arm, side):
    """The pose's shoulder, elbow, wrist and knuckles of one arm."""
    names = ("upperarm_", "lowerarm_", "hand_", "middle_01_")
    return np.array([arm.pose.bones[n + side].head for n in names])


def _inside(joints, back, to_face):
    """How many points along the arm `joints` lie in the box, `back` taking the pose to her head at rest."""
    points = np.concatenate([a + (b - a) * ALONG for a, b in zip(joints[:-1], joints[1:])])
    p = to_face((np.c_[points, np.ones(len(points))] @ np.array(back).T)[:, :3])
    ahead = p[:, 1]
    return int(np.count_nonzero((np.abs(p[:, 0]) < WIDE + ahead * math.tan(SIDE)) & (p[:, 2] > CHIN) &
                                (p[:, 2] < BROW + ahead * math.tan(ABOVE)) & (ahead > NEAR) & (ahead < FAR)))


def _down(angle, left, shoulder):
    """The turn that swings an arm down by `angle` at `shoulder`, about her chest's line to her left."""
    return Matrix.Translation(shoulder) @ Matrix.Rotation(angle, 4, left) @ Matrix.Translation(-shoulder)


def _need(arm, side, back, left, to_face):
    """The least swing down that clears the box, or else the one that leaves least of the arm in it."""
    joints = _arm(arm, side)
    if not _inside(joints, back, to_face):
        return 0.0
    shoulder = Vector(joints[0])
    swings = np.arange(0.0, FURTHEST + 1e-9, STEP)
    counts = []
    for swing in swings:
        turn = np.array(_down(swing, left, shoulder))
        counts.append(_inside(np.c_[joints, np.ones(4)] @ turn.T[:, :3], back, to_face))
        if not counts[-1]:
            return swing
    return swings[int(np.argmin(counts))]


def keep(arm, action, to_face):
    """Swings each arm down in the keys of `action` wherever it would pass before her face. `to_face` takes points
    of her at rest to her head sculpt's frame."""
    head, chest = arm.pose.bones["Head"], arm.pose.bones["spine_03"]
    lean = chest.bone.matrix_local.to_3x3().inverted() @ Vector((1.0, 0.0, 0.0))
    for side in "lr":
        upper = arm.pose.bones["upperarm_" + side]
        keys = Channel(action, upper.name, "rotation_quaternion")
        frames = np.array([keys.frame(k) for k in range(keys.count())])
        needed = np.zeros(len(frames))
        with Posed(arm, action) as posed:
            for k, frame in enumerate(frames):
                posed.at(frame)
                left = (chest.matrix.to_3x3() @ lean).normalized()
                needed[k] = _need(arm, side, head.bone.matrix_local @ head.matrix.inverted(), left, to_face)
            if not needed.any():
                continue
            swings = eased(frames, needed, EASE)
            turns = {}
            for k, frame in enumerate(frames):
                if swings[k] > 0.0:
                    posed.at(frame)
                    left = (chest.matrix.to_3x3() @ lean).normalized()
                    swung = _down(swings[k], left, upper.head.copy()) @ upper.matrix
                    turns[k] = arm.convert_space(pose_bone=upper, matrix=swung, from_space="POSE",
                                                 to_space="LOCAL").to_quaternion()
        for k, turn in sorted(turns.items()):
            if turn.dot(Quaternion(keys.get(k))) < 0.0:
                turn.negate()
            keys.set(k, turn)
        for curve in keys.curves:
            curve.update()
        print("CLEAR %-22s %s: %d keys swung, %.0f degrees at most" % (action.name, side, len(turns),
                                                                     math.degrees(max(swings))))
