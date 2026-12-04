"""The Folio snake as it is drawn: a serpent three times the grinner's height long under the head of a grown woman.
Her face is pale and grave: black eyes under arched brows, a straight nose, closed lips. Her dark hair is drawn back
over where her ears would be into a knot. Her pale skin runs on unbroken down her whole body, which is thickest a
third of the way back and tapers to a fine tail. Her head is built a woman's size and grown SIZE times.

A point's colour is flat paint and its alpha the number of its part, and its UV metres round and along its form, as
tools/folio/figure.py has them for the grinner.

Its rig: `root` at the origin, which the clips' travel moves; a chain of LINKS bones along the body, body_00 under
her head to the tail's tip, which branches at BASE, the links ahead of it pointing to her head and those behind it to
the tail, so that a bone turned in Godot carries only what lies beyond it from the middle; `head`, on the top of
the neck, carrying `jaw` and `mouth`, from whose lips her needles fly along its y.

At rest the body lies straight back along +Y from a neck that rises in a J to her head, upright and facing -Y.
carried() poses it from a clip's controls, all 0 at rest unless named below:

- the body lies on a path whose heading swings `alpha` radians (ALPHA) either way of straight ahead once every WAVE
  metres, with `phase` waves of it slid forward past the root; `settle` (SETTLE) is the share of that swing it keeps
  where it leaves the ground, rising to all of it a little way back; `tail` degrees curl the tail to her left and
  `bend` degrees the whole body, more the farther back;
- the top of her neck stands `fwd`, `left` and `up` metres from where it rests above the root's path, and the neck
  rises to it from the ground in a smooth curve of its own length, the fuller for `slack`;
- her head turns `yaw` degrees to her left, `pitch` down and `roll` onto her left side, and her jaw drops `jaw`;
- `travel` moves the root ahead.
"""
import numpy as np
from .form import Form, srgb
from .rigging import rx, ry, rz, shift, about

X, Y, Z = np.eye(3)
AHEAD = -Y
PARTS = ("skin", "lip", "eye", "hair", "maw")


def _paint(colour, part):
    return np.append(srgb(colour), 0.45 + 0.038 * PARTS.index(part))


PAL = dict(skin=_paint((0.82, 0.76, 0.77), "skin"), socket=_paint((0.75, 0.68, 0.71), "skin"),
           lid=_paint((0.62, 0.52, 0.56), "skin"), lash=_paint((0.10, 0.08, 0.10), "eye"),
           eye=_paint((0.04, 0.04, 0.07), "eye"), lip=_paint((0.60, 0.42, 0.45), "lip"),
           maw=_paint((0.18, 0.08, 0.12), "maw"), hair=_paint((0.16, 0.13, 0.13), "hair"),
           streak=_paint((0.22, 0.18, 0.17), "hair"), brow=_paint((0.19, 0.15, 0.14), "hair"),
           parting=_paint((0.42, 0.36, 0.37), "skin"))

# Each detail level: the head's sides and the metres between its rings, the body's, and how many of the small
# things it keeps: at 1 her brows and the parting of her hair, at 2 the lash line too.
DETAIL = [(28, 0.010, 14, 0.022, 2), (18, 0.018, 10, 0.045, 1), (12, 0.030, 8, 0.090, 0), (8, 0.050, 6, 0.150, 0)]
LEVELS = len(DETAIL)


def _unit(v):
    return np.asarray(v, dtype=np.float64) / np.linalg.norm(v)


def _ease(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3.0 - 2.0 * x)


# ---------------------------------------------------------------- the body

LONG = 3.55                 # from the top of the neck, inside her head, to the tip of the tail
LINKS = 48
U = np.linspace(0.0, LONG, LINKS + 1)             # each joint's way along the body
BASE = 20                                         # the joint the chain branches from, a third of the way back
NAMES = ["body_%02d" % k for k in range(LINKS)]
# The body's radius along it, and the belly's flattened share of it.
GIRTH = np.array([(0.0, 0.040), (0.04, 0.046), (0.14, 0.047), (0.30, 0.054), (0.55, 0.066), (0.90, 0.078),
                  (1.30, 0.085), (1.90, 0.085), (2.40, 0.077), (2.80, 0.062), (3.10, 0.045), (3.33, 0.027),
                  (3.47, 0.013), (3.55, 0.0)])
FLAT = 0.8


def girth(u):
    return np.interp(u, GIRTH[:, 0], GIRTH[:, 1])


# ---------------------------------------------------------------- the head

