"""The Pulp grinner's clips, keyed by hand on the controls of `motion`: heavy and lumbering until it strikes, then
all at once. It knuckle-walks at the realistic grinner's pace over the ground, a fist or foot landing every
quarter of a stride; its moves keep the realistic grinner's lengths and marks, so that it fights at the same
pace, and spend them their own way: it rears and hammers down with both fists, or bounds in and lands on them.
"""
import numpy as np
from grinner.keys import Curve, Kind, held, twice, swaying, at, glide, thrown, trod, sided, both
from .figure import WRIST, ANKLE

BEARING = dict(sided(dict(elbow_out=10.0, hand_yaw=-8.0), dict(elbow_out=14.0, hand_yaw=-12.0, claw=-6.0)),
               head_pitch=-12.0, neck_pitch=-4.0, head_roll=3.0, jaw=2.0)
CARRIED = Curve((0.0, 0.0), (0.4, 0.45), (0.8, 0.95), (1.0, 1.0), loop=False)
REST = (WRIST[0], -WRIST[1], WRIST[2])


def borne(controls):
    return {name: controls.get(name, 0.0) + BEARING.get(name, 0.0) for name in {*controls, *BEARING}}


def reach(make, *keys):
    """A fist's way through (time, metres out from the middle, ahead of the root, above the ground) of its wrist."""
    return {name: make(*((key[0], key[1 + k] - REST[k]) for key in keys))
            for k, name in enumerate(("hand_x", "hand_fwd", "hand_up"))}


# ---------------------------------------------------------------- walk: on its knuckles, a limb a quarter stride

STRIDE = 0.58
SURGE, SURGES_AT = 0.22, 0.1
# where in the stride each limb lands: a fist, the foot behind it on the other side, the other fist, the other foot
LANDS = dict(hand_l=0.0, foot_r=0.25, hand_r=0.5, foot_l=0.75)
PLANTED = 0.62


def _gone(phase):
    """How far it has come, unwrapped: quicker as it vaults over its fists, twice a stride."""
    return STRIDE * (phase - SURGE / (4.0 * np.pi) * np.sin(4.0 * np.pi * (phase - SURGES_AT)))


FIST = dict(up=Curve((0.0, 0.0), (PLANTED, 0.0), (0.7, 0.05), (0.8, 0.1), (0.9, 0.07), (0.97, 0.01)),
            pitch=Curve((0.0, 0.0), (0.5, -6.0), (PLANTED, -20.0), (0.72, -38.0), (0.86, 6.0), (0.96, 8.0)),
            claw=Curve((0.0, 0.0), (PLANTED, 0.0), (0.72, -24.0), (0.9, 6.0), (0.97, 0.0)),
            out=Curve((0.0, 0.0), (PLANTED, 0.0), (0.78, 0.035), (0.97, 0.0)))
TREAD = dict(up=Curve((0.0, 0.0), (0.5, 0.0), (PLANTED, 0.06), (0.72, 0.095), (0.8, 0.1), (0.92, 0.04), (0.98, 0.005)),
             pitch=Curve((0.0, -6.0), (0.08, 0.0), (0.5, 0.0), (PLANTED, 22.0), (0.72, 34.0), (0.88, -4.0), (0.97, -10.0)),
             out=Curve((0.0, 0.0), (PLANTED, 0.0), (0.8, 0.03), (0.97, 0.0)),
             knee=Curve((0.0, 6.0), (PLANTED, 6.0), (0.78, 24.0), (0.95, 10.0)))


def _limb(phase, lands):
    """How far ahead of where it rests a limb landing at `lands` is at `phase`, and how far into its own stride."""
    own = (phase - lands) % 1.0
    start = lands + np.floor(phase - lands)
    here = 0.5 * (_gone(lands + PLANTED) - _gone(lands))
    if own <= PLANTED:
        return here - (_gone(start + own) - _gone(start)), own
    return -here + 2.0 * here * CARRIED((own - PLANTED) / (1.0 - PLANTED)), own


