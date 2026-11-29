"""The Gouache dusk grinner's clips, keyed by hand on the controls of `motion`: slow and deliberate until it
strikes. It stalks in long careful strides at the realistic grinner's pace over the ground, its claws dragging
behind; its moves keep the realistic grinner's lengths and marks, so that it fights at the same pace, and spend
them their own way: a long uncoiling, then a whip of the arms.
"""
import numpy as np
from grinner.keys import Curve, Kind, held, twice, swaying, at, glide, thrown, trod, sided, both
from .figure import WRIST

BEARING = dict(sided(dict(elbow_out=24.0, ear_back=6.0), dict(elbow_out=18.0, ear_back=10.0, ear_droop=6.0)),
               head_roll=3.0, cap_roll=-4.0, tip_roll=-8.0)
CARRIED = Curve((0.0, 0.0), (0.45, 0.5), (0.8, 0.95), (1.0, 1.0), loop=False)


def borne(controls):
    return {name: controls.get(name, 0.0) + BEARING.get(name, 0.0) for name in {*controls, *BEARING}}


def reach(make, *keys):
    """A hand's way through (time, metres out from the middle, ahead of the root, above the ground)."""
    rest = (WRIST[0], -WRIST[1], WRIST[2])
    return {name: make(*((key[0], key[1 + k] - rest[k]) for key in keys))
            for k, name in enumerate(("hand_x", "hand_fwd", "hand_up"))}


# ---------------------------------------------------------------- stalk: long careful strides, claws dragging

STRIDE = 0.64
PLANTED = 0.60
SURGE, SURGES_AT = 0.45, 0.28


def _gone(phase):
    """How far it has come: slow while both feet stand, quicker over one."""
    return STRIDE * (phase - SURGE / (4.0 * np.pi) * np.sin(4.0 * np.pi * (phase - SURGES_AT) + np.pi))


STEP = dict(foot_up=Curve((0.0, 0.0), (0.44, 0.0), (PLANTED, 0.065), (0.74, 0.19), (0.88, 0.12), (0.97, 0.03)),
            foot_pitch=Curve((0.0, -4.0), (0.06, 0.0), (0.44, 0.0), (PLANTED, 20.0), (0.70, 46.0), (0.84, 14.0), (0.95, -8.0)),
            foot_x=Curve((0.0, 0.0), (PLANTED, 0.0), (0.8, 0.045)),
            knee_out=Curve((0.0, 8.0), (PLANTED, 8.0), (0.78, 32.0), (0.95, 12.0)))
DRAG = dict(reach(Curve, (0.0, 0.19, -0.20, 0.18), (0.25, 0.20, -0.14, 0.18), (0.42, 0.18, 0.02, 0.30), (0.52, 0.17, 0.10, 0.25),
                  (0.62, 0.17, 0.07, 0.185), (0.85, 0.19, -0.14, 0.18)),
            hand_pitch=Curve((0.0, -10.0), (0.28, -6.0), (0.44, 30.0), (0.56, 12.0), (0.66, -2.0), (0.85, -10.0)),
            claw=Curve((0.0, 2.0), (0.30, 6.0), (0.44, -24.0), (0.56, -10.0), (0.66, 0.0), (0.85, 2.0)),
            elbow_out=Curve((0.0, 4.0), (0.44, 14.0), (0.7, 0.0)))
ROCK = dict(hips_x=swaying((0.05, 0.0), (0.20, 0.045), (0.42, 0.04)),
            hips_roll=swaying((0.04, 0.0), (0.18, 5.0), (0.42, 4.0)),
            hips_yaw=swaying((0.0, -9.0), (0.25, 0.0)),
            hips_up=twice((0.04, -0.045), (0.16, -0.03), (0.36, -0.005)),
            hips_pitch=twice((0.05, 5.0), (0.32, 1.0)),
            spine_pitch=twice((0.08, 3.0), (0.34, 0.0)),
            chest_roll=swaying((0.08, 0.0), (0.22, -3.0), (0.44, -2.5)),
            chest_yaw=swaying((0.03, 9.0), (0.28, 0.0)),
            neck_yaw=swaying((0.03, -3.0), (0.28, 0.0)),
            head_roll=swaying((0.10, 0.0), (0.26, -5.0), (0.46, -4.0)),
            head_pitch=twice((0.08, -5.0), (0.34, -1.0)),
            head_yaw=swaying((0.05, -3.0), (0.30, 0.0)),
            jaw=twice((0.10, 2.0), (0.30, 8.0)),
            cap_pitch=twice((0.12, 8.0), (0.22, 2.0), (0.38, -8.0)),
            cap_roll=swaying((0.14, 0.0), (0.30, -8.0), (0.48, -5.0)),
            tip_pitch=twice((0.18, 16.0), (0.30, 2.0), (0.44, -16.0)),
            tip_roll=swaying((0.20, 0.0), (0.36, -16.0), (0.49, -9.0)))
