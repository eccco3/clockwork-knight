"""The copperplate grinner's clips, keyed by hand on the controls of `pose`: it stalks like a heron, slow and
high-stepping with its head thrust out and its claws trailing, stands twitching its head about like a bird and
chattering its teeth, lashes one long arm down from overhead and scoops the other up under it, dives flat with
both arms out and its jaw gaping, and dies on its back with its limbs drawing in like a spider's.

Idle and Stalk loop; the moves play once from rest, and their marks say when their windows open and close, as
tools/grinner/moves.py tells them.
"""
import numpy as np
from grinner.keys import Curve, Kind, twice, swaying, held, at, glide, thrown, trod, sided, both

FINGERS = ("ring", "middle", "index")
TWO_PI = 2.0 * np.pi


def _claws(hooked, splayed=0.0):
    """A hand's fingers: `hooked` closes them into a rake, `splayed` opens and fans them."""
    out = {"curl_" + name: 38.0 * hooked - 16.0 * splayed for name in FINGERS}
    out.update(spread=3.0 * hooked + 15.0 * splayed, thumb_curl=30.0 * hooked - 8.0 * splayed, thumb_out=16.0 * splayed)
    return out


def _tail(sway, lift, phase=0.0, lag=0.07, curl=0.0):
    """The tail's joints: swung `sway` degrees each, wave-like when `phase` runs, lifted `lift` and curled on."""
    out = {}
    for k in range(1, 5):
        out["tail_yaw_%d" % k] = sway * np.sin(TWO_PI * (phase - lag * k)) * (0.6 + 0.2 * k)
        out["tail_lift_%d" % k] = lift * (1.4 - 0.2 * k) + curl * (k - 1)
    return out


def _merge(*parts):
    out = {}
    for part in parts:
        for name, value in part.items():
            out[name] = out.get(name, 0.0) + value
    return out


# ---------------------------------------------------------------- stalk

STRIDE = 0.58                                  # metres walked in one cycle of the stalk
PLANTED = 0.60                                 # the share of the cycle each foot stands
CARRIED = Curve((0.0, 0.0), (0.38, 0.40), (0.78, 0.93), (1.0, 1.0), loop=False)
STEP = dict(foot_z=Curve((0.0, 0.0), (PLANTED, 0.0), (0.72, 0.125), (0.84, 0.150), (0.95, 0.035)),
            foot_pitch=Curve((0.0, -6.0), (0.06, 0.0), (0.40, 0.0), (PLANTED, 24.0), (0.70, 46.0), (0.82, 18.0), (0.93, -14.0)),
            foot_x=Curve((0.0, 0.0), (PLANTED, 0.0), (0.80, 0.022)),
            knee=Curve((0.0, 0.0), (PLANTED, 0.0), (0.80, 9.0)),
            toe_follow=Curve((0.0, 0.0), (PLANTED - 0.05, 0.0), (PLANTED + 0.06, 1.0), (0.90, 1.0), (0.995, 0.0)),
            toe=Curve((0.0, 0.0), (0.45, 0.0), (PLANTED + 0.02, 14.0), (0.74, -10.0), (0.85, -6.0), (0.95, 16.0)))
ROCK = dict(hips_x=swaying((0.05, 0.0), (0.25, 0.030), (0.40, 0.022)),
            hips_roll=swaying((0.05, 0.0), (0.28, -4.0)),
            hips_yaw=swaying((0.0, -9.0), (0.25, 0.0)),
            hips_z=twice((0.05, -0.050), (0.30, -0.022)),
            hips_y=twice((0.08, 0.012), (0.33, -0.010)),
            hips_pitch=twice((0.05, 10.0), (0.30, 6.0)),
            spine_yaw=swaying((0.03, 5.0), (0.28, 0.0)),
            chest_yaw=swaying((0.06, 8.0), (0.31, 0.0)),
            spine_roll=swaying((0.08, 0.0), (0.30, 3.0)),
            chest_roll=swaying((0.10, 0.0), (0.32, 3.0)),
            chest_pitch=twice((0.10, 5.0), (0.35, 2.0)),
            neck_pitch=twice((0.14, -7.0), (0.40, 5.0)),
            head_pitch=twice((0.18, -1.0), (0.44, -9.0)),
            head_yaw=swaying((0.10, 6.0), (0.35, 0.0)),
            head_roll=swaying((0.20, 5.0), (0.45, 0.0)),
            jaw=twice((0.00, 3.0), (0.03, 12.0), (0.07, 2.0), (0.40, 3.0)))