# Her head stands with its axis at HEAD_AT, the bottom of her chin, at rest. Level rings of its skin from the chin
# to the crown: (height, middle, (across, behind, ahead)) about that axis, as figure.py's SKULL has the grinner's.
# Built a woman's size, it is then grown SIZE times about the top of her neck, to carry across the field.
HEAD_AT = np.array((0.0, -0.46, 0.35))
SIZE = 1.12
SKULL = [(0.000, -0.059, 0.0), (0.006, -0.054, (0.018, 0.0125, 0.0125)), (0.014, -0.039, (0.031, 0.029, 0.029)),
         (0.026, -0.0215, (0.043, 0.0425, 0.0425)), (0.036, -0.0145, (0.050, 0.0525, 0.0525)),
         (0.050, -0.008, (0.056, 0.060, 0.060)), (0.064, -0.002, (0.061, 0.067, 0.067)),
         (0.085, 0.006, (0.066, 0.076, 0.076)), (0.105, 0.0125, (0.069, 0.0805, 0.0805)),
         (0.122, 0.0115, (0.071, 0.0855, 0.0855)), (0.145, 0.011, (0.073, 0.085, 0.085)),
         (0.168, 0.0105, (0.071, 0.0795, 0.0795)), (0.188, 0.009, (0.064, 0.069, 0.069)),
         (0.204, 0.008, (0.053, 0.054, 0.054)), (0.216, 0.006, (0.037, 0.036, 0.036)),
         (0.223, 0.0035, (0.019, 0.0185, 0.0185)), (0.226, 0.003, 0.0)]
CROWN = HEAD_AT[2] + SKULL[-1][0]
PIVOT = HEAD_AT + (0.0, 0.012, 0.070)            # where her head turns on her neck: the neck's top
HINGE = HEAD_AT + (0.0, 0.024, 0.066)            # where her jaw turns
CHIN = HEAD_AT + (0.0, -0.062, 0.006)
MOUTH_Z = HEAD_AT[2] + 0.043                      # the parting of her lips
LIPS = HEAD_AT + (0.0, -0.073, 0.043)
EYE = (0.032, HEAD_AT[2] + 0.105)                # across and height of her left eye's middle
NECKWARD = _unit((0.0, -0.28, 1.0))               # the way her neck runs up into her head
HELD = {"head": 1.0}


def grown(p):
    """Where a point of her head as built lies once it is grown."""
    return PIVOT + SIZE * (np.asarray(p, dtype=np.float64) - PIVOT)


# ---------------------------------------------------------------- laying the body

def _ahead(theta):
    """The level way `theta` radians to the left of straight ahead."""
    theta = np.asarray(theta, dtype=np.float64)
    return np.stack([np.sin(theta), -np.cos(theta), np.zeros_like(theta)], -1)


def _hermite(p0, t0, p1, t1, n):
    s = np.linspace(0.0, 1.0, n)[:, None]
    return (2 * s ** 3 - 3 * s ** 2 + 1) * p0 + (s ** 3 - 2 * s ** 2 + s) * t0 + (-2 * s ** 3 + 3 * s ** 2) * p1 \
        + (s ** 3 - s ** 2) * t1


def _along(points, arc, d):
    return np.stack([np.interp(d, arc, points[:, i]) for i in range(3)], -1)


def lay(lead, heading, top, top_way, slack, theta):
    """A body that leaves the ground at `lead` (x, y) heading `heading` radians and rises from there in a smooth
    curve to the top of its neck, `top`, running up into the head along `top_way`; behind the lead it lies on the
    ground, heading theta(u, u_lead) radians at u metres along it. Returns its joints, how far along the body it
    leaves the ground, and its middle line: metres along it and where they lie, a centimetre or so apart."""
    u_lead = 0.5
    for _ in range(3):
        start = np.array((lead[0], lead[1], FLAT * girth(u_lead)))
        chord = np.linalg.norm(top - start)
        neck = _hermite(start, _ahead(heading) * chord * slack, top, top_way * chord, 240)
        arc = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(neck, axis=0), axis=1))])
        u_lead = arc[-1]
    us = np.append(np.arange(u_lead, LONG, 0.01), LONG)
    th = theta(us, u_lead)
    ground = np.concatenate([[start[:2]], start[:2] - np.cumsum(_ahead(0.5 * (th[1:] + th[:-1]))[:, :2]
                                                               * np.diff(us)[:, None], axis=0)])
    line_u = np.concatenate([u_lead - arc[::-1], us[1:]])
    line = np.concatenate([neck[::-1], np.column_stack([ground[1:], FLAT * girth(us[1:])])])
    return _along(line, line_u, U), u_lead, (line_u, line)


