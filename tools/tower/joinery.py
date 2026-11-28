"""What the towers' parts are made with: timbers turned between two points, rods, bands, studs, plates cut to an
outline or to an arc, and leaves of spring steel. Everything is a carved piece (sculpt/carve.py).

World frame as the figures': +X the tower's left, -Y the way it faces at rest, +Z up, metres, the ground at z = 0.
"""
import numpy as np
from sculpt import gen, works as W
from sculpt.sdf import V
from sculpt.gen import Frame
from sculpt.carve import part

UP, FWD, BACK, LEFT = V(0, 0, 1), V(0, -1, 0), V(0, 1, 0), V(1, 0, 0)


def hung(bone, pieces):
    """The pieces, all riding on `bone`."""
    for pc in pieces:
        pc["bone"] = bone
    return pieces


def along(a, b, hint=None):
    """A frame at `a` whose z runs to `b`, and how far that is."""
    a, b = np.asarray(a, dtype=np.float64), np.asarray(b, dtype=np.float64)
    way = b - a
    if hint is None:
        hint = LEFT if abs(way[0]) < 0.9 * np.linalg.norm(way) else UP
    return Frame(a, way, hint), float(np.linalg.norm(way))


def turned(name, mat, a, b, profile, segs, mirror=False, **finish):
    """A piece turned on the line from a to b: profile(length) gives its (distance from a, radius) points."""
    frame, length = along(a, b)
    return part(name, mat, gen.lathe(profile(length), segs), frame, mirror, **finish)


def rod(name, mat, a, b, r, segs, mirror=False):
    return turned(name, mat, a, b, lambda length: [(0.0, r), (length, r)], segs, mirror)


def stud(name, mat, at, toward, size, segs, mirror=False):
    """A domed head standing out from `at` the way `toward` points."""
    return part(name, mat, gen.dome(size, size * 0.55, segs, 2), Frame(np.asarray(at, dtype=np.float64), toward), mirror)


def band(name, mat, frame, z0, z1, r, proud, segs, mirror=False, **oval):
    """A hoop round the frame's z from z0 to z1, standing `proud` of the radius r it binds."""
    lip = min(0.25 * (z1 - z0), proud)
    section = [(z0, r - proud), (z0, r + proud - lip), (z0 + lip, r + proud), (z1 - lip, r + proud), (z1, r + proud - lip),
               (z1, r - proud)]
    return part(name, mat, gen.lathe_ring(section, segs, **oval), frame, mirror)


def block(name, mat, centre, half, mirror=False, frame=None):
    """A square-cut block, its sides along the axes of `frame` or of the world."""
    frame = frame or Frame(V(0, 0, 0))
    v, q = gen.box(half)
    return part(name, mat, (v + np.asarray(centre, dtype=np.float64), q), frame, mirror, sharp=20.0)


def side_on(x):
    """The frame of a plate standing at `x` in the plane the tower faces along: its (x, y) are the world's
    (y, z), and its z runs to the tower's left."""
    return Frame(V(x, 0, 0), LEFT, BACK)


def plate(name, mat, outline, z0, z1, frame, mirror=False):
    """A flat plate cut to a convex outline in the frame's plane, from z0 to z1, with both faces."""
    v, q, n = W.slab(outline, min(z0, z1), max(z0, z1), back=True)
    return dict(name=name, mat=mat, v=frame.w(v), q=q, n=frame.dir(n), grain=frame, mirror=mirror)


def arc_plate(name, mat, inner, outer, a0, a1, steps, z0, z1, frame, mirror=False, teeth=0.0):
    """A flat plate that is part of a ring about the frame's z, from the angle a0 to a1 (degrees from the frame's
    x toward its y) and from z0 to z1. `teeth` cuts every other step of its outer edge that deep."""
    a = np.radians(np.linspace(a0, a1, steps + 1))
    out = outer - teeth * (np.arange(steps + 1) % 2)
    rim = lambda r, z: np.column_stack([r * np.cos(a), r * np.sin(a), np.full(len(a), z)])
    spoke = np.column_stack([np.cos(a), np.sin(a), np.zeros(len(a))])
    s = W.Solid()
    s.band(rim(inner, z1), rim(out, z1), [(0, 0, 1)] * len(a))
    s.band(rim(inner, z0), rim(out, z0), [(0, 0, -1)] * len(a))
    s.band(rim(out, z0), rim(out, z1), spoke)
    s.band(rim(inner, z0), rim(inner, z1), -spoke)
    for k in (0, -1):
        side = np.cross((0, 0, 1), spoke[k]) * (-1 if k == 0 else 1)
        s.flat([rim(inner, z0)[k], rim(out, z0)[k], rim(out, z1)[k], rim(inner, z1)[k]], side)
    v, q, n = s.made()
    return dict(name=name, mat=mat, v=frame.w(v), q=q, n=frame.dir(n), grain=frame, mirror=mirror)


def leaf(name, mat, line, across, width, thick, frame, mirror=False, **finish):
    """A leaf of a spring: a strip along the points of `line`, `width` wide the way `across` points and `thick`
    through, each a number or one a point. Its broad faces shade as one curve; its edges stay crisp."""
    line = np.asarray(line, dtype=np.float64)
    across = np.asarray(across, dtype=np.float64)
    count = len(line)
    width, thick = np.broadcast_to(width, count), np.broadcast_to(thick, count)
    tang = np.gradient(line, axis=0)
    tang /= np.linalg.norm(tang, axis=1)[:, None]
    out = np.cross(tang, across)
    out /= np.linalg.norm(out, axis=1)[:, None]
    corner = lambda sw, st: line + 0.5 * sw * width[:, None] * across + 0.5 * st * thick[:, None] * out
    s = W.Solid()
    s.band(corner(-1, 1), corner(1, 1), out)
    s.band(corner(-1, -1), corner(1, -1), -out)
    s.band(corner(1, -1), corner(1, 1), np.tile(across, (count, 1)))
    s.band(corner(-1, -1), corner(-1, 1), np.tile(-across, (count, 1)))
    for k, way in ((0, -tang[0]), (-1, tang[-1])):
        s.flat([corner(-1, -1)[k], corner(1, -1)[k], corner(1, 1)[k], corner(-1, 1)[k]], way)
    v, q, n = s.made()
    return dict(name=name, mat=mat, v=frame.w(v), q=q, n=frame.dir(n), grain=frame, mirror=mirror, **finish)


def made(name, mat, solid, frame, mirror=False):
    """A piece of clockwork from sculpt/works.py, placed in `frame`."""
    return W.solid(name, mat, solid, frame, mirror)
