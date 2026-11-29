extends RefCounted
## The anime takes' towers facing +Z, at the old footprint (some 2.4 m across) and deck height: a scaffold
## gantry of pipe, planks and tarpaulin for the plain, lived-in take, and a black iron spire on four talons
## under a star deck for the sharp one. Either is passed to the cel stage's figures() as its tower builder.

const Blockout := preload("res://dev/styles/paper_ink_kit/blockout.gd")
const Towers := preload("res://dev/styles/cel/towers.gd")

const DECK := Towers.DECK


static func _chain(b: Blockout, pts: Array[Vector3], r0: float, r1: float, col: Color) -> void:
	for i in pts.size() - 1:
		b.limb(pts[i], pts[i + 1], lerpf(r0, r1, i / float(pts.size() - 1)),
			lerpf(r0, r1, (i + 1) / float(pts.size() - 1)), col)


## Builders' scaffold: four pipe standards, ledgers and braces, a plank deck with toe boards, a tarpaulin
## lashed down the back, a ladder and a work lamp. The arrow tower shelters its crossbow under a tin roof; the
## lobber swings flasks from a derrick beside a crate of them.
static func gantry(b: Blockout, pal: Dictionary, lobber: bool) -> void:
	var w := 1.1
	var top := DECK + (1.05 if lobber else 1.95)
	for side in 4:
		var rot := Basis(Vector3.UP, PI * 0.5 * side)
		b.tube(rot * Vector3(w, -0.25, w), rot * Vector3(w, top, w), 0.04, 0.04, pal.iron, 8)
		b.box(rot * Vector3(w, 0.0, w), Vector3(0.24, 0.04, 0.24), pal.oak)
		for y: float in [0.55, 1.45, 2.32]:
			b.tube(rot * Vector3(-w - 0.15, y, w), rot * Vector3(w + 0.15, y, w), 0.032, 0.032, pal.iron, 8)
		for bay in 2:
			var lean := 1.0 if (bay + side) % 2 == 0 else -1.0
			b.tube(rot * Vector3(-w * lean, 0.55 + bay * 0.9, w + 0.05), rot * Vector3(w * lean, 1.45 + bay * 0.87, w + 0.05),
				0.026, 0.026, pal.iron, 6)
		for y: float in [0.55, 1.45, 2.32]:
			b.tube(rot * Vector3(w, y - 0.06, w), rot * Vector3(w, y + 0.06, w), 0.06, 0.06, pal.brass, 8)
		if side != 0:
			for y: float in [DECK + 0.5, DECK + 1.0]:
				b.tube(rot * Vector3(-w, y, w), rot * Vector3(w, y, w), 0.028, 0.028, pal.iron, 8)
			b.box(rot * Vector3(0, DECK + 0.09, w - 0.03), Vector3(2.3, 0.18, 0.03), pal.oak, rot)
	for k in 6:
		b.box(Vector3(lerpf(-1.04, 1.04, k / 5.0), DECK - 0.03, 0), Vector3(0.38, 0.05, 2.5), pal.oak if k % 2 == 0 else pal.wood)
	b.box(Vector3(0, DECK - 0.1, w + 0.08), Vector3(2.3, 0.14, 0.03), pal.red)
	b.box(Vector3(0.02, 1.42, -w - 0.07), Vector3(2.05, 1.8, 0.02), pal.roof, Basis(Vector3.RIGHT, 0.03))
	b.box(Vector3(-w - 0.07, DECK + 0.55, -0.25), Vector3(0.02, 0.95, 1.5), pal.roof, Basis(Vector3.BACK, 0.04))
	for s: float in [-0.2, 0.2]:
		b.tube(Vector3(w + 0.12, -0.2, 0.3 + s), Vector3(w + 0.06, DECK + 0.9, 0.3 + s), 0.022, 0.022, pal.steel, 6)
	for k in 9:
		var y := 0.15 + k * 0.3
		b.tube(Vector3(w + 0.118 - y * 0.02, y, 0.1), Vector3(w + 0.118 - y * 0.02, y, 0.5), 0.016, 0.016, pal.steel, 6)
	var lamp := Vector3(-w, top + 0.02, w)
	b.tube(lamp, lamp + Vector3(0.12, 0.3, 0.12), 0.025, 0.025, pal.iron, 6)
	b.box(lamp + Vector3(0.2, 0.34, 0.2), Vector3(0.3, 0.2, 0.14), pal.dark, Basis(Vector3.UP, PI * 0.25) * Basis(Vector3.RIGHT, 0.4))
	b.flat = 1.0
	b.box(lamp + Vector3(0.24, 0.31, 0.24), Vector3(0.24, 0.14, 0.1), pal.lantern, Basis(Vector3.UP, PI * 0.25) * Basis(Vector3.RIGHT, 0.4))
	b.flat = 0.0
	if lobber:
		Towers.derrick(b, pal, Vector3(0, DECK, -0.25), 1.15)
		b.box(Vector3(0.6, DECK + 0.2, 0.65), Vector3(0.7, 0.4, 0.5), pal.oak, Basis(Vector3.UP, 0.2))
		for k in 3:
			Towers.flask(b, pal, Vector3(0.38 + k * 0.22, DECK + 0.46, 0.62 + k * 0.04), 0.1)
		b.tube(Vector3(-0.65, DECK, 0.55), Vector3(-0.65, DECK + 0.62, 0.55), 0.2, 0.2, pal.copper, 12)
	else:
		b.box(Vector3(0, top + 0.08, -0.05), Vector3(2.7, 0.04, 2.75), pal.steel, Basis(Vector3.RIGHT, 0.09))
		for k in 7:
			b.box(Vector3(lerpf(-1.25, 1.25, k / 6.0), top + 0.115, -0.05), Vector3(0.07, 0.035, 2.75), pal.steel,
				Basis(Vector3.RIGHT, 0.09))
		Towers.crossbow(b, pal, Vector3(0, DECK + 0.72, 0.2), DECK, 1.0)
		b.box(Vector3(-0.55, DECK + 0.16, -0.55), Vector3(0.5, 0.32, 0.4), pal.oak)


