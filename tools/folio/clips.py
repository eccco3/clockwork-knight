"""The Folio grinner's clips, keyed by hand on the controls of `motion`: a bouncing, long-armed child that is never
still. It waddles in short quick steps at the realistic grinner's pace over the ground, rocking from foot to foot
with its arms swinging; idle, it rubs its claws and looks about with a twitch of its head. Its moves keep the
realistic grinner's lengths and marks, so that it fights at the same pace, and spend them their own way: a hop and
a double slap from overhead, a frog's leap, a jerk back, and a sit-down and topple to die. Its own move, Climb,
hauls it up out of a grinner pit's shaft (tools/folio/pit.py) onto the rim, where its root stands throughout.
"""
import numpy as np
from grinner.keys import Curve, Kind, held, twice, swaying, at, glide, thrown, trod, sided, both
from .figure import WRIST
from .pit import MOUTH, DEPTH, CLIMBS

BEARING = dict(sided(dict(elbow_out=-10.0), dict(elbow_out=-13.0)), head_roll=4.0)
CARRIED = Curve((0.0, 0.0), (0.4, 0.45), (0.8, 0.95), (1.0, 1.0), loop=False)
REST = (WRIST[0], -WRIST[1], WRIST[2])
HUNG = (0.2, 0.04, 0.43)                         # where a wrist hangs at ease, its elbow bent back


def borne(controls):
    return {name: controls.get(name, 0.0) + BEARING.get(name, 0.0) for name in {*controls, *BEARING}}


def reach(make, *keys):
    """A hand's way through (time, metres out from the middle, ahead of the root, above the ground)."""
    return {name: make(*((key[0], key[1 + k] - REST[k]) for key in keys))
            for k, name in enumerate(("hand_x", "hand_fwd", "hand_up"))}


# ---------------------------------------------------------------- waddle: short quick bouncing steps

STRIDE = 0.387                                   # metres a loop of two steps, at the realistic grinner's 0.29 m/s
PLANTED = 0.56
SURGE, SURGES_AT = 0.3, 0.3


def _gone(phase):
    """How far it has come: slower while both feet stand, quicker over one."""
    return STRIDE * (phase - SURGE / (4.0 * np.pi) * np.sin(4.0 * np.pi * (phase - SURGES_AT) + np.pi))


STEP = dict(foot_up=Curve((0.0, 0.012), (0.07, 0.0), (0.48, 0.0), (0.52, 0.012), (PLANTED, 0.04), (0.68, 0.1), (0.84, 0.085),
                          (0.96, 0.016)),
            foot_pitch=Curve((0.0, -6.0), (0.07, 0.0), (0.48, 0.0), (PLANTED, 18.0), (0.66, 26.0), (0.82, -6.0), (0.94, -14.0)),
            foot_x=Curve((0.0, 0.0), (PLANTED, 0.0), (0.76, 0.03), (0.96, 0.004)),
            knee_out=Curve((0.0, 0.0), (PLANTED, 2.0), (0.74, 10.0), (0.95, 2.0)))
SWING = dict(reach(Curve, (0.0, 0.215, 0.15, 0.47), (0.25, 0.22, 0.0, 0.43), (0.5, 0.215, -0.18, 0.48), (0.75, 0.22, 0.0, 0.44)),
             hand_pitch=Curve((0.0, 24.0), (0.25, 2.0), (0.5, -26.0), (0.75, 0.0)),
             claw=Curve((0.0, -14.0), (0.2, 4.0), (0.5, 16.0), (0.7, -2.0)),
             elbow_out=Curve((0.0, 6.0), (0.5, -2.0)))
ROCK = dict(hips_x=swaying((0.08, 0.0), (0.22, 0.045), (0.42, 0.04)),
            hips_roll=swaying((0.06, 0.0), (0.2, 7.0), (0.42, 6.0)),
            hips_yaw=swaying((0.0, -7.0), (0.25, 0.0)),
            hips_up=twice((0.03, -0.05), (0.14, -0.015), (0.28, 0.028), (0.4, 0.01)),
            hips_pitch=twice((0.04, 4.0), (0.3, -2.0)),
            spine_pitch=twice((0.08, 4.0), (0.34, 0.0)),
            chest_roll=swaying((0.1, 0.0), (0.26, -5.0), (0.46, -4.0)),
            chest_yaw=swaying((0.03, 8.0), (0.28, 0.0)),
            neck_pitch=twice((0.07, -4.0), (0.33, 2.0)),
            head_roll=swaying((0.13, 0.0), (0.3, -7.0), (0.48, -5.0)),
            head_pitch=twice((0.09, 8.0), (0.36, -3.0)),
            head_yaw=swaying((0.06, -5.0), (0.32, 2.0)))


