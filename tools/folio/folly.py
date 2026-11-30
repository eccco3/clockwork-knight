"""The Folio towers' folly, which both kinds stand their tops on: a stone base with lighter quoins at its corners, an
arched door at the front and slits in the other three faces, under a jettied storey framed in dark timber, its
panels plastered cream, a window in each face, and a boarded floor `DECK` metres up. tools/folio/belvedere.py and
derrick.py put the arrow tower's and the lobber's tops on it.

Each paint below is an sRGB colour and its part's number: the lens inks a line wherever two parts meet, so the
timbers stand out from the plaster, each quoin from the wall and each course of the roof from the next. Timbers
stand a little proud of the plaster, each kind of member by a different few millimetres, so none lies in another's
face. `lod` is the detail level, 0 the finest: the coarser levels keep every member a figure is known by and drop
what no longer shows at their distance.

Points are metres in Blender's space: +X the tower's left, -Y the way it faces, +Z up, the ground at z = 0.
"""
import numpy as np
from .carpentry import paint, X, Y, Z

# paints: (sRGB colour, part)
STONE = (0.79, 0.76, 0.69), 0
QUOIN = (0.89, 0.86, 0.78), 1
PLINTH = (0.63, 0.61, 0.57), 1
PLASTER = (0.94, 0.90, 0.79), 2
TIMBER = (0.42, 0.31, 0.24), 3
ROOF = (0.31, 0.43, 0.68), 4
ROOF_COURSE = (0.31, 0.43, 0.68), 5
CAP = (0.20, 0.27, 0.48), 6
DARK = (0.22, 0.26, 0.40), 7
DOOR = (0.52, 0.38, 0.27), 8
BRASS = (0.84, 0.68, 0.33), 9
IRON = (0.36, 0.38, 0.47), 10
FLOOR = (0.69, 0.56, 0.41), 11
WOOD = (0.80, 0.67, 0.48), 12
RED = (0.70, 0.34, 0.27), 4
BLUE = (0.30, 0.40, 0.64), 8
CORD = (0.88, 0.82, 0.68), 0
LEATHER = (0.50, 0.38, 0.30), 6
ELIXIR = (0.72, 0.92, 0.55), 2

DECK = 2.50                                    # the floor's top
STONE_HALF, PLINTH_HALF = 0.72, 0.79           # the stone storey's half width, and its plinth's
STOREY = 0.16, 1.22                            # where the stone storey begins and ends
SILL = 0.845, 1.22, 1.32                       # the jetty's sill: half width, bottom, top
WALL = 0.80                                    # the plaster's face
HEAD = 0.845, 2.38                             # the head beam: half width, bottom
FLOOR_HALF = 0.88
POST = 0.70, 0.83                              # a corner post's faces from the middle
RAIL = 1.83, 1.91                              # the middle rail
STUD = 0.23, 0.31                              # a stud's edges either side of the middle
LIGHT = 0.15, 1.99, 2.29                       # a window's half width, sill and head
PROUD = {"post": 0.830, "stud": 0.827, "frame": 0.828, "rail": 0.824, "brace": 0.821, "cross": 0.818, "pane": 0.806}
FACES = ((-Y, X), (X, Y), (Y, -X), (-X, -Y))   # each face's outward way and the way across it, left to right seen from without


def p(spec, glow=False):
    """The paint of a (colour, part) spec; a paint already made passes through."""
    if isinstance(spec, np.ndarray):
        return spec
    colour, part = spec
    return paint(colour, part, glow)


def course_parts(spec, k):
    """Every other course of a wall or roof as another part, so the lens draws the joints between them."""
    colour, part = spec
    return paint(colour, part if k % 2 == 0 else (part + 6) % 13)


def on_face(out, way, d, u, z):
    """The point `u` across face `out` (whose way across is `way`), `z` up, `d` from the middle."""
    return out * d + way * u + Z * z


def face_box(w, out, way, u0, u1, z0, z1, d0, d1, spec, hold, skip=()):
    """A block lying in a face, from u0 to u1 across it, z0 to z1 up and d0 to d1 out from the middle."""
    lo = on_face(out, way, d0, u0, z0)
    hi = on_face(out, way, d1, u1, z1)
    centre = 0.5 * (lo + hi)
    half = np.abs(np.array([(hi - lo) @ way, (hi - lo) @ out, (hi - lo) @ Z])) * 0.5
    w.block(centre, (way, out, Z), half, p(spec), hold, skip=skip)


def face_beam(w, out, way, a, b, depth, size, spec, hold):
    """A timber in a face from (u, z) `a` to `b`, standing `depth` out from the middle, size across and deep."""
    d = depth - 0.5 * size[1]
    w.beam(on_face(out, way, d, *a), on_face(out, way, d, *b), size, p(spec), hold, face=out)


