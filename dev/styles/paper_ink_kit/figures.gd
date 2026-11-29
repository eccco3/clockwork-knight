extends RefCounted
## The siege's figures as blockouts facing +Z, their gameplay sizes kept and every proportion a take's own: each
## reads its colours from a palette and its proportions from a dictionary, falling back to a plain middle.

const Blockout := preload("blockout.gd")

const GRINNER := 1.25
const KNIGHT := 1.8
const DECK := 2.5


## A waddling grinner at `step` radians of its stride. Shares of its height: head, leg, girth, arm, limb, claws.
## hunch leans it forward in radians, grin is its mouth's share of its face, reach raises its arms.
static func grinner(b: Blockout, pal: Dictionary, p: Dictionary, step := 0.0) -> void:
	var tall := GRINNER
	var hr: float = tall * p.get("head", 0.13)
	var squash: float = p.get("squash", 1.0)
	var wide: float = hr * p.get("wide", 1.0)
	var leg: float = tall * p.get("leg", 0.4)
	var girth: float = tall * p.get("girth", 0.12)
	var arm: float = tall * p.get("arm", 0.44)
	var limb_r: float = tall * p.get("limb", 0.034)
	var taper: float = p.get("taper", 0.75)
	var hunch: float = p.get("hunch", 0.3)
	var grin: float = p.get("grin", 0.8)
	var up := Vector3(0, cos(hunch), sin(hunch))
	var hip := Vector3(0, leg, 0)
	var spine := maxf(tall - leg - hr * squash * 1.7, girth * 0.5) / cos(hunch)
	var chest := hip + up * spine
	var head := chest + up * hr * squash * 0.7 + Vector3(0, 0, 0.0 if p.get("tubes", false) else hr * 0.3)
	var top_r := girth * float(p.get("chest", 0.85))

	var stride := sin(step) * leg * 0.32
	for s: float in [-1.0, 1.0]:
		var top := hip + Vector3(s * girth * 0.5, 0, 0)
		var foot := Vector3(s * girth * 0.8, limb_r, s * stride)
		var knee := top.lerp(foot, 0.5) + Vector3(s * girth * 0.3, 0, leg * 0.2)
		_bone(b, pal, p, top, knee, limb_r * 1.25, limb_r)
		_bone(b, pal, p, knee, foot, limb_r, limb_r * taper)
		b.tube(top, top.lerp(knee, 0.6), limb_r * 2.0, limb_r * 1.8, pal.shorts)
		b.ball(foot + Vector3(0, 0, limb_r * 1.4), Vector3(limb_r * 1.4, limb_r, limb_r * 2.6), pal.shorts)
	if p.get("tubes", false):
		b.tube(hip - Vector3(0, girth * 0.35, 0), hip + up * girth * 0.3, girth * 1.02, girth * 1.02, pal.shorts)
		b.tube(hip + up * girth * 0.3, chest + up * top_r * 0.5, girth, top_r, pal.shirt)
	else:
		b.limb(hip + up * girth * 0.25, hip - Vector3(0, girth * 0.3, 0), girth * 0.97, girth * 0.8, pal.shorts)
		b.limb(hip + up * girth * 0.3, chest, girth, top_r, pal.shirt)

	var surf := func(t: float, phi: float, proud: float) -> Vector3:
		var r := lerpf(girth, top_r, t) * proud
		return hip + up * lerpf(girth * 0.3, spine, t) + Vector3(sin(phi) * r, -sin(hunch) * cos(phi) * r,
			cos(hunch) * cos(phi) * r)
	for k in int(p.get("stripes", 4)):
		var t := (k + 0.6) / (float(p.get("stripes", 4)) + 0.4)
		var at := hip + up * lerpf(girth * 0.3, spine, t)
		b.tube(at, at + up * tall * 0.012, lerpf(girth, top_r, t) * 1.015, lerpf(girth, top_r, t) * 1.015, pal.stripe)
	for s: float in [-1.0, 1.0]:
		for back: float in [0.0, PI]:
			var phi := back + s * 0.45 * (1.0 if back == 0.0 else -1.0)
			var last: Vector3 = surf.call(0.0, phi, 1.04)
			for k in 3:
				var next: Vector3 = surf.call((k + 1) / 3.0, phi, 1.04)
				b.limb(last, next, limb_r * 0.45, limb_r * 0.45, pal.braces)
				last = next
			b.limb(last, chest + up * top_r * 0.95 + Vector3(s * top_r * 0.45, 0, 0), limb_r * 0.45, limb_r * 0.45,
				pal.braces)

	var reach: float = p.get("reach", 0.55)
	var claws: float = tall * p.get("claws", 0.06)
	for s: float in [-1.0, 1.0]:
		var sh := chest + Vector3(s * top_r * float(p.get("shoulder", 1.05)), -top_r * 0.1, 0)
		var lift := (reach + 0.22 * sin(step * 1.0 + s * 1.4)) * PI * 0.5
		var dir := Vector3(s * 0.22, -cos(lift), sin(lift)).normalized()
		var elbow := sh + (dir + Vector3(s * 0.4, -0.35, -0.2)).normalized() * arm * 0.48
		var hand := elbow + (dir + Vector3(-s * 0.2, 0.15, 0.35)).normalized() * arm * 0.52
		_bone(b, pal, p, sh, elbow, limb_r * 1.05, limb_r * 0.85)
		b.limb(sh, sh.lerp(elbow, 0.45), limb_r * 1.5, limb_r * 1.3, pal.shirt)
		_bone(b, pal, p, elbow, hand, limb_r * 0.85, limb_r * taper)
		var palm := limb_r * float(p.get("hands", 1.5))
		b.ball(hand, Vector3.ONE * palm, pal.skin)
		var fore := (hand - elbow).normalized()
		var side := fore.cross(Vector3.UP).normalized()
		for k in 3:
			var c := (fore + side * (k - 1) * 0.55 + Vector3(0, -0.25, 0)).normalized()
			b.limb(hand + c * palm * 0.6, hand + c * (palm + claws), palm * 0.38, palm * 0.05, pal.skin)

	if p.get("tubes", false):
		b.tube(head - Vector3(0, hr * squash, 0), head + Vector3(0, hr * squash * 0.6, 0), wide, wide, pal.skin)
	else:
		b.ball(head, Vector3(wide, hr * squash, hr), pal.skin)
	b.ball(head + Vector3(0, hr * squash * 0.1, -hr * 0.05), Vector3(wide * 1.07, hr * squash * 1.03, hr * 1.07),
		pal.hair, Basis(Vector3.RIGHT, -0.3), p.get("hairline", 0.1))
	if p.get("ears", 0.0) > 0.0:
		for s: float in [-1.0, 1.0]:
			b.ball(head + Vector3(s * wide, -hr * 0.05, 0), Vector3(hr * 0.12, hr * 0.3, hr * 0.22) * float(p.ears),
				pal.skin)
	var jaw := head + Vector3(0, -hr * squash * 0.4, 0)
	var front := hr * (0.74 if p.get("tubes", false) else 0.52)
	b.ball(jaw + Vector3(0, 0, front), Vector3(wide * grin * 0.82, hr * squash * 0.24 * grin, hr * 0.42), pal.mouth)
	var teeth := int(p.get("teeth", 7))
	var gape := Vector3(wide * grin * 0.82, hr * squash * 0.24 * grin, hr * 0.42)
	for k in teeth:
		var phi := lerpf(-1.1, 1.1, k / float(teeth - 1))
		var out := Vector3(sin(phi) * gape.z, 0, cos(phi) * gape.x).normalized()
		b.card(jaw + Vector3(sin(phi) * gape.x * 0.96, gape.y * 0.12, front + cos(phi) * gape.z * 0.96), out,
			Blockout.rect(gape.x * 1.55 / teeth, gape.y * 1.25), gape.z * 0.2, pal.teeth)
	for s: float in [-1.0, 1.0]:
		var eye := head + Vector3(s * wide * 0.4, hr * squash * 0.14, hr * 0.84)
		var er := hr * float(p.get("eyes", 0.17))
		b.ball(eye, Vector3.ONE * er, pal.eye)
		b.ball(eye + Vector3(0, 0, er * 0.75), Vector3.ONE * er * 0.45, pal.pupil)
	if p.get("nose", 0.0) > 0.0:
		b.limb(head + Vector3(0, -hr * 0.05, hr * 0.9), head + Vector3(0, -hr * 0.2, hr * (1.0 + float(p.nose))),
			hr * 0.16, hr * 0.07, pal.skin)