FLAP = twice((0.07, 14.0), (0.18, 2.0), (0.36, -5.0))


def _step(phase):
    phase %= 1.0
    out = at(STEP, phase)
    here, there = 0.5 * (_gone(PLANTED) - _gone(0.0)), -0.5 * (_gone(PLANTED) - _gone(0.0))
    out["foot_fwd"] = here + _gone(0.0) - _gone(phase) if phase <= PLANTED else \
        there + (here - there) * CARRIED((phase - PLANTED) / (1.0 - PLANTED))
    return out


def stalk(phase):
    """The left foot lands at phase 0, the right at 0.5; each hand creeps ahead with the other side's foot and
    is dragged back along the ground."""
    out = at(ROCK, phase)
    out.update(sided(dict(_step(phase), **at(DRAG, phase), ear_droop=FLAP(phase)),
                     dict(_step(phase + 0.5), **at(DRAG, phase + 0.5), ear_droop=FLAP(phase + 0.04))))
    out["travel"] = _gone(phase) - _gone(0.0)
    return borne(out)


# ---------------------------------------------------------------- idle: sways, cocks its head, drums its claws

STAND = dict(hips_x=Curve((0.00, 0.016), (0.42, 0.016), (0.54, -0.016), (0.92, -0.016)),
             hips_roll=Curve((0.00, 2.5), (0.42, 2.5), (0.54, -2.5), (0.92, -2.5)),
             chest_roll=Curve((0.03, -2.0), (0.45, -2.0), (0.57, 2.0), (0.95, 2.0)),
             head_roll=Curve((0.00, 0.0), (0.30, 0.0), (0.39, -17.0), (0.62, -15.0), (0.71, 9.0), (0.90, 8.0), (0.97, 0.0)),
             head_yaw=Curve((0.00, 0.0), (0.30, 0.0), (0.39, 14.0), (0.62, 12.0), (0.71, -16.0), (0.90, -14.0), (0.97, 0.0)),
             neck_pitch=Curve((0.00, 0.0), (0.30, 0.0), (0.40, -6.0), (0.62, -5.0), (0.72, 3.0), (0.92, 0.0)),
             jaw=Curve((0.00, 2.0), (0.40, 2.0), (0.50, 15.0), (0.62, 13.0), (0.70, 2.0), (0.80, 2.0), (0.815, 13.0), (0.83, 2.0),
                       (0.845, 13.0), (0.86, 2.0), (0.875, 11.0), (0.89, 2.0)),
             cap_roll=Curve((0.00, 0.0), (0.33, 0.0), (0.42, 9.0), (0.50, -3.0), (0.58, 0.0), (0.66, 0.0), (0.74, -8.0),
                            (0.82, 3.0), (0.90, 0.0)),
             tip_roll=Curve((0.00, 0.0), (0.35, 0.0), (0.44, 20.0), (0.52, -9.0), (0.60, 4.0), (0.68, 0.0), (0.76, -18.0),
                            (0.84, 8.0), (0.92, -2.0)),
             tip_pitch=Curve((0.00, 0.0), (0.80, 0.0), (0.83, 8.0), (0.86, -4.0), (0.89, 6.0), (0.93, 0.0)))
