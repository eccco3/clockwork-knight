"""The Crystal dawn grinner's clips, keyed by hand on the controls of `motion`: poses struck fast and held, the
cap, ears and jaw arriving late. Idle and Waddle loop; the moves play once, their marks as the realistic
grinner's, so that it fights at the same pace.
"""
import numpy as np
from grinner.keys import Curve, Kind, held, twice, swaying, at, glide, thrown, trod, sided, both

BEARING = dict(both(dict(arm_out=7.0, arm_fwd=4.0, elbow=16.0, wrist=14.0, foot_x=0.025, foot_yaw=12.0, ear_back=8.0)),
               hips_pitch=6.0, spine_pitch=8.0, chest_pitch=8.0, neck_pitch=-10.0, head_pitch=-16.0, hips_up=-0.035, jaw=5.0,
               cap_pitch=-6.0)
STEPPED = Curve((0.0, 0.0), (0.5, 0.6), (1.0, 1.0), loop=False)


def borne(controls):
    return {name: controls.get(name, 0.0) + BEARING.get(name, 0.0) for name in {*controls, *BEARING}}


def _foot(curves, t, fwd):
    return dict(at(curves, t), foot_fwd=fwd)


# ---------------------------------------------------------------- waddle: a lurch from foot to foot

STRIDE = 0.29
PLANTED = 0.62
SURGE, SURGES_AT = 0.8, 0.31


def _gone(phase):
    """How far it has lurched: slow while both feet stand, quick over one."""
    return STRIDE * (phase - SURGE / (4.0 * np.pi) * np.sin(4.0 * np.pi * (phase - SURGES_AT) + np.pi))


STEP = dict(foot_up=Curve((0.0, 0.0), (PLANTED, 0.0), (0.76, 0.095), (0.92, 0.04)),
            foot_pitch=Curve((0.0, -6.0), (0.05, 0.0), (0.5, 0.0), (PLANTED, 16.0), (0.70, 30.0), (0.84, -6.0), (0.95, -14.0)),
            foot_x=Curve((0.0, 0.0), (PLANTED, 0.0), (0.8, 0.03)),
            knee_out=Curve((0.0, 4.0), (PLANTED, 4.0), (0.8, 22.0)))
SWING = dict(arm_fwd=Curve((0.02, -18.0), (0.20, -20.0), (0.52, 20.0), (0.70, 22.0)),
             elbow=Curve((0.10, 0.0), (0.60, 20.0)),
             wrist=Curve((0.18, -10.0), (0.68, 22.0)),
             arm_out=Curve((0.05, 0.0), (0.55, 5.0)))
ROCK = dict(hips_x=swaying((0.04, 0.0), (0.18, 0.036), (0.42, 0.036)),
            hips_roll=swaying((0.04, 0.0), (0.16, 8.0), (0.42, 7.0)),
            hips_yaw=swaying((0.0, -7.0), (0.25, 0.0)),
            hips_up=twice((0.04, -0.026), (0.14, -0.018), (0.34, 0.014)),
            hips_pitch=twice((0.05, 4.0), (0.32, -1.0)),
            chest_roll=swaying((0.08, 0.0), (0.22, -4.0), (0.44, -3.0)),
            chest_yaw=swaying((0.03, 11.0), (0.28, 0.0)),
            head_roll=swaying((0.10, 0.0), (0.24, -6.0), (0.46, -5.0)),
            head_pitch=twice((0.08, 4.0), (0.34, -3.0)),
            head_yaw=swaying((0.05, -4.0), (0.30, 0.0)),
            jaw=twice((0.02, 4.0), (0.07, 16.0), (0.13, 0.0), (0.40, 0.0)),
            cap_pitch=twice((0.10, 12.0), (0.20, 4.0), (0.36, -12.0)),
            cap_roll=swaying((0.12, 0.0), (0.28, -12.0), (0.46, -8.0)))
FLAP = twice((0.07, 16.0), (0.16, 2.0), (0.34, -6.0))


def _step(phase):
    phase %= 1.0
    out = at(STEP, phase)
    here, there = 0.5 * (_gone(PLANTED) - _gone(0.0)), -0.5 * (_gone(PLANTED) - _gone(0.0))
    out["foot_fwd"] = here + _gone(0.0) - _gone(phase) if phase <= PLANTED else \
        there + (here - there) * STEPPED((phase - PLANTED) / (1.0 - PLANTED))
    return out