## One bone of a grinner's limb: round, or with `strips` a flat strip of card pinned by a brad at its top.
static func _bone(b: Blockout, pal: Dictionary, p: Dictionary, a: Vector3, c: Vector3, ra: float, rb: float) -> void:
	if p.get("strips", false):
		b.beam(a, c, (ra + rb) * 1.3, 0.012, pal.skin)
		b.ball(a, Vector3.ONE * ra * 0.6, pal.brass)
	else:
		b.limb(a, c, ra, rb, pal.skin)


## The clockwork knight on guard, sword up in her right hand. Shares of her height: head, leg, shoulder, waist,
## limb. flare widens her tabard, crest and sword and key scale those; key 0 leaves the winding key off.
static func knight(b: Blockout, pal: Dictionary, p: Dictionary) -> void:
	var tall := KNIGHT
	var hr: float = tall * p.get("head", 0.072)
	var leg: float = tall * p.get("leg", 0.5)
	var sh_w: float = tall * p.get("shoulder", 0.115)
	var waist: float = tall * p.get("waist", 0.062)
	var limb_r: float = tall * p.get("limb", 0.024)
	var hip := Vector3(0, leg, 0)
	var head := Vector3(0, tall - hr * 1.1, 0)
	var neck := head - Vector3(0, hr * 1.25, 0)
	var chest := neck - Vector3(0, tall * 0.07, 0)

	for s: float in [-1.0, 1.0]:
		var top := hip + Vector3(s * waist * 0.7, 0, 0)
		var knee := Vector3(s * waist * 1.2, leg * 0.52, 0.05 + s * 0.09)
		var ankle := Vector3(s * waist * 1.9, limb_r * 2.0, s * 0.2)
		b.limb(top, knee, limb_r * 1.6, limb_r * 1.2, pal.wood)
		b.ball(knee, Vector3.ONE * limb_r * 1.5, pal.brass)
		b.limb(knee, ankle, limb_r * 1.35, limb_r * 0.9, pal.armour)
		b.ball(ankle + Vector3(0, -limb_r * 0.8, limb_r * 1.8), Vector3(limb_r * 1.4, limb_r * 1.1, limb_r * 3.0),
			pal.armour)
	var hem := hip - Vector3(0, tall * 0.2 * float(p.get("skirt", 1.0)), 0)
	b.tube(hip + Vector3(0, tall * 0.06, 0), hem, waist * 1.12, waist * float(p.get("flare", 2.0)), pal.tabard)
	b.limb(hip + Vector3(0, tall * 0.07, 0), chest, waist, sh_w * 0.7, pal.armour)
	b.tube(hip + Vector3(0, tall * 0.05, 0), hip + Vector3(0, tall * 0.075, 0), waist * 1.18, waist * 1.18, pal.brass)
	b.limb(chest + Vector3(0, tall * 0.03, 0), neck + Vector3(0, hr * 0.5, 0), limb_r * 1.1, limb_r, pal.wood)
	b.tube(chest + Vector3(0, tall * 0.035, 0), chest + Vector3(0, tall * 0.055, 0), limb_r * 2.2, limb_r * 1.5,
		pal.brass)

	var hands := {}
	for s: float in [-1.0, 1.0]:
		var sh := chest + Vector3(s * sh_w, tall * 0.02, 0)
		var right := s < 0.0
		var elbow := sh + (Vector3(-0.45, -0.25, 0.55) if right else Vector3(0.75, -0.75, -0.15)).normalized() * tall * 0.165
		var hand := elbow + (Vector3(0.1, 0.75, 0.6) if right else Vector3(0.1, -0.5, 0.85)).normalized() * tall * 0.16
		hands[s] = hand
		b.ball(sh, Vector3.ONE * limb_r * 1.9 * float(p.get("pauldron", 1.0)), pal.armour)
		b.limb(sh, elbow, limb_r * 1.15, limb_r * 0.95, pal.wood)
		b.ball(elbow, Vector3.ONE * limb_r * 1.25, pal.brass)
		b.limb(elbow, hand, limb_r * 1.2, limb_r * 0.9, pal.armour)
		b.ball(hand, Vector3.ONE * limb_r * 1.25, pal.wood)

	b.ball(head, Vector3(hr * 0.95, hr * 1.1, hr), pal.armour)
	b.box(head + Vector3(0, 0, hr * 0.96), Vector3(hr * 0.2, hr * 1.6, hr * 0.16), pal.brass)
	b.box(head + Vector3(0, hr * 0.12, hr * 0.93), Vector3(hr * 1.35, hr * 0.2, hr * 0.2), pal.brass)
	b.tube(head - Vector3(0, hr * 1.0, 0), head - Vector3(0, hr * 0.75, 0), hr * 0.8, hr * 0.92, pal.brass)
	var crest: float = p.get("crest", 1.0)
	if crest > 0.0:
		var fin := PackedVector2Array()
		for i in 9:
			var a := PI * i / 8.0
			fin.append(Vector2(cos(a) * hr * 1.25, sin(a) * hr * 0.75 * crest))
		b.plate(Transform3D(Basis(Vector3.UP, PI * 0.5), head + Vector3(0, hr * 0.8, -hr * 0.1)), fin, hr * 0.12,
			pal.plume)

	var grip: Vector3 = hands[-1.0]
	var point := Vector3(-0.25, 0.9, 0.35).normalized()
	var blade: float = tall * 0.5 * float(p.get("sword", 1.0))
	var held := Blockout.aim(grip - point * tall * 0.05, grip + point)
	b.limb(grip - point * tall * 0.06, grip + point * tall * 0.05, limb_r * 0.55, limb_r * 0.55, pal.dark)
	b.box(grip + point * tall * 0.055, Vector3(tall * 0.13, limb_r * 0.8, limb_r * 0.9), pal.brass, held.basis)
	var broad := Transform2D(0.0, Vector2.ONE * float(p.get("sword_wide", 1.0)), 0.0, Vector2.ZERO)
	b.plate(Transform3D(held.basis, grip + point * tall * 0.06), broad * PackedVector2Array([Vector2(-0.028, 0),
		Vector2(0.028, 0), Vector2(0.022, blade * 0.9), Vector2(0, blade), Vector2(-0.022, blade * 0.9)]), 0.012,
		pal.steel)

	var key: float = p.get("key", 0.0)
	if key > 0.0:
		var back := chest + Vector3(0, -tall * 0.03, -sh_w * 0.6)
		b.tube(back, back + Vector3(0, 0, -tall * 0.09 * key), limb_r * 0.5, limb_r * 0.5, pal.brass)
		for s: float in [-1.0, 1.0]:
			b.plate(Transform3D(Basis.IDENTITY, back + Vector3(s * tall * 0.045 * key, 0, -tall * 0.09 * key)),
				Blockout.disc(tall * 0.05 * key, 12), 0.02, pal.brass)


