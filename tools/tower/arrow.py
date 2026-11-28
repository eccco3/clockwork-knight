"""The arbalest's arrow: a short bolt with a square steel head and three crimson vanes.

`bolt` carves the ones that lie in the magazine. `flight` is the one the game draws by the hundred, loosed, flying
and stuck (scripts/arrows.gd): seventeen triangles, coloured at its points, its tip at its origin and its shaft
running back along +Y, so that in the game it points along +Z.
"""
import bpy
import numpy as np
from sculpt import bl, gen
from sculpt.sdf import V
from sculpt.gen import Frame
from sculpt.carve import part
from .joinery import UP, BACK, LEFT, plate

LENGTH = 0.52
SHAFT = 0.0085                                 # the shaft's radius
HEAD = 0.062, 0.0135                           # the head's length and its greatest radius
VANE = 0.100, 0.024                            # a vane's length and height
WOOD, STEEL, CRIMSON = (0.50, 0.33, 0.17), (0.50, 0.51, 0.54), (0.45, 0.04, 0.035)
FAT = 1.15                                     # how much thicker the flying one is drawn, to show at a distance


def _vane(k, r, axis):
    """The k-th vane of an arrow on `axis`, whose z runs from its tip to its tail: the way it stands out, and its
    outline, along the arrow from the tip and out from its middle."""
    a = 2 * np.pi * k / 3
    long, high = VANE
    start = LENGTH - long - 0.012
    return axis.dir((np.cos(a), np.sin(a), 0.0)), [(start, r), (start + 0.022, r + high), (start + long - 0.012, r + high), (start + long, r)]


def bolt(name, tip, n, tail=BACK):
    """A bolt with its head at `tip` and its tail the way `tail` points: by default it lies as the tower faces."""
    axis = Frame(np.asarray(tip, dtype=np.float64), tail, UP if abs(tail[2]) < 0.9 else LEFT)
    back = axis.dir((0, 0, 1))
    long, wide = HEAD
    out = [part(name + "_head", "steel", gen.lathe([(0.0, 0.0), (0.72 * long, wide), (long, SHAFT)], 4, phase=0.5), axis, sharp=15.0),
           part(name + "_shaft", "wood", gen.lathe([(long - 0.004, SHAFT), (LENGTH, SHAFT)], n(6)), axis)]
    for k in range(3):
        stands, outline = _vane(k, SHAFT - 0.001, axis)
        out.append(plate("%s_vane_%d" % (name, k), "fletch", outline, -0.001, 0.001, Frame(axis.o, np.cross(back, stands), back)))
    return out


def flight(name):
    """The flying arrow as an object of its own."""
    r, (long, wide) = SHAFT * FAT, HEAD
    ring = lambda rad, y: [(rad * np.sin(a), y, rad * np.cos(a)) for a in 2 * np.pi * np.arange(3) / 3]
    v = [(0.0, 0.0, 0.0)] + ring(wide * FAT, 0.8 * long)                    # the head: 0, 1..3
    faces = [(0, (k + 1) % 3 + 1, k + 1) for k in range(3)] + [(1, 2, 3)]
    colour = [STEEL] * 4
    v += ring(r, 0.8 * long) + ring(r, LENGTH)                              # the shaft: 4..6, 7..9
    faces += [(4 + k, 4 + (k + 1) % 3, 7 + (k + 1) % 3, 7 + k) for k in range(3)] + [(7, 8, 9)]
    colour += [WOOD] * 6
    for k in range(3):
        out, outline = _vane(k, r, Frame(V(0, 0, 0), BACK, UP))
        at = len(v)
        v += [tuple(BACK * along + out * high) for along, high in outline]
        faces.append((at, at + 1, at + 2, at + 3))
        colour += [CRIMSON] * 4
    ob = bl.to_object(name, np.array(v), faces, colors=np.array(colour))
    paint = bpy.data.materials.new(name)        # its colours straight into the base colour, which the exporter then keeps
    paint.use_nodes = True
    points = paint.node_tree.nodes.new("ShaderNodeVertexColor")
    points.layer_name = "Col"
    paint.node_tree.links.new(points.outputs["Color"], paint.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
    ob.data.materials.append(paint)
    return ob