DRUM = dict(claw=Curve((0.00, 0.0), (0.06, 0.0), (0.09, 32.0), (0.12, 2.0), (0.15, 30.0), (0.18, 2.0), (0.21, 26.0), (0.26, 0.0)),
            hand_up=Curve((0.00, 0.0), (0.05, 0.0), (0.09, 0.035), (0.21, 0.03), (0.27, 0.0)),
            hand_pitch=Curve((0.00, 0.0), (0.05, 0.0), (0.10, 10.0), (0.22, 8.0), (0.28, 0.0)))
SCRAPE = dict(hand_fwd=Curve((0.00, 0.0), (0.52, 0.0), (0.74, -0.16), (0.82, -0.15), (0.92, 0.02), (0.97, 0.0)),
              hand_up=Curve((0.00, 0.0), (0.52, 0.0), (0.76, -0.01), (0.80, 0.0), (0.88, 0.07), (0.97, 0.0)),
              hand_pitch=Curve((0.00, 0.0), (0.52, 0.0), (0.60, -6.0), (0.76, -10.0), (0.88, 22.0), (0.97, 0.0)),
              claw=Curve((0.00, 0.0), (0.54, 0.0), (0.60, 6.0), (0.78, 4.0), (0.88, -18.0), (0.97, 0.0)))
FLICK = Curve((0.00, 0.0), (0.36, 0.0), (0.385, 30.0), (0.42, -6.0), (0.46, 0.0), (0.68, 0.0), (0.705, 26.0), (0.74, -6.0),
              (0.78, 0.0))
BREATH = twice((0.02, 0.0), (0.24, 1.0), (0.32, 0.9))


def idle(phase):
    breath = BREATH(phase)
    out = at(STAND, phase)
    out.update(sided(dict(at(DRUM, phase), ear_back=FLICK(phase - 0.01)), dict(at(SCRAPE, phase), ear_back=FLICK(phase))))
    out.update(hips_up=-0.012 * breath, chest_pitch=-3.0 * breath, spine_pitch=-1.5 * breath, head_pitch=2.5 * breath)
    return borne(out)


# ---------------------------------------------------------------- swipe: uncoils upright, scythes down twice

SWIPE = dict(hit=0.40, recover=0.58, shrug=0.70)
LUNGE = dict(hips_fwd=held((0.14, -0.05), (0.30, -0.07), (0.40, 0.20), (0.72, 0.18), (1.08, 0.0)),
             hips_up=held((0.14, 0.05), (0.30, 0.07), (0.40, -0.10), (0.72, -0.09), (1.08, 0.0)),
             hips_pitch=held((0.14, -16.0), (0.30, -20.0), (0.40, 14.0), (0.72, 12.0), (1.08, 0.0)),
             spine_pitch=held((0.14, -11.0), (0.30, -14.0), (0.40, 8.0), (0.72, 8.0), (1.08, 0.0)),
             chest_pitch=held((0.14, -13.0), (0.30, -16.0), (0.42, 10.0), (0.72, 8.0), (1.08, 0.0)),
             chest_yaw=held((0.14, -20.0), (0.30, -26.0), (0.42, 28.0), (0.48, 24.0), (0.58, -26.0), (0.74, -20.0), (1.08, 0.0)),
             hips_yaw=held((0.14, -6.0), (0.30, -8.0), (0.42, 10.0), (0.58, -6.0), (1.08, 0.0)),
             neck_pitch=held((0.14, 8.0), (0.30, 10.0), (0.40, -10.0), (0.72, -8.0), (1.08, 0.0)),
             head_pitch=held((0.14, 14.0), (0.30, 18.0), (0.40, -16.0), (0.72, -14.0), (1.08, 0.0)),
             head_yaw=held((0.14, 12.0), (0.30, 14.0), (0.42, -12.0), (0.58, 12.0), (1.08, 0.0)),
             jaw=held((0.10, 28.0), (0.30, 40.0), (0.44, 42.0), (0.48, 2.0), (0.72, 2.0), (0.82, 9.0), (1.08, 0.0)),
             cap_pitch=held((0.08, 16.0), (0.18, -14.0), (0.30, -10.0), (0.38, -28.0), (0.47, 22.0), (0.57, -8.0), (0.68, 4.0),
                            (1.08, 0.0)),
             tip_pitch=held((0.10, 30.0), (0.21, -26.0), (0.32, -14.0), (0.41, -44.0), (0.50, 40.0), (0.61, -16.0), (0.73, 8.0),
                            (1.1, 0.0)),
             tip_roll=held((0.44, 0.0), (0.53, -28.0), (0.65, 22.0), (0.76, -8.0), (0.9, 0.0)))