def _turned(v, axis, angle):
    k = _unit(axis)
    return v * np.cos(angle) + np.cross(k, v) * np.sin(angle) + k * np.dot(k, v) * (1.0 - np.cos(angle))


def frames(joints, u_lead, back):
    """Each link's frame, 4x4: across to its left, along toward the tail, its back, and its middle. On the ground a
    link's back is up; up the neck each is carried from the one below by the least turn, and the neck twists evenly
    from the ground so that its top's back is the back of her head, `back`."""
    run = joints[1:] - joints[:-1]
    run /= np.linalg.norm(run, axis=1)[:, None]
    middles = 0.5 * (U[1:] + U[:-1])
    up = np.zeros_like(run)
    lowest = LINKS - 1
    for k in range(LINKS - 1, -1, -1):
        if middles[k] >= u_lead:
            up[k] = _unit(Z - np.dot(Z, run[k]) * run[k])
            lowest = k
        else:
            axis = np.cross(run[k + 1], run[k])
            sine = np.linalg.norm(axis)
            up[k] = _unit(_turned(up[k + 1], axis, np.arctan2(sine, np.dot(run[k + 1], run[k]))) if sine > 1e-9
                          else up[k + 1])
            up[k] = _unit(up[k] - np.dot(up[k], run[k]) * run[k])
    want = _unit(back - np.dot(back, run[0]) * run[0])
    twist = np.arctan2(np.dot(np.cross(up[0], want), run[0]), np.dot(up[0], want))
    for k in range(lowest):
        up[k] = _turned(up[k], run[k], twist * (lowest - k) / lowest)
    out = np.tile(np.eye(4), (LINKS, 1, 1))
    out[:, :3, 0] = np.cross(run, up)
    out[:, :3, 1] = run
    out[:, :3, 2] = up
    out[:, :3, 3] = 0.5 * (joints[1:] + joints[:-1])
    return out


# At rest: the body leaves the ground a little behind her head and lies straight back.
REST, REST_LEAD, REST_LINE = lay((0.0, PIVOT[1] + 0.21), 0.0, PIVOT, NECKWARD, 1.0,
                                 lambda us, u_lead: np.zeros_like(us))
REST_FRAMES = frames(REST, REST_LEAD, Y)
REST_INVERSE = np.linalg.inv(REST_FRAMES)


# ---------------------------------------------------------------- posing

WAVE = 2.13                 # metres of path to a whole swing of its heading, either way and back
ALPHA = 1.9                 # radians the path's heading swings: the body spans about a third of its length
SETTLE = 0.6
TOP_UP = 0.37               # the neck's top, as it rests: how high, and how far ahead of where the body leaves
TOP_AHEAD = 0.20            # the ground on the path's average
LEAD_AHEAD = 0.40           # how far ahead of the root the body leaves the ground, on average


class Path:
    """The ground path: its heading swings `alpha` radians either way once every WAVE metres. Where it runs is
    measured from its middle, less how far it gets ahead with each wave (`drift`, a share of its length), so that
    it repeats."""

    def __init__(self, alpha):
        s = np.linspace(0.0, WAVE, 2049)
        self.alpha = alpha
        th = self.theta(s)
        ds = np.diff(s)
        ahead = np.concatenate([[0.0], np.cumsum(0.5 * (np.cos(th[1:]) + np.cos(th[:-1])) * ds)])
        left = np.concatenate([[0.0], np.cumsum(0.5 * (np.sin(th[1:]) + np.sin(th[:-1])) * ds)])
        self.drift = ahead[-1] / WAVE
        self.s = s
        self.ahead = ahead - self.drift * s
        self.ahead -= self.ahead.mean()
        self.left = left - left.mean()

    def theta(self, sigma):
        return self.alpha * np.sin(2.0 * np.pi * np.asarray(sigma) / WAVE)

    def at(self, sigma):
        """Where the path runs at `sigma` metres along it: (ahead, left), less its drift."""
        s = sigma % WAVE
        return np.interp(s, self.s, self.ahead), np.interp(s, self.s, self.left)


_paths = {}


def path(alpha):
    key = round(float(alpha), 4)
    if key not in _paths:
        _paths[key] = Path(key)
    return _paths[key]


