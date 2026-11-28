"""The arrow tower's skeleton. Its pieces are rigid, each riding whole on one bone, but for the bow's leaves, which
bend over a limb's two bones, and the string, stretched between the limbs' tips and the bone `string` at its middle.

The game turns `turret` about the upright and tips `cradle` about the trunnion to aim, and looses along the y of
`muzzle`, from its head. The clips move the rest: `key` and `shaft` in the trestle; the crank `wheel`s, the `rod`s
and the `fly`; the magazine on `slide` and the ready `bolt` in it; the `limb`s, their `tip`s and the `string`; and
the `escape` wheel and `balance` on the butt.
"""
from sculpt import rig as R
from sculpt.sdf import V
from . import trestle as T, arbalest as A
from .joinery import UP, FWD, LEFT

P = A.PIVOT
_PIN, _LUG = A.lug(0.0)
BONES = list(R.both_sides([
    ("root", None, V(0, 0, 0), V(0, 0, 0.3)),
    ("key", "root", V(0, 0, T.BARREL), V(0, 0.25, T.BARREL)),
    ("shaft", "root", T.SHAFT + UP * 1.0, T.SHAFT + UP * 1.3),
    ("turret", "root", V(0, 0, T.DECK), V(0, 0, T.DECK + 0.3)),
    ("cradle", "turret", P, P + FWD * 0.3),
    ("muzzle", "cradle", P + A.MUZZLE, P + A.MUZZLE + FWD * 0.2),
    ("wheel", "cradle", P, P + LEFT * 0.12),
    ("rod", "cradle", P + V(0, *_PIN), P + V(0, *_LUG)),
    ("slide", "cradle", P + V(0, -0.40, A.MAGAZINE[3]), P + V(0, -0.60, A.MAGAZINE[3])),
    ("bolt", "slide", P + V(0, -0.44, A.BOLT_Z), P + V(0, -0.64, A.BOLT_Z)),
    ("string", "cradle", P + V(0, A.BRACE, A.STRING_Z), P + V(0, A.BRACE + 0.1, A.STRING_Z)),
    ("limb_l", "cradle", P + A.hinge(0), P + A.hinge(1)),
    ("tip_l", "limb_l", P + A.hinge(1), P + A.limb(1.0)),
    ("fly", "cradle", P + V(0, A.FLY_Y, 0), P + V(0.1, A.FLY_Y, 0)),
    ("escape", "cradle", P + A.ESCAPE, P + A.ESCAPE + UP * 0.03),
    ("balance", "cradle", P + A.BALANCE, P + A.BALANCE + UP * 0.03),
]))
NAMES = [bone[0] for bone in BONES]


def armature(name):
    return R.armature(name, BONES)