SCYTHE_R = dict(reach(held, (0.14, 0.34, -0.22, 1.20), (0.30, 0.36, -0.30, 1.46), (0.40, 0.08, 1.10, 0.62),
                      (0.50, -0.20, 0.86, 0.26), (0.72, -0.16, 0.74, 0.26), (1.08, WRIST[0], -WRIST[1], WRIST[2])),
                hand_pitch=held((0.14, 150.0), (0.30, 168.0), (0.40, 82.0), (0.50, 24.0), (0.72, 16.0), (1.08, 0.0)),
                hand_out=held((0.14, 14.0), (0.30, 18.0), (0.40, -10.0), (0.50, -30.0), (0.72, -24.0), (1.08, 0.0)),
                claw=held((0.14, -22.0), (0.30, -28.0), (0.40, 6.0), (0.50, 30.0), (0.72, 20.0), (1.08, 0.0)),
                elbow_out=held((0.14, 46.0), (0.30, 58.0), (0.40, 20.0), (0.50, 8.0), (1.08, 0.0)),
                elbow_up=held((0.14, 20.0), (0.30, 30.0), (0.40, 40.0), (0.50, 10.0), (1.08, 0.0)))
SCYTHE_L = dict(reach(held, (0.16, 0.30, -0.14, 1.08), (0.36, 0.34, -0.24, 1.38), (0.48, 0.08, 1.06, 0.60),
                      (0.58, -0.18, 0.82, 0.26), (0.76, -0.14, 0.70, 0.26), (1.12, WRIST[0], -WRIST[1], WRIST[2])),
                hand_pitch=held((0.16, 140.0), (0.36, 160.0), (0.48, 82.0), (0.58, 24.0), (0.76, 16.0), (1.12, 0.0)),
                hand_out=held((0.16, 12.0), (0.36, 16.0), (0.48, -10.0), (0.58, -30.0), (0.76, -24.0), (1.12, 0.0)),
                claw=held((0.16, -20.0), (0.36, -26.0), (0.48, 6.0), (0.58, 30.0), (0.76, 20.0), (1.12, 0.0)),
                elbow_out=held((0.16, 40.0), (0.36, 52.0), (0.48, 20.0), (0.58, 8.0), (1.12, 0.0)),
                elbow_up=held((0.16, 16.0), (0.36, 26.0), (0.48, 40.0), (0.58, 10.0), (1.12, 0.0)))
STEP_IN = dict(foot_fwd=held((0.30, 0.0), (0.40, 0.30), (0.86, 0.30), (1.04, 0.0)),
               foot_up=held((0.30, 0.0), (0.35, 0.09), (0.40, 0.0), (0.86, 0.0), (0.95, 0.07), (1.04, 0.0)),
               foot_pitch=held((0.30, 0.0), (0.35, -16.0), (0.41, 0.0)))
PUSH_OFF = dict(foot_pitch=held((0.14, 16.0), (0.30, 22.0), (0.40, 34.0), (0.72, 30.0), (1.02, 0.0)),
                foot_up=held((0.14, 0.03), (0.30, 0.04), (0.40, 0.04), (0.72, 0.04), (1.02, 0.0)),
                foot_fwd=held((0.14, -0.02), (0.30, -0.03), (0.40, -0.06), (0.86, -0.06), (1.02, 0.0)))
EARS_PINNED = held((0.10, 40.0), (0.30, 46.0), (0.40, -8.0), (0.50, 28.0), (0.72, 18.0), (1.08, 0.0))


def swipe(t):
    """Uncoils to its full height with both claws drawn up behind its head, drops onto its left foot and scythes
    down across with the right arm and then the left; its jaw snaps shut on the first."""
    out = at(LUNGE, t)
    out.update(sided(dict(at(SCYTHE_L, t), **at(STEP_IN, t), ear_back=EARS_PINNED(t - 0.02)),
                     dict(at(SCYTHE_R, t), **at(PUSH_OFF, t), ear_back=EARS_PINNED(t))))
    return borne(out)