def _step(phase):
    phase %= 1.0
    out = at(STEP, phase)
    here, there = 0.5 * (_gone(PLANTED) - _gone(0.0)), -0.5 * (_gone(PLANTED) - _gone(0.0))
    out["foot_fwd"] = here + _gone(0.0) - _gone(phase) if phase <= PLANTED else \
        there + (here - there) * CARRIED((phase - PLANTED) / (1.0 - PLANTED))
    return out


def waddle(phase):
    """The left foot lands at phase 0, the right at 0.5; each arm swings ahead with the other side's foot."""
    out = at(ROCK, phase)
    out.update(sided(dict(_step(phase), **at(SWING, phase + 0.5)), dict(_step(phase + 0.5), **at(SWING, phase))))
    out["travel"] = _gone(phase) - _gone(0.0)
    return borne(out)


# ---------------------------------------------------------------- idle: bobs, rubs its claws, looks about

BOB = dict(hips_up=twice((0.0, 0.0), (0.12, -0.04), (0.25, 0.0)),
           hips_x=swaying((0.05, 0.022), (0.4, 0.02)),
           hips_roll=swaying((0.05, 3.5), (0.4, 3.0)),
           chest_roll=swaying((0.08, -2.5), (0.42, -2.0)),
           head_roll=Curve((0.0, 0.0), (0.18, 0.0), (0.26, 14.0), (0.44, 12.0), (0.52, -10.0), (0.7, -9.0), (0.8, 0.0)),
           head_yaw=Curve((0.0, 0.0), (0.18, 0.0), (0.26, -10.0), (0.44, -9.0), (0.52, 12.0), (0.7, 10.0), (0.8, 0.0)),
           head_pitch=Curve((0.0, 0.0), (0.6, 0.0), (0.66, 10.0), (0.74, 8.0), (0.82, 0.0)))
RUB = dict(reach(Curve, (0.0, 0.215, -0.04, 0.43), (0.24, 0.215, -0.04, 0.43), (0.36, 0.105, 0.23, 0.66),
                 (0.42, 0.09, 0.27, 0.7), (0.47, 0.105, 0.23, 0.65), (0.52, 0.09, 0.27, 0.7), (0.57, 0.105, 0.23, 0.65),
                 (0.62, 0.09, 0.27, 0.7), (0.68, 0.11, 0.23, 0.66), (0.8, 0.215, -0.04, 0.43)),
           hand_pitch=Curve((0.0, 0.0), (0.24, 0.0), (0.36, 70.0), (0.68, 70.0), (0.8, 0.0)),
           hand_out=Curve((0.0, 0.0), (0.24, 0.0), (0.36, -40.0), (0.68, -40.0), (0.8, 0.0)),
           claw=Curve((0.0, 0.0), (0.24, 0.0), (0.4, -16.0), (0.47, 10.0), (0.52, -16.0), (0.57, 10.0), (0.62, -16.0),
                      (0.68, 0.0)),
           elbow_out=Curve((0.0, 0.0), (0.24, 0.0), (0.36, 34.0), (0.68, 34.0), (0.8, 0.0)))
TWITCH = Curve((0.0, 0.0), (0.06, 0.0), (0.08, 8.0), (0.11, -1.5), (0.14, 0.0), (0.88, 0.0), (0.9, -7.0), (0.93, 1.5),
               (0.96, 0.0))
BREATH = twice((0.02, 0.0), (0.22, 1.0), (0.3, 0.9))


def idle(phase):
    breath = BREATH(phase)
    out = at(BOB, phase)
    out.update(both(at(RUB, phase)))
    out["head_roll"] += TWITCH(phase)
    out["hand_up_r"] += 0.025 * np.sin(phase * 2.0 * np.pi * 6.0) * (0.36 < phase % 1.0 < 0.68)
    out.update(chest_pitch=-2.5 * breath, spine_pitch=-1.2 * breath)
    out["hips_up"] += -0.01 * breath
    return borne(out)