SWING = dict(arm_fwd=Curve((0.05, -16.0), (0.55, 12.0)),
             arm_out=Curve((0.00, 2.0), (0.50, 6.0)),
             elbow=Curve((0.15, 2.0), (0.65, 17.0)),
             wrist_curl=Curve((0.30, -10.0), (0.80, 14.0)),
             shoulder_fwd=Curve((0.05, -5.0), (0.55, 6.0)),
             shoulder_up=Curve((0.30, 4.0), (0.80, -2.0)))
DRAG = Curve((0.35, 2.0), (0.85, 26.0))


def _step(phase):
    phase = phase % 1.0
    out = {name: curve(phase) for name, curve in STEP.items()}
    out["foot_y"] = STRIDE * (phase - 0.5 * PLANTED - CARRIED((phase - PLANTED) / (1.0 - PLANTED)))
    return out


def _swing(phase):
    out = {name: curve(phase) for name, curve in SWING.items()}
    out.update({"curl_" + name: DRAG(phase - 0.035 * k) for k, name in enumerate(FINGERS)})
    out.update(spread=5.0, thumb_curl=0.5 * DRAG(phase - 0.1))
    return out


def stalk(phase):
    """Left foot planted at phase 0, right at 0.5; each arm swings with the other side's leg."""
    out = {name: curve(phase) for name, curve in ROCK.items()}
    out.update(sided(_step(phase), _step(phase + 0.5)))
    out.update(sided(_swing(phase), _swing(phase + 0.5)))
    out.update(_tail(9.0, 3.0 + 2.5 * np.sin(2.0 * TWO_PI * (phase - 0.1)), phase + 0.15))
    out.update(travel=STRIDE * phase, head_level=0.9)
    return out


# ---------------------------------------------------------------- idle

BREATH = twice((0.02, 0.0), (0.22, 1.0), (0.30, 0.9))
STAND = dict(hips_x=Curve((0.10, 0.012), (0.45, 0.014), (0.60, -0.010), (0.95, -0.012)),
             hips_roll=Curve((0.12, -1.5), (0.47, -1.7), (0.62, 1.2), (0.97, 1.4)),
             hips_yaw=Curve((0.16, -1.5), (0.66, 1.5)),
             head_yaw=Curve((0.00, 0.0), (0.30, 2.0), (0.325, -22.0), (0.36, -20.0), (0.62, -19.0), (0.645, 14.0), (0.68, 12.0),
                            (0.90, 12.0), (0.94, 0.0)),
             head_roll=Curve((0.00, 0.0), (0.30, 0.0), (0.33, 11.0), (0.62, 9.0), (0.65, -13.0), (0.90, -11.0), (0.94, 0.0)),
             head_pitch=Curve((0.00, 0.0), (0.32, 4.0), (0.64, -6.0), (0.92, 0.0)),
             neck_yaw=Curve((0.31, 0.0), (0.35, -8.0), (0.62, -8.0), (0.66, 6.0), (0.90, 6.0), (0.95, 0.0)),
             jaw=Curve((0.39, 2.0), (0.405, 16.0), (0.42, 2.0), (0.435, 15.0), (0.45, 2.0), (0.465, 13.0), (0.48, 2.0),
                       (0.70, 5.0), (0.99, 2.0)))
DRUM = Curve((0.00, 0.0), (0.05, 1.0), (0.10, 0.15), (0.14, 0.0), (0.99, 0.0))
LOLL = Curve((0.30, 1.0), (0.80, -1.0))
FLICK = Curve((0.00, 0.0), (0.72, 0.0), (0.75, 1.0), (0.79, -0.4), (0.84, 0.0))


