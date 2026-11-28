"""The lobber tower's skeleton. Its pieces are rigid, each riding whole on one bone, but for the sling's thongs,
which hang down its three bones, and the springs, wound between `arm`, `spring` and the turret.

The game turns `turret` about the upright to aim, and turns `cradle`, which carries only the dial, about the axle
by as much as the lob differs from the one `muzzle` rests at: bombs leave from `muzzle`'s head along its y. The
clips move the rest: `key` and `shaft` in the trestle; the `arm` with its wheels, the `spring`s and the `fly`; the
`catch`; the sling's bones; the `bomb` in its cup and the `stack` of them on the rail; and the clock's `escape`
wheel and `balance`.
"""
from sculpt import rig as R
from sculpt.sdf import V
from . import trestle as T, sling as S
from .joinery import UP, FWD, LEFT

P = S.PIVOT
_FACE, _SIZE = S.CLOCK
_LOB = S.spoke(S.LOFT)
BONES = [
    ("root", None, V(0, 0, 0), V(0, 0, 0.3)),
    ("key", "root", V(0, 0, T.BARREL), V(0, 0.25, T.BARREL)),
    ("shaft", "root", T.SHAFT + UP * 1.0, T.SHAFT + UP * 1.3),
    ("turret", "root", V(0, 0, T.DECK), V(0, 0, T.DECK + 0.3)),
    ("cradle", "turret", P, P + FWD * 0.3),
    ("muzzle", "cradle", P + S.MUZZLE, P + S.MUZZLE + _LOB * 0.2),
    ("arm", "turret", P, P + S.spoke(S.COCKED, 0.4)),
    ("spring", "turret", P, P + UP * 0.1),
    ("fly", "turret", P + S.FLY, P + S.FLY + LEFT * 0.1),
    ("catch", "turret", P + S.LATCH + LEFT * 0.066, P + S.LATCH + LEFT * 0.066 + S.spoke(S.COCKED - 90.0, 0.08)),
] + [("sling_%d" % (k + 1), "sling_%d" % k if k else "arm", P + S.TIP - UP * S.LINK * k, P + S.TIP - UP * S.LINK * (k + 1)) for k in range(S.LINKS)] + [
    ("bomb", "turret", P + S.HUNG, P + S.HUNG + UP * 0.1),
    ("stack", "turret", P + S.slot(1), P + S.slot(1) + UP * 0.1),
    ("escape", "turret", _FACE.w(V(0, S.ESCAPE, 0.010) * _SIZE), _FACE.w(V(0, S.ESCAPE, 0.040) * _SIZE)),
    ("balance", "turret", _FACE.w(V(0, S.BALANCE, 0.018) * _SIZE), _FACE.w(V(0, S.BALANCE, 0.048) * _SIZE)),
]
NAMES = [bone[0] for bone in BONES]


def armature(name):
    return R.armature(name, BONES)