# ---------------------------------------------------------------- swipe: up on its toes, both claws slap down

SWIPE = dict(hit=0.40, recover=0.58, shrug=0.70)
RISE = dict(hips_fwd=held((0.12, -0.04), (0.3, -0.06), (0.4, 0.2), (0.6, 0.19), (1.02, 0.0)),
            hips_up=held((0.1, -0.085), (0.24, 0.07), (0.32, 0.1), (0.4, -0.17), (0.6, -0.155), (1.02, 0.0)),
            hips_pitch=held((0.12, -10.0), (0.3, -18.0), (0.4, 18.0), (0.62, 16.0), (1.04, 0.0)),
            spine_pitch=held((0.12, -8.0), (0.3, -14.0), (0.4, 10.0), (0.62, 9.0), (1.04, 0.0)),
            chest_pitch=held((0.12, -10.0), (0.3, -18.0), (0.42, 12.0), (0.64, 9.0), (1.04, 0.0)),
            neck_pitch=held((0.12, 6.0), (0.3, 10.0), (0.4, -16.0), (0.64, -12.0), (1.04, 0.0)),
            head_pitch=held((0.12, 10.0), (0.3, 16.0), (0.4, -18.0), (0.64, -14.0), (1.04, 0.0)),
            head_roll=held((0.3, 0.0), (0.4, 8.0), (0.7, 6.0), (1.04, 0.0)))
SLAP_L = dict(reach(held, (0.12, 0.24, -0.06, 0.91), (0.3, 0.2, -0.14, 1.51), (0.4, 0.1, 0.98, 0.74), (0.48, 0.09, 1.06, 0.43),
                    (0.62, 0.11, 0.98, 0.41), (1.02, *HUNG)),
              hand_pitch=held((0.12, 120.0), (0.3, 175.0), (0.4, 70.0), (0.48, 20.0), (0.62, 10.0), (1.02, 0.0)),
              claw=held((0.12, -20.0), (0.3, -30.0), (0.4, 10.0), (0.48, 36.0), (0.62, 24.0), (1.02, 0.0)),
              elbow_out=held((0.12, 30.0), (0.3, 40.0), (0.4, 6.0), (0.62, 6.0), (1.02, 0.0)),
              elbow_up=held((0.12, 24.0), (0.3, 40.0), (0.4, 30.0), (0.5, 6.0), (1.02, 0.0)))
SLAP_R = {name: Curve(*((t + 0.025, v) for t, v in zip(curve.t[1:-1], curve.v[1:-1])), loop=False)
          for name, curve in SLAP_L.items()}
HOP_IN = dict(foot_fwd=held((0.28, 0.0), (0.38, 0.24), (0.84, 0.24), (1.02, 0.0)),
              foot_up=held((0.28, 0.0), (0.33, 0.1), (0.38, 0.0), (0.84, 0.0), (0.93, 0.07), (1.02, 0.0)),
              foot_pitch=held((0.28, 0.0), (0.33, -18.0), (0.39, 0.0)))
TOES = dict(foot_pitch=held((0.12, 8.0), (0.3, 30.0), (0.4, 26.0), (0.7, 22.0), (1.0, 0.0)),
            foot_up=held((0.12, 0.012), (0.3, 0.06), (0.4, 0.052), (0.7, 0.046), (1.0, 0.0)),
            foot_fwd=held((0.12, 0.0), (0.4, -0.04), (0.84, -0.04), (1.0, 0.0)))


def swipe(t):
    """Rises on its toes with both claws drawn up over its head, hops in on its left foot and slaps them down
    together in front of it, the right a beat behind the left, and holds them low before it straightens."""
    out = at(RISE, t)
    out.update(sided(dict(at(SLAP_L, t), **at(HOP_IN, t)), dict(at(SLAP_R, t), **at(TOES, t))))
    return borne(out)


# ---------------------------------------------------------------- pounce: squats like a frog and leaps flat