def waddle(phase):
    """The left foot lands at phase 0, the right at 0.5; each arm swings with the other side's leg."""
    out = at(ROCK, phase)
    out.update(sided(dict(_step(phase), **at(SWING, phase), ear_droop=FLAP(phase)),
                     dict(_step(phase + 0.5), **at(SWING, phase + 0.5), ear_droop=FLAP(phase + 0.04))))
    out["travel"] = _gone(phase) - _gone(0.0)
    return borne(out)


# ---------------------------------------------------------------- idle: it cocks its head and gnashes

STAND = dict(hips_x=Curve((0.00, 0.014), (0.44, 0.014), (0.50, -0.014), (0.94, -0.014)),
             hips_roll=Curve((0.00, 3.0), (0.44, 3.0), (0.50, -3.0), (0.94, -3.0)),
             chest_roll=Curve((0.02, -2.0), (0.46, -2.0), (0.53, 2.0), (0.96, 2.0)),
             head_roll=Curve((0.00, 5.0), (0.28, 5.0), (0.315, -17.0), (0.34, -14.0), (0.60, -14.0), (0.635, 10.0), (0.66, 8.0),
                             (0.86, 8.0), (0.92, 5.0)),
             head_yaw=Curve((0.00, 0.0), (0.28, 0.0), (0.315, 22.0), (0.34, 19.0), (0.60, 19.0), (0.635, -26.0), (0.66, -23.0),
                            (0.86, -23.0), (0.92, 0.0)),
             head_pitch=Curve((0.00, 0.0), (0.28, 0.0), (0.315, 6.0), (0.60, 5.0), (0.635, -4.0), (0.86, -4.0), (0.92, 0.0)),
             jaw=Curve((0.00, 0.0), (0.36, 0.0), (0.38, 24.0), (0.40, 0.0), (0.42, 20.0), (0.44, 0.0), (0.68, 0.0), (0.74, 14.0),
                       (0.84, 16.0), (0.86, 0.0)),
             cap_roll=Curve((0.00, 0.0), (0.29, 0.0), (0.33, 20.0), (0.37, -8.0), (0.41, 3.0), (0.45, 0.0), (0.61, 0.0),
                            (0.65, -22.0), (0.69, 9.0), (0.73, -3.0), (0.77, 0.0)),
             cap_pitch=Curve((0.00, 0.0), (0.37, 0.0), (0.39, 8.0), (0.43, -4.0), (0.47, 0.0), (0.85, 0.0), (0.875, 9.0), (0.91, 0.0)))
FLICK = Curve((0.00, 0.0), (0.30, 0.0), (0.325, 34.0), (0.36, -6.0), (0.40, 0.0), (0.62, 0.0), (0.645, 30.0), (0.68, -6.0),
              (0.72, 0.0))
FLEX = Curve((0.00, 0.0), (0.04, 30.0), (0.08, 4.0), (0.12, 26.0), (0.17, 0.0), (0.99, 0.0))
BREATH = twice((0.02, 0.0), (0.22, 1.0), (0.30, 0.9))


def idle(phase):
    breath = BREATH(phase)
    out = at(STAND, phase)
    arm = lambda p: dict(wrist=FLEX(p), elbow=0.3 * FLEX(p - 0.01), arm_out=2.0 * breath, arm_fwd=-2.0 * breath)
    out.update(sided(dict(arm(phase - 0.50), ear_back=FLICK(phase - 0.01)), dict(arm(phase - 0.08), ear_back=FLICK(phase))))
    out.update(hips_up=-0.006 * breath, chest_pitch=-2.5 * breath, spine_pitch=-1.0 * breath)
    return borne(out)


# ---------------------------------------------------------------- swipe: rears, lunges, slashes twice