ROLL = dict(chest_roll=swaying((0.08, 7.0), (0.3, 4.0)), chest_yaw=swaying((0.0, -9.0), (0.25, 0.0)),
            hips_yaw=swaying((0.05, 6.0), (0.3, 0.0)), hips_roll=swaying((0.3, -4.0), (0.5, 0.0)),
            hips_x=swaying((0.3, -0.02), (0.5, 0.0)), hips_up=twice((0.05, -0.018), (0.28, 0.012)),
            spine_pitch=twice((0.1, 2.5), (0.32, -1.0)), neck_yaw=swaying((0.0, 5.0), (0.25, 0.0)),
            head_roll=swaying((0.1, -6.0), (0.35, -2.0)), head_pitch=twice((0.12, 4.0), (0.32, -2.0)),
            jaw=Curve((0.0, 2.0), (0.3, 2.0), (0.36, 16.0), (0.42, 3.0), (0.8, 2.0), (0.86, 12.0), (0.9, 2.0)))


def walk(phase):
    out = at(ROLL, phase)
    for limb, lands in LANDS.items():
        part, side = limb.split("_")
        ahead, own = _limb(phase, lands)
        if part == "hand":
            out.update({"hand_fwd_" + side: ahead, "hand_up_" + side: FIST["up"](own), "hand_pitch_" + side: FIST["pitch"](own),
                        "claw_" + side: FIST["claw"](own), "hand_x_" + side: FIST["out"](own)})
        else:
            out.update({"foot_fwd_" + side: ahead, "foot_up_" + side: TREAD["up"](own), "foot_pitch_" + side: TREAD["pitch"](own),
                        "foot_x_" + side: TREAD["out"](own), "knee_out_" + side: TREAD["knee"](own)})
    out["travel"] = _gone(phase) - _gone(0.0)
    return borne(out)


# ---------------------------------------------------------------- idle: heaves, glowers, beats its chest

BREATH = twice((0.02, 0.0), (0.3, 1.0), (0.42, 0.85))
GLOWER = dict(head_yaw=Curve((0.0, 0.0), (0.08, 0.0), (0.14, 22.0), (0.3, 20.0), (0.36, -18.0), (0.48, -16.0), (0.54, 0.0)),
              neck_yaw=Curve((0.0, 0.0), (0.08, 0.0), (0.14, 8.0), (0.3, 7.0), (0.36, -7.0), (0.48, -6.0), (0.54, 0.0)),
              head_roll=Curve((0.0, 0.0), (0.12, 0.0), (0.18, -8.0), (0.3, -7.0), (0.38, 6.0), (0.48, 5.0), (0.54, 0.0)))
# rears up from about 0.58 of the loop, beats its chest four times, roars, and drops back onto its fists
REAR = dict(hips_up=Curve((0.0, 0.0), (0.56, 0.0), (0.62, 0.055), (0.84, 0.055), (0.9, 0.0)),
            hips_fwd=Curve((0.0, 0.0), (0.56, 0.0), (0.62, -0.05), (0.84, -0.05), (0.9, 0.0)),
            hips_pitch=Curve((0.0, 0.0), (0.56, 0.0), (0.63, -26.0), (0.84, -24.0), (0.91, 0.0)),
            spine_pitch=Curve((0.0, 0.0), (0.56, 0.0), (0.63, -14.0), (0.76, -12.0), (0.79, -18.0), (0.84, -14.0), (0.91, 0.0)),
            chest_pitch=Curve((0.0, 0.0), (0.57, 0.0), (0.64, -10.0), (0.76, -9.0), (0.79, -16.0), (0.84, -10.0), (0.91, 0.0)),
            neck_pitch=Curve((0.0, 0.0), (0.57, 0.0), (0.64, 12.0), (0.76, 12.0), (0.79, 4.0), (0.84, 6.0), (0.91, 0.0)),
            head_pitch=Curve((0.0, 0.0), (0.57, 0.0), (0.64, 34.0), (0.76, 32.0), (0.79, 12.0), (0.84, 16.0), (0.91, 0.0)),
            jaw=Curve((0.0, 2.0), (0.58, 2.0), (0.64, 8.0), (0.76, 10.0), (0.79, 40.0), (0.84, 36.0), (0.88, 4.0), (0.94, 2.0)))
BEAT = [0.655, 0.685, 0.715, 0.745]