LEAP, LEAP_HEIGHT, TAKES_OFF, LANDS = 4.0, 0.5, 0.60, 1.10
POUNCE = dict(shrug=TAKES_OFF, hit=0.94, heed=LANDS, recover=1.16)
SQUAT = dict(hips_up=held((0.15, -0.29), (0.48, -0.32), (0.58, 0.0), (0.62, 0.087), (1.06, 0.058), (1.13, -0.29), (1.4, -0.26),
                          (1.8, 0.0)),
             hips_fwd=held((0.15, 0.087), (0.48, 0.1), (0.6, 0.23), (1.06, 0.116), (1.4, 0.1), (1.8, 0.0)),
             hips_pitch=held((0.15, 34.0), (0.48, 38.0), (0.6, 56.0), (0.84, 60.0), (1.02, 30.0), (1.13, 40.0), (1.4, 36.0),
                             (1.8, 0.0)),
             spine_pitch=held((0.15, 8.0), (0.48, 10.0), (0.6, 4.0), (0.84, 2.0), (1.04, 8.0), (1.13, 12.0), (1.4, 10.0), (1.8, 0.0)),
             chest_pitch=held((0.15, 6.0), (0.48, 8.0), (0.6, -4.0), (0.84, -6.0), (1.04, 8.0), (1.13, 10.0), (1.4, 8.0), (1.8, 0.0)),
             neck_pitch=held((0.15, -20.0), (0.48, -24.0), (0.6, -30.0), (0.9, -26.0), (1.13, -22.0), (1.4, -18.0), (1.8, 0.0)),
             head_pitch=held((0.15, -24.0), (0.48, -28.0), (0.6, -36.0), (0.9, -30.0), (1.13, -28.0), (1.4, -22.0), (1.8, 0.0)))
GRAB = dict(reach(held, (0.15, 0.14, 0.33, 0.14), (0.48, 0.14, 0.36, 0.13), (0.62, 0.16, 0.85, 0.91), (0.84, 0.14, 1.18, 1.05),
                  (0.94, 0.12, 1.24, 0.74), (1.08, 0.13, 1.07, 0.14), (1.4, 0.14, 0.85, 0.14), (1.8, *HUNG)),
            hand_pitch=held((0.15, 40.0), (0.48, 46.0), (0.62, 110.0), (0.84, 120.0), (0.94, 90.0), (1.08, 40.0), (1.4, 30.0),
                            (1.8, 0.0)),
            claw=held((0.15, -10.0), (0.48, -14.0), (0.62, -34.0), (0.84, -36.0), (0.98, 20.0), (1.08, 30.0), (1.8, 0.0)),
            elbow_out=held((0.15, 40.0), (0.48, 44.0), (0.62, 10.0), (1.08, 30.0), (1.4, 34.0), (1.8, 0.0)))
FROG = dict(foot_up=held((0.52, 0.0), (0.62, 0.17), (0.7, 0.29), (0.86, 0.52), (1.0, 0.29), (1.09, 0.0)),
            foot_fwd=held((0.56, 0.0), (0.68, -0.61), (0.86, -0.43), (1.02, 0.23), (1.1, 0.17), (1.4, 0.17), (1.8, 0.0)),
            foot_pitch=held((0.15, 0.0), (0.52, 0.0), (0.62, 60.0), (0.86, 50.0), (1.04, -16.0), (1.11, 0.0)),
            knee_out=held((0.15, 46.0), (0.48, 50.0), (0.62, 8.0), (1.04, 10.0), (1.13, 48.0), (1.4, 44.0), (1.8, 0.0)),
            foot_x=held((0.15, 0.07), (0.48, 0.07), (0.62, 0.0), (1.04, 0.0), (1.13, 0.08), (1.4, 0.08), (1.8, 0.0)))
QUIVER = held((0.18, 0.0), (0.23, 1.0), (0.28, -1.0), (0.33, 1.0), (0.38, -1.0), (0.43, 1.0), (0.48, 0.0))


def _leapt(t):
    return LEAP * glide(t, 0.50, TAKES_OFF, LANDS, 1.20)


def pounce(t):
    """Squats like a frog with its claws on the ground between its knees and quivers, springs into a flat dive
    with both arms thrust out ahead, lands on claws and feet together in a squat, and stays down a beat."""
    out = at(SQUAT, t)
    out.update(both(dict(at(GRAB, t), **at(FROG, t))))
    out.update(travel=_leapt(t), hips_x=0.01 * QUIVER(t), hips_yaw=4.0 * QUIVER(t), head_yaw=6.0 * QUIVER(t - 0.02))
    flown = LEAP_HEIGHT * thrown(t, TAKES_OFF, LANDS)
    out["hips_up"] += flown
    for side, late in (("_l", 0.0), ("_r", 0.03)):
        out["hand_up" + side] += flown
        out["foot_up" + side] += LEAP_HEIGHT * thrown(t - late, TAKES_OFF, LANDS) * 0.7
    return borne(out)