SWIPE = dict(hit=0.40, recover=0.58, shrug=0.70)
LUNGE = dict(hips_fwd=held((0.10, -0.06), (0.30, -0.07), (0.40, 0.17), (0.72, 0.16), (1.05, 0.0)),
             hips_up=held((0.10, 0.03), (0.30, 0.035), (0.40, -0.11), (0.72, -0.10), (1.05, 0.0)),
             hips_pitch=held((0.10, -12.0), (0.30, -14.0), (0.40, 22.0), (0.72, 20.0), (1.05, 0.0)),
             spine_pitch=held((0.10, -8.0), (0.30, -9.0), (0.40, 12.0), (0.72, 10.0), (1.05, 0.0)),
             chest_pitch=held((0.10, -12.0), (0.30, -14.0), (0.42, 16.0), (0.72, 12.0), (1.05, 0.0)),
             chest_yaw=held((0.10, -22.0), (0.30, -26.0), (0.42, 30.0), (0.48, 26.0), (0.58, -28.0), (0.74, -24.0), (1.05, 0.0)),
             hips_yaw=held((0.10, -6.0), (0.30, -8.0), (0.42, 10.0), (0.58, -6.0), (1.05, 0.0)),
             head_pitch=held((0.10, -6.0), (0.30, -4.0), (0.40, -26.0), (0.72, -22.0), (1.05, 0.0)),
             head_yaw=held((0.10, 14.0), (0.30, 16.0), (0.42, -14.0), (0.58, 14.0), (1.05, 0.0)),
             jaw=held((0.08, 40.0), (0.30, 44.0), (0.44, 46.0), (0.48, -5.0), (0.72, -5.0), (0.80, 10.0), (1.05, 0.0)),
             cap_pitch=held((0.07, 26.0), (0.14, -24.0), (0.30, -18.0), (0.37, -44.0), (0.46, 34.0), (0.56, -10.0), (0.66, 6.0),
                            (1.05, 0.0)),
             cap_roll=held((0.42, 0.0), (0.50, -24.0), (0.62, 20.0), (0.72, -6.0), (0.85, 0.0)))
SLASH_R = dict(arm_fwd=held((0.11, -20.0), (0.30, -28.0), (0.40, 128.0), (0.50, 26.0), (0.72, 20.0), (1.05, 0.0)),
               arm_out=held((0.11, 112.0), (0.30, 120.0), (0.40, 24.0), (0.50, -34.0), (0.72, -30.0), (1.05, 0.0)),
               elbow=held((0.11, 84.0), (0.30, 92.0), (0.40, 10.0), (0.50, 4.0), (0.72, 10.0), (1.05, 0.0)),
               wrist=held((0.11, -40.0), (0.30, -44.0), (0.42, -6.0), (0.50, 30.0), (0.72, 26.0), (1.05, 0.0)))
SLASH_L = dict(arm_fwd=held((0.13, -10.0), (0.36, -18.0), (0.48, 120.0), (0.58, 24.0), (0.76, 20.0), (1.08, 0.0)),
               arm_out=held((0.13, 92.0), (0.36, 100.0), (0.48, 22.0), (0.58, -32.0), (0.76, -28.0), (1.08, 0.0)),
               elbow=held((0.13, 70.0), (0.36, 76.0), (0.48, 10.0), (0.58, 4.0), (0.76, 10.0), (1.08, 0.0)),
               wrist=held((0.13, -34.0), (0.36, -38.0), (0.50, -6.0), (0.58, 30.0), (0.76, 26.0), (1.08, 0.0)))
STEP_IN = dict(foot_fwd=held((0.30, 0.0), (0.40, 0.24), (0.84, 0.24), (1.02, 0.0)),
               foot_up=held((0.30, 0.0), (0.35, 0.07), (0.40, 0.0), (0.84, 0.0), (0.93, 0.06), (1.02, 0.0)),
               foot_pitch=held((0.30, 0.0), (0.35, -16.0), (0.41, 0.0)))
PUSH_OFF = dict(foot_pitch=held((0.30, 0.0), (0.40, 30.0), (0.72, 28.0), (1.0, 0.0)),
                foot_up=held((0.30, 0.0), (0.40, 0.03), (0.72, 0.03), (1.0, 0.0)),
                foot_fwd=held((0.10, -0.03), (0.30, -0.03), (0.40, -0.05), (0.84, -0.05), (1.0, 0.0)))
EARS_PINNED = held((0.08, 46.0), (0.30, 50.0), (0.40, -10.0), (0.50, 30.0), (0.72, 20.0), (1.05, 0.0))


def swipe(t):
    """Rears up roaring with the right claw cocked, lunges onto the left foot and slashes down across with the
    right and then the left; its jaw snaps shut on the first."""
    out = at(LUNGE, t)
    out.update(sided(dict(at(SLASH_L, t), **at(STEP_IN, t), ear_back=EARS_PINNED(t - 0.02)),
                     dict(at(SLASH_R, t), **at(PUSH_OFF, t), ear_back=EARS_PINNED(t))))
    return borne(out)


# ---------------------------------------------------------------- pounce: coils, dives, slams down

