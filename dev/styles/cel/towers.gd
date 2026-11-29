extends RefCounted
## The siege's towers rethought, five silhouettes facing +Z in place of the oak trestle every earlier sketch
## kept: a stone keep, a cask on legs, an iron tripod, a clockwork carousel and a half-timbered folly. Each
## keeps the gameplay size (a footprint some 2.4 m across, a deck 2.5 m up) and role: an arrow tower carries a
## repeating crossbow, a lobber something that slings flasks. Colours come from the take's palette.

const Blockout := preload("res://dev/styles/paper_ink_kit/blockout.gd")

const DECK := 2.5
const KINDS: Array[String] = ["keep", "cask", "tripod", "carousel", "folly"]


static func build(kind: String, b: Blockout, pal: Dictionary, lobber: bool) -> void:
	match kind:
		"keep": keep(b, pal, lobber)
		"cask": cask(b, pal, lobber)
		"tripod": tripod(b, pal, lobber)
		"carousel": carousel(b, pal, lobber)
		"folly": folly(b, pal, lobber)


static func _round(r: float, y: float, turn: float) -> Vector3:
	return Vector3(sin(turn) * r, y, cos(turn) * r)


static func _flat_gear(b: Blockout, at: Vector3, r: float, teeth: int, thick: float, col: Color) -> void:
	b.plate(Transform3D(Basis(Vector3.RIGHT, PI * 0.5), at), Blockout.gear(r, teeth, 0.12), thick, col)


static func _side_gear(b: Blockout, at: Vector3, r: float, teeth: int, col: Color) -> void:
	b.plate(Transform3D(Basis(Vector3.UP, PI * 0.5), at), Blockout.gear(r, teeth, 0.16), 0.04, col)


static func flask(b: Blockout, pal: Dictionary, at: Vector3, r: float) -> void:
	b.flat = 1.0
	b.ball(at, Vector3.ONE * r, pal.elixir)
	b.flat = 0.0
	b.tube(at + Vector3(0, r * 0.8, 0), at + Vector3(0, r * 1.6, 0), r * 0.34, r * 0.3, pal.rope, 8)


static func _pennant(b: Blockout, pal: Dictionary, foot: Vector3, tall: float, size := 1.0) -> void:
	b.tube(foot, foot + Vector3(0, tall, 0), 0.028, 0.018, pal.dark, 6)
	b.plate(Transform3D(Basis(Vector3.UP, 0.5), foot + Vector3(0, tall - 0.5 * size, 0)),
		Blockout.flag(0.8 * size, 0.46 * size), 0.014, pal.red)


## A repeating crossbow on a post from `foot` up to its pivot: stock, magazine, steel prod, string, a bolt
## laid ready and a crank's gear.
static func crossbow(b: Blockout, pal: Dictionary, pivot: Vector3, foot: float, s := 1.0, drop := -0.18) -> void:
	var dir := Vector3(0, drop, 1).normalized()
	var lift := dir.cross(Vector3.RIGHT).normalized()
	var held := Basis(Vector3.RIGHT, lift, dir)
	b.tube(Vector3(pivot.x, foot, pivot.z), pivot, 0.1 * s, 0.07 * s, pal.dark, 8)
	b.box(pivot + dir * 0.3 * s, Vector3(0.15, 0.13, 1.65) * s, pal.oak, held)
	b.box(pivot + dir * 0.2 * s + lift * 0.21 * s, Vector3(0.3, 0.3, 0.6) * s, pal.red, held)
	b.box(pivot + dir * 0.2 * s + lift * 0.38 * s, Vector3(0.34, 0.05, 0.64) * s, pal.brass, held)
	_side_gear(b, pivot + Vector3(0.11 * s, -0.02, -0.25 * s), 0.24 * s, 10, pal.brass)
	var nose := pivot + dir * 1.02 * s
	var last := Vector3.ZERO
	for i in 9:
		var u := lerpf(-1.0, 1.0, i / 8.0)
		var at := nose + Vector3(u * 0.95 * s, 0, 0) - dir * u * u * 0.32 * s
		if i > 0:
			var thick := 0.045 * s * (1.0 - 0.5 * maxf(absf(u), absf(u - 0.25)))
			b.limb(last, at, thick, thick, pal.steel)
		last = at
	var nut := pivot + dir * 0.0 + lift * 0.075 * s
	for side: float in [-1.0, 1.0]:
		b.limb(nose + Vector3(side * 0.95 * s, 0, 0) - dir * 0.32 * s, nut, 0.009, 0.009, pal.rope)
	b.limb(nut, nose + dir * 0.25 * s + lift * 0.075 * s, 0.016 * s, 0.016 * s, pal.rope)
	b.tube(nose + dir * 0.25 * s + lift * 0.075 * s, nose + dir * 0.45 * s + lift * 0.075 * s, 0.04 * s, 0.0, pal.steel, 6)