# ---------------------------------------------------------------- flinch: jerks back, flails, one step catches it

KNOCKED = -0.16
JERK = dict(hips_pitch=held((0.06, -16.0), (0.24, -12.0), (0.52, 0.0)),
            spine_pitch=held((0.06, -12.0), (0.24, -10.0), (0.52, 0.0)),
            chest_pitch=held((0.05, -18.0), (0.24, -14.0), (0.54, 0.0)),
            chest_yaw=held((0.06, 16.0), (0.24, 12.0), (0.52, 0.0)),
            neck_pitch=held((0.04, -18.0), (0.14, -6.0), (0.24, -9.0), (0.54, 0.0)),
            head_pitch=held((0.04, -28.0), (0.12, -8.0), (0.24, -12.0), (0.56, 0.0)),
            head_roll=held((0.05, -16.0), (0.24, -12.0), (0.54, 0.0)),
            hips_up=held((0.06, 0.065), (0.24, -0.04), (0.52, 0.0)))
FLAIL = dict(reach(held, (0.07, 0.34, 0.08, 1.07), (0.24, 0.32, 0.11, 0.91), (0.54, *HUNG)),
             hand_pitch=held((0.07, 80.0), (0.24, 60.0), (0.54, 0.0)),
             hand_out=held((0.07, 34.0), (0.24, 24.0), (0.54, 0.0)),
             claw=held((0.07, -34.0), (0.24, -22.0), (0.54, 0.0)),
             elbow_out=held((0.07, 44.0), (0.24, 36.0), (0.54, 0.0)))


def _hop(t, lift, land):
    """A step's rise, 0..1, between `lift` and `land`."""
    return thrown(t, lift, land) if lift < t < land else 0.0


def _back(t, travel, stands, lift, land):
    hop = _hop(t, lift, land)
    return dict(foot_fwd=-trod(t, travel, stands, [(lift, land, CARRIED)]), foot_up=0.1 * hop, foot_pitch=18.0 * hop)


def _knocked(t):
    return KNOCKED * glide(t, 0.03, 0.08, 0.22, 0.34)


def flinch(t):
    out = at(JERK, t)
    out.update(sided(dict(at(FLAIL, t - 0.015), **_back(t, _knocked, (0.0, KNOCKED), 0.22, 0.38)),
                     dict(at(FLAIL, t), **_back(t, _knocked, (0.0, KNOCKED), 0.05, 0.2))))
    out["travel"] = _knocked(t)
    return borne(out)


# ---------------------------------------------------------------- death: sits down hard and topples back

REELED = -0.26
DOWN, LAIN = 0.50, 0.32                          # how far its hips sink and how far behind its feet they come to lie
TOPPLE = held((0.56, 0.0), (0.7, 20.0), (0.86, 80.0), (0.94, 94.0), (1.0, 88.0), (1.08, 90.0))
SIT = dict(hips_up=held((0.07, 0.055), (0.3, 0.0), (0.44, 0.03), (0.52, -0.055), (0.62, -DOWN + 0.03), (0.66, -DOWN + 0.07),
                        (0.72, -DOWN), (0.9, -DOWN - 0.01), (0.96, -DOWN + 0.04), (1.04, -DOWN)),
           hips_fwd=held((0.5, 0.0), (0.64, -0.17), (0.92, -LAIN + 0.03), (1.04, -LAIN)),
           hips_pitch=held((0.07, -14.0), (0.3, -8.0), (0.5, -10.0), (0.62, 10.0), (0.7, 4.0)),
           hips_yaw=held((0.1, 10.0), (0.4, -14.0), (0.6, 6.0), (0.9, 0.0)),
           spine_pitch=held((0.07, -12.0), (0.5, -6.0), (0.62, 14.0), (0.72, 8.0), (0.92, -4.0), (1.1, -2.0)),
           chest_pitch=held((0.06, -20.0), (0.5, -10.0), (0.62, 16.0), (0.72, 10.0), (0.94, -4.0), (1.1, 0.0)),
           chest_roll=held((1.0, 0.0), (1.4, 6.0)),
           neck_pitch=held((0.05, -14.0), (0.5, -4.0), (0.64, 20.0), (0.86, 28.0), (0.94, 12.0), (1.06, 24.0)),
           head_pitch=held((0.05, -30.0), (0.3, -8.0), (0.5, -4.0), (0.64, 26.0), (0.86, 36.0), (0.94, 12.0), (1.0, 34.0),
                           (1.1, 28.0)),
           head_yaw=held((0.07, 14.0), (0.5, 6.0), (1.04, 0.0), (1.5, 32.0), (1.62, 28.0)),
           head_roll=held((1.04, 0.0), (1.5, 18.0)))