# ---------------------------------------------------------------- pounce: coils, dives flat, slams down

LEAP, LEAP_HEIGHT, TAKES_OFF, LANDS = 4.0, 0.42, 0.60, 1.10
POUNCE = dict(shrug=TAKES_OFF, hit=0.94, heed=LANDS, recover=1.16)
COIL = dict(hips_up=held((0.15, -0.24), (0.48, -0.27), (0.58, 0.0), (0.60, 0.05), (1.06, 0.03), (1.13, -0.27), (1.36, -0.25),
                         (1.74, 0.0)),
            hips_fwd=held((0.15, -0.08), (0.48, -0.10), (0.60, 0.14), (1.06, 0.06), (1.36, 0.05), (1.74, 0.0)),
            hips_pitch=held((0.15, 14.0), (0.48, 18.0), (0.60, 36.0), (0.82, 26.0), (1.00, -6.0), (1.13, 22.0), (1.36, 20.0),
                            (1.74, 0.0)),
            spine_pitch=held((0.15, 10.0), (0.48, 12.0), (0.60, -6.0), (0.84, -10.0), (1.04, 6.0), (1.13, 12.0), (1.36, 10.0),
                             (1.74, 0.0)),
            chest_pitch=held((0.15, 8.0), (0.48, 10.0), (0.60, -8.0), (0.84, -12.0), (1.02, 8.0), (1.13, 12.0), (1.36, 10.0),
                             (1.74, 0.0)),
            neck_pitch=held((0.15, -12.0), (0.48, -14.0), (0.60, -16.0), (0.90, -12.0), (1.13, -12.0), (1.36, -10.0), (1.74, 0.0)),
            head_pitch=held((0.15, -20.0), (0.48, -24.0), (0.60, -30.0), (0.90, -22.0), (1.13, -26.0), (1.36, -22.0), (1.74, 0.0)),
            jaw=held((0.10, 8.0), (0.48, 12.0), (0.58, 40.0), (1.04, 44.0), (1.10, 0.0), (1.36, 0.0), (1.52, 7.0), (1.74, 0.0)),
            cap_pitch=held((0.08, 22.0), (0.18, 10.0), (0.48, 14.0), (0.58, -30.0), (1.00, -26.0), (1.12, 34.0), (1.22, -10.0),
                           (1.32, 8.0), (1.44, 0.0)),
            tip_pitch=held((0.10, 36.0), (0.22, 14.0), (0.48, 20.0), (0.60, -50.0), (1.02, -44.0), (1.15, 54.0), (1.26, -20.0),
                           (1.37, 12.0), (1.50, 0.0)))
GRASP = dict(reach(held, (0.15, 0.27, -0.26, 0.30), (0.48, 0.29, -0.32, 0.34), (0.60, 0.20, 0.80, 0.80), (0.84, 0.16, 1.10, 1.00),
                   (0.94, 0.12, 1.14, 0.78), (1.08, 0.14, 0.98, 0.21), (1.36, 0.16, 0.84, 0.20),
                   (1.74, WRIST[0], -WRIST[1], WRIST[2])),
             hand_pitch=held((0.15, -36.0), (0.48, -46.0), (0.60, 96.0), (0.84, 112.0), (0.94, 84.0), (1.08, 34.0), (1.36, 22.0),
                             (1.74, 0.0)),
             claw=held((0.15, -16.0), (0.48, -24.0), (0.60, -30.0), (0.84, -34.0), (0.98, 16.0), (1.08, 28.0), (1.74, 0.0)),
             elbow_out=held((0.15, 26.0), (0.48, 32.0), (0.60, 10.0), (1.08, 26.0), (1.36, 30.0), (1.74, 0.0)),
             ear_back=held((0.10, 44.0), (0.48, 50.0), (1.04, 56.0), (1.14, -12.0), (1.26, 18.0), (1.40, 0.0)),
             ear_droop=held((1.06, 0.0), (1.14, 30.0), (1.28, -6.0), (1.40, 0.0)))
