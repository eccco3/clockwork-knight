"""The lobber tower's clips, keyed by hand on the engine's own measures.

Loose is one throw, from cocked to cocked. The gate swings off the arm and the springs whip it up; the sling trails,
then flings out into line with the arm, and at the mark `loose` the bomb goes. The arm strikes the buffer and
shudders; the empty sling flicks on over the tip, falls back and slaps against the arm. The next bomb slides round
the rail's end and drops into the cup, the rest of them follow it down a place, and the wheels wind the arm back
under the gate with the bomb swinging beneath, the fly spinning six times as fast as the arm turns. Idle loops
while it waits, cocked, the bomb swaying in its sling and the clock ticking. The clock ticks a whole number of
beats in either, so one clip cuts to the next without a blend.

The `bomb` thrown is the one that next hangs on the rail: the frame after it leaves it stands at the rail's turn,
where the first of the `stack` hung, and the stack a place higher, its topmost within the retort. SNAPS names
those two bones, whose keys the game must not blend between.
"""
import numpy as np
from sculpt import rig as R
from sculpt.keys import Curve
from sculpt.turns import turn, X, Y, Z, SAME
from . import sling as S, turret
from .sling_rig import NAMES

FPS = 60
CYCLE = 2.40                                   # seconds a throw takes
WAIT = 2.0                                     # seconds the Idle loops in
LOOSED = 9.0 / FPS                             # when the bomb leaves, on a frame
MARKS = {"Loose": {"loose": LOOSED}}           # clip -> mark -> its second
LOOPS = ["Idle"]
SNAPS = ["bomb", "stack"]                      # bones that jump from a frame to the next
MOVED = ("bomb", "stack")

HANGS = 270.0                                  # the way straight down, as the engine's angles go
GEAR = S.WHEEL[0] / S.PINION[0]
OPEN = 78.0                                    # degrees the gate swings off the arm
BEATS = 2.5                                    # the clock's, a second
seconds = lambda *keys: Curve(*keys, loop=False)

# Where the arm points through a throw.
ARM = seconds((0.0, S.COCKED), (0.04, 203.0), (0.09, 186.0), (LOOSED, 90.0 + S.LOFT), (0.19, 124.0), (0.215, 107.5), (0.225, S.STOP),
              (0.26, 108.5), (0.30, S.STOP), (0.335, 105.6), (0.37, S.STOP), (1.05, S.STOP), (1.15, 106.0), (2.05, 203.0), (2.15, S.COCKED),
              (CYCLE, S.COCKED))
# The way the sling lies, from the arm's tip to its cup, and how much farther round its cup end lies than its tip end.
LIES = seconds((0.0, HANGS), (0.04, 269.0), (0.09, 243.0), (0.12, 204.0), (LOOSED, 90.0 + S.LOFT), (0.18, 110.0), (0.215, 76.0), (0.26, 58.0),
               (0.33, 68.0), (0.42, 104.0), (0.52, 182.0), (0.60, 252.0), (0.64, 272.5), (0.71, 262.0), (0.79, 271.5), (0.87, 266.5), (0.93, HANGS),
               (0.97, 268.2), (1.03, 270.6), (1.10, HANGS), (1.35, 266.0), (1.75, 265.0), (2.05, 267.5), (2.15, 270.5), (2.22, 273.5), (2.31, 269.0),
               (CYCLE, HANGS))
TRAILS = seconds((0.0, 0.0), (0.05, 13.0), (0.10, 24.0), (LOOSED, 0.0), (0.19, -14.0), (0.24, -32.0), (0.31, -40.0), (0.41, -8.0), (0.51, 30.0),
                 (0.60, 16.0), (0.64, -3.0), (0.70, -6.0), (0.80, 2.0), (0.93, 0.0), (0.97, 3.0), (1.03, -1.0), (1.10, 0.0), (1.40, 3.0), (2.15, 0.0),
                 (2.25, -3.5), (2.33, 1.0), (CYCLE, 0.0))
SLIDES = 0.66, 0.86, 0.94                      # when the next bomb leaves the rail's turn, tips off its end, and lands in the cup
FOLLOWS = seconds((1.05, 1.0), (1.42, 0.0), (1.47, 0.035), (1.53, 0.0))     # how far up the rail the stack waits, in places
GATE = seconds((0.0, 0.0), (0.035, OPEN), (0.06, OPEN - 9.0), (0.10, OPEN), (2.03, OPEN), (2.14, -2.0), (2.19, 0.0))
WINDS = seconds((1.05, 0.0), (2.15, 1.0))      # the winding done, of the whole


def _cup(arm, lies, trails):
    """The middle of the cup, from the axle."""
    return S.spoke(arm, S.ARM) + S.LINK * (S.spoke(lies - trails) + S.spoke(lies) + S.spoke(lies + trails))


def _strike(skeleton, arm, lies, trails, bomb, rise, gate, wound, beats):
    """Put the engine in a pose: its arm pointing `arm`, its sling lying `lies` and trailing by `trails`; the
    ready bomb at `bomb` from the axle, or in the cup if that is None; the stack `rise` places up the rail; the
    gate swung `gate` degrees off the arm; `wound` of a throw's winding done."""
    swing, step = turret.tick(beats)
    thrown = S.COCKED - arm
    cupped = turn(X, HANGS - lies - trails)
    turned = dict.fromkeys(NAMES, SAME)
    turned.update(arm=turn(X, thrown), spring=turn(X, 0.5 * thrown), fly=turn(X, -GEAR * thrown), catch=turn(S.spoke(S.COCKED - 90.0), gate),
                  sling_1=turn(X, HANGS - lies + trails), sling_2=turn(X, HANGS - lies), sling_3=cupped, bomb=cupped if bomb is None else SAME,
                  key=turn(Y, 180.0 * wound), shaft=turn(Z, -720.0 * wound), balance=turn(X, -swing), escape=turn(X, step))
    at = _cup(arm, lies, trails) if bomb is None else bomb
    R.strike(skeleton, turned, dict(bomb=at - S.HUNG, stack=S.UPHILL * S.PITCH * rise))
    return 0.0


def idle(skeleton, phase):
    sway = 2 * np.pi * phase
    return _strike(skeleton, S.COCKED, HANGS + 1.1 * np.sin(sway), 0.7 * np.sin(sway - 0.9), None, 0.0, 0.0, 0.0, BEATS * WAIT * phase)


def loose(skeleton, phase):
    t = phase * CYCLE
    arm, lies, trails = ARM(t), LIES(t), TRAILS(t)
    leaves, tips, lands = SLIDES
    gone = t > LOOSED + 0.5 / FPS
    if not gone or t >= lands:
        bomb = None
    elif t < tips:
        bomb = S.CORNER + (S.LIP - S.CORNER) * np.clip((t - leaves) / (tips - leaves), 0.0, 1.0) ** 2
    else:                                       # it tips off the rail's end and falls in
        u = (t - tips) / (lands - tips)
        cup = _cup(arm, lies, trails)
        bomb = S.LIP + (cup - S.LIP) * S.V(u, u, u * u)
    return _strike(skeleton, arm, lies, trails, bomb, FOLLOWS(t) if gone else 0.0, GATE(t), WINDS(t), BEATS * t)


CLIPS = {"Idle": (idle, round(WAIT * FPS)), "Loose": (loose, round(CYCLE * FPS))}


def record(skeleton):
    """Key every clip. Returns name -> action."""
    return {name: R.record(skeleton, name, frames, lambda phase, pose=pose: pose(skeleton, phase), MOVED)
            for name, (pose, frames) in CLIPS.items()}