def _pound(phase, first):
    """A fist's way to its chest and back, striking at every other beat from `first`."""
    keys = [(0.0, *REST), (0.57, *REST), (0.63, 0.24, 0.3, 0.86)]
    for k, beat in enumerate(BEAT):
        mine = (k % 2) == first
        keys.append((beat, 0.1 if mine else 0.26, 0.2 if mine else 0.34, 0.9 if mine else 0.96))
    keys += [(0.79, 0.36, 0.2, 1.02), (0.84, 0.36, 0.22, 0.98), (0.9, REST[0], REST[1] + 0.04, 0.24), (0.94, *REST)]
    return {name: Curve(*((t, v - REST[k]) for t, *p in keys for v in [p[k]]))(phase)
            for k, name in enumerate(("hand_x", "hand_fwd", "hand_up"))}


DRUM = dict(claw=Curve((0.0, 0.0), (0.2, 0.0), (0.23, 30.0), (0.26, 0.0), (0.29, 28.0), (0.32, 0.0), (0.35, 24.0), (0.39, 0.0)))
POUNDED = dict(hand_pitch=Curve((0.0, 0.0), (0.57, 0.0), (0.63, 80.0), (0.78, 80.0), (0.82, 120.0), (0.9, 10.0), (0.94, 0.0)),
               hand_yaw=Curve((0.0, 0.0), (0.57, 0.0), (0.63, -70.0), (0.78, -70.0), (0.82, 0.0)),
               elbow_out=Curve((0.0, 0.0), (0.57, 0.0), (0.63, 60.0), (0.78, 60.0), (0.82, 70.0), (0.88, 10.0), (0.94, 0.0)),
               elbow_up=Curve((0.0, 0.0), (0.57, 0.0), (0.63, 10.0), (0.78, 10.0), (0.82, 40.0), (0.9, 0.0)))
SET = dict(foot_fwd=Curve((0.0, 0.0), (0.58, 0.0), (0.62, 0.06), (0.88, 0.06), (0.93, 0.0)),
           foot_up=Curve((0.0, 0.0), (0.58, 0.0), (0.6, 0.04), (0.62, 0.0), (0.9, 0.0), (0.915, 0.035), (0.93, 0.0)),
           knee_out=Curve((0.0, 4.0), (0.58, 4.0), (0.63, 14.0), (0.88, 14.0), (0.93, 4.0)))


def idle(phase):
    breath = BREATH(phase)
    out = at(GLOWER, phase)
    for name, value in at(REAR, phase).items():
        out[name] = out.get(name, 0.0) + value
    left = dict(_pound(phase, 0), **at(DRUM, phase))
    right = dict(_pound(phase, 1))
    for hand in (left, right):
        for name, value in at(POUNDED, phase).items():
            hand[name] = hand.get(name, 0.0) + value
    out.update(sided(dict(left, **at(SET, phase)), dict(right, **at(SET, phase - 0.01))))
    out["hips_up"] += -0.015 * breath
    out["chest_pitch"] = out.get("chest_pitch", 0.0) - 4.0 * breath
    out["spine_pitch"] = out.get("spine_pitch", 0.0) - 2.0 * breath
    out["head_pitch"] = out.get("head_pitch", 0.0) + 3.0 * breath
    return borne(out)


# ---------------------------------------------------------------- swipe: rears up, hammers down with both fists

SWIPE = dict(hit=0.40, recover=0.58, shrug=0.70)
HEAVE = dict(hips_up=held((0.16, 0.1), (0.3, 0.13), (0.4, 0.02), (0.5, -0.07), (0.72, -0.06), (1.1, 0.0)),
             hips_fwd=held((0.16, -0.06), (0.3, -0.08), (0.4, 0.12), (0.5, 0.2), (0.72, 0.18), (1.1, 0.0)),
             hips_pitch=held((0.16, -28.0), (0.3, -36.0), (0.4, 6.0), (0.5, 22.0), (0.72, 20.0), (1.1, 0.0)),
             spine_pitch=held((0.16, -14.0), (0.3, -18.0), (0.4, 8.0), (0.5, 14.0), (0.72, 12.0), (1.1, 0.0)),
             chest_pitch=held((0.16, -10.0), (0.3, -14.0), (0.42, 12.0), (0.5, 16.0), (0.72, 12.0), (1.1, 0.0)),
             neck_pitch=held((0.16, 6.0), (0.3, 10.0), (0.4, -6.0), (0.72, -4.0), (1.1, 0.0)),
             head_pitch=held((0.16, 26.0), (0.3, 30.0), (0.4, -14.0), (0.5, -20.0), (0.72, -16.0), (1.1, 0.0)),
             chest_yaw=held((0.16, 6.0), (0.3, 8.0), (0.4, -4.0), (0.6, -2.0), (1.1, 0.0)),
             jaw=held((0.12, 30.0), (0.3, 44.0), (0.4, 46.0), (0.47, 0.0), (0.72, 0.0), (0.84, 10.0), (1.1, 0.0)))