## A counterweight trebuchet standing at `foot`, its arm thrown up and back with a flask swinging in the sling.
static func trebuchet(b: Blockout, pal: Dictionary, foot: Vector3, s := 1.0, weight := "dark") -> void:
	var pivot := foot + Vector3(0, 1.05 * s, 0)
	for side: float in [-1.0, 1.0]:
		for lean: float in [-1.0, 1.0]:
			b.beam(foot + Vector3(side * 0.34 * s, 0, lean * 0.5 * s), pivot + Vector3(side * 0.2 * s, 0.06, 0),
				0.08 * s, 0.08 * s, pal.oak)
	b.tube(pivot - Vector3(0.3 * s, 0, 0), pivot + Vector3(0.3 * s, 0, 0), 0.04 * s, 0.04 * s, pal.steel, 8)
	var arm := Vector3(0, 0.78, -0.62).normalized()
	var long := pivot + arm * 1.45 * s
	var short := pivot - arm * 0.55 * s
	b.beam(short, long, 0.09 * s, 0.09 * s, pal.oak)
	b.box(short - Vector3(0, 0.26 * s, 0), Vector3(0.44, 0.4, 0.4) * s, pal[weight])
	b.limb(short, short - Vector3(0, 0.1 * s, 0), 0.02, 0.02, pal.rope)
	_side_gear(b, pivot + Vector3(0.26 * s, 0, 0), 0.3 * s, 12, pal.brass)
	var cup := long + Vector3(0, -0.5 * s, -0.22 * s)
	b.limb(long, cup + Vector3(0, 0.12 * s, 0), 0.01, 0.01, pal.rope)
	flask(b, pal, cup, 0.13 * s)


## A spring catapult at `foot`: a spoon held back against its coil, a flask in the bowl.
static func spoon(b: Blockout, pal: Dictionary, foot: Vector3, s := 1.0) -> void:
	b.box(foot + Vector3(0, 0.1 * s, 0), Vector3(0.6, 0.2, 1.3) * s, pal.oak)
	var pivot := foot + Vector3(0, 0.25 * s, 0.45 * s)
	var arm := Vector3(0, 0.72, -0.7).normalized()
	var tip := pivot + arm * 1.6 * s
	b.limb(pivot, tip, 0.075 * s, 0.06 * s, pal.oak)
	b.tube(tip - arm * 0.05, tip + Vector3(0, 0.2 * s, 0), 0.1 * s, 0.3 * s, pal.brass, 10)
	flask(b, pal, tip + Vector3(0, 0.3 * s, 0), 0.19 * s)
	var mid := pivot + arm * 0.75 * s
	var seat := foot + Vector3(0, 0.2 * s, -0.35 * s)
	for k in 6:
		var at := seat.lerp(mid, (k + 0.5) / 6.5)
		b.tube(at, at + (mid - seat).normalized() * 0.035 * s, 0.15 * s, 0.15 * s, pal.steel, 10)
	for side: float in [-1.0, 1.0]:
		b.limb(foot + Vector3(side * 0.34 * s, 0.1 * s, 0.5 * s), foot + Vector3(side * 0.34 * s, 1.05 * s, 0.62 * s),
			0.06 * s, 0.05 * s, pal.oak)
		b.ball(pivot + Vector3(side * 0.34 * s, 0, 0), Vector3.ONE * 0.2 * s, pal.red)
	b.limb(foot + Vector3(-0.4 * s, 1.05 * s, 0.62 * s), foot + Vector3(0.4 * s, 1.05 * s, 0.62 * s), 0.07 * s,
		0.07 * s, pal.red)