def _hand(phase, breath):
    """The arm lolls, and now and then its claws close one after another, the last finger first."""
    out = {"curl_" + name: 4.0 + 34.0 * DRUM(phase - 0.028 * k) for k, name in enumerate(FINGERS)}
    out.update(thumb_curl=12.0 * DRUM(phase - 0.10), wrist_curl=6.0 * DRUM(phase - 0.04) + 3.0 * LOLL(phase - 0.08),
               arm_fwd=2.5 * LOLL(phase), arm_out=1.0 + 1.5 * LOLL(phase + 0.2), elbow=3.0 + 2.0 * LOLL(phase - 0.05),
               shoulder_up=3.5 * breath, spread=3.0)
    return out


def idle(phase):
    breath = BREATH(phase)
    out = {name: curve(phase) for name, curve in STAND.items()}
    out.update(sided(_hand(phase - 0.14, breath), _hand(phase - 0.62, breath)))
    out.update(_tail(7.0, 2.0, phase, 0.06, 14.0 * FLICK(phase)))
    out.update(hips_z=-0.010 - 0.006 * breath, hips_pitch=1.0 - 1.0 * breath, spine_pitch=-1.8 * breath,
               chest_pitch=1.5 - 3.2 * breath, head_level=0.6)
    return out


# ---------------------------------------------------------------- pounce

STEPPED = Curve((0.0, 0.0), (0.5, 0.56), (1.0, 1.0), loop=False)
LEAP, LEAP_HEIGHT, TAKES_OFF, LANDS = 4.0, 0.26, 0.62, 1.10
POUNCE = dict(shrug=TAKES_OFF, hit=0.94, heed=LANDS, recover=1.16)    # it shrugs blows off in the air
COIL = dict(hips_y=held((0.16, 0.10), (0.50, 0.14), (0.62, 0.0), (0.85, -0.04), (1.10, 0.02), (1.26, -0.03), (1.60, 0.0)),
            hips_z=held((0.16, -0.22), (0.50, -0.27), (0.62, -0.04), (1.04, -0.16), (1.22, -0.28), (1.50, -0.12), (1.85, 0.0)),
            hips_pitch=held((0.16, 28.0), (0.50, 36.0), (0.62, 66.0), (0.85, 76.0), (1.00, 30.0), (1.12, 26.0), (1.24, 40.0),
                            (1.55, 16.0), (1.85, 0.0)),
            spine_pitch=held((0.16, 8.0), (0.50, 10.0), (0.62, -6.0), (0.85, -10.0), (1.06, 8.0), (1.22, 16.0), (1.55, 5.0),
                             (1.85, 0.0)),
            chest_pitch=held((0.16, 6.0), (0.50, 8.0), (0.62, -8.0), (0.85, -12.0), (1.06, 10.0), (1.22, 18.0), (1.55, 5.0),
                             (1.85, 0.0)),
            neck_pitch=held((0.16, -14.0), (0.50, -18.0), (0.85, -24.0), (1.12, 0.0), (1.60, 0.0)),
            head_pitch=held((0.16, -12.0), (0.50, -14.0), (0.85, -20.0), (1.12, 6.0), (1.24, 10.0), (1.60, -3.0), (1.85, 0.0)),
            head_roll=held((0.16, 9.0), (0.50, 12.0), (0.62, 0.0), (1.12, -6.0), (1.50, 0.0)),
            jaw=held((0.16, 6.0), (0.50, 10.0), (0.62, 40.0), (0.94, 46.0), (1.06, 0.0), (1.12, 8.0), (1.18, 0.0)))
WIGGLE = held((0.16, 0.0), (0.22, 1.0), (0.44, 1.0), (0.52, 0.0))
SPRING = dict(foot_z=held((0.62, 0.0), (0.74, 0.12), (0.92, 0.28), (1.04, 0.28), (1.10, 0.0)),
              foot_pitch=held((0.46, 0.0), (0.58, 28.0), (0.64, 55.0), (0.82, 40.0), (1.02, 0.0), (1.08, -10.0), (1.14, 0.0)),
              knee=held((0.16, 10.0), (0.50, 12.0), (0.62, 0.0), (1.12, 6.0), (1.24, 14.0), (1.55, 5.0), (1.85, 0.0)),
              leg_free=held((0.56, 0.0), (0.64, 1.0), (1.02, 1.0), (1.10, 0.0)))