# both fists climb behind its head, then come down together through the hit window to the ground ahead
HAMMER = dict(reach(held, (0.16, 0.24, -0.05, 1.18), (0.3, 0.2, -0.16, 1.4), (0.4, 0.14, 0.62, 0.95), (0.47, 0.12, 0.9, 0.42),
                    (0.55, 0.13, 0.96, 0.17), (0.72, 0.15, 0.9, 0.17), (1.1, *REST)),
              hand_pitch=held((0.16, 150.0), (0.3, 170.0), (0.4, 120.0), (0.47, 60.0), (0.55, 20.0), (0.72, 16.0), (1.1, 0.0)),
              hand_yaw=held((0.16, 40.0), (0.3, 50.0), (0.4, 30.0), (0.55, 10.0), (1.1, 0.0)),
              claw=held((0.16, 10.0), (0.3, 20.0), (0.42, 30.0), (0.55, 10.0), (0.72, 0.0), (1.1, 0.0)),
              elbow_out=held((0.16, 50.0), (0.3, 60.0), (0.4, 24.0), (0.5, 10.0), (1.1, 0.0)),
              elbow_up=held((0.16, 60.0), (0.3, 70.0), (0.4, 40.0), (0.5, 0.0), (1.1, 0.0)))
BRACE = dict(foot_fwd=held((0.3, 0.0), (0.38, 0.22), (0.86, 0.22), (1.04, 0.0)),
             foot_up=held((0.3, 0.0), (0.34, 0.07), (0.38, 0.0), (0.86, 0.0), (0.95, 0.06), (1.04, 0.0)),
             foot_pitch=held((0.3, 0.0), (0.34, -14.0), (0.39, 0.0)),
             knee_out=held((0.16, 10.0), (0.38, 20.0), (0.86, 20.0), (1.04, 0.0)))
SET_BACK = dict(foot_pitch=held((0.16, 12.0), (0.3, 18.0), (0.42, 26.0), (0.72, 24.0), (1.02, 0.0)),
                foot_up=held((0.16, 0.035), (0.3, 0.05), (0.42, 0.07), (0.72, 0.065), (1.02, 0.0)),
                knee_out=held((0.16, 16.0), (0.42, 22.0), (0.8, 22.0), (1.04, 0.0)))


def swipe(t):
    """Rears up on its legs with both fists drawn back over its head, roaring, then hammers them down together
    onto whatever stands before it, stepping in with its left foot, and heaves itself back onto its knuckles."""
    out = at(HEAVE, t)
    fist = at(HAMMER, t)
    out.update(sided(dict(fist, **at(BRACE, t)), dict(at(HAMMER, t - 0.015), **at(SET_BACK, t))))
    return borne(out)


# ---------------------------------------------------------------- pounce: crouches, bounds, lands on its fists

LEAP, LEAP_HEIGHT, TAKES_OFF, LANDS_AT = 4.0, 0.5, 0.60, 1.10
POUNCE = dict(shrug=TAKES_OFF, hit=0.94, heed=LANDS_AT, recover=1.16)
GATHER = dict(hips_up=held((0.15, -0.12), (0.5, -0.14), (0.6, 0.06), (1.06, 0.04), (1.12, -0.14), (1.36, -0.12), (1.74, 0.0)),
              hips_fwd=held((0.15, 0.06), (0.5, 0.08), (0.6, -0.1), (1.0, 0.0), (1.12, 0.1), (1.74, 0.0)),
              hips_pitch=held((0.15, 12.0), (0.5, 16.0), (0.6, 8.0), (0.8, 10.0), (1.0, 22.0), (1.12, 26.0), (1.36, 22.0),
                              (1.74, 0.0)),
              spine_pitch=held((0.15, 6.0), (0.5, 8.0), (0.6, 0.0), (0.82, -4.0), (1.04, 8.0), (1.12, 12.0), (1.74, 0.0)),
              chest_pitch=held((0.15, 6.0), (0.5, 8.0), (0.6, 0.0), (0.82, -4.0), (1.04, 10.0), (1.12, 14.0), (1.74, 0.0)),
              neck_pitch=held((0.15, -10.0), (0.5, -12.0), (0.9, -10.0), (1.12, -8.0), (1.74, 0.0)),
              head_pitch=held((0.15, -16.0), (0.5, -20.0), (0.6, -26.0), (0.9, -32.0), (1.12, -22.0), (1.4, -14.0), (1.74, 0.0)),
              jaw=held((0.12, 10.0), (0.5, 16.0), (0.6, 44.0), (1.06, 46.0), (1.12, 0.0), (1.4, 0.0), (1.54, 12.0), (1.74, 0.0)))