TUCK = dict(foot_up=held((0.50, 0.0), (0.60, 0.15), (0.66, 0.20), (0.84, 0.46), (1.00, 0.28), (1.09, 0.0)),
            foot_fwd=held((0.56, 0.0), (0.68, -0.44), (0.84, -0.34), (1.02, 0.22), (1.10, 0.16), (1.36, 0.16), (1.74, 0.0)),
            foot_pitch=held((0.15, 0.0), (0.50, 0.0), (0.60, 52.0), (0.84, 46.0), (1.04, -20.0), (1.11, 0.0)),
            knee_out=held((0.15, 30.0), (0.48, 34.0), (0.60, 0.0), (1.04, 0.0), (1.13, 34.0), (1.36, 32.0), (1.74, 0.0)),
            foot_x=held((0.15, 0.04), (0.48, 0.04), (0.60, 0.0), (1.04, 0.0), (1.13, 0.06), (1.36, 0.06), (1.74, 0.0)))
QUIVER = held((0.18, 0.0), (0.23, 1.0), (0.28, -1.0), (0.33, 1.0), (0.38, -1.0), (0.43, 1.0), (0.48, 0.0))


def _leapt(t):
    return LEAP * glide(t, 0.50, TAKES_OFF, LANDS, 1.20)


def pounce(t):
    """Folds down onto its haunches with its claws drawn back and quivers, springs into a flat dive with both
    arms thrown out ahead, brings them down as it lands in a heap, and stays folded a beat."""
    out = at(COIL, t)
    out.update(both(dict(at(GRASP, t), **at(TUCK, t))))
    out.update(travel=_leapt(t), hips_x=0.012 * QUIVER(t), hips_yaw=4.0 * QUIVER(t), tip_roll=14.0 * QUIVER(t - 0.03))
    flown = LEAP_HEIGHT * thrown(t, TAKES_OFF, LANDS)
    out["hips_up"] += flown
    for side, late in (("_l", 0.0), ("_r", 0.03)):
        out["hand_up" + side] += flown
        out["foot_up" + side] += LEAP_HEIGHT * thrown(t - late, TAKES_OFF, LANDS) * 0.6
    return borne(out)


# ---------------------------------------------------------------- flinch: snaps upright, one step catches it

KNOCKED = -0.16
RECOIL = dict(hips_pitch=held((0.06, -14.0), (0.24, -12.0), (0.52, 0.0)),
              spine_pitch=held((0.06, -12.0), (0.24, -10.0), (0.52, 0.0)),
              chest_pitch=held((0.05, -20.0), (0.24, -16.0), (0.54, 0.0)),
              chest_yaw=held((0.06, 14.0), (0.24, 12.0), (0.52, 0.0)),
              neck_pitch=held((0.04, -14.0), (0.14, -6.0), (0.24, -8.0), (0.54, 0.0)),
              head_pitch=held((0.04, -24.0), (0.12, -8.0), (0.24, -12.0), (0.56, 0.0)),
              head_roll=held((0.05, -14.0), (0.24, -12.0), (0.54, 0.0)),
              hips_up=held((0.06, 0.04), (0.24, -0.03), (0.52, 0.0)),
              jaw=held((0.05, 34.0), (0.24, 28.0), (0.36, 0.0)),
              cap_pitch=held((0.05, 30.0), (0.14, -22.0), (0.24, 10.0), (0.34, -4.0), (0.46, 0.0)),
              tip_pitch=held((0.07, 54.0), (0.17, -40.0), (0.28, 22.0), (0.39, -10.0), (0.52, 0.0)),
              tip_roll=held((0.08, 20.0), (0.20, -16.0), (0.32, 7.0), (0.46, 0.0)))
THROWN_UP = dict(reach(held, (0.07, 0.44, 0.02, 0.82), (0.24, 0.42, 0.06, 0.70), (0.54, WRIST[0], -WRIST[1], WRIST[2])),
                 hand_pitch=held((0.07, 70.0), (0.24, 56.0), (0.54, 0.0)),
                 hand_out=held((0.07, 30.0), (0.24, 24.0), (0.54, 0.0)),
                 claw=held((0.07, -30.0), (0.24, -22.0), (0.54, 0.0)),
                 elbow_out=held((0.07, 40.0), (0.24, 34.0), (0.54, 0.0)),
                 ear_back=held((0.05, 48.0), (0.24, 40.0), (0.36, -10.0), (0.50, 0.0)))