DIVE = dict(arm_fwd=held((0.16, -45.0), (0.50, -55.0), (0.64, 60.0), (0.80, 128.0), (0.94, 124.0), (1.06, 70.0), (1.14, 44.0),
                         (1.26, 38.0), (1.60, 4.0), (1.85, 0.0)),
            arm_out=held((0.16, 25.0), (0.50, 30.0), (0.80, 22.0), (0.94, 18.0), (1.14, -12.0), (1.26, -14.0), (1.60, 0.0)),
            elbow=held((0.16, 60.0), (0.50, 75.0), (0.70, 20.0), (0.80, -10.0), (0.94, 10.0), (1.02, 75.0), (1.10, 105.0),
                       (1.28, 105.0), (1.85, 0.0)),
            wrist_curl=held((0.16, -15.0), (0.80, -30.0), (0.94, -34.0), (1.10, 25.0), (1.24, 30.0), (1.60, 0.0)),
            shoulder_up=held((0.16, 8.0), (0.80, 16.0), (0.94, 16.0), (1.14, -4.0), (1.60, 0.0)))
DIVE_CLAWS = held((0.16, 0.6), (0.80, 0.2), (0.94, 0.9), (1.24, 1.0), (1.60, 0.0)), \
    held((0.62, 0.0), (0.80, 1.0), (0.92, 0.8), (1.02, 0.0))
STREAM = held((0.16, 22.0), (0.50, 30.0), (0.66, -6.0), (1.00, -10.0), (1.16, 16.0), (1.50, 4.0), (1.85, 0.0))


def _leapt(t):
    return LEAP * glide(t, 0.52, TAKES_OFF, LANDS, 1.22)


def _spring(t, late):
    out = at(SPRING, t - late)
    out.update(foot_y=trod(t, _leapt, (0.0, LEAP), [(TAKES_OFF + late, LANDS + late, STEPPED)]))
    return out


def _dive(t, much):
    out = {name: much * value for name, value in at(DIVE, t).items()}
    out.update(_claws(*(c(t) for c in DIVE_CLAWS)))
    return out


def pounce(t):
    """Coils with its tail up and a wiggle of the hips, dives four metres flat with both arms out and its jaw
    gaping, rakes them down as the feet come under to land, and stands up out of the crouch."""
    out = at(COIL, t)
    wiggle = WIGGLE(t) * np.sin(TWO_PI * 4.5 * (t - 0.16))
    out.update(hips_x=0.014 * wiggle, hips_yaw=-5.0 * wiggle, spine_yaw=3.0 * wiggle, travel=_leapt(t), head_level=0.6)
    out["hips_z"] += LEAP_HEIGHT * thrown(t, TAKES_OFF, LANDS)
    out.update(_tail(10.0 * WIGGLE(t), STREAM(t), 4.5 * t))
    out.update(sided(dict(_dive(t - 0.03, 0.92), **_spring(t, 0.0)), dict(_dive(t, 1.0), **_spring(t, -0.03))))
    return out


# ---------------------------------------------------------------- swipe