LEAP, LEAP_HEIGHT, TAKES_OFF, LANDS = 4.0, 0.42, 0.60, 1.10
POUNCE = dict(shrug=TAKES_OFF, hit=0.94, heed=LANDS, recover=1.16)
COIL = dict(hips_up=held((0.13, -0.21), (0.48, -0.23), (0.58, 0.02), (0.60, 0.05), (1.06, 0.03), (1.13, -0.24), (1.36, -0.22),
                         (1.72, 0.0)),
            hips_fwd=held((0.13, -0.07), (0.48, -0.09), (0.60, 0.12), (1.06, 0.06), (1.13, 0.06), (1.36, 0.05), (1.72, 0.0)),
            hips_pitch=held((0.13, 30.0), (0.48, 34.0), (0.60, 64.0), (0.82, 44.0), (1.00, 6.0), (1.13, 36.0), (1.36, 34.0),
                            (1.72, 0.0)),
            spine_pitch=held((0.13, 10.0), (0.48, 12.0), (0.60, -8.0), (0.84, -12.0), (1.04, 8.0), (1.13, 14.0), (1.36, 12.0),
                             (1.72, 0.0)),
            chest_pitch=held((0.13, 8.0), (0.48, 10.0), (0.60, -10.0), (0.84, -16.0), (1.02, 12.0), (1.13, 16.0), (1.36, 12.0),
                             (1.72, 0.0)),
            head_pitch=held((0.13, -34.0), (0.48, -38.0), (0.60, -44.0), (0.90, -30.0), (1.13, -40.0), (1.36, -36.0), (1.72, 0.0)),
            jaw=held((0.10, 10.0), (0.48, 14.0), (0.58, 46.0), (1.04, 48.0), (1.10, -5.0), (1.36, -5.0), (1.50, 8.0), (1.72, 0.0)),
            cap_pitch=held((0.08, 30.0), (0.16, 14.0), (0.48, 18.0), (0.58, -40.0), (1.00, -34.0), (1.12, 46.0), (1.22, -12.0),
                           (1.32, 10.0), (1.42, 0.0)))
REACH = dict(arm_fwd=held((0.13, -52.0), (0.48, -60.0), (0.60, 120.0), (0.84, 168.0), (0.94, 160.0), (1.08, 52.0), (1.36, 46.0),
                          (1.72, 0.0)),
             arm_out=held((0.13, 26.0), (0.48, 30.0), (0.60, 14.0), (0.84, 22.0), (1.08, 4.0), (1.36, 6.0), (1.72, 0.0)),
             elbow=held((0.13, 70.0), (0.48, 78.0), (0.60, 6.0), (0.84, 40.0), (0.94, 30.0), (1.06, -8.0), (1.36, 0.0),
                        (1.72, 0.0)),
             wrist=held((0.13, 20.0), (0.48, 24.0), (0.60, -30.0), (0.90, -44.0), (1.06, 20.0), (1.36, 14.0), (1.72, 0.0)),
             ear_back=held((0.10, 50.0), (0.48, 54.0), (1.04, 60.0), (1.14, -14.0), (1.26, 20.0), (1.40, 0.0)),
             ear_droop=held((1.06, 0.0), (1.14, 34.0), (1.28, -6.0), (1.40, 0.0)))
TUCK = dict(foot_up=held((0.56, 0.0), (0.66, 0.16), (0.84, 0.50), (1.00, 0.30), (1.09, 0.0)),
            foot_fwd=held((0.56, 0.0), (0.68, -0.34), (0.84, -0.20), (1.02, 0.20), (1.10, 0.14), (1.36, 0.14), (1.72, 0.0)),
            foot_pitch=held((0.13, 0.0), (0.50, 0.0), (0.60, 48.0), (0.84, 40.0), (1.04, -22.0), (1.11, 0.0)),
            knee_out=held((0.13, 26.0), (0.48, 28.0), (0.60, 0.0), (1.04, 0.0), (1.13, 30.0), (1.36, 28.0), (1.72, 0.0)),
            foot_x=held((0.13, 0.03), (0.48, 0.03), (0.60, 0.0), (1.04, 0.0), (1.13, 0.05), (1.36, 0.05), (1.72, 0.0)))
QUIVER = held((0.16, 0.0), (0.21, 1.0), (0.26, -1.0), (0.31, 1.0), (0.36, -1.0), (0.41, 1.0), (0.46, 0.0))


def _leapt(t):
    return LEAP * glide(t, 0.50, TAKES_OFF, LANDS, 1.20)