## A tower on its trestle, an arrow tower's repeating arbalest on its deck or a lobber's staff sling. chunk
## thickens its timbers, base and top are the trestle's half-widths, gear and shield and flag scale those.
static func tower(b: Blockout, pal: Dictionary, p: Dictionary, lobber: bool) -> void:
	var chunk: float = p.get("chunk", 1.0)
	var base: float = p.get("base", 1.15)
	var top: float = p.get("top", 0.72)
	var gear: float = p.get("gear", 1.0)
	var dr: float = p.get("deck", 1.05)
	var bw := 0.11 * chunk
	for side in 4:
		var rot := Basis(Vector3.UP, PI * 0.5 * side)
		b.beam(rot * Vector3(base, -0.15, base), rot * Vector3(top, DECK - 0.05, top), bw, bw, pal.oak)
		for tier: float in p.get("tiers", [0.5, 1.2, 1.9]):
			var w := lerpf(base, top, tier / DECK)
			b.beam(rot * Vector3(-w, tier, w), rot * Vector3(w, tier, w), bw * 0.7, bw * 0.7, pal.oak)
		var w0 := lerpf(base, top, 0.5 / DECK)
		var w1 := lerpf(base, top, 1.9 / DECK)
		b.beam(rot * Vector3(-w0, 0.5, w0), rot * Vector3(w1, 1.9, w1), bw * 0.5, bw * 0.5, pal.oak)
		b.beam(rot * Vector3(w0, 0.5, w0), rot * Vector3(-w1, 1.9, w1), bw * 0.5, bw * 0.5, pal.oak)
	b.tube(Vector3(0, DECK - 0.1, 0), Vector3(0, DECK, 0), dr, dr, pal.oak, 8)
	b.plate(Transform3D(Basis(Vector3.RIGHT, PI * 0.5), Vector3(0, DECK - 0.15, 0)), Blockout.gear(dr * 0.86 * gear,
		24, 0.1), 0.05, pal.brass)
	for i in 8:
		var q0 := Vector3(sin(TAU * (i + 0.5) / 8.0), 0, cos(TAU * (i + 0.5) / 8.0)) * dr * 0.95 + Vector3(0, DECK, 0)
		var q1 := Vector3(sin(TAU * (i + 1.5) / 8.0), 0, cos(TAU * (i + 1.5) / 8.0)) * dr * 0.95 + Vector3(0, DECK, 0)
		b.tube(q0, q0 + Vector3(0, 0.22, 0), 0.026 * chunk, 0.02 * chunk, pal.brass, 6)
		b.beam(q0 + Vector3(0, 0.22, 0), q1 + Vector3(0, 0.22, 0), 0.03 * chunk, 0.03 * chunk, pal.brass)
	var shield: float = p.get("shield", 1.0)
	for side in 4:
		var out := Basis(Vector3.UP, PI * 0.5 * side) * Vector3.BACK
		var c := out * (dr * 0.93 + 0.03) + Vector3(0, DECK - 0.24, 0)
		b.card(c, out, Transform2D(0.0, Vector2.ONE * shield, 0.0, Vector2.ZERO) * PackedVector2Array([Vector2(-0.24, 0.3),
			Vector2(0.24, 0.3), Vector2(0.24, -0.1), Vector2(0, -0.3), Vector2(-0.24, -0.1)]), 0.03, pal.red)
		b.card(c + out * 0.03, out, Blockout.gear(0.13 * shield, 8, 0.3), 0.02, pal.brass)
	var pole := Vector3(-dr * 0.5, DECK, -dr * 0.5)
	var flag: float = p.get("flag", 1.0)
	b.tube(pole, pole + Vector3(0, 2.1, 0), 0.022 * chunk, 0.015 * chunk, pal.dark, 6)
	b.plate(Transform3D(Basis(Vector3.UP, 0.5), pole + Vector3(0, 2.05 - 0.5 * flag, 0)),
		Blockout.flag(0.78 * flag, 0.5 * flag), 0.012, pal.red)
	if lobber:
		_sling(b, pal, chunk, gear)
	else:
		_arbalest(b, pal, chunk, gear, p.get("bow", 1.0))