SWIPE = dict(hit=0.40, recover=0.58, shrug=0.70)          # it shrugs blows off as the arms follow through
REAR = dict(hips_z=held((0.14, -0.05), (0.34, 0.02), (0.42, -0.04), (0.54, -0.14), (0.70, -0.15), (0.98, -0.04), (1.20, 0.0)),
            hips_y=held((0.30, 0.05), (0.40, 0.0), (0.54, -0.09), (0.70, -0.09), (1.00, -0.01), (1.20, 0.0)),
            hips_pitch=held((0.14, 4.0), (0.34, -12.0), (0.54, 24.0), (0.70, 26.0), (1.00, 6.0), (1.20, 0.0)),
            spine_pitch=held((0.34, -10.0), (0.54, 12.0), (0.70, 14.0), (1.00, 3.0), (1.20, 0.0)),
            chest_pitch=held((0.14, 3.0), (0.34, -14.0), (0.54, 14.0), (0.70, 16.0), (1.00, 4.0), (1.20, 0.0)),
            spine_yaw=held((0.34, -8.0), (0.50, 8.0), (1.00, 0.0)),
            chest_yaw=held((0.34, -16.0), (0.50, 14.0), (0.62, 18.0), (1.00, 0.0)),
            neck_pitch=held((0.34, -10.0), (0.50, 8.0), (1.00, 0.0)),
            head_pitch=held((0.34, -10.0), (0.52, 6.0), (1.00, 0.0)),
            head_roll=held((0.14, -8.0), (0.34, -12.0), (0.52, 8.0), (0.72, 8.0), (1.20, 0.0)),
            jaw=held((0.20, 10.0), (0.34, 38.0), (0.46, 42.0), (0.56, 0.0), (0.60, 6.0), (0.64, 0.0)))
TIPTOE = dict(foot_pitch=held((0.24, 0.0), (0.36, 14.0), (0.50, 0.0)), knee=held((0.40, 0.0), (0.54, 8.0), (1.00, 0.0)))
LASH = dict(arm_fwd=held((0.14, -20.0), (0.34, 150.0), (0.40, 140.0), (0.50, 60.0), (0.58, 35.0), (0.72, 30.0), (1.00, 8.0),
                         (1.20, 0.0)),
            arm_out=held((0.14, 20.0), (0.34, 35.0), (0.44, 5.0), (0.56, -25.0), (0.72, -20.0), (1.00, -4.0), (1.20, 0.0)),
            elbow=held((0.14, 50.0), (0.34, 75.0), (0.42, -10.0), (0.50, -20.0), (0.60, 25.0), (0.74, 50.0), (1.00, 15.0),
                       (1.20, 0.0)),
            wrist_curl=held((0.34, -35.0), (0.46, 0.0), (0.58, 40.0), (1.00, 6.0), (1.20, 0.0)),
            shoulder_up=held((0.34, 18.0), (0.52, -4.0), (1.00, 0.0)),
            shoulder_fwd=held((0.34, -14.0), (0.50, 18.0), (0.66, 16.0), (1.00, 0.0)))
SCOOP = dict(arm_fwd=held((0.14, -30.0), (0.36, -40.0), (0.46, 30.0), (0.56, 75.0), (0.66, 70.0), (1.00, 10.0), (1.20, 0.0)),
             arm_out=held((0.14, 30.0), (0.36, 55.0), (0.48, 20.0), (0.58, -18.0), (0.70, -14.0), (1.20, 0.0)),
             elbow=held((0.14, 30.0), (0.36, 45.0), (0.48, -10.0), (0.58, 10.0), (0.70, 40.0), (1.00, 12.0), (1.20, 0.0)),
             wrist_curl=held((0.36, -25.0), (0.50, 5.0), (0.60, 35.0), (1.00, 5.0), (1.20, 0.0)),
             shoulder_fwd=held((0.36, -8.0), (0.56, 12.0), (1.00, 0.0)))
LASH_CLAWS = held((0.44, 0.0), (0.52, 0.9), (0.66, 1.0), (1.00, 0.2), (1.20, 0.0)), \
    held((0.14, 0.4), (0.34, 1.0), (0.44, 0.6), (0.52, 0.0))
WHIP = held((0.34, 16.0), (0.52, -8.0), (0.80, 5.0), (1.20, 0.0))


def swipe(t):
    """Rears with its right arm flung up behind its head and its jaw gaping, lashes the arm down across its
    front as the left scoops up under it, snaps its teeth shut and unfolds."""
    out = at(REAR, t)
    feet = at(TIPTOE, t)
    claws = _claws(*(c(t) for c in LASH_CLAWS))
    out.update(head_level=0.6, **sided(dict(at(SCOOP, t), **claws, **feet), dict(at(LASH, t), **claws, **feet)))
    out.update(_tail(0.0, WHIP(t), curl=0.3 * WHIP(t)))
    out["tail_yaw_1"], out["tail_yaw_2"] = -1.2 * REAR["chest_yaw"](t), -0.8 * REAR["chest_yaw"](t - 0.06)
    return out