SPLAY = dict(hand_pitch=held((0.07, 80.0), (0.24, 20.0), (0.36, 100.0), (0.5, 50.0), (0.62, 30.0), (0.9, 10.0), (1.1, 0.0)),
             hand_out=held((0.07, 30.0), (0.5, 34.0), (0.86, 50.0), (0.96, 84.0)),
             claw=held((0.07, -30.0), (0.5, -20.0), (0.86, -34.0), (0.98, 10.0), (1.3, 4.0)),
             elbow_out=held((0.07, 46.0), (0.5, 40.0), (0.86, 60.0), (0.96, 80.0)),
             elbow_up=held((0.86, 0.0), (0.96, 10.0)))
SPLAY_L = reach(held, (0.09, 0.36, 0.16, 1.16), (0.27, 0.42, -0.17, 0.91), (0.4, 0.38, 0.25, 1.18), (0.54, 0.34, 0.05, 0.94),
                (0.64, 0.4, 0.08, 0.47), (0.86, 0.5, -0.33, 0.35), (0.96, 0.56, -0.5, 0.11), (1.04, 0.55, -0.5, 0.09),
                (1.4, 0.58, -0.47, 0.09))
SPLAY_R = reach(held, (0.07, 0.35, 0.22, 1.13), (0.24, 0.4, -0.11, 0.94), (0.36, 0.36, 0.33, 1.21), (0.5, 0.32, 0.11, 0.94),
                (0.62, 0.38, 0.14, 0.5), (0.84, 0.42, -0.55, 0.35), (0.94, 0.42, -0.99, 0.12), (1.02, 0.4, -1.05, 0.09),
                (1.4, 0.38, -1.07, 0.09))
KICK = held((1.66, 0.0), (1.7, 1.0), (1.76, 0.1), (1.82, 0.8), (1.9, 0.0))
LEGS_UP = dict(knee_up=held((0.4, 0.0), (0.62, 60.0), (0.88, 72.0), (1.5, 64.0)),
               foot_pitch=held((0.5, 0.0), (0.86, -34.0), (0.96, 8.0), (1.1, 0.0)),
               foot_up=held((0.86, 0.0), (0.94, 0.2), (1.04, 0.02), (1.1, 0.0)))
SLID = 0.24
SLIDES = held((0.96, 0.0), (1.5, SLID - 0.02), (1.7, SLID))
FALLS_OUT = held((0.9, 0.0), (1.4, 46.0), (1.6, 42.0))


def _reeled(t):
    return REELED * glide(t, 0.03, 0.1, 0.36, 0.5)


def death(t):
    """The blow throws its head back and its arms up; it reels two steps back with its arms wheeling, sits down
    hard and bounces, and topples onto its back, arms flung wide and knees up. One leg slides out, the other knee
    falls aside, its head rolls over, and one foot kicks."""
    out = at(SIT, t)
    out["hips_pitch"] -= TOPPLE(t)
    left = dict(at(SPLAY, t - 0.03), **at(SPLAY_L, t), **_back(t, _reeled, (0.0, -0.2), 0.3, 0.46))
    right = dict(at(SPLAY, t), **at(SPLAY_R, t), **_back(t, _reeled, (0.0, -0.3), 0.08, 0.28))
    for foot, late in ((left, 0.03), (right, 0.0)):
        for name, value in at(LEGS_UP, t - late).items():
            foot[name] = foot.get(name, 0.0) + value
    left["foot_fwd"] += SLIDES(t)
    left["knee_up"] -= 30.0 * SLIDES(t) / SLID
    right["knee_out"] = FALLS_OUT(t)
    right["foot_pitch"] += 30.0 * KICK(t)
    right["foot_up"] += 0.08 * KICK(t)
    out.update(sided(left, right))
    out["travel"] = _reeled(t)
    return borne(out)