## A derrick at `foot`: a mast, a boom stayed from its head, and a flask hung ready in a rope cradle.
static func derrick(b: Blockout, pal: Dictionary, foot: Vector3, s := 1.0) -> void:
	var head := foot + Vector3(0, 2.0 * s, -0.15 * s)
	b.beam(foot, head, 0.11 * s, 0.11 * s, pal.oak)
	var heel := foot + Vector3(0, 0.45 * s, 0.06 * s)
	var tip := foot + Vector3(0, 1.75 * s, 1.35 * s)
	b.beam(heel, tip, 0.075 * s, 0.075 * s, pal.oak)
	b.limb(head, tip, 0.012, 0.012, pal.rope)
	b.limb(head, foot + Vector3(0, 0.1, -0.7 * s), 0.012, 0.012, pal.rope)
	_side_gear(b, heel + Vector3(0.09 * s, 0.25 * s, -0.1 * s), 0.26 * s, 12, pal.brass)
	b.limb(tip, tip - Vector3(0, 0.45 * s, 0), 0.01, 0.01, pal.rope)
	flask(b, pal, tip - Vector3(0, 0.6 * s, 0), 0.14 * s)
	b.ball(tip, Vector3.ONE * 0.06 * s, pal.brass)


static func _rack(b: Blockout, pal: Dictionary, at: Vector3, n: int, r := 0.1) -> void:
	for k in n:
		flask(b, pal, at + Vector3((k - (n - 1) * 0.5) * r * 2.4, r, 0), r)


## A round stone keep, battered and corbelled out to a crenellated walk: the arrow tower roofed with a tiled
## cone on posts, the lobber open to the sky round its trebuchet.
static func keep(b: Blockout, pal: Dictionary, lobber: bool) -> void:
	b.tube(Vector3(0, -0.25, 0), Vector3(0, 0.35, 0), 1.28, 1.16, pal.stone_dark)
	b.tube(Vector3(0, 0.35, 0), Vector3(0, 2.05, 0), 1.12, 0.92, pal.stone)
	b.tube(Vector3(0, 2.05, 0), Vector3(0, 2.4, 0), 0.92, 1.22, pal.stone_dark)
	b.tube(Vector3(0, 2.4, 0), Vector3(0, DECK, 0), 1.24, 1.24, pal.stone)
	for k in 8:
		var a := TAU * (k + 0.5) / 8.0
		b.box(_round(1.1, DECK + 0.2, a), Vector3(0.52, 0.42, 0.24), pal.stone, Basis(Vector3.UP, a))
	for a: float in [0.0, 2.1, 4.2]:
		b.card(_round(1.0, 1.35, a), _round(1, 0, a), Blockout.rect(0.1, 0.5), 0.1, pal.dark)
	b.card(_round(1.08, 0.5, 0.9), _round(1, 0, 0.9), PackedVector2Array([Vector2(-0.24, -0.5), Vector2(0.24, -0.5),
		Vector2(0.24, 0.12), Vector2(0.12, 0.3), Vector2(-0.12, 0.3), Vector2(-0.24, 0.12)]), 0.12, pal.oak)
	if lobber:
		trebuchet(b, pal, Vector3(0, DECK, 0), 1.15, "stone_dark")
		_pennant(b, pal, _round(0.95, DECK, 2.6), 2.0)
		_rack(b, pal, Vector3(0.45, DECK, 0.7), 3)
	else:
		for k in 4:
			var a := TAU * (k + 0.5) / 4.0
			b.beam(_round(0.92, DECK, a), _round(0.92, DECK + 1.45, a), 0.1, 0.1, pal.oak)
		b.tube(Vector3(0, DECK + 1.4, 0), Vector3(0, DECK + 1.55, 0), 1.5, 1.42, pal.oak, 12)
		b.tube(Vector3(0, DECK + 1.55, 0), Vector3(0, DECK + 2.75, 0), 1.42, 0.0, pal.roof, 12)
		b.ball(Vector3(0, DECK + 2.75, 0), Vector3.ONE * 0.09, pal.brass)
		_pennant(b, pal, Vector3(0, DECK + 2.75, 0), 0.9, 0.8)
		crossbow(b, pal, Vector3(0, DECK + 0.72, 0.3), DECK, 1.0)


