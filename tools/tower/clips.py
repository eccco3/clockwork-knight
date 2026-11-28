"""The arrow tower's clips, keyed by hand on the engine's own measures.

Loose is one shot, from drawn to drawn: the string slips its hooks and the bolt goes at the mark `loose`; the bow
rings; the wheels turn once, cranking the magazine forward to take the string and back to draw it, while the next
bolt drops to the track; the fly spins four times, the key half a turn and the shaft twice. Played end to end it
shoots as fast as it can. Idle loops while it waits, drawn, with only its escapement ticking. Every wheel ends a
clip looking as it began, so one clip cuts to the next without a blend.
"""
import numpy as np
from sculpt import rig as R
from sculpt.keys import Curve
from sculpt.turns import turn, X, Y, Z, SAME
from . import arbalest as A
from .rig import NAMES

FPS = 60
CYCLE = 0.40                                   # seconds a shot takes
WAIT = 2.0                                     # seconds the Idle loops in
MARKS = {"Loose": {"loose": 0.0}}              # clip -> mark -> its second
LOOPS = ["Idle"]

SPIN = Curve((0.0, 0.0), (0.10, 0.07), (0.90, 0.955), (1.0, 1.0), loop=False)     # the wheels' turn, of one whole
DROP = Curve((0.0, 0.0), (0.03, 1.0), (0.64, 1.0), (0.80, 0.0), (1.0, 0.0), loop=False)   # how far up in the magazine the next bolt waits
RISE = 0.0245                                  # metres, a bolt's place above the one below
RING, DIES, PITCH = 0.16, 0.05, 1.0 / 15.0     # the bow's ringing once loosed: its swing as flex, the seconds it dies in, a swing's seconds
BEAT = 115.0, 12.0                             # degrees the balance swings each way, and the escape wheel steps at a tick


def _flex(nock):
    """How far the bow is bent, of fully drawn, when the string's middle is held at `nock`: its length never changes."""
    lo, hi = -0.5, 1.5
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        end = A.tip(mid)
        if np.hypot(end[0], nock - end[1]) > A.SPAN:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


DRAWN = _flex(A.NOTCH)


def _tick(beats):
    """The balance's swing and the escape wheel's turn, `beats` swings of the balance after the clip began."""
    ticks = 2.0 * beats
    done = np.floor(ticks)
    return BEAT[0] * np.sin(2 * np.pi * beats), BEAT[1] * (done + min(1.0, 4.0 * (ticks - done)))


def _strike(skeleton, wheels, spun, flex, nock, lift, beats):
    """Put the engine in a pose: its wheels turned `wheels` degrees and its drive `spun` of a shot's turning, its
    bow bent `flex` with the string's middle at `nock`, and the ready bolt `lift` metres up in the magazine."""
    pin, pulled = A.lug(wheels)
    pin0, pulled0 = A.lug(0.0)
    slope = lambda a, b: np.degrees(np.arctan2(b[1] - a[1], b[0] - a[0]))
    swing, step = _tick(beats)
    turned = dict.fromkeys(NAMES, SAME)
    turned.update(wheel=turn(X, wheels), rod=turn(X, slope(pin, pulled) - slope(pin0, pulled0)), fly=turn(X, -4.0 * wheels),
                  key=turn(Y, 180.0 * spun), shaft=turn(Z, -720.0 * spun), balance=turn(Z, swing), escape=turn(Z, -step))
    for side, sign in (("l", 1.0), ("r", -1.0)):
        turned["limb_" + side] = turn(Z, sign * A.BEND[0] * flex)
        turned["tip_" + side] = turn(Z, sign * sum(A.BEND) * flex)
    R.strike(skeleton, turned, dict(slide=A.V(0, pulled[0] - pulled0[0], 0), rod=A.V(0, *(pin - pin0)),
                                    string=A.V(0, nock - A.BRACE, 0), bolt=A.V(0, 0, lift)))
    return 0.0


MOVED = ("slide", "rod", "string", "bolt")


def idle(skeleton, phase):
    return _strike(skeleton, 0.0, 0.0, DRAWN, A.NOTCH, 0.0, 5.0 * phase)


def loose(skeleton, phase):
    wheels = 360.0 * SPIN(phase)
    hooks = A.NOTCH + A.lug(wheels)[1][0] - A.lug(0.0)[1][0]
    t = phase * CYCLE
    if phase <= 0.0 or phase >= 1.0:
        flex, nock = DRAWN, A.NOTCH
    elif wheels < 180.0:                       # the string is free, and the bow rings
        flex = -RING * np.exp(-t / DIES) * np.cos(2 * np.pi * (t - 1.0 / FPS) / PITCH)
        nock = A.tip(flex)[1]
    else:                                      # the hooks have it
        nock = max(hooks, A.BRACE)
        flex = _flex(nock)
    return _strike(skeleton, wheels, SPIN(phase), flex, nock, RISE * DROP(phase), 2.0 * phase)


CLIPS = {"Idle": (idle, round(WAIT * FPS)), "Loose": (loose, round(CYCLE * FPS))}


def record(skeleton):
    """Key every clip. Returns name -> action."""
    return {name: R.record(skeleton, name, frames, lambda phase, pose=pose: pose(skeleton, phase), MOVED)
            for name, (pose, frames) in CLIPS.items()}