def pounce(t):
    """Drops into a coil and quivers, springs into a flat dive with its claws thrown ahead, brings both down as
    it lands in a heap, and stays folded a beat."""
    out = at(COIL, t)
    out.update(both(dict(at(REACH, t), **at(TUCK, t))))
    out.update(travel=_leapt(t), hips_x=0.012 * QUIVER(t), hips_yaw=4.0 * QUIVER(t), cap_roll=8.0 * QUIVER(t - 0.03))
    out["hips_up"] += LEAP_HEIGHT * thrown(t, TAKES_OFF, LANDS)
    out["foot_up_l"] += LEAP_HEIGHT * thrown(t, TAKES_OFF, LANDS) * 0.6
    out["foot_up_r"] += LEAP_HEIGHT * thrown(t - 0.03, TAKES_OFF, LANDS) * 0.6
    return borne(out)


# ---------------------------------------------------------------- flinch: snaps back, one step catches it

KNOCKED = -0.16
RECOIL = dict(hips_pitch=held((0.06, -12.0), (0.24, -10.0), (0.50, 0.0)),
              spine_pitch=held((0.06, -12.0), (0.24, -10.0), (0.50, 0.0)),
              chest_pitch=held((0.05, -24.0), (0.24, -20.0), (0.52, 0.0)),
              chest_yaw=held((0.06, 14.0), (0.24, 12.0), (0.50, 0.0)),
              head_pitch=held((0.04, -30.0), (0.12, -16.0), (0.24, -18.0), (0.54, 0.0)),
              head_roll=held((0.05, -14.0), (0.24, -12.0), (0.52, 0.0)),
              hips_up=held((0.06, 0.03), (0.24, -0.03), (0.50, 0.0)),
              jaw=held((0.05, 36.0), (0.24, 30.0), (0.34, 0.0)),
              cap_pitch=held((0.05, 44.0), (0.14, -30.0), (0.24, 14.0), (0.34, -6.0), (0.46, 0.0)),
              cap_roll=held((0.06, 16.0), (0.18, -12.0), (0.30, 5.0), (0.42, 0.0)))
THROWN_UP = dict(arm_out=held((0.06, 64.0), (0.24, 56.0), (0.52, 0.0)), arm_fwd=held((0.06, 26.0), (0.24, 20.0), (0.52, 0.0)),
                 elbow=held((0.06, 62.0), (0.24, 54.0), (0.52, 0.0)), wrist=held((0.06, -46.0), (0.24, -38.0), (0.52, 0.0)),
                 ear_back=held((0.05, 52.0), (0.24, 44.0), (0.36, -10.0), (0.50, 0.0)))
def _hop(t, lift, land):
    """A step's rise, 0..1, between `lift` and `land`."""
    return thrown(t, lift, land) if lift < t < land else 0.0


def _back(t, travel, stands, lift, land):
    hop = _hop(t, lift, land)
    return dict(foot_fwd=-trod(t, travel, stands, [(lift, land, STEPPED)]), foot_up=0.07 * hop, foot_pitch=14.0 * hop)


def _knocked(t):
    return KNOCKED * glide(t, 0.03, 0.08, 0.22, 0.34)


def flinch(t):
    out = at(RECOIL, t)
    out.update(sided(dict(at(THROWN_UP, t - 0.015), **_back(t, _knocked, (0.0, KNOCKED), 0.22, 0.38)),
                     dict(at(THROWN_UP, t), **_back(t, _knocked, (0.0, KNOCKED), 0.05, 0.20))))
    out["travel"] = _knocked(t)
    return borne(out)


# ---------------------------------------------------------------- death: teeters, topples like a plank