## A spire of black iron: four talons that grip the hill, pinch to a waist and flare under an eight-pointed
## deck, a lit slit up the shaft, lanterns under the points and long banners down two sides. The arrow tower
## frames its crossbow between two horns; the lobber hangs its flask from one tall hook.
static func spire(b: Blockout, pal: Dictionary, lobber: bool) -> void:
	for k in 4:
		var a := TAU * (k + 0.5) / 4.0
		var out := Vector3(sin(a), 0, cos(a))
		var leg: Array[Vector3] = []
		for i in 9:
			var t := i / 8.0
			var r := lerpf(1.42, 0.24, sin(minf(t / 0.62, 1.0) * PI * 0.5)) + maxf(t - 0.62, 0.0) / 0.38 * 0.66
			leg.append(out * r + Vector3(0, lerpf(-0.25, DECK - 0.1, t), 0))
		_chain(b, leg, 0.05, 0.11, pal.iron)
		b.tube(leg[1], out * 1.75 + Vector3(0, -0.05, 0), 0.07, 0.0, pal.iron, 4)
		var side := out.cross(Vector3.UP)
		b.plate(Transform3D(Basis(out, Vector3.UP, side), leg[3]), PackedVector2Array([Vector2(0, -0.45), Vector2(0.62, 0.55),
			Vector2(-0.05, 0.75)]), 0.03, pal.iron)
	b.tube(Vector3(0, 0.5, 0), Vector3(0, DECK - 0.1, 0), 0.2, 0.3, pal.iron, 4)
	b.tube(Vector3(0, 1.35, 0), Vector3(0, 1.47, 0), 0.36, 0.36, pal.plaster, 8)
	b.flat = 1.0
	b.tube(Vector3(0, 1.75, 0), Vector3(0, 1.85, 0), 0.31, 0.32, pal.lantern, 8)
	b.flat = 0.0
	var lying := Basis(Vector3.RIGHT, PI * 0.5)
	b.plate(Transform3D(lying, Vector3(0, DECK - 0.11, 0)), Blockout.star(1.62, 1.0, 8, PI / 8.0), 0.1, pal.iron)
	b.plate(Transform3D(lying, Vector3(0, DECK - 0.03, 0)), Blockout.star(1.3, 0.98, 8, PI / 8.0), 0.06, pal.plaster)
	for k in 8:
		var a := TAU * k / 8.0 + PI / 8.0
		var tip := Vector3(sin(a), 0, cos(a)) * 1.5 + Vector3(0, DECK - 0.16, 0)
		if k % 2 == 0:
			b.limb(tip, tip - Vector3(0, 0.32, 0), 0.01, 0.01, pal.dark)
			b.flat = 1.0
			b.ball(tip - Vector3(0, 0.44, 0), Vector3(0.09, 0.14, 0.09), pal.lantern)
			b.flat = 0.0
			b.tube(tip - Vector3(0, 0.34, 0), tip - Vector3(0, 0.28, 0), 0.1, 0.02, pal.iron, 6)
	for s: float in [-1.0, 1.0]:
		b.card(Vector3(s * 1.02, DECK - 0.95, 0), Vector3(s, 0, 0), PackedVector2Array([Vector2(-0.2, 0.8), Vector2(0.2, 0.8),
			Vector2(0.2, -0.6), Vector2(0, -0.95), Vector2(-0.2, -0.6)]), 0.012, pal.red)
		b.card(Vector3(s * 1.035, DECK - 0.75, 0), Vector3(s, 0, 0), Blockout.star(0.13, 0.05, 4), 0.012, pal.plaster)
	if lobber:
		var hook: Array[Vector3] = []
		for i in 11:
			var t := i / 10.0
			var bend := maxf(t - 0.55, 0.0) / 0.45
			hook.append(Vector3(0, DECK + 2.75 * sin(minf(t / 0.8, 1.0) * PI * 0.5) - bend * bend * 0.55,
				-0.6 + t * 0.35 + bend * 1.15))
		_chain(b, hook, 0.12, 0.025, pal.iron)
		b.tube(hook[7], hook[7] + Vector3(0, 0.75, -0.25), 0.05, 0.0, pal.iron, 4)
		b.tube(hook[4], hook[4] + Vector3(0, 0.1, -0.7), 0.06, 0.0, pal.iron, 4)
		b.tube(hook[3] - Vector3(0, 0.06, 0), hook[3] + Vector3(0, 0.06, 0), 0.16, 0.16, pal.plaster, 8)
		var tip := hook[10]
		b.limb(tip, tip - Vector3(0, 0.5, 0), 0.01, 0.01, pal.rope)
		Towers.flask(b, pal, tip - Vector3(0, 0.66, 0), 0.16)
		for k in 3:
			Towers.flask(b, pal, Vector3(-0.3 + k * 0.3, DECK + 0.11, 0.55), 0.11)
	else:
		for s: float in [-1.0, 1.0]:
			var horn: Array[Vector3] = []
			for i in 9:
				var t := i / 8.0
				horn.append(Vector3(s * (0.78 + sin(t * PI) * 0.42 - t * 0.5), DECK + t * 2.6, -0.25 + t * t * 0.5))
			_chain(b, horn, 0.11, 0.012, pal.iron)
			b.tube(horn[2] - Vector3(0, 0.05, 0), horn[2] + Vector3(0, 0.05, 0), 0.14, 0.14, pal.plaster, 8)
		Towers.crossbow(b, pal, Vector3(0, DECK + 0.72, 0.15), DECK, 1.05)
		b.tube(Vector3(0, DECK, -0.7), Vector3(0, DECK + 2.1, -0.7), 0.03, 0.0, pal.iron, 4)
