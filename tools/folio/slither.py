"""The Folio snake's clips, keyed on tools/folio/snake.py's controls.

Idle: she holds her head up and looks about while her coils shift and her tail sways. Slither: her body slides along
its own path of tight curves, a wave a second, while her head rides level above it. Spit: she draws her head up and
back, lunges and spits three needles from her lips between `hit` and `recover`, then settles; from `shrug` to `heed`
blows only jolt her. Flinch: her head snaps back and away. Death: she rears, falls onto her left side and her coils
slacken.
"""
import numpy as np
from grinner.keys import Kind, held
from . import snake

SETTLED = 0.25              # the waves her body has slid on in idle: her neck leaves the ground heading aside
SPIT = dict(shrug=0.52, hit=0.68, recover=0.86, heed=1.05)
VOLLEY = 3                  # needles to a spit, evenly from `hit` to `recover`
_WAY = snake.path(snake.ALPHA)


def _sway(p, *terms):
    return sum(size * np.sin(2.0 * np.pi * (times * p + at)) for size, times, at in terms)


def idle(p):
    return dict(phase=SETTLED + _sway(p, (0.02, 1, 0.0)), alpha=snake.ALPHA * (1.0 + _sway(p, (0.012, 2, 0.1))),
                yaw=_sway(p, (13.0, 1, 0.0), (4.0, 3, 0.08)), pitch=2.0 + _sway(p, (3.0, 2, 0.2)),
                roll=_sway(p, (3.0, 1, 0.13)), left=_sway(p, (0.022, 1, 0.92)), fwd=_sway(p, (0.012, 2, 0.0)),
                up=_sway(p, (0.010, 2, 0.05)), tail=_sway(p, (14.0, 2, 0.9)))


def slither(p):
    """A wave a second: the path slides back under her a whole wave while the root goes ahead its drift."""
    phase = SETTLED + p
    lead = np.degrees(_WAY.theta(phase * snake.WAVE) * snake.SETTLE)
    return dict(phase=phase, travel=_WAY.drift * snake.WAVE * p, yaw=0.14 * lead, roll=-0.05 * lead,
                left=_sway(p, (0.03, 1, 0.1)), up=_sway(p, (0.008, 2, 0.1)), pitch=3.0, tail=_sway(p, (6.0, 1, 0.3)))


def _plus(base, curve):
    return lambda t: base + curve(t)


def _moves(curves, t):
    return {name: curve(t) for name, curve in curves.items()}


SPITTING = dict(
    phase=_plus(SETTLED, held((0.45, -0.03), (0.66, 0.02), (1.3, 0.0))),
    alpha=_plus(snake.ALPHA, held((0.45, 0.05), (0.66, -0.03), (1.2, 0.0))),
    slack=_plus(1.0, held((0.42, 0.35), (0.56, 0.40), (0.66, -0.10), (1.0, 0.0))),
    up=held((0.42, 0.20), (0.56, 0.22), (0.66, 0.06), (0.90, 0.05), (1.45, 0.0)),
    fwd=held((0.42, -0.13), (0.56, -0.14), (0.66, 0.20), (0.73, 0.15), (0.79, 0.19), (0.84, 0.15), (0.92, 0.17),
             (1.45, 0.0)),
    pitch=held((0.42, -12.0), (0.56, -14.0), (0.66, 10.0), (0.71, 5.0), (0.77, 9.0), (0.80, 5.0), (0.86, 8.0),
               (1.10, 3.0), (1.45, 0.0)),
    yaw=held((0.40, -4.0), (0.66, 2.0), (1.2, 0.0)),
    jaw=held((0.60, 0.0), (0.67, 13.0), (0.88, 11.0), (1.02, 0.0)),
    tail=held((0.45, 18.0), (0.8, -6.0), (1.4, 0.0)))

FLINCHING = dict(
    phase=_plus(SETTLED, held((0.12, -0.02), (0.6, 0.0))), alpha=_plus(snake.ALPHA, held((0.1, 0.05), (0.6, 0.0))),
    fwd=held((0.08, -0.10), (0.22, -0.08), (0.6, 0.0)), up=held((0.08, 0.05), (0.25, 0.03), (0.6, 0.0)),
    pitch=held((0.08, -16.0), (0.25, -8.0), (0.6, 0.0)), yaw=held((0.10, 16.0), (0.30, 8.0), (0.6, 0.0)),
    roll=held((0.10, -8.0), (0.6, 0.0)), jaw=held((0.06, 6.0), (0.3, 0.0)), tail=held((0.15, -20.0), (0.6, 0.0)),
    travel=held((0.15, -0.05), (0.6, -0.06)))

DYING = dict(
    phase=_plus(SETTLED, held((0.4, -0.03), (1.2, 0.08), (1.8, 0.10))),
    alpha=_plus(snake.ALPHA, held((0.35, 0.06), (0.9, -0.20), (1.6, -0.45))),
    slack=_plus(1.0, held((0.3, 0.2), (1.0, -0.2))),
    up=held((0.30, 0.14), (0.55, 0.05), (0.95, -0.30), (1.15, -0.345)),
    fwd=held((0.30, -0.10), (0.60, 0.0), (1.0, 0.18), (1.2, 0.22)),
    left=held((0.60, 0.0), (1.0, 0.10), (1.2, 0.12)),
    roll=held((0.30, -10.0), (0.60, 10.0), (1.0, 70.0), (1.2, 84.0)),
    pitch=held((0.30, -24.0), (0.60, -10.0), (1.0, 18.0), (1.2, 12.0)),
    yaw=held((0.30, -18.0), (0.70, 8.0), (1.1, 24.0), (1.4, 22.0)),
    jaw=held((0.25, 14.0), (0.60, 10.0), (1.0, 6.0), (1.3, 9.0)),
    tail=held((0.40, 30.0), (0.80, -25.0), (1.3, 15.0), (1.8, 0.0)),
    bend=held((0.50, 10.0), (1.0, -12.0), (1.6, -6.0)))

MOVES = {"Spit": (lambda t: _moves(SPITTING, t), 1.5, SPIT), "Flinch": (lambda t: _moves(FLINCHING, t), 0.6, {}),
         "Death": (lambda t: _moves(DYING, t), 2.4, {})}
SNAKE = Kind("folio_snake", {"Idle": (idle, 120), "Slither": (slither, 30)}, MOVES,
             {"rear": _moves(SPITTING, 0.5), "lunge": _moves(SPITTING, 0.7)})