# ---------------------------------------------------------------- climb: up out of a pit's shaft onto its rim

def kept(*keys):
    """Keys in seconds of a move that need not begin at rest."""
    return Curve(*keys, loop=False)


SHAFT = -CLIMBS                                  # the shaft's middle, behind the root, where it stands once out
EDGE = SHAFT + MOUTH                             # the shaft's near edge, which it climbs
FLOOR = -DEPTH
CLIMB = dict(out=2.1)                            # up on the rim, it can be struck
HAUL = dict(hips_fwd=kept((0.0, SHAFT + 0.05), (0.38, SHAFT), (0.58, EDGE - 0.3), (0.75, EDGE - 0.24), (1.0, EDGE - 0.27),
                          (1.55, EDGE - 0.2), (2.0, EDGE - 0.04), (2.4, EDGE + 0.12), (2.85, 0.0)),
            hips_up=kept((0.0, FLOOR - 0.2), (0.38, FLOOR - 0.3), (0.58, FLOOR + 0.25), (0.75, FLOOR + 0.16), (1.0, FLOOR + 0.22),
                         (1.55, -0.72), (2.0, -0.45), (2.4, -0.3), (2.75, 0.03), (3.1, 0.0)),
            hips_pitch=kept((0.0, 15.0), (0.38, 25.0), (0.58, 0.0), (0.75, 5.0), (1.0, 10.0), (1.55, 35.0), (2.0, 40.0), (2.4, 30.0),
                            (2.8, -4.0), (3.1, 0.0)),
            hips_roll=kept((0.75, 0.0), (0.9, 6.0), (1.1, -5.0), (1.3, 5.0), (1.5, -3.0), (1.8, 6.0), (2.2, -4.0), (2.6, 0.0)),
            hips_x=kept((1.5, 0.0), (1.8, 0.03), (2.2, -0.02), (2.6, 0.0)),
            spine_pitch=kept((0.0, 5.0), (0.38, 10.0), (0.58, -5.0), (1.0, 5.0), (1.55, 12.0), (2.0, 10.0), (2.4, 8.0), (2.8, -2.0),
                             (3.1, 0.0)),
            chest_pitch=kept((0.0, -5.0), (0.38, 0.0), (0.58, -10.0), (0.75, 5.0), (1.0, 8.0), (1.55, 20.0), (2.0, 15.0),
                             (2.4, 10.0), (2.8, -3.0), (3.1, 0.0)),
            neck_pitch=kept((0.0, -25.0), (0.38, -30.0), (0.58, -20.0), (0.75, -10.0), (1.0, -15.0), (1.55, -30.0), (2.0, -30.0),
                            (2.4, -20.0), (2.8, 0.0)),
            head_pitch=kept((0.0, -30.0), (0.38, -35.0), (0.58, -25.0), (0.75, -5.0), (1.0, -10.0), (1.55, -25.0), (2.0, -25.0),
                            (2.4, -15.0), (2.8, 5.0), (3.1, 0.0)),
            head_yaw=kept((2.5, 0.0), (2.62, 14.0), (2.74, -12.0), (2.86, 8.0), (3.0, 0.0)))