## A fat cask on three stubby legs, hooped in brass, a porthole and a tap in its belly: the arrow tower with
## an oversized toy crossbow on its lid, the lobber with a spring spoon.
static func cask(b: Blockout, pal: Dictionary, lobber: bool) -> void:
	for k in 3:
		var a := TAU * k / 3.0 + PI / 3.0
		b.limb(_round(1.05, 0.0, a), _round(0.7, 0.75, a), 0.2, 0.17, pal.oak)
		b.ball(_round(1.1, 0.02, a), Vector3(0.3, 0.14, 0.3), pal.dark)
	b.tube(Vector3(0, 0.55, 0), Vector3(0, 1.5, 0), 0.92, 1.26, pal.oak)
	b.tube(Vector3(0, 1.5, 0), Vector3(0, 2.4, 0), 1.26, 0.98, pal.oak)
	for hoop: Vector2 in [Vector2(0.72, 1.0), Vector2(1.5, 1.28), Vector2(2.25, 1.06)]:
		b.tube(Vector3(0, hoop.x - 0.07, 0), Vector3(0, hoop.x + 0.07, 0), hoop.y, hoop.y, pal.brass)
	b.tube(Vector3(0, 2.4, 0), Vector3(0, DECK, 0), 1.08, 1.08, pal.wood)
	b.card(Vector3(0, 1.55, 1.24), Vector3.BACK, Blockout.disc(0.34, 16), 0.1, pal.brass)
	b.flat = 1.0
	b.card(Vector3(0, 1.55, 1.3), Vector3.BACK, Blockout.disc(0.24, 16), 0.02, pal.elixir)
	b.flat = 0.0
	b.limb(_round(1.1, 0.95, 0.9), _round(1.4, 0.95, 0.9), 0.07, 0.06, pal.brass)
	b.limb(_round(1.4, 0.95, 0.9), _round(1.4, 0.75, 0.9), 0.06, 0.05, pal.brass)
	b.plate(Transform3D(Basis(Vector3.RIGHT, -1.0), Vector3(0, DECK + 0.3, -0.95)), Blockout.disc(0.5, 14), 0.08, pal.wood)
	_pennant(b, pal, _round(0.85, DECK, 3.9), 1.9, 1.2)
	if lobber:
		spoon(b, pal, Vector3(0, DECK, 0.1), 1.15)
	else:
		crossbow(b, pal, Vector3(0, DECK + 0.75, 0.15), DECK, 1.3, -0.12)