static func _arbalest(b: Blockout, pal: Dictionary, chunk: float, gear: float, bow: float) -> void:
	var pivot := Vector3(0, DECK + 0.78, 0)
	var dir := Vector3(0, -0.2, 0.98).normalized()
	var lift := dir.cross(Vector3.RIGHT).normalized()
	var held := Basis(Vector3.RIGHT, lift, dir)
	b.tube(Vector3(0, DECK, 0), Vector3(0, DECK + 0.1, 0), 0.52, 0.46, pal.dark, 12)
	for s: float in [-1.0, 1.0]:
		b.beam(Vector3(s * 0.17, DECK + 0.1, 0), Vector3(s * 0.17, DECK + 0.9, 0), 0.05 * chunk, 0.26, pal.oak)
		b.plate(Transform3D(Basis(Vector3.UP, PI * 0.5), pivot + Vector3(s * 0.1, 0, 0)), Blockout.gear(0.36 * gear,
			16, 0.14), 0.03, pal.brass)
	b.plate(Transform3D(Basis(Vector3.UP, PI * 0.5), pivot + Vector3(0.22, -0.4, 0.2)), Blockout.gear(0.15 * gear, 10,
		0.2), 0.03, pal.brass)
	b.tube(pivot - Vector3(0.28, 0, 0), pivot + Vector3(0.28, 0, 0), 0.03, 0.03, pal.steel, 8)
	b.box(pivot + dir * 0.35, Vector3(0.13 * chunk, 0.11 * chunk, 1.7), pal.oak, held)
	b.box(pivot + dir * 0.3 + lift * 0.2, Vector3(0.3, 0.28, 0.62), pal.red, held)
	for z: float in [0.05, 0.55]:
		b.box(pivot + dir * z + lift * 0.2, Vector3(0.32, 0.3, 0.05), pal.brass, held)
	var nose := pivot + dir * 1.1
	var last := Vector3.ZERO
	for i in 9:
		var u := lerpf(-1.0, 1.0, i / 8.0)
		var at := nose + Vector3(u * 0.95 * bow, 0, 0) - dir * u * u * 0.3 * bow
		if i > 0:
			var thick := 0.034 * chunk * (1.0 - 0.55 * maxf(absf(u), absf(u - 0.25)))
			b.limb(last, at, thick, thick, pal.steel)
		last = at
	var nut := pivot + dir * 0.02 + lift * 0.07
	for s: float in [-1.0, 1.0]:
		b.limb(nose + Vector3(s * 0.95 * bow, 0, 0) - dir * 0.3 * bow, nut, 0.007, 0.007, pal.rope)
	b.limb(nut, nose + dir * 0.25 + lift * 0.07, 0.012, 0.012, pal.rope)
	b.limb(nose + dir * 0.25 + lift * 0.07, nose + dir * 0.4 + lift * 0.07, 0.028, 0.002, pal.steel)
	var fan := pivot - dir * 0.3 + lift * 0.42
	for a: float in [0.6, -0.6]:
		var blade := Basis(Vector3.RIGHT, a) * Vector3(0, 0, 0.62)
		b.beam(fan - blade, fan + blade, 0.05, 0.13, pal.dark)