def pose(c):
    """The joints of the pose of controls `c`, as the root has them, how far along the body it leaves the ground,
    and her head's turn."""
    g = lambda name, default=0.0: c.get(name, default)
    way = path(g("alpha", ALPHA))
    sigma = g("phase") * WAVE
    ahead, left = way.at(sigma)
    lead = (left, -(LEAD_AHEAD + ahead))
    settle, tail, bend = g("settle", SETTLE), np.radians(g("tail")), np.radians(g("bend"))

    def theta(us, u_lead):
        back = us - u_lead
        swing = settle + (1.0 - settle) * _ease(back / 0.7)
        return way.theta(sigma - back) * swing + tail * _ease((us - LONG + 0.8) / 0.8) ** 2 + bend * us / LONG

    turn = rz(g("yaw")) @ ry(g("roll")) @ rx(g("pitch"))
    top = np.array((g("left"), -(LEAD_AHEAD + TOP_AHEAD + g("fwd")), TOP_UP + g("up")))
    joints, u_lead, _ = lay(lead, way.theta(sigma) * settle, top, turn[:3, :3] @ NECKWARD, g("slack", 1.0), theta)
    return joints, u_lead, turn


def carried(c):
    """Where every bone is carried from rest in the pose of controls `c`: bone -> 4x4."""
    joints, u_lead, turn = pose(c)
    root = shift((0.0, -c.get("travel", 0.0), 0.0))
    links = root @ frames(joints, u_lead, turn[:3, :3] @ Y) @ REST_INVERSE
    out = {name: links[k] for k, name in enumerate(NAMES)}
    out["root"] = root
    out["head"] = out["mouth"] = root @ shift(joints[0]) @ turn @ shift(-PIVOT)
    out["jaw"] = out["head"] @ about(grown(HINGE), rx(c.get("jaw", 0.0)))
    return out


# bone -> (parent, head, tail), parents first
BONES = {"root": (None, np.zeros(3), np.array((0.0, 0.0, 0.12)))}
for _k in range(BASE, LINKS):
    BONES[NAMES[_k]] = ("root" if _k == BASE else NAMES[_k - 1], REST[_k], REST[_k + 1])
for _k in range(BASE - 1, -1, -1):
    BONES[NAMES[_k]] = ("root" if _k == BASE - 1 else NAMES[_k + 1], REST[_k + 1], REST[_k])
BONES["head"] = (NAMES[0], PIVOT, PIVOT + NECKWARD * 0.16 * SIZE)
BONES["jaw"] = ("head", grown(HINGE), grown(CHIN))
BONES["mouth"] = ("head", grown(LIPS), grown(LIPS) + AHEAD * 0.05)


def flesh():
    """For the missiles that lodge in her (scripts/hurtbox.gd): each bone's flesh, how far it runs along the bone
    and its radius."""
    out = {name: [float(U[k + 1] - U[k]), float(girth(0.5 * (U[k] + U[k + 1])) + 0.015)] for k, name in enumerate(NAMES)}
    out["head"] = [0.15 * SIZE, 0.09 * SIZE]
    return out


# What a blow that does not make her flinch jolts, as scripts/enemy.gd's `jolted`: her neck and head; and the bone
# missiles aim at, the link that keeps nearest the root as she moves.
JOLTED = dict({NAMES[k]: 0.1 for k in range(6)}, head=0.3)
AIMED = NAMES[16]


# ---------------------------------------------------------------- holds

# Where each bone holds the body most: her head a little way up inside it, each link at its middle.
_MIDDLES = np.concatenate([[-0.06], 0.5 * (U[1:] + U[:-1])])
_HOLDERS = ["head"] + NAMES


def hold(u):
    k = int(np.searchsorted(_MIDDLES, u))
    if k == 0:
        return dict(HELD)
    if k >= len(_MIDDLES):
        return {_HOLDERS[-1]: 1.0}
    f = (u - _MIDDLES[k - 1]) / (_MIDDLES[k] - _MIDDLES[k - 1])
    return {bone: w for bone, w in ((_HOLDERS[k - 1], 1.0 - f), (_HOLDERS[k], f)) if w > 1e-4}


def jawed(p):
    """The share of a point of her face that goes with her jaw: below her lips' parting, ahead of the hinge."""
    q = p - HEAD_AT
    return float(_ease((MOUTH_Z - p[2]) / 0.008) * _ease((0.02 - q[1]) / 0.025))


# ---------------------------------------------------------------- forms

def _rest_at(u):
    """Where the body's middle lies at rest `u` metres along it, inside her head where u is less than 0."""
    if u <= 0.0:
        return PIVOT - NECKWARD * u
    return _along(REST_LINE[1], REST_LINE[0], u)