SLAM = dict(reach(held, (0.15, 0.3, 0.3, 0.16), (0.5, 0.32, 0.26, 0.16), (0.6, 0.3, 0.24, 0.62), (0.8, 0.22, 0.42, 1.12),
                  (0.94, 0.16, 0.72, 0.88), (1.04, 0.15, 0.84, 0.35), (1.1, 0.16, 0.78, 0.17), (1.36, 0.2, 0.62, 0.17),
                  (1.74, *REST)),
            hand_pitch=held((0.15, 0.0), (0.5, -10.0), (0.6, 120.0), (0.8, 170.0), (0.94, 110.0), (1.04, 40.0), (1.1, 10.0),
                            (1.36, 6.0), (1.74, 0.0)),
            hand_yaw=held((0.6, 0.0), (0.8, 40.0), (1.0, 20.0), (1.1, 0.0)),
            claw=held((0.15, 0.0), (0.5, 0.0), (0.8, 24.0), (0.96, 34.0), (1.1, 6.0), (1.74, 0.0)),
            elbow_out=held((0.15, 20.0), (0.5, 26.0), (0.8, 50.0), (0.94, 30.0), (1.1, 16.0), (1.74, 0.0)),
            elbow_up=held((0.6, 20.0), (0.8, 60.0), (0.94, 30.0), (1.1, 0.0)))
TUCKED = dict(foot_up=held((0.55, 0.0), (0.62, 0.1), (0.84, 0.3), (1.0, 0.18), (1.1, 0.0)),
              foot_fwd=held((0.15, -0.04), (0.5, -0.05), (0.62, -0.3), (0.84, -0.2), (1.02, 0.12), (1.1, 0.06), (1.36, 0.06),
                            (1.74, 0.0)),
              foot_pitch=held((0.15, 0.0), (0.5, 0.0), (0.6, 24.0), (0.7, 40.0), (0.84, 30.0), (1.04, -16.0), (1.12, 0.0)),
              knee_out=held((0.15, 26.0), (0.5, 30.0), (0.6, 4.0), (1.04, 4.0), (1.12, 30.0), (1.36, 28.0), (1.74, 0.0)),
              foot_x=held((0.15, 0.03), (0.5, 0.04), (0.6, 0.0), (1.04, 0.0), (1.12, 0.05), (1.36, 0.05), (1.74, 0.0)))
QUIVER = held((0.18, 0.0), (0.23, 1.0), (0.28, -1.0), (0.33, 1.0), (0.38, -1.0), (0.43, 1.0), (0.48, 0.0))


def _leapt(t):
    return LEAP * glide(t, 0.5, TAKES_OFF, LANDS_AT, 1.2)


def pounce(t):
    """Gathers itself down on its fists and quivers, bounds up with both fists swung high over its head, and comes
    down on them where it lands, folding over them a beat before it rises."""
    out = at(GATHER, t)
    out.update(both(dict(at(SLAM, t), **at(TUCKED, t))))
    out.update(travel=_leapt(t), hips_x=0.012 * QUIVER(t), hips_yaw=4.0 * QUIVER(t), chest_roll=3.0 * QUIVER(t - 0.02))
    flown = LEAP_HEIGHT * thrown(t, TAKES_OFF, LANDS_AT)
    out["hips_up"] += flown
    for side, late in (("_l", 0.0), ("_r", 0.025)):
        out["hand_up" + side] += flown
        out["foot_up" + side] += LEAP_HEIGHT * thrown(t - late, TAKES_OFF, LANDS_AT) * 0.7
    return borne(out)


# ---------------------------------------------------------------- flinch: rocks back on its haunches

