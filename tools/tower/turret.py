"""What every tower's turret has, whatever engine it carries: the turntable in the deck's toothed ring with the
pinion that walks it round, the pennant in the hall's crimson, and a small clock that ticks while the engine waits.
The turntable and the pennant ride on the bone `turret`; the clock's plate on the bone it is given, its wheels on
`escape` and `balance`, which `tick` turns.
"""
import numpy as np
from sculpt import gen, works as W
from sculpt.sdf import V
from sculpt.gen import Frame
from sculpt.carve import part
from .trestle import DECK, RING
from .joinery import UP, BACK, LEFT, hung, turned, rod, stud, band, plate, made

TABLE = RING[0] - 0.015                        # the turntable's radius
TOP = DECK + 0.105                             # and its top, which an engine stands on
BEAT = 115.0, 12.0                             # degrees the clock's balance swings each way, and its escape wheel steps at a tick


def table(n):
    flat = Frame(V(0, 0, 0))
    out = [part("turntable", "wood_dark", gen.lathe([(DECK + 0.004, 0.0), (DECK + 0.004, TABLE - 0.030), (DECK + 0.034, TABLE),
                                                     (DECK + 0.090, TABLE), (TOP, TABLE - 0.030), (TOP, 0.0)], n(40)), flat, sharp=20.0),
           band("turntable_hoop", "brass", flat, DECK + 0.046, DECK + 0.080, TABLE, 0.006, n(40))]
    for k in range(10):
        a = 2 * np.pi * (k + 0.5) / 10
        out.append(stud("turntable_stud_%d" % k, "brass", V((TABLE - 0.055) * np.cos(a), (TABLE - 0.055) * np.sin(a), DECK + 0.104), UP, 0.014, n(6)))

    bore, ring_tip, ring_teeth = RING              # the pinion that walks the deck's ring, out on its arm
    teeth = 6
    pinion_tip = teeth * ring_tip / ring_teeth
    reach = W.pitch_radius(ring_teeth, ring_tip) + W.pitch_radius(teeth, pinion_tip)
    way = V(np.cos(np.radians(150)), np.sin(np.radians(150)), 0)
    out.append(made("walker", "brass", W.wheel(teeth, pinion_tip, 0.032, back=True), Frame(way * reach + UP * (DECK + 0.002), UP, LEFT)))
    arm = W.bar((way * (TABLE - 0.08))[:2], (way * reach)[:2], 0.060, 0.034, n(5))
    out.append(plate("walker_arm", "steel", arm, DECK + 0.040, DECK + 0.052, flat))
    out.append(stud("walker_cap", "brass", way * reach + UP * (DECK + 0.052), UP, 0.022, n(8)))
    return hung("turret", out)


def pennant(n, foot):
    """The pennant on its staff, which stands at `foot`; it streams back."""
    staff = lambda length: [(0.0, 0.019), (0.05, 0.019), (0.07, 0.014), (length - 0.16, 0.012), (length - 0.15, 0.020),
                            (length - 0.13, 0.020), (length - 0.12, 0.010), (length - 0.09, 0.022), (length, 0.0)]
    out = [turned("staff", "wood_dark", foot, foot + UP * 1.78, staff, n(8)),
           band("staff_socket", "brass", Frame(foot, UP, LEFT), -0.004, 0.035, 0.019, 0.007, n(8))]
    long, high, top = 0.62, 0.17, 1.58
    t, s = np.meshgrid(np.linspace(0, 1, n(12)), np.linspace(-1, 1, 5), indexing="ij")
    cloth = foot + BACK * 0.012 + np.stack([0.045 * np.sin(2.9 * np.pi * t) * t, long * t * (0.76 + 0.24 * np.abs(s)),
                                           top - high + high * s * (1 - 0.30 * t) - 0.13 * t * t], axis=-1)
    out.append(part("pennant", "pennant", gen.patch(cloth + LEFT * 0.003, cloth - LEFT * 0.003), Frame(V(0, 0, 0))))
    return hung("turret", out)


def clock(n, face, escape, balance, bone, size=1.0):
    """A small clock on a plate lying in the plane of `face`, on `bone`: an escape wheel at (0, escape) of the
    face and the balance that lets it tick round at (0, balance), each turning about the face's z."""
    at = lambda x, y, z: face.w(np.array((x, y, z)) * size)
    stood = lambda x, y, z: Frame(at(x, y, z), face.dir((0, 0, 1)), face.dir((1, 0, 0)))
    out = hung(bone, [plate("clock_plate", "brass", W.bar(V(0, escape - 0.022) * size, V(0, balance + 0.025) * size, 0.044 * size, 0.046 * size, n(5)),
                            0.0, 0.004 * size, face),
                      plate("clock_bridge", "steel", W.bar(V(-0.043, balance) * size, V(0.043, balance) * size, 0.007 * size, 0.007 * size, 3),
                            0.031 * size, 0.034 * size, face)])
    for sx in (1, -1):
        out += hung(bone, [rod("clock_pillar_%d" % sx, "brass", at(sx * 0.043, balance, 0.004), at(sx * 0.043, balance, 0.032), 0.0045 * size, n(6))])
    out += hung("escape", [made("escape", "steel", W.wheel(15, 0.028 * size, 0.004 * size, kind="clock", lean=0.3, spokes=4, back=True),
                                stood(0, escape, 0.010)),
                           made("escape_cap", "brass", W.stud(0.006 * size, 0.004 * size), stood(0, escape, 0.014))])
    rim = stood(0, balance, 0.018)
    ring = [(-0.003, 0.030), (0.0, 0.034), (0.003, 0.030), (0.0, 0.026)]
    out += hung("balance", [part("balance", "brass", gen.lathe_ring([(z * size, r * size) for z, r in ring], n(16)), rim),
                            plate("balance_arm", "brass", W.bar(V(-0.028, 0) * size, V(0.028, 0) * size, 0.004 * size, 0.004 * size, 3),
                                  -0.0015 * size, 0.0015 * size, rim),
                            made("balance_spring", "steel", W.spiral(0.005 * size, 0.019 * size, 4, 0.0016 * size, -0.007 * size, n(10), back=True), rim),
                            rod("balance_staff", "steel", at(0, balance, 0.006), at(0, balance, 0.028), 0.003 * size, n(5))])
    return out


def tick(beats):
    """The balance's swing and the escape wheel's turn, in degrees, `beats` swings of the balance after a clip
    began. A whole number of beats leaves the clock looking as it began."""
    ticks = 2.0 * beats
    done = np.floor(ticks)
    return BEAT[0] * np.sin(2 * np.pi * beats), BEAT[1] * (done + min(1.0, 4.0 * (ticks - done)))