def _body(form, sides, step):
    us = np.concatenate([[-0.035, -0.02], np.arange(0.0, LONG, 0.02), [LONG]])
    stations = []
    for u in us:
        r = girth(max(u, 0.0)) if u >= 0.0 else girth(0.0) * np.sqrt(max(1.0 + u / 0.035, 0.0))
        stations.append((_rest_at(u), (r, r * FLAT, r) if r > 0.0 else 0.0, hold(u)))
    form.tube(stations, PAL["skin"], sides, step)


def _almond(wide, up, down, n, tilt=0.0, phase=0.5):
    """(across, up) at n points round an almond, from its outer corner over the top, its outer corner raised
    `tilt` radians."""
    a = 2.0 * np.pi * (np.arange(n) + phase) / n
    s = np.sin(a)
    x, z = wide * np.cos(a), np.where(s > 0.0, up, down) * s
    return np.stack([x * np.cos(tilt) - z * np.sin(tilt), x * np.sin(tilt) + z * np.cos(tilt)], axis=1)


def _eyes(side, head, n, lash):
    """Black from lid to lid, in sockets a shade darker, the upper lid inked dark."""
    on = lambda shape, lifted: [head.front(EYE[0] + x, EYE[1] + z, lifted) for x, z in shape]
    tilt = np.radians(4.0)
    lid = _almond(0.0156, 0.0070, 0.0060, n, tilt)
    rim = lambda t, turn, where: PAL["socket"] if t < 1.0 else (PAL["lash"] if lash and turn < 0.5 else PAL["lid"])
    side.loft([on(_almond(0.0210, 0.0124, 0.0102, n, tilt), 0.0006), on(_almond(0.0173, 0.0088, 0.0074, n, tilt), 0.0009),
               on(lid, 0.0011)], rim, [HELD] * 3, inside=PIVOT)
    side.loft([on(lid, 0.0015), on(lid * 0.55, 0.0021), head.front(EYE[0], EYE[1], 0.0024)], PAL["eye"], [HELD] * 3,
              flat=(X, Z), inside=PIVOT)


def _brow(side, head):
    """A fine arch above the eye, highest two thirds of the way out."""
    xs = np.linspace(0.013, 0.052, 9)
    f = (xs - xs[0]) / (xs[-1] - xs[0])
    middle = EYE[1] + 0.017 + 0.007 * np.sin(np.pi * np.minimum(f / 1.3, 1.0)) ** 0.8 - 0.004 * f
    half = 0.0019 * (1.0 - 0.6 * f)
    side.strip([head.front(x, z + h, 0.0012) for x, z, h in zip(xs, middle, half)],
               [head.front(x, z - h, 0.0012) for x, z, h in zip(xs, middle, half)], PAL["brow"], HELD, PIVOT)


def _nose(form, head, sides, step):
    """Straight and narrow, from between her eyes to a small tip over neat nostrils."""
    on = lambda z, ahead: head.front(0.0, HEAD_AT[2] + z, 0.0) + AHEAD * ahead
    form.tube([(on(0.112, -0.003), 0.0, HELD), (on(0.102, 0.001), (0.0044, 0.0036), HELD),
               (on(0.090, 0.004), (0.0052, 0.0042), HELD), (on(0.079, 0.0075), (0.0064, 0.0052), HELD),
               (on(0.0725, 0.0070), (0.0086, 0.0050), HELD), (on(0.0675, 0.0025), (0.0078, 0.0038), HELD),
               (on(0.0655, -0.001), 0.0, HELD)], PAL["skin"], sides, step * 0.4)


def _mouth(form, head, points):
    """Closed lips, no wider than her nostrils' span twice, the upper bowed, the lower fuller, the corners drawn a
    little down; between them a dark line that opens as her jaw drops."""
    half = 0.022
    xs = np.linspace(-half, half, points)
    f = np.abs(xs) / half
    parting = MOUTH_Z - 0.0012 * f ** 2
    upper = parting + 0.0062 * (1.0 - f ** 2) ** 0.6 - 0.0012 * np.exp(-(xs / 0.004) ** 2) + 0.0008 * f
    lower = parting - 0.0082 * (1.0 - f ** 2) ** 0.7
    gap = 0.0006 * (1.0 - f ** 2)
    rows = [upper, parting + gap, parting - gap, lower]
    lifted = 0.0012 + 0.0022 * (1.0 - f ** 2)
    lines = [[head.front(x, z, l) for x, z, l in zip(xs, row, lifted)] for row in rows]
    shares = (1.0 - f ** 2) ** 0.5
    holds = [[dict(HELD)] * points] * 2 + [[{"head": 1.0 - s, "jaw": s} if s > 0.02 else dict(HELD) for s in shares]] * 2
    first = len(form.pts)
    form.sheet(lines, [PAL["lip"], PAL["maw"], PAL["lip"]], dict(HELD), PIVOT)
    for row, held in enumerate(holds):
        for k, hold_ in enumerate(held):
            form.holds[first + row * points + k] = hold_
    return range(first, len(form.pts))