def stone(w, lod, hold):
    # the plinth, sunk into whatever ground it stands on, and its sloping weathering
    w.box((-PLINTH_HALF, -PLINTH_HALF, -0.35), (PLINTH_HALF, PLINTH_HALF, 0.10), p(PLINTH), hold, skip=((2, -1), (2, 1)))
    lo, hi = PLINTH_HALF, STONE_HALF
    for out, way in FACES:
        w.flat([on_face(out, way, lo, -lo, 0.10), on_face(out, way, lo, lo, 0.10), on_face(out, way, hi, hi, STOREY[0]),
                on_face(out, way, hi, -hi, STOREY[0])], p(PLINTH), hold, way, out + Z)
    # the walls
    for out, way in FACES:
        w.flat([on_face(out, way, hi, -hi, STOREY[0]), on_face(out, way, hi, hi, STOREY[0]), on_face(out, way, hi, hi, STOREY[1]),
                on_face(out, way, hi, -hi, STOREY[1])], p(STONE), hold, way, out)
    # quoins, long and short in turn up each corner
    courses = 6 if lod < 3 else 0
    step = (STOREY[1] - STOREY[0]) / max(courses, 1)
    for k in range(courses):
        z0, z1 = STOREY[0] + k * step + 0.004, STOREY[0] + (k + 1) * step - 0.004
        for sx in (-1.0, 1.0):
            for sy in (-1.0, 1.0):
                a, b = (0.30, 0.17) if (k + (sx * sy > 0)) % 2 else (0.17, 0.30)
                x0, x1 = sorted((sx * (hi - b), sx * (hi + 0.014)))
                y0, y1 = sorted((sy * (hi - a), sy * (hi + 0.014)))
                w.box((x0, y0, z0), (x1, y1, z1), course_parts(QUOIN, k), hold, skip=((2, -1),) if k == 0 else ())
    # the door: planks in a round-headed arch of voussoirs on jamb stones, under strap hinges
    out, way = FACES[0]
    r, spring = 0.25, 0.78
    sides = 14 if lod == 0 else 8 if lod < 3 else 4
    arch = [(r * np.cos(a), spring + r * np.sin(a)) for a in np.linspace(0.0, np.pi, sides + 1)]
    outline = [(-r, STOREY[0]), (r, STOREY[0])] + arch
    w.board(outline, on_face(out, way, hi, 0.0, 0.0), way, Z, 0.0, 0.009, p(DOOR), hold, back=False)
    if lod < 2:
        for z in (0.36, 0.66):
            face_box(w, out, way, -0.22, 0.05, z, z + 0.035, hi + 0.009, hi + 0.014, IRON, hold)
        face_box(w, out, way, 0.12, 0.16, 0.50, 0.54, hi + 0.009, hi + 0.020, IRON, hold)
    if lod < 3:
        stones = 7 if lod < 2 else 5
        for k in range(stones):
            a0, a1 = np.pi * k / stones + 0.012, np.pi * (k + 1) / stones - 0.012
            ring = [((r + 0.005) * np.cos(a), spring + (r + 0.005) * np.sin(a)) for a in np.linspace(a0, a1, 3)]
            ring += [((r + 0.12) * np.cos(a), spring + (r + 0.12) * np.sin(a)) for a in np.linspace(a1, a0, 3)]
            w.board(ring, on_face(out, way, hi, 0.0, 0.0), way, Z, 0.0, 0.018, course_parts(QUOIN, k), hold, back=False)
        for k, (z0, z1) in enumerate(((STOREY[0], 0.40), (0.40, 0.60), (0.60, spring))):
            wide = 0.12 if k % 2 == 0 else 0.08
            for s in (-1.0, 1.0):
                u0, u1 = sorted((s * (r + 0.005), s * (r + 0.005 + wide)))
                face_box(w, out, way, u0, u1, z0 + 0.004, z1 - 0.004, hi, hi + 0.018, course_parts(QUOIN, k + 1), hold)
    # a slit in each other face, with a lintel and a sill
    for out, way in FACES[1:]:
        face_box(w, out, way, -0.035, 0.035, 0.52, 0.86, hi, hi + 0.004, DARK, hold)
        if lod < 3:
            face_box(w, out, way, -0.10, 0.10, 0.86, 0.93, hi, hi + 0.016, QUOIN, hold)
            face_box(w, out, way, -0.08, 0.08, 0.47, 0.52, hi, hi + 0.022, QUOIN, hold)