def _hop(t, lift, land):
    """A step's rise, 0..1, between `lift` and `land`."""
    return thrown(t, lift, land) if lift < t < land else 0.0


def _back(t, travel, stands, lift, land):
    hop = _hop(t, lift, land)
    return dict(foot_fwd=-trod(t, travel, stands, [(lift, land, CARRIED)]), foot_up=0.09 * hop, foot_pitch=16.0 * hop)


def _knocked(t):
    return KNOCKED * glide(t, 0.03, 0.08, 0.22, 0.34)


def flinch(t):
    out = at(RECOIL, t)
    out.update(sided(dict(at(THROWN_UP, t - 0.015), **_back(t, _knocked, (0.0, KNOCKED), 0.22, 0.38)),
                     dict(at(THROWN_UP, t), **_back(t, _knocked, (0.0, KNOCKED), 0.05, 0.20))))
    out["travel"] = _knocked(t)
    return borne(out)


# ---------------------------------------------------------------- death: reels, folds, sprawls on its back

REELED = -0.30
DOWN, LAIN = 0.50, 0.30                          # how far its hips sink and how far behind its feet they come to lie
TOPPLE = held((0.50, 0.0), (0.64, 26.0), (0.80, 88.0), (0.90, 118.0), (0.96, 108.0), (1.04, 114.0))
FOLD = dict(hips_up=held((0.07, 0.03), (0.30, 0.0), (0.42, 0.02), (0.50, -0.03), (0.66, -0.24), (0.82, -0.46), (0.90, -DOWN),
                         (0.96, -DOWN + 0.035), (1.04, -DOWN)),
            hips_fwd=held((0.50, 0.0), (0.70, -0.12), (0.90, -LAIN + 0.02), (1.04, -LAIN)),
            hips_pitch=held((0.07, -14.0), (0.30, -8.0), (0.50, -12.0), (0.84, -2.0)),
            hips_x=held((0.20, 0.0), (0.30, 0.02), (0.42, -0.02), (0.50, 0.0)),
            spine_pitch=held((0.07, -12.0), (0.50, -9.0), (0.90, -18.0), (1.10, -22.0)),
            chest_pitch=held((0.06, -20.0), (0.50, -12.0), (0.84, -8.0), (0.92, -14.0), (1.10, -8.0)),
            chest_roll=held((1.00, 0.0), (1.40, 5.0)),
            neck_pitch=held((0.05, -12.0), (0.50, -4.0), (0.84, 30.0), (0.92, 16.0), (1.06, 26.0)),
            head_pitch=held((0.05, -26.0), (0.30, -8.0), (0.50, -4.0), (0.80, 40.0), (0.90, 14.0), (0.97, 38.0), (1.08, 30.0)),
            head_yaw=held((0.07, 12.0), (0.50, 6.0), (1.04, 0.0), (1.50, 30.0), (1.62, 27.0)),
            head_roll=held((1.04, 0.0), (1.50, 16.0)),
            jaw=held((0.05, 42.0), (0.50, 34.0), (0.84, 40.0), (0.90, 4.0), (0.96, 28.0), (1.40, 20.0), (2.00, 15.0)),
            cap_pitch=held((0.05, 30.0), (0.14, -20.0), (0.26, 8.0), (0.50, 0.0), (0.80, 40.0), (0.90, 56.0), (0.95, 70.0),
                           (1.04, 30.0), (1.14, 38.0)),
            tip_pitch=held((0.07, 54.0), (0.18, -36.0), (0.30, 16.0), (0.50, 0.0), (0.82, 50.0), (0.92, 64.0), (0.98, 84.0),
                           (1.08, 14.0), (1.20, 20.0)),
            tip_roll=held((0.95, 0.0), (1.06, 24.0), (1.34, 34.0)))