def _hairline(turn):
    """How high her hair's edge runs round her head: across her brow, down over her temples and where her ears
    would be, to the nape."""
    front = np.cos(2.0 * np.pi * (turn - 0.75))
    return HEAD_AT[2] + np.interp(front, (-1.0, -0.5, 0.0, 0.35, 0.6, 0.85, 1.0),
                                  (0.050, 0.060, 0.090, 0.115, 0.150, 0.170, 0.180))


def _hair(form, head, sides, fine):
    """Drawn back from a parting into a knot at the back of her head, combed in fine streaks."""
    fs = (0.0, 0.12, 0.28, 0.46, 0.64, 0.80, 0.92)
    turns = (np.arange(sides) + 0.5) / sides
    rings = []
    for f in fs:
        lifted = 0.0016 + 0.0062 * min(f / 0.3, 1.0)
        rings.append([head.at(t, _hairline(t) + (CROWN - 0.0005 - _hairline(t)) * (1.0 - (1.0 - f) ** 1.4), lifted)
                      for t in turns])
    rings.append(np.array((0.0, head.ring(CROWN)[0], CROWN + 0.0078)))
    streaked = lambda t, turn, where: PAL["streak"] if np.sin(2.0 * np.pi * turn * 5.0 + 0.4) \
        + 0.7 * np.sin(2.0 * np.pi * turn * 12.0 + 1.9) > 1.05 else PAL["hair"]
    form.loft(rings, streaked, [HELD] * len(rings), inside=PIVOT)
    if fine:
        zs = np.linspace(_hairline(0.75) + 0.002, CROWN - 0.004, 8)
        line = [head.front(0.0, z, 0.0082 if z > _hairline(0.75) + 0.015 else 0.0016 + 0.0062 * (z - zs[0]) / 0.015)
                for z in zs]
        form.strip([p + X * 0.0016 for p in line], [p - X * 0.0016 for p in line], PAL["parting"], HELD, PIVOT)
    knot = HEAD_AT + (0.0, 0.0, 0.150)
    back = head.ring(knot[2])
    y0 = back[0] + back[1][1]
    form.tube([(knot + Y * (y0 - 0.006 - knot[1]), (0.018, 0.016, 0.018), HELD),
               (knot + Y * (y0 + 0.006 - knot[1]), (0.030, 0.026, 0.028), HELD),
               (knot + Y * (y0 + 0.022 - knot[1]), (0.033, 0.028, 0.030), HELD),
               (knot + Y * (y0 + 0.037 - knot[1]), (0.026, 0.022, 0.024), HELD),
               (knot + Y * (y0 + 0.046 - knot[1]), 0.0, HELD)], PAL["hair"], max(6, sides // 2), 0.008, across=X)


def _head(form, side, sides, step, fine):
    head = form.stack([(HEAD_AT[2] + z, HEAD_AT[1] + m, r, HELD) for z, m, r in SKULL], PAL["skin"], sides, step)
    _hair(form, head, sides, fine)
    _eyes(side, head, (8, 10, 14)[fine], fine > 1)
    if fine:
        _brow(side, head)
    _nose(form, head, max(4, sides // 4), step)
    return _mouth(form, head, (7, 11, 15)[fine])


def build(level):
    """Every form of the snake at a detail level, 0 the finest."""
    head_sides, head_step, sides, step, fine = DETAIL[level]
    figure, side = Form(), Form()
    lips = _head(figure, side, head_sides, head_step, fine)
    figure.add(side)
    figure.add(side.mirrored())
    for k, (p, held) in enumerate(zip(figure.pts, figure.holds)):
        if held == HELD and k not in lips:
            share = jawed(p)
            if share > 0.02:
                figure.holds[k] = {"head": 1.0 - share, "jaw": share} if share < 0.98 else {"jaw": 1.0}
    figure.pts = [grown(p) for p in figure.pts]
    _body(figure, sides, step)
    return figure
