"""The lobber's bomb: a round flask of glowing green elixir, collared in brass and sealed with crimson wax.

`flask` carves the ones that hang on the engine. `flight` is the one the game draws in the air (scripts/bombs.gd):
its middle at its origin and its neck up. Its points' colours tell the game's shader what they are: red is how
much of the glass shows there, and where none does, green is wax over brass.
"""
import numpy as np
from sculpt import bl, gen
from sculpt.gen import Frame
from sculpt.carve import part
from .joinery import UP, LEFT, band

GLASS = 0.075                                  # the flask's radius
COLLAR = 0.090, 0.042                          # the height above its middle of the flange it hangs by, and the flange's radius
SEAL = 0.124                                   # its top
FAT = 1.2                                      # how much bigger the flying one is drawn, to show at a distance

_NECK = [(0.066, 0.031), (0.084, 0.025), (COLLAR[0], 0.025), (COLLAR[0], COLLAR[1]), (0.098, COLLAR[1]), (0.101, 0.026), (0.103, 0.0)]
_WAX = [(0.100, 0.026), (0.108, 0.027), (0.118, 0.020), (SEAL, 0.0)]


def flask(name, at, n, up=UP, girdled=True):
    """A bomb with its middle at `at` and its neck the way `up` points, `girdled` in brass round its middle."""
    axis = Frame(np.asarray(at, dtype=np.float64), up, LEFT)
    glass = [(-GLASS, 0.0)] + gen.arc(0.0, GLASS, 180.0 - 180.0 / n(9), 24.0, n(9) - 1) + [(0.080, 0.024)]
    return [part(name, "glow", gen.lathe(glass, n(16)), axis, sharp=60.0),
            part(name + "_neck", "brass", gen.lathe(_NECK, n(10)), axis, sharp=30.0),
            part(name + "_seal", "lacquer", gen.lathe(_WAX, n(8)), axis)] \
        + [band(name + "_girdle", "brass", axis, -0.007, 0.007, GLASS - 0.003, 0.0045, n(14))] * girdled


def flight(name):
    """The flying bomb as an object of its own."""
    sides, v, colour, faces = 8, [], [], []
    rows = [(-GLASS, 0.0, 1, 0)] + [(z, r, 1, 0) for z, r in gen.arc(0.0, GLASS, 144.0, 36.0, 4)] \
        + [(0.068, 0.030, 0, 0), (COLLAR[0], 0.040, 0, 0), (0.100, 0.026, 0, 1), (SEAL, 0.0, 0, 1)]
    rings = []
    for z, r, glass, wax in rows:
        around = [0.0] if r == 0.0 else 2 * np.pi * np.arange(sides) / sides
        rings.append(range(len(v), len(v) + len(around)))
        v += [(r * FAT * np.cos(a), r * FAT * np.sin(a), z * FAT) for a in around]
        colour += [(glass, wax, 0.0)] * len(around)
    for a, b in zip(rings[:-1], rings[1:]):
        for k in range(sides):
            k1 = (k + 1) % sides
            faces.append((a[0], b[k1], b[k]) if len(a) == 1 else (a[k], a[k1], b[0]) if len(b) == 1 else (a[k], a[k1], b[k1], b[k]))
    ob = bl.to_object(name, np.array(v), faces, colors=np.array(colour, dtype=np.float64))
    bl.grain_layers(ob.data, np.array(v), 0.0)
    ob.data.materials.append(bl.painted(name))
    return ob