def storey(w, lod, hold):
    """The jettied storey: joists out over the stone, the sill, plaster, the frame of timbers and the floor."""
    if lod < 2:
        for out, way in FACES:
            for u in (-0.56, -0.28, 0.0, 0.28, 0.56):
                face_box(w, out, way, u - 0.035, u + 0.035, 1.15, SILL[1], STONE_HALF - 0.02, SILL[0] - 0.02, TIMBER, hold,
                         skip=((2, 1),))
    half, z0, z1 = SILL
    w.box((-half, -half, z0), (half, half, z1), p(TIMBER), hold)
    for out, way in FACES:
        w.flat([on_face(out, way, WALL, -WALL, z1), on_face(out, way, WALL, WALL, z1), on_face(out, way, WALL, WALL, HEAD[1]),
                on_face(out, way, WALL, -WALL, HEAD[1])], p(PLASTER), hold, way, out)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            x0, x1 = sorted((sx * POST[0], sx * POST[1]))
            y0, y1 = sorted((sy * POST[0], sy * POST[1]))
            w.box((x0, y0, z1), (x1, y1, HEAD[1]), p(TIMBER), hold, skip=((2, -1), (2, 1)))
    inner = POST[0]
    for out, way in FACES:
        d = PROUD
        face_box(w, out, way, -inner, inner, RAIL[0], RAIL[1], WALL - 0.01, d["rail"], TIMBER, hold, skip=((0, -1), (0, 1)))
        if lod < 3:
            for s in (-1.0, 1.0):
                u0, u1 = sorted((s * STUD[0], s * STUD[1]))
                face_box(w, out, way, u0, u1, z1, HEAD[1], WALL - 0.01, d["stud"], TIMBER, hold, skip=((2, -1), (2, 1)))
        if lod < 2:
            for s in (-1.0, 1.0):
                face_beam(w, out, way, (s * (inner - 0.035), z1 + 0.035), (s * (STUD[1] + 0.035), RAIL[0] - 0.035), d["brace"],
                          (0.075, 0.03), TIMBER, hold)
                face_beam(w, out, way, (s * (inner - 0.035), HEAD[1] - 0.035), (s * (STUD[1] + 0.035), RAIL[1] + 0.035), d["brace"],
                          (0.075, 0.03), TIMBER, hold)
            for s, depth in ((1.0, d["brace"]), (-1.0, d["cross"])):
                face_beam(w, out, way, (-s * (STUD[0] - 0.03), z1 + 0.03), (s * (STUD[0] - 0.03), RAIL[0] - 0.03), depth,
                          (0.065, 0.03), TIMBER, hold)
        # a window: a dark light in a frame, crossed by a mullion and a transom
        lw, ls, lh = LIGHT
        face_box(w, out, way, -lw, lw, ls, lh, WALL, d["pane"], DARK, hold, skip=((1, -1),))
        if lod < 3:
            face_box(w, out, way, -lw - 0.045, lw + 0.045, ls - 0.035, ls, WALL - 0.01, d["frame"] + 0.006, TIMBER, hold)
            face_box(w, out, way, -lw - 0.03, lw + 0.03, lh, lh + 0.03, WALL - 0.01, d["frame"], TIMBER, hold)
            for s in (-1.0, 1.0):
                u0, u1 = sorted((s * lw, s * (lw + 0.03)))
                face_box(w, out, way, u0, u1, ls, lh, WALL - 0.01, d["frame"], TIMBER, hold, skip=((2, -1), (2, 1)))
        if lod < 2:
            face_box(w, out, way, -0.012, 0.012, ls, lh, WALL, d["pane"] + 0.008, TIMBER, hold, skip=((2, -1), (2, 1)))
            face_box(w, out, way, -lw, lw, 2.165, 2.19, WALL, d["pane"] + 0.006, TIMBER, hold, skip=((0, -1), (0, 1)))
    half, z0 = HEAD
    w.box((-half, -half, z0), (half, half, DECK - 0.04), p(TIMBER), hold, skip=((2, 1),))
    w.box((-FLOOR_HALF, -FLOOR_HALF, DECK - 0.04), (FLOOR_HALF, FLOOR_HALF, DECK), p(FLOOR), hold)


def build(w, lod, hold):
    stone(w, lod, hold)
    storey(w, lod, hold)


def shadow(w, hold):
    """The folly as its shadow needs it: the base, the jetty and the floor."""
    w.box((-STONE_HALF, -STONE_HALF, -0.1), (STONE_HALF, STONE_HALF, SILL[1]), p(STONE), hold, skip=((2, -1),))
    w.box((-WALL - 0.03, -WALL - 0.03, SILL[1]), (WALL + 0.03, WALL + 0.03, DECK - 0.04), p(PLASTER), hold)
    w.box((-FLOOR_HALF, -FLOOR_HALF, DECK - 0.04), (FLOOR_HALF, FLOOR_HALF, DECK), p(FLOOR), hold)