REELED = -0.30
PIVOT = 0.40
TOPPLE = held((0.50, 0.0), (0.60, 8.0), (0.74, 44.0), (0.84, 90.0), (0.90, 82.0), (0.98, 90.0))
STIFFEN = dict(hips_pitch=held((0.07, -16.0), (0.30, -10.0), (0.50, -14.0), (0.84, -4.0)),
               spine_pitch=held((0.07, -14.0), (0.50, -12.0), (0.84, -6.0), (1.0, -16.0)),
               chest_pitch=held((0.06, -24.0), (0.50, -16.0), (0.84, -8.0), (0.92, -18.0), (1.04, -12.0)),
               neck_pitch=held((0.84, 0.0), (0.90, 14.0), (1.02, 4.0)),
               head_pitch=held((0.05, -30.0), (0.30, -10.0), (0.50, -4.0), (0.80, 22.0), (0.86, -6.0), (0.93, 16.0), (1.04, 4.0)),
               head_yaw=held((0.07, 12.0), (0.50, 6.0), (1.04, 0.0), (1.50, 34.0), (1.62, 30.0)),
               head_roll=held((1.04, 0.0), (1.50, 14.0)),
               hips_up=held((0.07, 0.04), (0.30, 0.0), (0.42, 0.03), (0.50, 0.0), (0.84, 0.0), (0.90, 0.045), (0.98, 0.0)),
               hips_x=held((0.20, 0.0), (0.30, 0.02), (0.42, -0.02), (0.50, 0.0)),
               jaw=held((0.05, 46.0), (0.50, 38.0), (0.84, 44.0), (0.87, 4.0), (0.94, 30.0), (1.40, 20.0), (2.00, 14.0)),
               cap_pitch=held((0.05, 46.0), (0.14, -26.0), (0.26, 10.0), (0.50, 0.0), (0.80, 40.0), (0.86, 30.0), (0.92, -64.0),
                              (1.02, -40.0), (1.12, -52.0)),
               cap_roll=held((0.92, 0.0), (1.02, 18.0), (1.30, 26.0)))
FLAIL = dict(arm_out=held((0.07, 78.0), (0.30, 60.0), (0.42, 84.0), (0.50, 70.0), (0.84, 50.0), (0.90, 78.0), (1.10, 72.0)),
             arm_fwd=held((0.07, 34.0), (0.24, -30.0), (0.36, 50.0), (0.50, 10.0), (0.80, 60.0), (0.86, 30.0), (0.92, -8.0),
                          (0.98, 16.0), (1.08, 2.0)),
             elbow=held((0.07, 50.0), (0.30, 30.0), (0.50, 40.0), (0.84, 20.0), (0.92, 4.0), (0.98, 26.0), (1.08, -12.0)),
             wrist=held((0.07, -40.0), (0.50, -30.0), (0.84, -20.0), (0.94, 10.0), (1.20, -12.0)),
             ear_back=held((0.05, 54.0), (0.50, 40.0), (0.84, 56.0), (0.90, -16.0), (1.00, 10.0), (1.10, 0.0)),
             ear_droop=held((0.84, 0.0), (0.92, 26.0), (1.10, 16.0)))
TWITCH = held((1.66, 0.0), (1.70, 1.0), (1.76, 0.1), (1.82, 0.8), (1.90, 0.0))
KICK = dict(foot_up=held((0.84, 0.0), (0.93, 0.30), (1.06, 0.03), (1.12, 0.07), (1.18, 0.03)),
            knee_up=held((0.56, 0.0), (0.84, 80.0)),
            foot_pitch=held((0.50, 0.0), (0.84, -60.0), (0.93, -20.0), (1.06, -72.0)),
            foot_yaw=held((0.98, 0.0), (1.30, 22.0)))


def _reeled(t):
    return REELED * glide(t, 0.03, 0.10, 0.36, 0.50)


def death(t):
    """The blow throws its arms up; it teeters on its heels with its arms wheeling, goes over backward stiff as
    a plank, bounces once with its legs kicked up, and lies with its head rolled aside. One claw twitches."""
    out = at(STIFFEN, t)
    over = TOPPLE(t)
    out["hips_pitch"] -= over
    out["hips_fwd"] = -PIVOT * np.sin(np.radians(over))
    out["hips_up"] -= (PIVOT - 0.045) * (1.0 - np.cos(np.radians(over)))
    left = dict(at(FLAIL, t - 0.05), **_back(t, _reeled, (0.0, -0.22), 0.30, 0.46))
    right = dict(at(FLAIL, t), **_back(t, _reeled, (0.0, -0.34), 0.08, 0.28))
    for foot, late in ((left, 0.03), (right, 0.0)):
        for name, value in at(KICK, t - late).items():
            foot[name] = foot.get(name, 0.0) + value
    right["wrist"] += 50.0 * TWITCH(t)
    right["elbow"] += 14.0 * TWITCH(t - 0.02)
    left["ear_back"] += 26.0 * TWITCH(t - 0.3)
    out.update(sided(left, right))
    out["travel"] = _reeled(t)
    return borne(out)


MOVES = {"Pounce": (pounce, 1.9, POUNCE), "Swipe": (swipe, 1.2, SWIPE), "Flinch": (flinch, 0.6, {}), "Death": (death, 2.4, {})}
GRINNER = Kind("grinner", {"Idle": (idle, 96), "Waddle": (waddle, 30)}, MOVES, {})