## A riveted iron tripod under a six-sided fighting top, braced and spiked: the arrow tower behind a slotted
## gun shield, the lobber with a trebuchet whose counterweight is a block of iron.
static func tripod(b: Blockout, pal: Dictionary, lobber: bool) -> void:
	var feet: Array[Vector3] = []
	for k in 3:
		var a := TAU * k / 3.0
		feet.append(_round(1.3, -0.2, a))
		b.beam(feet[k], _round(0.42, 2.4, a), 0.16, 0.12, pal.iron)
		b.ball(_round(1.27, 0.0, a), Vector3(0.22, 0.1, 0.22), pal.iron)
	for tier: float in [0.33, 0.68]:
		for k in 3:
			var p0 := feet[k].lerp(_round(0.42, 2.4, TAU * k / 3.0), tier)
			var p1 := feet[(k + 1) % 3].lerp(_round(0.42, 2.4, TAU * (k + 1) / 3.0), tier)
			b.beam(p0, p1, 0.08, 0.05, pal.iron)
			b.ball(p0, Vector3.ONE * 0.09, pal.brass)
	b.tube(Vector3(0, 1.85, 0), Vector3(0, 2.4, 0), 0.25, 1.0, pal.iron, 6)
	b.tube(Vector3(0, 2.4, 0), Vector3(0, DECK, 0), 1.1, 1.1, pal.steel, 6)
	for k in 6:
		var a := TAU * k / 6.0
		b.tube(_round(1.05, 2.45, a), _round(1.5, 2.6, a), 0.07, 0.0, pal.iron, 4)
	b.tube(_round(0.8, DECK, 2.5), _round(0.8, DECK + 2.3, 2.5), 0.03, 0.02, pal.iron, 6)
	b.plate(Transform3D(Basis(Vector3.UP, 0.5), _round(0.8, DECK + 1.2, 2.5)), PackedVector2Array([Vector2(0, 0),
		Vector2(1.3, 0.35), Vector2(0.9, 0.55), Vector2(1.3, 0.8), Vector2(0, 1.1)]), 0.014, pal.red)
	if lobber:
		trebuchet(b, pal, Vector3(0, DECK, 0), 1.2, "iron")
	else:
		crossbow(b, pal, Vector3(0, DECK + 0.7, 0.05), DECK, 1.05)
		for side: float in [-1.0, 1.0]:
			b.box(Vector3(side * 0.42, DECK + 0.62, 0.92), Vector3(0.6, 1.15, 0.05), pal.steel, Basis(Vector3.UP, side * 0.35))
			b.tube(Vector3(side * 0.42, DECK + 1.15, 0.9), Vector3(side * 0.5, DECK + 1.6, 0.95), 0.06, 0.0, pal.iron, 4)

## A clockwork carousel: one copper column rising from a great gear, struts fanning to a round deck hung with
## lanterns. The arrow tower turns its crossbow under a parasol; the lobber swings an orrery arm.
static func carousel(b: Blockout, pal: Dictionary, lobber: bool) -> void:
	b.tube(Vector3(0, -0.25, 0), Vector3(0, 0.22, 0), 1.2, 1.05, pal.stone)
	_flat_gear(b, Vector3(0, 0.34, 0), 1.2, 18, 0.2, pal.brass)
	b.tube(Vector3(0, 0.4, 0), Vector3(0, 2.4, 0), 0.34, 0.22, pal.copper)
	for y: float in [0.75, 1.4, 2.0]:
		b.tube(Vector3(0, y, 0), Vector3(0, y + 0.1, 0), 0.4 - y * 0.05, 0.4 - y * 0.05, pal.brass)
	for k in 5:
		var a := TAU * k / 5.0 + 0.3
		var last := _round(0.25, 1.35, a)
		for i in 4:
			var t := (i + 1) / 4.0
			var next := _round(lerpf(0.25, 1.0, t * t), lerpf(1.35, 2.4, sqrt(t)), a)
			b.limb(last, next, 0.05, 0.05, pal.copper)
			last = next
	_flat_gear(b, Vector3(0, 2.36, 0), 1.16, 24, 0.08, pal.brass)
	b.tube(Vector3(0, 2.4, 0), Vector3(0, DECK, 0), 1.08, 1.08, pal.wood, 16)
	for k in 5:
		var a := TAU * k / 5.0 + 0.3
		var top := _round(1.12, DECK + 0.02, a)
		b.limb(top, top - Vector3(0, 0.3, 0), 0.012, 0.012, pal.dark)
		b.flat = 1.0
		b.ball(top - Vector3(0, 0.42, 0), Vector3(0.1, 0.13, 0.1), pal.lantern)
		b.flat = 0.0
		b.tube(top - Vector3(0, 0.33, 0), top - Vector3(0, 0.27, 0), 0.11, 0.03, pal.dark, 8)
	if lobber:
		var pivot := Vector3(0, DECK + 1.5, 0)
		b.tube(Vector3(0, DECK, 0), pivot, 0.1, 0.07, pal.copper, 10)
		var arm := Vector3(0, 0.38, 0.92).normalized()
		b.limb(pivot - arm * 1.0, pivot + arm * 1.5, 0.05, 0.04, pal.brass)
		b.ball(pivot - arm * 1.05, Vector3.ONE * 0.27, pal.brass)
		b.ball(pivot, Vector3.ONE * 0.16, pal.copper)
		b.tube(pivot + arm * 1.45, pivot + arm * 1.45 + Vector3(0, 0.14, 0), 0.07, 0.2, pal.copper, 10)
		flask(b, pal, pivot + arm * 1.45 + Vector3(0, 0.24, 0), 0.15)
		b.plate(Transform3D(Basis(Vector3.UP, PI * 0.5), pivot), Blockout.gear(0.62, 14, 0.14),
			0.03, pal.brass)
		b.flat = 1.0
		b.ball(pivot + Vector3(0, 0.55, 0), Vector3(0.12, 0.16, 0.12), pal.lantern)
		b.flat = 0.0
		b.limb(pivot, pivot + Vector3(0, 0.4, 0), 0.02, 0.02, pal.dark)
		_rack(b, pal, Vector3(0, DECK, -0.65), 3)
	else:
		var top := Vector3(0, DECK + 2.35, 0)
		b.tube(Vector3(0, DECK, -0.35), top + Vector3(0, -0.6, -0.0), 0.05, 0.04, pal.copper, 8)
		b.tube(top - Vector3(0, 0.62, 0), top, 1.45, 0.04, pal.roof, 10)
		b.tube(top - Vector3(0, 0.74, 0), top - Vector3(0, 0.62, 0), 1.45, 1.45, pal.red, 10)
		b.tube(top, top + Vector3(0, 0.35, 0), 0.03, 0.0, pal.brass, 6)
		b.ball(top + Vector3(0, 0.05, 0), Vector3.ONE * 0.08, pal.brass)
		crossbow(b, pal, Vector3(0, DECK + 0.7, 0.2), DECK, 1.0)