def _gripping(catch, lift, plant, late):
    """A hand's way up: down by its knees, thrust up to catch the rim at `catch`, planted there until `lift`, then
    planted again further on at `plant`, and hung at its side once she stands; `late` delays all of it."""
    return dict(reach(kept, (0.0, 0.2, SHAFT + 0.25, FLOOR + 0.45), (0.38 + late, 0.22, SHAFT + 0.15, FLOOR + 0.25),
                      (0.5 + late, 0.2, EDGE - 0.12, -0.35), (catch, 0.22, EDGE + 0.08, 0.07), (catch + 0.06, 0.22, EDGE + 0.08, 0.05),
                      (lift, 0.22, EDGE + 0.08, 0.05), (plant - 0.1, 0.2, EDGE + 0.35, 0.12), (plant, 0.2, EDGE + 0.42, 0.05),
                      (2.45 + late, 0.2, EDGE + 0.42, 0.05), (2.8 + late, *HUNG)),
                hand_pitch=kept((0.0, 30.0), (0.38 + late, 20.0), (0.5 + late, 160.0), (catch, 80.0), (lift, 75.0),
                                (plant - 0.1, 80.0), (plant, 95.0), (2.45 + late, 90.0), (2.8 + late, 0.0)),
                claw=kept((0.0, 0.0), (0.38 + late, -10.0), (0.55 + late, -30.0), (catch + 0.02, 40.0), (lift, 40.0),
                          (plant - 0.08, -10.0), (plant, 30.0), (2.45 + late, 30.0), (2.8 + late, 0.0)),
                elbow_out=kept((0.0, 30.0), (0.5, 10.0), (0.75, 15.0), (1.3, 50.0), (1.6, 55.0), (2.0, 35.0), (2.4, 30.0),
                               (2.8 + late, 0.0)),
                elbow_up=kept((0.0, 0.0), (0.75, 10.0), (1.3, 40.0), (1.6, 45.0), (2.0, 20.0), (2.4, 10.0), (2.8 + late, 0.0)))


def _scrabbling(holds, over, stands):
    """A foot's way up: on the shaft's floor, kicking at the wall it climbs through `holds` (time, height), over the
    edge at `over` onto the rim, and a step forward to stand at `stands`."""
    up = [(0.0, FLOOR), (0.38, FLOOR), (0.6, FLOOR + 0.12)] + list(holds) + [(over - 0.12, 0.12), (over, 0.0),
                                                                               (stands - 0.22, 0.0), (stands - 0.11, 0.07),
                                                                               (stands, 0.0)]
    return dict(foot_up=kept(*up),
                foot_fwd=kept((0.0, SHAFT + 0.05), (0.38, SHAFT + 0.05), (0.6, EDGE - 0.3), (holds[0][0], EDGE - 0.1),
                              (over - 0.15, EDGE - 0.12), (over - 0.08, EDGE + 0.02), (over, EDGE + 0.13),
                              (stands - 0.22, EDGE + 0.13), (stands, 0.0)),
                foot_pitch=kept((0.0, 0.0), (0.6, 30.0), (holds[0][0], 50.0), (over - 0.15, 45.0), (over - 0.06, 10.0),
                                (over, 0.0), (stands - 0.11, -15.0), (stands, 0.0)),
                knee_out=kept((0.0, 40.0), (0.38, 46.0), (0.6, 10.0), (1.0, 20.0), (over - 0.3, 40.0), (over, 55.0),
                              (stands - 0.22, 50.0), (stands, 0.0)),
                foot_x=kept((0.0, 0.06), (0.6, 0.0), (over, 0.08), (stands - 0.22, 0.08), (stands, 0.0)))


def climb(t):
    """Crouched on the shaft's floor it looks up and coils, springs and catches the near edge with both claws, hangs
    kicking at the wall, hauls itself up until its chest folds over the rim, gets its left foot up, then its right,
    and squats a moment on the rim before it stands, shaking its head."""
    out = at(HAUL, t)
    left = dict(at(_gripping(0.62, 1.9, 2.15, 0.0), t), **at(_scrabbling(((0.72, -1.25), (0.86, -1.05), (0.92, -1.12),
                                                                          (1.1, -0.95), (1.25, -0.78), (1.5, -0.6),
                                                                          (1.62, -0.5)), 1.9, 2.75), t))
    right = dict(at(_gripping(0.65, 1.85, 2.0, 0.03), t), **at(_scrabbling(((0.8, -1.3), (0.98, -1.0), (1.2, -0.85),
                                                                             (1.45, -0.62), (1.95, -0.55)), 2.3, 2.97), t))
    out.update(sided(left, right))
    return borne(out)


MOVES = {"Pounce": (pounce, 1.9, POUNCE), "Swipe": (swipe, 1.2, SWIPE), "Flinch": (flinch, 0.6, {}), "Death": (death, 2.4, {}),
         "Climb": (climb, 3.1, CLIMB)}
GRINNER = Kind("grinner", {"Idle": (idle, 120), "Waddle": (waddle, 40)}, MOVES, {})