# ---------------------------------------------------------------- flinch

RECOIL = dict(hips_z=held((0.07, -0.05), (0.20, -0.08), (0.42, -0.05), (0.60, 0.0)),
              hips_y=held((0.07, 0.05), (0.20, 0.06), (0.42, 0.0)),
              hips_pitch=held((0.07, -6.0), (0.22, -3.0), (0.42, 5.0), (0.60, 0.0)),
              spine_pitch=held((0.07, -8.0), (0.22, -4.0), (0.42, 4.0), (0.60, 0.0)),
              chest_pitch=held((0.08, -13.0), (0.24, -6.0), (0.44, 6.0), (0.60, 0.0)),
              chest_yaw=held((0.08, -14.0), (0.26, -8.0), (0.46, 3.0), (0.60, 0.0)),
              neck_pitch=held((0.06, -18.0), (0.18, -8.0), (0.34, 6.0), (0.50, 0.0)),
              head_pitch=held((0.06, -22.0), (0.16, -10.0), (0.30, 8.0), (0.46, -2.0), (0.60, 0.0)),
              head_yaw=held((0.06, 24.0), (0.20, 14.0), (0.34, -6.0), (0.50, 0.0)),
              head_roll=held((0.08, -14.0), (0.30, 4.0), (0.60, 0.0)),
              jaw=held((0.05, 34.0), (0.20, 12.0), (0.36, 0.0), (0.40, 8.0), (0.44, 0.0)))
THROWN_UP = dict(arm_out=held((0.09, 36.0), (0.26, 18.0), (0.46, -3.0), (0.60, 0.0)),
                 arm_fwd=held((0.09, 30.0), (0.28, 10.0), (0.60, 0.0)),
                 elbow=held((0.09, 55.0), (0.30, 30.0), (0.60, 0.0)),
                 shoulder_up=held((0.07, 16.0), (0.30, 4.0), (0.60, 0.0)),
                 wrist_curl=held((0.09, -28.0), (0.30, 10.0), (0.60, 0.0)))
STARTLED = held((0.08, 1.0), (0.30, 0.0))
BACK_R = dict(foot_z=held((0.07, 0.0), (0.15, 0.07), (0.24, 0.0)), toe=held((0.07, 0.0), (0.13, 10.0), (0.24, 0.0)),
              foot_pitch=held((0.07, 0.0), (0.13, 16.0), (0.21, -6.0), (0.26, 0.0)))
BACK_L = dict(foot_z=held((0.24, 0.0), (0.33, 0.07), (0.42, 0.0)), toe=held((0.24, 0.0), (0.30, 10.0), (0.42, 0.0)),
              foot_pitch=held((0.24, 0.0), (0.30, 16.0), (0.39, -6.0), (0.44, 0.0)))
KNOCKED = -0.16
LASHED = held((0.08, -18.0), (0.24, 14.0), (0.42, -4.0), (0.60, 0.0))


def _knocked(t):
    return KNOCKED * glide(t, 0.04, 0.12, 0.30, 0.42)


def flinch(t):
    """Head and neck whip away from the blow with a yelp, the arms fly up, and two short steps back catch it."""
    out = at(RECOIL, t)
    arm = lambda t, much: {name: much * value for name, value in dict(at(THROWN_UP, t), **_claws(0.0, STARTLED(t))).items()}
    out.update(travel=_knocked(t), head_level=0.3)
    out.update(_tail(0.0, LASHED(t), curl=0.4 * LASHED(t - 0.05)))
    out.update(sided(dict(arm(t - 0.02, 0.8), **at(BACK_L, t), foot_y=trod(t, _knocked, (0.0, KNOCKED), [(0.24, 0.42, STEPPED)])),
                     dict(arm(t, 1.0), **at(BACK_R, t), foot_y=trod(t, _knocked, (0.0, KNOCKED), [(0.07, 0.24, STEPPED)]))))
    return out


# ---------------------------------------------------------------- death