## A half-timbered folly: a jettied plaster storey framed in dark oak on a stone plinth. The arrow tower has a
## belvedere under a slate pyramid and weathervane; the lobber a railed terrace with a derrick.
static func folly(b: Blockout, pal: Dictionary, lobber: bool) -> void:
	b.box(Vector3(0, 0.4, 0), Vector3(2.05, 1.3, 2.05), pal.stone)
	b.box(Vector3(0, -0.15, 0), Vector3(2.3, 0.3, 2.3), pal.stone_dark)
	b.box(Vector3(0, 1.72, 0), Vector3(2.3, 1.36, 2.3), pal.plaster)
	b.box(Vector3(0, DECK - 0.05, 0), Vector3(2.5, 0.1, 2.5), pal.oak)
	for side in 4:
		var rot := Basis(Vector3.UP, PI * 0.5 * side)
		var f := 1.17
		b.beam(rot * Vector3(-1.2, 1.08, f), rot * Vector3(1.2, 1.08, f), 0.14, 0.1, pal.oak)
		b.beam(rot * Vector3(-1.2, 2.36, f), rot * Vector3(1.2, 2.36, f), 0.12, 0.1, pal.oak)
		b.beam(rot * Vector3(1.14, 1.05, 1.14), rot * Vector3(1.14, 2.4, 1.14), 0.14, 0.14, pal.oak)
		b.beam(rot * Vector3(0.38, 1.1, f), rot * Vector3(0.38, 2.35, f), 0.09, 0.08, pal.oak)
		b.beam(rot * Vector3(-0.38, 1.1, f), rot * Vector3(-0.38, 2.35, f), 0.09, 0.08, pal.oak)
		b.beam(rot * Vector3(0.42, 1.12, f), rot * Vector3(1.1, 2.3, f), 0.08, 0.07, pal.oak)
		b.beam(rot * Vector3(-0.42, 1.12, f), rot * Vector3(-1.1, 2.3, f), 0.08, 0.07, pal.oak)
		b.box(rot * Vector3(0, 1.8, f), Vector3(0.5, 0.62, 0.06), pal.dark, rot)
		b.beam(rot * Vector3(0, 1.5, f + 0.03), rot * Vector3(0, 2.1, f + 0.03), 0.04, 0.03, pal.oak)
		b.beam(rot * Vector3(-0.26, 1.8, f + 0.03), rot * Vector3(0.26, 1.8, f + 0.03), 0.04, 0.03, pal.oak)
		for q in 3:
			b.box(rot * Vector3(1.03, 0.0 + q * 0.42, 1.03), Vector3(0.3, 0.2, 0.3), pal.stone_dark, rot)
	b.card(Vector3(0.0, 0.2, 1.03), Vector3.BACK, PackedVector2Array([Vector2(-0.3, -0.45), Vector2(0.3, -0.45),
		Vector2(0.3, 0.25), Vector2(0.15, 0.45), Vector2(-0.15, 0.45), Vector2(-0.3, 0.25)]), 0.08, pal.dark)
	if lobber:
		for side in 4:
			var rot := Basis(Vector3.UP, PI * 0.5 * side)
			b.beam(rot * Vector3(-1.2, DECK + 0.42, 1.2), rot * Vector3(1.2, DECK + 0.42, 1.2), 0.07, 0.07, pal.oak)
			for x: float in [-1.2, -0.4, 0.4]:
				b.beam(rot * Vector3(x, DECK, 1.2), rot * Vector3(x, DECK + 0.42, 1.2), 0.07, 0.07, pal.oak)
		derrick(b, pal, Vector3(0, DECK, -0.2), 1.15)
		b.box(Vector3(-0.7, DECK + 0.35, -0.7), Vector3(0.45, 0.7, 0.45), pal.roof)
		b.tube(Vector3(-0.7, DECK + 0.7, -0.7), Vector3(-0.7, DECK + 1.05, -0.7), 0.16, 0.1, pal.copper, 8)
		_rack(b, pal, Vector3(0.6, DECK, 0.75), 3)
	else:
		for side in 4:
			var rot := Basis(Vector3.UP, PI * 0.5 * side)
			b.beam(rot * Vector3(1.05, DECK, 1.05), rot * Vector3(1.05, DECK + 1.15, 1.05), 0.11, 0.11, pal.oak)
			b.beam(rot * Vector3(-1.1, DECK + 1.1, 1.05), rot * Vector3(1.1, DECK + 1.1, 1.05), 0.1, 0.1, pal.oak)
			b.beam(rot * Vector3(-1.1, DECK + 0.3, 1.05), rot * Vector3(-0.45, DECK + 0.3, 1.05), 0.06, 0.06, pal.oak)
			b.beam(rot * Vector3(0.45, DECK + 0.3, 1.05), rot * Vector3(1.1, DECK + 0.3, 1.05), 0.06, 0.06, pal.oak)
		for side in 4:
			var rot := Basis(Vector3.UP, PI * 0.5 * side)
			var up := Vector3(0, 1.1, -1.4).normalized()
			b.plate(Transform3D(rot * Basis(Vector3.RIGHT, up, Vector3.RIGHT.cross(up)), rot * Vector3(0, DECK + 1.15, 1.4)),
				PackedVector2Array([Vector2(-1.4, 0), Vector2(1.4, 0), Vector2(0, Vector2(1.1, 1.4).length())]), 0.03, pal.roof)
		var vane := Vector3(0, DECK + 2.2, 0)
		b.tube(vane, vane + Vector3(0, 0.75, 0), 0.025, 0.015, pal.dark, 6)
		b.plate(Transform3D(Basis(Vector3.UP, 0.6), vane + Vector3(0, 0.55, 0)), PackedVector2Array([Vector2(-0.5, 0.03),
			Vector2(0.25, 0.03), Vector2(0.25, 0.12), Vector2(0.5, 0.0), Vector2(0.25, -0.12), Vector2(0.25, -0.03),
			Vector2(-0.5, -0.03), Vector2(-0.62, -0.14), Vector2(-0.62, 0.14)]), 0.012, pal.brass)
		crossbow(b, pal, Vector3(0, DECK + 0.62, 0.35), DECK, 0.95)