KNOCKED = -0.14
RECOIL = dict(hips_pitch=held((0.06, -18.0), (0.24, -14.0), (0.52, 0.0)),
              spine_pitch=held((0.06, -10.0), (0.24, -8.0), (0.52, 0.0)),
              chest_pitch=held((0.05, -14.0), (0.24, -12.0), (0.54, 0.0)),
              chest_yaw=held((0.06, 14.0), (0.24, 12.0), (0.52, 0.0)),
              neck_pitch=held((0.04, -16.0), (0.14, -6.0), (0.24, -8.0), (0.54, 0.0)),
              head_pitch=held((0.04, -26.0), (0.12, -10.0), (0.24, -12.0), (0.56, 0.0)),
              head_roll=held((0.05, -16.0), (0.24, -12.0), (0.54, 0.0)),
              hips_up=held((0.06, 0.05), (0.24, -0.02), (0.52, 0.0)),
              jaw=held((0.05, 36.0), (0.24, 30.0), (0.36, 2.0), (0.6, 0.0)))
THROWN_UP = dict(reach(held, (0.07, 0.38, 0.05, 0.6), (0.24, 0.36, 0.1, 0.48), (0.4, 0.3, 0.26, 0.2), (0.54, *REST)),
                 hand_pitch=held((0.07, 60.0), (0.24, 50.0), (0.42, 10.0), (0.54, 0.0)),
                 hand_out=held((0.07, 24.0), (0.24, 20.0), (0.54, 0.0)),
                 claw=held((0.07, 30.0), (0.24, 22.0), (0.54, 0.0)),
                 elbow_out=held((0.07, 40.0), (0.24, 34.0), (0.54, 0.0)))


def _hop(t, lift, land):
    return thrown(t, lift, land) if lift < t < land else 0.0


def _back(t, travel, stands, lift, land, rise=0.08):
    hop = _hop(t, lift, land)
    return dict(foot_fwd=-trod(t, travel, stands, [(lift, land, CARRIED)]), foot_up=rise * hop, foot_pitch=16.0 * hop)


def _knocked(t):
    return KNOCKED * glide(t, 0.03, 0.08, 0.22, 0.34)


def flinch(t):
    out = at(RECOIL, t)
    out.update(sided(dict(at(THROWN_UP, t - 0.015), **_back(t, _knocked, (0.0, KNOCKED), 0.2, 0.36)),
                     dict(at(THROWN_UP, t), **_back(t, _knocked, (0.0, KNOCKED), 0.05, 0.2))))
    out["travel"] = _knocked(t)
    return borne(out)


# ---------------------------------------------------------------- death: reels, drops to its knees, falls on its face

REELED = -0.26
SLUMP = dict(hips_up=held((0.07, 0.05), (0.3, 0.02), (0.5, -0.02), (0.72, -0.2), (0.86, -0.22), (1.1, -0.21), (1.4, -0.26),
                          (1.56, -0.33), (1.64, -0.31), (2.4, -0.33)),
             hips_fwd=held((0.5, 0.0), (0.86, 0.04), (1.1, 0.06), (1.46, 0.26), (1.6, 0.3)),
             hips_pitch=held((0.07, -22.0), (0.3, -14.0), (0.5, -18.0), (0.86, -24.0), (1.1, -16.0), (1.3, 16.0), (1.5, 44.0),
                             (1.58, 52.0), (1.66, 47.0), (2.4, 48.0)),
             spine_pitch=held((0.07, -10.0), (0.5, -8.0), (0.86, -10.0), (1.1, 4.0), (1.5, 8.0), (1.6, 4.0)),
             chest_pitch=held((0.06, -16.0), (0.5, -10.0), (0.86, -6.0), (1.1, 8.0), (1.5, 4.0), (1.6, 0.0)),
             chest_roll=held((0.86, 0.0), (1.1, -8.0), (1.5, 4.0), (1.7, 6.0)),
             neck_pitch=held((0.05, -14.0), (0.5, -6.0), (0.9, 12.0), (1.1, 16.0), (1.3, 4.0), (1.46, -24.0), (1.6, -30.0), (2.4, -26.0)),
             head_pitch=held((0.05, -30.0), (0.3, -10.0), (0.6, 20.0), (0.9, 30.0), (1.2, 10.0), (1.44, -24.0), (1.58, -34.0),
                             (2.4, -30.0)),
             head_yaw=held((0.07, 14.0), (0.5, 6.0), (1.2, 0.0), (1.56, 34.0), (1.66, 40.0)),
             head_roll=held((1.2, 0.0), (1.56, 30.0), (1.66, 36.0)),
             jaw=held((0.05, 44.0), (0.5, 34.0), (0.9, 30.0), (1.3, 36.0), (1.45, 10.0), (1.56, 18.0), (1.7, 22.0), (2.4, 24.0)))