WHEEL = dict(hand_pitch=held((0.07, 80.0), (0.24, 20.0), (0.36, 100.0), (0.50, 50.0), (0.80, 70.0), (0.92, 10.0), (1.10, 0.0)),
             hand_out=held((0.07, 30.0), (0.50, 34.0), (0.84, 50.0), (0.94, 84.0)),
             claw=held((0.07, -30.0), (0.50, -20.0), (0.84, -34.0), (0.96, 24.0), (1.30, 12.0)),
             elbow_out=held((0.07, 46.0), (0.50, 40.0), (0.84, 60.0), (0.94, 80.0)),
             elbow_up=held((0.84, 0.0), (0.94, 10.0)),
             ear_back=held((0.05, 50.0), (0.50, 36.0), (0.84, 52.0), (0.92, -14.0), (1.02, 10.0), (1.12, 0.0)),
             ear_droop=held((0.84, 0.0), (0.94, 24.0), (1.12, 14.0)))
WHEEL_L = reach(held, (0.09, 0.46, 0.16, 1.02), (0.27, 0.52, -0.16, 0.78), (0.40, 0.46, 0.22, 1.04), (0.54, 0.42, 0.06, 0.82),
                (0.82, 0.52, -0.12, 0.66), (0.94, 0.74, -0.52, 0.10), (1.02, 0.72, -0.50, 0.05), (1.40, 0.76, -0.46, 0.05))
WHEEL_R = reach(held, (0.07, 0.44, 0.20, 1.00), (0.24, 0.50, -0.10, 0.80), (0.36, 0.45, 0.30, 1.06), (0.50, 0.40, 0.10, 0.80),
                (0.80, 0.50, -0.20, 0.72), (0.92, 0.52, -1.06, 0.12), (1.00, 0.50, -1.12, 0.05), (1.40, 0.46, -1.16, 0.05))
TWITCH = held((1.66, 0.0), (1.70, 1.0), (1.76, 0.1), (1.82, 0.8), (1.90, 0.0))
SPRAWL = dict(knee_up=held((0.56, 0.0), (0.86, 70.0), (1.50, 62.0)),
              foot_pitch=held((0.50, 0.0), (0.84, -30.0), (0.94, 8.0), (1.10, 0.0)),
              foot_up=held((0.86, 0.0), (0.93, 0.12), (1.03, 0.0)))
SLIDES = held((0.96, 0.0), (1.50, 0.20), (1.70, 0.22))
SPLAYS = held((0.90, 0.0), (1.40, 50.0), (1.60, 46.0))


def _reeled(t):
    return REELED * glide(t, 0.03, 0.10, 0.36, 0.50)


def death(t):
    """The blow straightens it and throws its arms up; it reels two steps with its arms wheeling, its knees give,
    and it sits down hard and goes over onto its back, arms flung wide, knees up. One leg slides out, the other
    knee falls aside, its head rolls over, and one claw twitches."""
    out = at(FOLD, t)
    out["hips_pitch"] -= TOPPLE(t)
    left = dict(at(WHEEL, t - 0.03), **at(WHEEL_L, t), **_back(t, _reeled, (0.0, -0.24), 0.30, 0.46))
    right = dict(at(WHEEL, t), **at(WHEEL_R, t), **_back(t, _reeled, (0.0, -0.36), 0.08, 0.28))
    for foot, late in ((left, 0.03), (right, 0.0)):
        for name, value in at(SPRAWL, t - late).items():
            foot[name] = foot.get(name, 0.0) + value
    left["foot_fwd"] += SLIDES(t)
    left["knee_up"] -= 34.0 * SLIDES(t) / 0.22
    right["knee_out"] = SPLAYS(t)
    right["claw"] += 40.0 * TWITCH(t)
    right["hand_pitch"] += 16.0 * TWITCH(t - 0.02)
    left["ear_back"] += 24.0 * TWITCH(t - 0.3)
    out.update(sided(left, right))
    out["travel"] = _reeled(t)
    return borne(out)


MOVES = {"Pounce": (pounce, 1.9, POUNCE), "Swipe": (swipe, 1.2, SWIPE), "Flinch": (flinch, 0.6, {}), "Death": (death, 2.4, {})}
GRINNER = Kind("grinner", {"Idle": (idle, 120), "Stalk": (stalk, 66)}, MOVES, {})