static func _sling(b: Blockout, pal: Dictionary, chunk: float, gear: float) -> void:
	var pivot := Vector3(0, DECK + 0.98, 0)
	var dir := Vector3(0, -0.42, 0.9).normalized()
	b.tube(Vector3(0, DECK, 0), Vector3(0, DECK + 0.1, 0), 0.52, 0.46, pal.dark, 12)
	b.beam(Vector3(0, DECK + 0.1, 0), Vector3(0, DECK + 1.95, 0), 0.2 * chunk, 0.09 * chunk, pal.oak)
	for s: float in [-1.0, 1.0]:
		b.beam(Vector3(s * 0.42, DECK + 0.1, -0.2), Vector3(s * 0.04, DECK + 1.05, 0), 0.05 * chunk, 0.05 * chunk,
			pal.oak)
	b.plate(Transform3D(Basis(Vector3.UP, PI * 0.5), pivot + Vector3(0.07, 0, 0)), Blockout.gear(0.4 * gear, 16,
		0.14), 0.03, pal.brass)
	b.ball(pivot + Vector3(0.1, 0, 0), Vector3.ONE * 0.06, pal.brass)
	b.beam(pivot - dir * 0.5 + Vector3(-0.07, 0, 0), pivot + dir * 1.75 + Vector3(-0.07, 0, 0), 0.07 * chunk,
		0.07 * chunk, pal.oak)
	b.tube(pivot + dir * 0.75 + Vector3(-0.07, 0, 0), pivot + dir * 1.3 + Vector3(-0.07, 0, 0), 0.058 * chunk,
		0.05 * chunk, pal.red, 8)
	var tip := pivot + dir * 1.75 + Vector3(-0.07, 0, 0)
	b.limb(tip, tip - Vector3(0, 0.42, 0), 0.008, 0.008, pal.rope)
	_flask(b, pal, tip - Vector3(0, 0.52, 0), 0.11)
	var bar := Vector3(0, DECK + 1.9, 0)
	b.beam(bar - Vector3(0.5, 0, 0), bar + Vector3(0.5, 0, 0), 0.05 * chunk, 0.05 * chunk, pal.oak)
	for k in 4:
		_flask(b, pal, bar + Vector3(lerpf(-0.42, 0.42, k / 3.0), -0.14, 0.02), 0.085)
	var still := bar + Vector3(-0.3, 0.22, -0.05)
	b.ball(still, Vector3(0.15, 0.13, 0.15), pal.copper)
	b.tube(still + Vector3(0, 0.1, 0), still + Vector3(0, 0.26, 0), 0.07, 0.02, pal.copper, 8)
	b.limb(still + Vector3(0, 0.26, 0), still + Vector3(-0.2, 0.2, 0), 0.016, 0.016, pal.copper)
	b.limb(still + Vector3(-0.2, 0.2, 0), still + Vector3(-0.22, -0.1, 0), 0.016, 0.016, pal.copper)
	b.flat = 1.0
	b.tube(Vector3(0.3, DECK + 0.1, 0.2), Vector3(0.3, DECK + 0.45, 0.2), 0.08, 0.08, pal.elixir, 8)
	b.flat = 0.0
	b.tube(Vector3(0.3, DECK + 0.45, 0.2), Vector3(0.3, DECK + 0.58, 0.2), 0.03, 0.025, pal.dark, 8)


static func _flask(b: Blockout, pal: Dictionary, at: Vector3, r: float) -> void:
	b.flat = 1.0
	b.ball(at, Vector3.ONE * r, pal.elixir)
	b.flat = 0.0
	b.tube(at + Vector3(0, r * 0.8, 0), at + Vector3(0, r * 1.5, 0), r * 0.32, r * 0.28, pal.rope, 8)