REELED = -0.30
FALL = dict(hips_y=held((0.08, 0.05), (0.55, 0.09), (0.80, 0.22), (0.95, 0.30), (1.08, 0.33)),
            hips_z=held((0.08, -0.04), (0.55, -0.09), (0.80, -0.30), (0.95, -0.47), (1.04, -0.54), (1.12, -0.52), (1.22, -0.545)),
            hips_x=held((0.55, 0.02), (1.10, 0.04)),
            hips_pitch=held((0.08, -8.0), (0.55, -14.0), (0.80, -40.0), (0.95, -66.0), (1.06, -84.0), (1.14, -80.0), (1.26, -83.0)),
            hips_yaw=held((0.50, -4.0), (1.10, -8.0)),
            spine_pitch=held((0.08, -6.0), (0.55, -3.0), (0.85, 12.0), (1.10, -2.0), (1.30, -4.0)),
            chest_pitch=held((0.08, -10.0), (0.55, -5.0), (0.85, 14.0), (1.10, -4.0), (1.18, -8.0), (1.40, -6.0), (1.70, -9.0),
                             (2.20, -5.0)),
            chest_yaw=held((0.08, -12.0), (0.50, -6.0), (1.10, 6.0), (1.50, 8.0)),
            neck_pitch=held((0.06, -16.0), (0.40, -8.0), (0.85, 12.0), (1.10, -12.0), (1.20, -8.0), (1.50, -10.0)),
            head_pitch=held((0.06, -24.0), (0.30, -15.0), (0.85, 20.0), (1.08, -10.0), (1.16, -4.0), (1.50, -8.0)),
            head_yaw=held((0.06, -20.0), (0.40, -8.0), (1.10, 0.0), (1.50, 30.0), (1.90, 38.0)),
            head_roll=held((0.06, 10.0), (0.40, 0.0), (1.50, -8.0)),
            jaw=held((0.05, 36.0), (0.50, 44.0), (1.06, 30.0), (1.12, 46.0), (1.50, 30.0), (2.05, 26.0), (2.12, 4.0), (2.30, 12.0)))
FLAIL = dict(arm_hang=held((0.10, -0.3), (0.55, -0.6), (1.10, 0.0)),
             arm_fwd=held((0.10, 15.0), (0.50, 30.0), (0.85, 70.0), (1.08, 55.0), (1.22, 34.0), (1.45, 36.0), (1.80, 56.0),
                          (2.20, 66.0)),
             arm_out=held((0.10, 50.0), (0.50, 62.0), (0.85, 40.0), (1.08, 55.0), (1.24, 62.0), (1.50, 50.0), (2.20, 12.0)),
             elbow=held((0.10, 50.0), (0.50, 35.0), (0.85, 45.0), (1.08, 20.0), (1.24, -8.0), (1.50, 20.0), (1.80, 80.0),
                        (2.20, 112.0)),
             shoulder_up=held((0.08, 14.0), (0.50, 8.0), (1.10, 12.0), (1.40, 4.0)),
             wrist_curl=held((0.10, -25.0), (0.50, 0.0), (1.08, -20.0), (1.24, 4.0), (1.60, 20.0), (2.20, 55.0)))
SLACK = held((0.08, -0.8), (0.50, -0.3), (1.10, -0.6), (1.40, 0.2), (2.20, 1.5))
TWITCH = held((1.86, 0.0), (1.92, 1.0), (2.00, 0.2), (2.08, 0.7), (2.26, 0.0))
FOLD = dict(leg_free=held((0.70, 0.0), (1.00, 1.0)),
            foot_z=held((0.70, 0.0), (0.95, 0.12), (1.20, 0.09), (1.50, 0.12), (2.20, 0.30)),
            foot_x=held((1.00, 0.0), (1.40, 0.05), (2.20, 0.03)),
            foot_pitch=held((0.80, 0.0), (1.10, -30.0), (1.40, -10.0), (2.20, 30.0)),
            knee=held((0.90, 0.0), (1.30, 36.0), (2.20, 48.0)),
            toe=held((1.00, 0.0), (1.30, 20.0), (2.20, -40.0)))