# its arms fly up, hang as it kneels, and are flung out wide as it lands on its face
FLUNG = dict(hand_pitch=held((0.07, 70.0), (0.3, 40.0), (0.9, 0.0), (1.3, 30.0), (1.56, 120.0), (2.4, 120.0)),
             hand_out=held((0.07, 30.0), (0.5, 20.0), (0.9, 0.0), (1.56, 40.0)),
             claw=held((0.07, 30.0), (0.5, 10.0), (1.56, -20.0), (2.4, -20.0)),
             elbow_out=held((0.07, 40.0), (0.5, 30.0), (0.9, 10.0), (1.4, 40.0), (1.56, 70.0)),
             elbow_up=held((0.9, 0.0), (1.56, 20.0)))
FLUNG_L = reach(held, (0.09, 0.42, 0.0, 0.66), (0.3, 0.4, 0.08, 0.5), (0.6, 0.34, 0.22, 0.24), (0.9, 0.3, 0.24, 0.16),
                (1.2, 0.38, 0.4, 0.2), (1.5, 0.62, 0.7, 0.1), (1.58, 0.66, 0.72, 0.06), (2.4, 0.66, 0.72, 0.06))
FLUNG_R = reach(held, (0.07, 0.4, 0.04, 0.7), (0.28, 0.38, 0.1, 0.52), (0.58, 0.32, 0.24, 0.26), (0.9, 0.3, 0.26, 0.16),
                (1.2, 0.36, 0.44, 0.22), (1.46, 0.56, 0.86, 0.12), (1.54, 0.58, 0.9, 0.06), (2.4, 0.58, 0.9, 0.06))
KNEEL = dict(knee_up=held((0.5, 0.0), (0.8, -30.0), (1.4, -34.0), (1.6, -60.0)),
             foot_pitch=held((0.5, 0.0), (0.8, 60.0), (1.4, 70.0)),
             foot_up=held((0.55, 0.0), (0.7, 0.12), (1.4, 0.12), (1.6, 0.14)),
             foot_fwd=held((0.6, 0.0), (0.8, -0.07), (1.35, -0.07), (1.6, -0.215)),
             knee_out=held((0.5, 6.0), (0.86, 10.0), (1.4, 12.0), (1.6, 6.0)))
TWITCH = held((1.9, 0.0), (1.94, 1.0), (2.0, 0.1), (2.06, 0.8), (2.14, 0.0))


def _reeled(t):
    return REELED * glide(t, 0.03, 0.1, 0.36, 0.5)


def death(t):
    """The blow rears it up with its arms thrown high; it reels back a step, its knees buckle and it kneels,
    swaying, then pitches forward onto its face with its arms flung wide. A fist twitches."""
    out = at(SLUMP, t)
    left = dict(at(FLUNG, t - 0.03), **at(FLUNG_L, t), **_back(t, _reeled, (0.0, -0.2), 0.3, 0.46))
    right = dict(at(FLUNG, t), **at(FLUNG_R, t), **_back(t, _reeled, (0.0, -0.3), 0.08, 0.28))
    for foot, late in ((left, 0.03), (right, 0.0)):
        for name, value in at(KNEEL, t - late).items():
            foot[name] = foot.get(name, 0.0) + value
    right["claw"] += 40.0 * TWITCH(t)
    right["hand_pitch"] += 20.0 * TWITCH(t - 0.02)
    out.update(sided(left, right))
    out["travel"] = _reeled(t)
    return borne(out)


MOVES = {"Pounce": (pounce, 1.9, POUNCE), "Swipe": (swipe, 1.2, SWIPE), "Flinch": (flinch, 0.6, {}), "Death": (death, 2.4, {})}
GRINNER = Kind("grinner", {"Idle": (idle, 120), "Walk": (walk, 60)}, MOVES, {})
