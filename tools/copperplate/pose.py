"""Poses the copperplate grinner's rig from an animator's controls.

A pose is a dict of named controls, zero at rest: angles in degrees, lengths in metres. The body is turned bone
by bone; each foot is put where its ball should stand and the leg solved to reach it. Paired controls end in
_l or _r and mean the same on both sides. `solve` turns controls into every bone's rotation from rest, in the
figure's axes (+X its left, -Y forward, +Z up).

  travel                          how far the root has gone
  hips_x/y/z, hips_pitch/roll/yaw the pelvis; pitch bows forward, roll leans left, yaw turns left
  spine_, chest_, neck_, head_    the same three turns, each on top of the bone below
  head_level                      0..1: how far the head ignores the body's lean
  jaw                             the jaw dropped open
  tail_yaw_1..4, tail_lift_1..4   each joint of the tail swung left, and lifted
  foot_x/y/z, foot_yaw/pitch/roll the ball of the foot; pitch lifts the hock higher over it, yaw turns the toes out
  toe, toe_follow, knee           toes bent up; 0..1: how far the toes leave the ground with the foot; the knee
                                  swung outward round the hip-to-hock line
  leg_free                        0..1: how far the foot is carried by the pelvis instead of standing on the ground
  shoulder_up/fwd, arm_fwd/out/twist, arm_hang (0..1: hangs plumb however the chest leans)
  elbow, wrist_curl/side, hand_twist
  curl_<finger>, spread, thumb_curl, thumb_out
"""
import numpy as np
from sculpt.sdf import V
from sculpt.turns import turn, lean, part, reach, hinged, X, Y, Z, SAME, FLIP
from . import form as F
from .form import unit

ELBOW_HINGE, KNEE_HINGE = unit(np.cross(F.UPPER, F.FORE)), unit(np.cross(F.THIGH, F.SHIN))
_span = unit(F.HOCK - F.HIP)
KNEE_WAY = (F.KNEE - F.HIP) - _span * ((F.KNEE - F.HIP) @ _span)
THIGH_LONG, SHIN_LONG = np.linalg.norm(F.KNEE - F.HIP), np.linalg.norm(F.HOCK - F.KNEE)
FAN = dict(index=1.0, middle=0.1, ring=-1.0)
SHARE = (0.8, 1.0, 0.9)
MOVED = ("root", "hips")


def _leg(c, hips, pelvis):
    """The left leg's bones, reaching from the posed pelvis to where the foot is put, and how far short they fall."""
    flat = turn(Z, c("foot_yaw"))
    foot = flat @ turn(X, c("foot_pitch")) @ turn(Y, c("foot_roll"))
    put = V(c("foot_x"), c("foot_y"), c("foot_z"))
    ball, free = F.BALL + put, c("leg_free")
    if free > 0.0:
        ball = ball + (pelvis + hips @ (F.BALL - F.PELVIS + put) - ball) * free
        foot = foot @ part(foot.T @ hips @ foot, free)
    hock, hip = ball + foot @ (F.HOCK - F.BALL), pelvis + hips @ (F.HIP - F.PELVIS)
    pole = turn(hock - hip, c("knee")) @ (hips @ KNEE_WAY + flat @ KNEE_WAY)
    thigh, shin, hinge, short = reach(hip, hock, THIGH_LONG, SHIN_LONG, pole)
    follows = max(c("toe_follow"), free)
    return {"thigh_l": hinged(thigh, hinge) @ hinged(F.THIGH, KNEE_HINGE).T,
            "shin_l": hinged(shin, hinge) @ hinged(F.SHIN, KNEE_HINGE).T,
            "foot_l": foot, "toe_l": flat @ part(flat.T @ foot, follows) @ turn(X, -c("toe"))}, short


def _arm(c, chest):
    clavicle = chest @ turn(Y, -c("shoulder_up")) @ turn(Z, -c("shoulder_fwd"))
    upper = part(clavicle, 1.0 - c("arm_hang")) @ turn(X, -c("arm_fwd")) @ turn(Y, -c("arm_out")) @ turn(F.UPPER, c("arm_twist"))
    fore = upper @ turn(ELBOW_HINGE, c("elbow"))
    hand = fore @ turn(F.FORE, c("hand_twist")) @ turn(F.CURL, c("wrist_curl")) @ turn(F.PALM, c("wrist_side"))
    out = {"clavicle_l": clavicle, "upperarm_l": upper, "forearm_l": fore, "hand_l": hand}
    for name, fan in FAN.items():
        at = hand @ turn(F.PALM, -fan * c("spread"))
        for k, share in enumerate(SHARE, 1):
            at = out["%s_%d_l" % (name, k)] = at @ turn(F.CURL, share * c("curl_" + name))
    at = hand @ turn(F.PALM, -c("thumb_out"))
    for k, share in enumerate((0.6, 1.0), 1):
        at = out["thumb_%d_l" % k] = at @ turn(F.THUMB_HINGE, share * c("thumb_curl"))
    return out


def solve(controls):
    """Every bone's rotation from rest about its own head, as name -> 3x3; where root and hips have moved to;
    and how far the feet's places lie beyond the legs' reach."""
    def c(name):
        return controls.get(name, 0.0)

    def turns(bone):
        return lean(c(bone + "_pitch"), c(bone + "_roll"), c(bone + "_yaw"))
    hips = turns("hips")
    spine = hips @ turns("spine")
    chest = spine @ turns("chest")
    neck = part(chest, 1.0 - 0.5 * c("head_level")) @ turns("neck")
    head = part(chest, 1.0 - c("head_level")) @ turns("neck") @ turns("head")
    out = {"root": SAME, "hips": hips, "spine": spine, "chest": chest, "neck": neck, "head": head,
           "jaw": head @ turn(X, c("jaw"))}
    at = hips
    for k in range(1, 5):
        at = out["tail_%d" % k] = at @ turn(Z, c("tail_yaw_%d" % k)) @ turn(X, c("tail_lift_%d" % k))
    moves = {"root": V(0, -c("travel"), 0), "hips": V(c("hips_x"), c("hips_y"), c("hips_z"))}
    pelvis = F.PELVIS + moves["hips"]
    strain = 0.0
    for side, m in (("_l", SAME), ("_r", FLIP)):
        def sided(name):
            return c(name + side)
        leg, short = _leg(sided, m @ hips @ m, pelvis * np.diag(m))
        strain = max(strain, short)
        out.update({name[:-2] + side: m @ r @ m for name, r in dict(_arm(sided, m @ chest @ m), **leg).items()})
    return out, moves, strain