DRAWN_IN = held((0.70, 0.0), (1.02, -0.06), (1.12, -0.22), (1.24, -0.17), (1.50, -0.19), (2.20, -0.27))
DROPPED = held((0.10, 14.0), (0.55, 20.0), (0.80, 0.0), (1.10, -8.0))
ASIDE = held((0.50, 0.0), (0.75, 40.0), (0.95, 80.0), (1.20, 84.0))


def _reeled(t):
    return REELED * glide(t, 0.03, 0.12, 0.40, 0.56)


def _folding(t, stands, step, late):
    back = dict(foot_z=held((step[0], 0.0), (0.5 * (step[0] + step[1]), 0.07), (step[1], 0.0)),
                foot_pitch=held((step[0], 0.0), (step[0] + 0.07, 16.0), (step[1] - 0.04, -8.0), (step[1] + 0.02, 0.0)),
                toe_follow=held((step[0], 0.0), (step[0] + 0.05, 1.0), (step[1] - 0.04, 1.0), (step[1], 0.0)))
    out = _merge(at(FOLD, t - late), at(back, t))
    out["foot_y"] = trod(t, _reeled, (0.0, stands), [(*step, STEPPED)]) + DRAWN_IN(t - late)
    return out


def death(t):
    """Reels two steps back with its arms thrown wide and its jaw agape, goes over onto its back with its legs
    kicking up, and its limbs draw in over it like a spider's; one hand closes a last time and the jaw clicks."""
    out = at(FALL, t)
    out.update(travel=_reeled(t), head_level=max(0.5 - t, 0.0))
    slack = SLACK(t)
    left = dict(at(FLAIL, t - 0.06), **_claws(0.4 * max(slack, 0.0), max(-slack, 0.0)), **_folding(t, -0.22, (0.34, 0.54), 0.10))
    right = dict(at(FLAIL, t), **_claws(0.4 * max(slack, 0.0) + 0.5 * TWITCH(t), max(-slack, 0.0)),
                 **_folding(t, -0.32, (0.10, 0.32), 0.0))
    left["arm_out"] *= 0.8
    out.update(sided(left, right))
    out.update(_tail(0.0, 0.0))
    out.update(tail_lift_1=DROPPED(t), tail_yaw_1=ASIDE(t), tail_yaw_2=0.12 * ASIDE(t - 0.1),
               tail_yaw_3=0.2 * ASIDE(t - 0.2))
    return out


# ---------------------------------------------------------------- poses that test the skin

POSES = {
    "stride": dict(sided(dict(foot_y=-0.22, foot_pitch=-10.0, arm_fwd=-30.0, elbow=10.0),
                         dict(foot_y=0.22, foot_pitch=30.0, arm_fwd=35.0, elbow=30.0)),
                   hips_z=-0.05, hips_yaw=-10.0, chest_yaw=10.0, jaw=25.0, tail_yaw_1=10.0, tail_yaw_2=15.0, tail_yaw_3=15.0),
    "reach": dict(sided(dict(arm_out=70.0, elbow=20.0, spread=14.0, curl_index=-10.0, curl_middle=-10.0, curl_ring=-10.0),
                        dict(arm_fwd=110.0, elbow=40.0, curl_index=45.0, curl_middle=45.0, curl_ring=45.0, thumb_curl=40.0)),
                  chest_yaw=10.0, head_yaw=-25.0, jaw=35.0),
    "crouch": dict(both(dict(foot_x=0.04, foot_yaw=14.0, knee=10.0, arm_fwd=40.0, elbow=60.0)), hips_z=-0.22, hips_pitch=20.0,
                   head_pitch=-20.0, tail_lift_1=20.0, tail_lift_2=20.0),
}

MOVES = {"Pounce": (pounce, 1.9, POUNCE), "Swipe": (swipe, 1.2, SWIPE), "Flinch": (flinch, 0.6, {}), "Death": (death, 2.4, {})}
KIND = Kind("copperplate_grinner", {"Idle": (idle, 180), "Stalk": (stalk, 60)}, MOVES, POSES)
