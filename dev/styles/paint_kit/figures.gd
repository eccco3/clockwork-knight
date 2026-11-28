extends RefCounted
## Blockout figures for the style sketches, each shaped by a take's own proportions (`p`) and colours (`c`):
## the grinner, the knight, the trestle tower with its arbalest or staff sling, the lobber's blast, and the
## grass, trees and far hills round them. None borrows a realistic mesh; gameplay heights are kept.

const Forms := preload("res://dev/styles/paint_kit/forms.gd")


static func _low(c: Dictionary, col: Color) -> Color:
	return col.lerp(c.get("deep", Color(0.12, 0.1, 0.25)), c.get("deepen", 0.35))


## A limb of two bones hanging from `root`: `out` swings it sideways, `swing` forward, `bend` folds its joint
## forward (an elbow) or back (a knee, negative). Gives [root, joint, tip, the lower bone's direction].
static func _chain(root: Vector3, side: float, upper: float, lower: float, out: float, swing: float, bend: float) -> Array:
	var d1 := Vector3(side * sin(out), -cos(out) * cos(swing), cos(out) * sin(swing))
	var s2 := swing + bend
	var o2 := out * 0.6
	var d2 := Vector3(side * sin(o2), -cos(o2) * cos(s2), cos(o2) * sin(s2))
	var joint := root + d1 * upper
	return [root, joint, joint + d2 * lower, d2]


static func _on_ball(radii: Vector3, yaw: float, lat: float, out := 1.0) -> Vector3:
	return Vector3(radii.x * cos(lat) * sin(yaw), radii.y * sin(lat), radii.z * cos(lat) * cos(yaw)) * out


## A grin across the front of a head of `radii`: a dark mouth and a row of teeth, square or fanged.
static func _grin(f: Forms, radii: Vector3, p: Dictionary, c: Dictionary) -> void:
	var wide: float = p.get("grin", 1.05)
	var lat0: float = p.get("grin_at", -0.38)
	var curl: float = p.get("grin_curl", 0.32)
	var gape: float = p.get("grin_gape", 0.17)
	var fangs: bool = p.get("fangs", false)
	var n := 5 if f.flat else 12
	for layer in 2:
		var out := 1.02 + 0.025 * layer
		var w := wide * (1.07 if layer == 0 else 1.0)
		var g := gape * (1.5 if layer == 0 else 1.0)
		for k in n:
			var edge := []
			for e in 2:
				var s := lerpf(-1.0, 1.0, float(k + e) / n)
				var taper := sqrt(maxf(1.0 - s * s, 0.0)) * 0.85 + 0.15
				var lat := lat0 + curl * s * s
				edge.append([_on_ball(radii, s * w, lat + g * taper, out), _on_ball(radii, s * w, lat - g * taper, out)])
			var col: Color = c["mouth"]
			if layer == 1:
				col = c["teeth"] if k % 2 == 0 else c["teeth"].darkened(0.14)
			var nrm: Vector3 = (edge[0][0] + edge[1][1]).normalized()
			f.finish = 0.36 if layer == 1 else Forms.MATTE
			if layer == 1 and fangs:
				var mid_low: Vector3 = (edge[0][1] + edge[1][1]) * 0.5
				var mid_top: Vector3 = (edge[0][0] + edge[1][0]) * 0.5
				var half: Vector3 = (edge[0][0] + edge[0][1]) * 0.5
				var half1: Vector3 = (edge[1][0] + edge[1][1]) * 0.5
				f.tri(edge[0][0], edge[1][0], mid_low.lerp(mid_top, 0.3), nrm, nrm, nrm, col, col, col)
				f.tri(edge[0][1], edge[1][1], mid_top.lerp(mid_low, 0.3) + (half1 - half) * 0.5, nrm, nrm, nrm, col, col, col)
			else:
				f.quad(edge[0][1], edge[1][1], edge[1][0], edge[0][0], col, col, nrm)
	f.finish = Forms.MATTE


## A grinner 1.25 m tall facing +Z, feet on the origin. `pose`: stride, reach, out, crouch.
static func grinner(f: Forms, p: Dictionary, c: Dictionary, pose: Dictionary) -> void:
	var leg: float = p.get("leg", 0.36)
	var torso: float = p.get("torso", 0.33)
	var head: Vector3 = p.get("head", Vector3(0.12, 0.13, 0.12))
	var neck: float = p.get("neck", 0.02)
	var hunch: float = p.get("hunch", 0.2)
	var hips: Vector2 = p.get("hips", Vector2(0.1, 0.085))
	var belly: Vector2 = p.get("belly", Vector2(0.12, 0.11))
	var chest: Vector2 = p.get("chest", Vector2(0.115, 0.085))
	var arm: float = p.get("arm", 0.36)
	var arm_r: float = p.get("arm_r", 0.028)
	var leg_r: float = p.get("leg_r", 0.036)
	var hand: float = p.get("hand", 0.04)
	var foot: Vector3 = p.get("foot", Vector3(0.045, 0.03, 0.08))
	var crane: float = p.get("crane", 0.03)
	var stride: float = pose.get("stride", 0.0)
	var crouch: float = pose.get("crouch", 0.15) + p.get("crouch", 0.0)
	var k: float = p.get("tall", 1.25) / (leg * cos(crouch * 0.6) + torso * cos(hunch) + neck + head.y * 1.85)
	var seg := 6 if f.flat else 12
	var skin: Color = c["skin"]
	var shorts: Color = c["shorts"]
	var shirt: Color = c["shirt"]

	var legs := []
	var lowest := 0.0
	for side: float in [-1.0, 1.0]:
		var swing: float = stride * side + crouch * 0.6
		var chain := _chain(Vector3(side * hips.x * 0.6, 0.0, 0.0), side, leg * 0.5, leg * 0.5, p.get("splay", 0.12),
			swing, -crouch * 1.2 - maxf(-stride * side, 0.0) * 0.9)
		legs.append(chain)
		lowest = minf(lowest, chain[2].y)
	f.push(Transform3D(Basis.IDENTITY.scaled(Vector3(k, k, k)), Vector3.ZERO))
	f.at(Vector3(0.0, -lowest + foot.y, 0.0))
	for i in 2:
		var chain: Array = legs[i]
		f.along = true
		f.limb([chain[0], chain[0].lerp(chain[1], 0.55), chain[1], chain[2]],
			[leg_r * 1.35, leg_r * 1.25, leg_r * 0.9, leg_r * 0.7], [shorts, shorts, skin, _low(c, skin)], seg)
		f.along = false
		f.ball(chain[2] + Vector3(0.0, -foot.y * 0.3, foot.z * 0.45), foot, skin, _low(c, skin), seg, 5)

	var spine := Vector3(0.0, cos(hunch), sin(hunch))
	var fore := Vector3(0.0, -sin(hunch), cos(hunch))
	var frame := Basis(Vector3.RIGHT, spine, fore)
	var shape := [[-0.16, hips * 0.55, shorts], [0.0, hips, shorts], [0.22, belly * 0.95, shorts], [0.4, belly, shorts],
		[0.44, belly * 0.98, shirt], [0.75, chest, shirt], [1.0, chest * Vector2(0.9, 0.85), shirt],
		[1.1, Vector2(0.045, 0.045), skin]]
	var bulge: float = p.get("paunch", 0.02)
	var rings := []
	for q in shape:
		var t: float = q[0]
		var centre: Vector3 = spine * (t * torso) + fore * (bulge * sin(clampf(t, 0.0, 1.0) * PI))
		var col: Color = q[2]
		rings.append(f.ring(centre, q[1].x, q[1].y, _low(c, col).lerp(col, clampf(t * 1.3, 0.0, 1.0)), frame))
	f.loft(rings, seg + 2)
	var braces: Color = c.get("braces", shorts)
	for side: float in [-1.0, 1.0]:
		var run := []
		for e in [0.42, 0.6, 0.8, 0.98]:
			var wide: Vector2 = belly.lerp(chest, clampf((e - 0.4) / 0.35, 0.0, 1.0))
			var x: float = side * chest.x * 0.5
			var z: float = wide.y * sqrt(maxf(1.0 - pow(x / wide.x, 2.0), 0.0)) * 1.06
			run.append(spine * (e * torso) + fore * (bulge * sin(e * PI) + z) + Vector3(x, 0.0, 0.0))
		var back := []
		for q: Vector3 in run:
			var along := q.dot(spine)
			var off := q.dot(fore) - bulge * sin(along / torso * PI)
			back.append(q - fore * (off * 2.0))
		back.reverse()
		f.limb(run + [spine * (torso * 1.03) + Vector3(side * chest.x * 0.5, 0.0, 0.0)] + back, [0.014], braces, 4, 0.5)

	var shoulder := spine * torso
	var reach: float = pose.get("reach", 0.0)
	for side: float in [-1.0, 1.0]:
		var swing: float = -stride * side * 0.8 + reach * (1.0 if side > 0.0 else 0.8) + hunch
		var chain := _chain(shoulder + Vector3(side * chest.x * 0.98, -0.015, 0.0), side, arm * 0.5, arm * 0.5,
			pose.get("out", 0.35), swing, 0.35 + reach * 0.3)
		f.along = true
		f.limb([chain[0], chain[1], chain[2]], [arm_r * 1.2, arm_r, arm_r * 0.85], [skin, skin, _low(c, skin)], seg)
		f.along = false
		f.ball(chain[0], Vector3(arm_r, arm_r, arm_r) * 1.45, shirt, null, seg, 5)
		f.ball(chain[2] + chain[3] * hand * 0.6, Vector3(hand, hand * 1.1, hand), skin, _low(c, skin), seg, 5)
		var claws: float = p.get("claws", 0.0)
		if claws > 0.0:
			for j in 3:
				var fan: Vector3 = (chain[3] + Vector3((j - 1) * 0.45, 0.0, 0.25)).normalized()
				f.limb([chain[2] + chain[3] * hand * 0.8, chain[2] + chain[3] * hand + fan * hand * claws],
					[hand * 0.32, 0.0], [skin, c.get("claw", _low(c, skin))], 4, 1.0, false)

	var nod: float = p.get("nod", -0.1) - hunch * 0.3
	f.at(shoulder + spine * neck + Vector3(0.0, head.y * 0.86, 0.0) + fore * crane, Basis(Vector3.RIGHT, nod))
	f.ball(Vector3.ZERO, head, skin, _low(c, skin), seg + 2, 8 if not f.flat else 5)
	var jaw: float = p.get("jaw", 0.0)
	var face := head
	if jaw > 0.0:
		face = Vector3(head.x * (1.0 + jaw * 0.35), head.y * 0.62, head.z * (1.0 + jaw * 0.25))
		f.at(Vector3(0.0, -head.y * 0.42, head.z * 0.12))
		f.ball(Vector3.ZERO, face, skin, _low(c, skin), seg + 2, 6 if not f.flat else 4)
		var lift := {"grin_at": p.get("jaw_grin_at", 0.12)}
		lift.merge(p)
		_grin(f, face, lift, c)
		f.pop()
	else:
		_grin(f, head, p, c)
	var eye: float = p.get("eye", 0.022)
	var eye_at: Vector2 = p.get("eye_at", Vector2(0.42, 0.18))
	for side: float in [-1.0, 1.0]:
		var spot := _on_ball(head, side * eye_at.x, eye_at.y, 0.97)
		f.finish = Forms.GLOWING if c.get("eye_glow", false) else 0.36
		f.ball(spot, Vector3(eye, eye, eye * 0.8), c["eye"], null, 6, 4)
		f.finish = Forms.MATTE
		if not c.get("eye_glow", false):
			f.ball(spot + spot.normalized() * eye * 0.62, Vector3(eye, eye, eye) * 0.48, c["pupil"], null, 5, 3)
		var ear: float = p.get("ear", 0.0)
		if ear > 0.0:
			var root := Vector3(side * head.x * 0.92, head.y * 0.05, -head.z * 0.1)
			f.limb([root, root + Vector3(side * 0.8, 0.55, -0.25).normalized() * ear], [head.y * 0.26, 0.0],
				[skin, _low(c, skin)], 4, 0.4, false)
	var nose: float = p.get("nose", 0.02)
	var tip := _on_ball(head, 0.0, -0.02, 0.96)
	f.limb([tip, tip + Vector3(0.0, -nose * 0.25, nose)], [nose * 0.55 + 0.008, nose * 0.3 + 0.006], [skin, c.get("nose", skin)], 5)
	var cap: Color = c["cap"]
	match p.get("cap", "bowl"):
		"bowl":
			f.ball(Vector3(0.0, head.y * 0.1, -head.z * 0.06), head * 1.07, cap.lightened(0.12), cap, seg + 2, 6, p.get("cap_from", 0.6), 1.0)
		"point":
			f.lathe([[head.x * 1.02, head.y * 0.3, cap.darkened(0.3)], [head.x * 0.8, head.y * 0.75, cap],
				[head.x * 0.3, head.y * 1.3, cap], [0.0, head.y * (1.3 + p.get("cap_tall", 0.6)), cap]], seg, head.z / head.x)
		"flat":
			f.lathe([[head.x * 1.25, head.y * 0.42, cap.darkened(0.3)], [head.x * 1.3, head.y * 0.5, cap],
				[head.x * 0.95, head.y * 0.62, cap], [head.x * 0.9, head.y * 1.02, cap], [0.0, head.y * 1.1, cap]],
				seg + 2, head.z / head.x)
	f.pop()
	f.pop()
	f.pop()


## The knight 1.8 m tall facing +Z, feet on the origin, her sword up.
static func knight(f: Forms, p: Dictionary, c: Dictionary) -> void:
	var leg: float = p.get("leg", 0.5)
	var torso: float = p.get("torso", 0.29)
	var head: Vector3 = p.get("head", Vector3(0.058, 0.07, 0.064))
	var shoulders: float = p.get("shoulders", 0.105)
	var waist: float = p.get("waist", 0.062)
	var hip: float = p.get("hip", 0.085)
	var limb: float = p.get("limb", 1.0)
	var pauldron: float = p.get("pauldron", 0.055)
	var skirt: float = p.get("skirt", 0.2)
	var flare: float = p.get("flare", 0.15)
	var sword: float = p.get("sword", 0.52)
	var blade: float = p.get("blade", 0.022)
	var hand: float = p.get("hand", 0.03)
	var foot: Vector3 = p.get("foot", Vector3(0.036, 0.028, 0.075))
	var arm: float = p.get("arm", 0.36)
	var k: float = 1.8 * p.get("tall", 1.0) / (leg + torso + 0.03 + head.y * 2.15)
	var seg := 6 if f.flat else 12
	var wood: Color = c["wood"]
	var plate: Color = c["plate"]
	var trim: Color = c["trim"]
	var cloth: Color = c["cloth"]
	f.push(Transform3D(Basis.IDENTITY.scaled(Vector3(k, k, k)), Vector3.ZERO))

	var stance: float = p.get("stance", 0.16)
	var lowest := 0.0
	var legs := []
	for side: float in [-1.0, 1.0]:
		var chain := _chain(Vector3(side * hip * 0.55, 0.0, 0.0), side, leg * 0.5, leg * 0.5, stance,
			0.28 * side + 0.08, -0.16 if side > 0.0 else -0.3)
		legs.append(chain)
		lowest = minf(lowest, chain[2].y)
	f.at(Vector3(0.0, -lowest + foot.y, 0.0))
	for chain: Array in legs:
		f.along = true
		f.finish = Forms.POLISHED
		f.limb([chain[0], chain[1]], [0.056 * limb, 0.04 * limb], [plate, _low(c, plate)], seg)
		f.limb([chain[1].lerp(chain[2], 0.12), chain[1].lerp(chain[2], 0.5), chain[2]],
			[0.044 * limb, 0.04 * limb, 0.026 * limb], [plate, plate, _low(c, plate)], seg)
		f.along = false
		f.ball(chain[1] + Vector3(0.0, 0.0, 0.022), Vector3(0.036, 0.042, 0.03) * limb, trim, plate, seg, 5)
		f.ball(chain[2] + Vector3(0.0, -foot.y * 0.35, foot.z * 0.42), foot, plate, _low(c, plate), seg, 5)
		f.finish = Forms.MATTE
		f.ball(chain[2], Vector3(0.024, 0.024, 0.024) * limb, wood, null, 6, 4)

	f.ball(Vector3.ZERO, Vector3(hip, 0.06, hip * 0.8), wood, _low(c, wood), seg, 5)
	f.lathe([[flare, -skirt, _low(c, cloth)], [flare * 0.97, -skirt + 0.012, trim], [flare * 0.95, -skirt + 0.024, cloth],
		[hip * 1.02, 0.02, cloth], [waist * 1.12, 0.075, cloth.lightened(0.1)]], seg + 2, 0.85, false)
	f.lathe([[waist * 1.2, 0.07, trim], [waist * 1.22, 0.09, trim], [waist, 0.095, wood], [waist * 0.96, 0.115, wood],
		[waist * 1.04, 0.125, wood]], seg, 0.82)
	f.finish = Forms.POLISHED
	var chest := [[0.12, waist * 1.1, 0.82, trim], [0.135, waist * 1.14, 0.82, plate], [0.24, shoulders * 0.92, 0.9, plate],
		[0.28, shoulders, 0.8, plate], [torso, shoulders * 0.82, 0.62, plate], [torso + 0.02, 0.03, 1.0, trim]]
	var rings := []
	for q in chest:
		rings.append(f.ring(Vector3(0.0, q[0], 0.0), q[1], q[1] * q[2], q[3]))
	f.loft(rings, seg + 2)
	f.at(Vector3(0.0, 0.235, shoulders * 0.86))
	f.gear(p.get("cog", 0.032), 0.012, 10, trim)
	f.pop()
	f.finish = Forms.MATTE
	f.limb([Vector3(0.0, torso + 0.01, 0.0), Vector3(0.0, torso + 0.05, 0.0)], [0.024], wood, 6, 1.0, false)

	var grip := Vector3.ZERO
	var point := Vector3.UP
	for side: float in [-1.0, 1.0]:
		var right := side < 0.0
		var chain := _chain(Vector3(side * shoulders * 1.02, torso - 0.02, 0.0), side, arm * 0.48, arm * 0.52,
			0.75 if right else 0.55, 1.45 if right else 0.35, 0.95 if right else 0.9)
		f.finish = Forms.POLISHED
		f.ball(chain[0] + Vector3(side * 0.008, 0.012, 0.0), Vector3(pauldron, pauldron * 0.8, pauldron), plate, trim, seg, 5)
		f.along = true
		f.limb([chain[0], chain[1]], [0.032 * limb, 0.027 * limb], [plate, _low(c, plate)], seg)
		f.limb([chain[1], chain[2]], [0.025 * limb, 0.034 * limb], [plate, trim], seg)
		f.along = false
		f.finish = Forms.MATTE
		f.ball(chain[1], Vector3(0.03, 0.03, 0.03) * limb, wood, null, 6, 4)
		f.ball(chain[2] + chain[3] * hand * 0.7, Vector3(hand, hand, hand), wood, _low(c, wood), seg, 5)
		if right:
			grip = chain[2] + chain[3] * hand * 0.7
			point = Vector3(-0.62, 1.0, 0.2).normalized()
		elif p.get("shield", 0.0) > 0.0:
			var r: float = p["shield"]
			f.at(chain[1].lerp(chain[2], 0.6) + Vector3(side * 0.035, 0.0, 0.02), Basis(Vector3.UP, side * 0.9) * Basis(Vector3.RIGHT, PI * 0.5))
			f.finish = Forms.POLISHED
			f.lathe([[r, 0.0, trim], [r, 0.012, trim], [r * 0.9, 0.018, cloth], [r * 0.3, 0.03, cloth.lightened(0.15)],
				[r * 0.26, 0.05, trim], [0.0, 0.07, trim]], seg + 4)
			f.finish = Forms.MATTE
			f.pop()
	var across := point.cross(Vector3.FORWARD).normalized()
	f.at(grip, Basis(across, point, across.cross(point)))
	f.limb([Vector3(0.0, -0.05, 0.0), Vector3(0.0, 0.05, 0.0)], [0.011], c.get("grip", wood.darkened(0.4)), 5)
	f.finish = Forms.POLISHED
	f.ball(Vector3(0.0, -0.062, 0.0), Vector3(0.018, 0.018, 0.018), trim, null, 6, 4)
	f.at(Vector3(0.0, 0.05, 0.0))
	f.box(Vector3(blade * 5.5, 0.016, 0.02), trim)
	f.box(Vector3(blade * 2.0, sword, 0.009), c["steel"], Vector2(0.12, 0.5), c["steel"].lightened(0.25))
	f.pop()
	f.pop()

	f.at(Vector3(0.0, torso + 0.035 + head.y * 0.86, 0.0), Basis(Vector3.RIGHT, -0.06))
	f.finish = Forms.MATTE
	f.ball(Vector3.ZERO, head, c["face"], _low(c, c["face"]), seg + 2, 6)
	for side: float in [-1.0, 1.0]:
		f.ball(_on_ball(head, side * 0.36, -0.08, 0.99), Vector3(0.16, 0.2, 0.1) * head.x, c.get("eyes", Color(0.12, 0.08, 0.12)), null, 5, 3)
	f.finish = Forms.POLISHED
	f.ball(Vector3(0.0, head.y * 0.06, -head.z * 0.1), head * Vector3(1.16, 1.12, 1.2), plate, trim, seg + 2, 6, 0.54, 1.0)
	var ridge := []
	for i in 9:
		var a := lerpf(-0.25, PI * 0.72, i / 8.0)
		ridge.append(Vector3(0.0, head.y * 0.06 + sin(a) * head.y * 1.14, -head.z * 0.1 + cos(a) * head.z * 1.22))
	var crest: float = p.get("crest", 0.008)
	f.limb(ridge, [crest], trim, 4, 2.2)
	f.finish = Forms.MATTE
	var plume: float = p.get("plume", 0.0)
	if plume > 0.0:
		var top := Vector3(0.0, head.y * 1.15, -head.z * 0.1)
		f.limb([top, top + Vector3(0.0, plume * 0.55, -plume * 0.15), top + Vector3(0.0, plume * 0.7, -plume * 0.6),
			top + Vector3(0.0, plume * 0.25, -plume * 1.1), top + Vector3(0.0, -plume * 0.35, -plume * 1.3)],
			[0.012, plume * 0.2, plume * 0.26, plume * 0.2, 0.0], [c["plume"].darkened(0.2), c["plume"]], seg, 0.6, false)
	f.pop()
	f.pop()
	f.pop()


static func _shield(f: Forms, w: float, h: float, c: Dictionary) -> void:
	var edge := [Vector3(-w * 0.5, 0.0, 0.0), Vector3(w * 0.5, 0.0, 0.0), Vector3(w * 0.5, -h * 0.45, 0.0),
		Vector3(w * 0.28, -h * 0.8, 0.0), Vector3(0.0, -h, 0.0), Vector3(-w * 0.28, -h * 0.8, 0.0), Vector3(-w * 0.5, -h * 0.45, 0.0)]
	var mid := Vector3(0.0, -h * 0.42, 0.0)
	for layer in 2:
		var grow := 1.14 if layer == 0 else 1.0
		var col: Color = c["trim"] if layer == 0 else c["red"]
		var z := Vector3(0.0, 0.0, 0.012 * layer)
		for i in edge.size():
			var a: Vector3 = mid + (edge[i] - mid) * grow + z
			var b: Vector3 = mid + (edge[(i + 1) % edge.size()] - mid) * grow + z
			f.tri(mid + z * 1.8, a, b, Vector3.BACK, Vector3.BACK, Vector3.BACK, col.lightened(0.12), col, _low(c, col))
	f.at(mid + Vector3(0.0, 0.0, 0.03))
	f.finish = Forms.POLISHED
	f.gear(w * 0.2, 0.015, 8, c["brass"])
	f.finish = Forms.MATTE
	f.pop()


## A trestle tower standing on the origin and facing +Z, with a deck 2.5 m up: `kind` arrow carries the
## repeating arbalest, lobber the staff sling. `aim` turns the engine.
static func tower(f: Forms, p: Dictionary, c: Dictionary, kind: StringName, aim := 0.0) -> void:
	var deck: float = p.get("deck", 2.5)
	var base: float = p.get("base", 0.95)
	var top: float = p.get("top", 0.6)
	var leg_r: float = p.get("leg_r", 0.075)
	var deck_r: float = p.get("deck_r", 1.0)
	var engine: float = p.get("engine", 1.0)
	var gears: float = p.get("gears", 1.0)
	var flag: float = p.get("flag", 1.0)
	var seg := 5 if f.flat else 8
	var oak: Color = c["oak"]
	var brass: Color = c["brass"]
	var iron: Color = c["iron"]
	var red: Color = c["red"]
	f.push(Transform3D(Basis(Vector3.BACK, p.get("lean", 0.0)) * Basis(Vector3.UP, p.get("twist", 0.0)), Vector3.ZERO))
	var corners := []
	for q in [Vector2(1, 1), Vector2(1, -1), Vector2(-1, -1), Vector2(-1, 1)]:
		var foot := Vector3(q.x * base, -0.5, q.y * base)
		var head := Vector3(q.x * top, deck - 0.08, q.y * top)
		corners.append([foot, head])
		f.along = true
		f.limb([foot, head], [leg_r * 1.2, leg_r], [_low(c, oak), oak], seg)
		f.along = false
		f.finish = Forms.POLISHED
		var shoe := foot.lerp(head, 0.5 / (deck + 0.42))
		f.limb([shoe, foot.lerp(head, 0.78 / (deck + 0.42))], [leg_r * 1.5, leg_r * 1.4], [_low(c, brass), brass], seg, 1.0, false)
		f.finish = Forms.MATTE
	var tiers := [0.5, 1.2, 1.9]
	for i in 4:
		var a: Array = corners[i]
		var b: Array = corners[(i + 1) % 4]
		var at := []
		for h: float in tiers:
			var t := (h * deck / 2.5 + 0.5) / (deck + 0.42)
			at.append([a[0].lerp(a[1], t), b[0].lerp(b[1], t)])
			f.limb(at[-1], [leg_r * 0.72], oak.darkened(0.12), seg)
		f.limb([at[0][0], at[2][1]], [p.get("brace", 0.028)], iron, 4)
		f.limb([at[0][1], at[2][0]], [p.get("brace", 0.028)], iron, 4)
	f.lathe([[deck_r * 0.78, deck - 0.2, _low(c, oak)], [deck_r, deck - 0.11, oak.darkened(0.15)], [deck_r, deck, oak.lightened(0.08)],
		[0.0, deck, oak.lightened(0.12)]], seg * 3)
	f.finish = Forms.POLISHED
	f.at(Vector3(0.0, deck - 0.05, 0.0), Basis(Vector3.RIGHT, PI * 0.5))
	f.gear(deck_r * 1.07, 0.07, int(22 * gears), brass, brass.darkened(0.2))
	f.pop()
	var rail := []
	for i in 13:
		var a := TAU * i / 12.0
		var post := Vector3(sin(a), 0.0, cos(a)) * deck_r * 0.93 + Vector3(0.0, deck, 0.0)
		rail.append(post + Vector3(0.0, 0.26, 0.0))
		if i < 12:
			f.limb([post, post + Vector3(0.0, 0.26, 0.0)], [0.018], iron, 4, 1.0, false)
	f.limb(rail, [0.02], brass, 4, 1.0, false)
	f.finish = Forms.MATTE
	var shield: float = p.get("shield", 1.0)
	for i in 4:
		var a := TAU * i / 4.0
		f.at(Vector3(sin(a), 0.0, cos(a)) * (top + 0.14) + Vector3(0.0, deck - 0.22, 0.0), Basis(Vector3.UP, a) * Basis(Vector3.RIGHT, 0.14))
		_shield(f, 0.48 * shield, 0.6 * shield, c)
		f.pop()
	for side: float in [-1.0, 1.0]:
		f.limb([Vector3(side * 0.2, -0.1, -base - 0.75), Vector3(side * 0.2, deck + 0.3, -deck_r * 0.98)], [0.03], oak.darkened(0.2), 4)
	for i in 8:
		var t := (i + 0.6) / 8.5
		var rung := Vector3(0.0, -0.1, -base - 0.75).lerp(Vector3(0.0, deck + 0.3, -deck_r * 0.98), t)
		f.limb([rung - Vector3(0.2, 0, 0), rung + Vector3(0.2, 0, 0)], [0.02], oak.darkened(0.1), 4, 1.0, false)
	f.at(Vector3(0.0, 0.62 * deck / 2.5 + 0.1, 0.0), Basis(Vector3.RIGHT, PI * 0.5))
	f.lathe([[0.2, -0.36, brass], [0.3, -0.33, brass], [0.31, -0.27, red], [0.33, 0.0, red.lightened(0.1)], [0.31, 0.27, red],
		[0.3, 0.33, brass], [0.2, 0.36, brass]], seg * 2)
	f.pop()
	f.limb([Vector3(0.0, 0.8, 0.0), Vector3(0.0, deck - 0.2, 0.0)], [0.035], iron, 5, 1.0, false)
	f.finish = Forms.POLISHED
	f.at(Vector3(0.0, deck - 0.42, 0.0), Basis(Vector3.RIGHT, PI * 0.5))
	f.gear(0.36 * gears, 0.04, 14, brass)
	f.pop()
	f.finish = Forms.MATTE
	var mast := Vector3(-deck_r * 0.82, deck, -deck_r * 0.42)
	var high := mast + Vector3(0.0, 2.5 * flag, 0.0)
	f.limb([mast, high], [0.026, 0.02], iron, 4)
	f.finish = Forms.POLISHED
	f.ball(high + Vector3(0.0, 0.05, 0.0), Vector3(0.05, 0.07, 0.05), brass, null, 6, 4)
	f.finish = Forms.MATTE
	var upper := []
	var lower := []
	var cols := []
	for i in 7:
		var t := i / 6.0
		var wave := Vector3(0.95 * flag * t, -0.1 * t * flag, sin(t * 7.0 + 0.6) * 0.1 * t * flag)
		upper.append(high + Vector3(0.0, -0.05, 0.0) + wave)
		lower.append(high + Vector3(0.0, -0.05 - 0.55 * flag * (1.0 - 0.35 * t), 0.0) + wave + Vector3(0.0, 0.0, sin(t * 6.0) * 0.05))
		cols.append(c["flag"].darkened(0.18 * (0.5 + 0.5 * sin(t * 7.0))))
	f.ribbon(upper, lower, cols)

	f.at(Vector3(0.0, deck, 0.0), Basis(Vector3.UP, aim).scaled(Vector3(engine, engine, engine)))
	f.lathe([[0.44, 0.0, iron], [0.44, 0.07, iron.lightened(0.1)], [0.0, 0.07, iron.lightened(0.15)]], seg * 2)
	if kind == &"arrow":
		_arbalest(f, c, gears, seg)
	else:
		_sling(f, c, gears, seg)
	f.pop()
	f.pop()


static func _arbalest(f: Forms, c: Dictionary, gears: float, seg: int) -> void:
	var oak: Color = c["oak"].lightened(0.12)
	var brass: Color = c["brass"]
	for side: float in [-1.0, 1.0]:
		f.at(Vector3(side * 0.2, 0.07, -0.05))
		f.box(Vector3(0.08, 0.62, 0.3), _low(c, oak), Vector2(1.0, 0.45), oak)
		f.pop()
		f.finish = Forms.POLISHED
		f.at(Vector3(side * 0.27, 0.56, -0.1), Basis(Vector3.UP, PI * 0.5))
		f.gear(0.36 * gears, 0.04, 16, brass)
		f.pop()
		f.at(Vector3(side * 0.3, 0.3, 0.2), Basis(Vector3.UP, PI * 0.5))
		f.gear(0.15 * gears, 0.04, 9, brass.darkened(0.1))
		f.pop()
		f.finish = Forms.MATTE
	f.at(Vector3(0.0, 0.6, -0.05), Basis(Vector3.RIGHT, -0.42))
	f.at(Vector3(0.0, -0.06, -0.55), Basis(Vector3.RIGHT, PI * 0.5))
	f.box(Vector3(0.15, 1.6, 0.13), oak, Vector2(0.8, 0.85), oak.lightened(0.1))
	f.pop()
	f.at(Vector3(0.0, 0.07, -0.42))
	f.box(Vector3(0.36, 0.44, 0.62), c["red"], Vector2.ONE, c["red"].lightened(0.12))
	f.at(Vector3(0.0, 0.44, 0.0))
	f.box(Vector3(0.4, 0.05, 0.66), c["iron"])
	f.pop()
	f.finish = Forms.POLISHED
	for z in [-0.2, 0.2]:
		f.at(Vector3(0.0, 0.0, z))
		f.box(Vector3(0.38, 0.46, 0.05), brass)
		f.pop()
	f.pop()
	var bow := []
	var radii := []
	for i in 9:
		var s := lerpf(-1.0, 1.0, i / 8.0)
		bow.append(Vector3(s * 0.82, 0.02, 0.95 - 0.3 * s * s))
		radii.append(lerpf(0.042, 0.018, absf(s)))
	f.limb(bow, radii, c["steel"], 5, 0.6)
	f.finish = Forms.MATTE
	f.limb([bow[0], Vector3(0.0, 0.04, 0.1), bow[8]], [0.012], c["cord"], 4, 1.0, false)
	f.limb([Vector3(0.0, 0.03, 0.1), Vector3(0.0, 0.03, 1.12)], [0.014, 0.01], c["cord"].lightened(0.2), 4, 1.0, false)
	f.pop()


static func _sling(f: Forms, c: Dictionary, gears: float, seg: int) -> void:
	var oak: Color = c["oak"].lightened(0.12)
	var brass: Color = c["brass"]
	for side: float in [-1.0, 1.0]:
		f.limb([Vector3(side * 0.3, 0.05, 0.0), Vector3(side * 0.1, 1.3, 0.0)], [0.06, 0.045], [_low(c, oak), oak], seg)
	f.finish = Forms.POLISHED
	f.limb([Vector3(-0.2, 1.22, 0.0), Vector3(0.2, 1.22, 0.0)], [0.03], brass, 5)
	f.at(Vector3(0.17, 1.22, 0.0), Basis(Vector3.UP, PI * 0.5))
	f.gear(0.4 * gears, 0.04, 18, brass)
	f.pop()
	f.at(Vector3(-0.17, 0.75, 0.05), Basis(Vector3.UP, PI * 0.5))
	f.gear(0.2 * gears, 0.04, 10, brass.darkened(0.1))
	f.pop()
	f.finish = Forms.MATTE
	var way := Vector3(0.0, sin(1.15), -cos(1.15))
	var pivot := Vector3(0.0, 1.22, 0.0)
	var tip := pivot + way * 2.0
	f.along = true
	f.limb([pivot - way * 0.55, pivot, tip], [0.05, 0.045, 0.026], [oak.darkened(0.15), oak, oak.lightened(0.1)], seg)
	f.along = false
	f.finish = Forms.POLISHED
	f.ball(pivot - way * 0.6, Vector3(0.14, 0.14, 0.14), c["iron"], null, seg + 2, 5)
	f.limb([tip - way * 0.12, tip], [0.034], brass, 5)
	f.finish = Forms.MATTE
	var pouch := tip + Vector3(0.0, -0.62, -0.12)
	f.limb([tip, pouch + Vector3(0.07, 0.05, 0.0)], [0.011], c["cord"], 4, 1.0, false)
	f.limb([tip, pouch + Vector3(-0.07, 0.05, 0.0)], [0.011], c["cord"], 4, 1.0, false)
	f.ball(pouch + Vector3(0.0, -0.04, 0.0), Vector3(0.12, 0.08, 0.12), c["cord"].darkened(0.3), null, seg, 4, 0.0, 0.55)
	_flask(f, c, pouch + Vector3(0.0, 0.04, 0.0), 0.1, seg)
	f.finish = Forms.POLISHED
	f.ball(Vector3(0.0, 0.3, 0.5), Vector3(0.22, 0.2, 0.22), c["copper"], _low(c, c["copper"]), seg + 2, 6)
	f.limb([Vector3(0.0, 0.46, 0.5), Vector3(0.0, 0.66, 0.5), Vector3(0.0, 0.78, 0.62), Vector3(0.0, 0.7, 0.8)],
		[0.07, 0.04, 0.03, 0.02], c["copper"].lightened(0.1), 5, 1.0, false)
	f.finish = Forms.MATTE
	for i in 3:
		_flask(f, c, Vector3(-0.5 + i * 0.16, 0.16, -0.45 - i * 0.05), 0.075, seg)
	f.limb([Vector3(0.35, 0.0, -0.3), Vector3(0.35, -0.9, -0.3)], [0.014], c["iron"], 4, 1.0, false)
	f.ball(Vector3(0.35, -0.98, -0.3), Vector3(0.09, 0.1, 0.09), c["iron"], null, seg, 4)


static func _flask(f: Forms, c: Dictionary, at: Vector3, r: float, seg: int) -> void:
	f.finish = 0.18
	f.ball(at, Vector3(r, r, r), c["elixir"], c["elixir"].darkened(0.25), seg, 5)
	f.finish = Forms.MATTE
	f.limb([at + Vector3(0.0, r * 0.8, 0.0), at + Vector3(0.0, r * 1.5, 0.0)], [r * 0.3], c["cord"], 4, 1.0, false)


## A lobber's blast `size` metres across the middle, on the origin. `p.kind`: billow, tongue or shard.
## `age` runs from 0, the flash, to 1, smoke.
static func blast(f: Forms, p: Dictionary, c: Dictionary, size: float, age: float, salt: int) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = salt
	var kind: String = p.get("kind", "billow")
	var seg := 6 if f.flat else 12
	var core: Color = c["blast_core"]
	var fire: Color = c["blast_fire"]
	var deep: Color = c["blast_deep"]
	var smoke: Color = c["blast_smoke"]
	var heart := Vector3(0.0, size * 0.34, 0.0)
	f.finish = 0.7
	f.lathe([[size * 0.8, 0.03, c["blast_smoke"]], [size * 0.5, 0.05, c["blast_pool"].lerp(c["blast_smoke"], age)],
		[0.0, 0.07, c["blast_pool"].lerp(c["blast_smoke"], age)]], seg * 2)
	var lobes := int(p.get("lobes", 10))
	for i in lobes:
		var way := Vector3(rng.randf_range(-1, 1), rng.randf_range(-0.25, 1.0), rng.randf_range(-1, 1)).normalized()
		var r := size * rng.randf_range(0.14, 0.25)
		f.finish = lerpf(0.12, 0.8, age)
		var col := fire.lerp(deep, rng.randf() * 0.7 + age * 0.3).lerp(smoke, age * 0.8)
		f.ball(heart + way * size * (0.44 + 0.12 * age), Vector3(r, r * 0.9, r), col, col.lerp(deep, 0.5), seg, 6)
	f.finish = Forms.MATTE
	for i in int(p.get("puffs", 7) * (0.3 + age)):
		var way := Vector3(rng.randf_range(-1, 1), rng.randf_range(0.5, 1.4), rng.randf_range(-1, 1)).normalized()
		var r := size * rng.randf_range(0.14, 0.26)
		f.ball(heart + way * size * (0.62 + 0.25 * age) + Vector3(0.0, size * 0.35 * age, 0.0), Vector3(r, r * 0.85, r),
			smoke.lerp(fire, 0.35 * (1.0 - age)).lightened(0.2), smoke, seg, 5)
	if age < 0.7:
		f.finish = Forms.GLOWING
		var bright := size * 0.42 * (1.0 - age)
		f.ball(heart, Vector3(bright, bright, bright), core, fire, seg + 2, 6)
		var spikes := int(p.get("spikes", 10))
		for i in spikes:
			var way := Vector3(rng.randf_range(-1, 1), rng.randf_range(-0.1, 1.1), rng.randf_range(-1, 1)).normalized()
			var far: float = size * rng.randf_range(0.6, 1.05) * p.get("spike_len", 1.0)
			var bend := Vector3(0.0, far * 0.45, 0.0) if kind == "tongue" else Vector3.ZERO
			f.limb([heart + way * size * 0.1, heart + way * far * 0.55 + bend * 0.4, heart + way * far + bend],
				[size * p.get("spike_r", 0.1), size * p.get("spike_r", 0.1) * 0.6, 0.0], [core, fire, fire.lerp(deep, 0.5)],
				5 if kind != "shard" else 3, 1.0, false)
		for i in 18:
			var way := Vector3(rng.randf_range(-1, 1), rng.randf_range(0.0, 1.2), rng.randf_range(-1, 1)).normalized()
			var r := size * rng.randf_range(0.012, 0.03)
			f.ball(heart + way * size * rng.randf_range(0.7, 1.3), Vector3(r, r, r), core, null, 4, 3)
	f.finish = Forms.MATTE


## A tuft of grass on the origin, lit as the ground it stands on. `kind`: leaf, wisp, dab, shard or crystal.
static func tuft(f: Forms, kind: String, root: Color, tip: Color, salt: int) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = salt
	var blades := {"leaf": 6, "wisp": 7, "dab": 3, "shard": 3, "crystal": 3}
	for i in blades[kind]:
		var a := rng.randf() * TAU
		var way := Vector3(sin(a), 0.0, cos(a))
		var side := Vector3(cos(a), 0.0, -sin(a))
		var tall := rng.randf_range(0.7, 1.0)
		var at := way * rng.randf_range(0.0, 0.12)
		match kind:
			"leaf":
				var l := []
				var r := []
				var cols := []
				for j in 5:
					var t := j / 4.0
					var mid := at + Vector3(0.0, tall * t * (1.0 - 0.25 * t), 0.0) + way * (0.55 * t * t)
					var w := 0.085 * sin(lerpf(0.25, 1.0, t) * PI)
					l.append(mid - side * w)
					r.append(mid + side * w)
					cols.append(root.lerp(tip, t))
				f.ribbon(l, r, cols, Vector3.UP)
			"wisp":
				var l := []
				var r := []
				var cols := []
				for j in 4:
					var t := j / 3.0
					var mid := at + Vector3(0.0, tall * 1.25 * t, 0.0) + way * (0.3 * t * t)
					var w := 0.022 * (1.0 - t)
					l.append(mid - side * w)
					r.append(mid + side * w)
					cols.append(root.lerp(tip, t * t))
				f.ribbon(l, r, cols, Vector3.UP)
			"dab":
				var mid := at + Vector3(0.0, 0.05 + 0.12 * i, 0.0)
				var up := (Vector3.UP * 0.55 + way * 0.8).normalized() * tall * 0.75
				f.ribbon([mid - side * 0.11, mid - side * 0.13 + up * 0.5, mid - side * 0.07 + up],
					[mid + side * 0.11, mid + side * 0.13 + up * 0.5, mid + side * 0.07 + up],
					[root, root.lerp(tip, 0.6), tip], Vector3.UP)
			"shard":
				var peak := at + Vector3(0.0, tall, 0.0) + way * 0.25
				f.tri(at - side * 0.09, at + side * 0.09, peak, Vector3.UP, Vector3.UP, Vector3.UP, root, root, tip)
			"crystal":
				f.limb([at, at + (Vector3.UP + way * 0.35).normalized() * tall], [0.06, 0.0], [root, tip], 3, 1.0, false)


## A tree or a stone standing on the origin, `s` metres tall. `kind`: round, cypress, pine, poplar, spire, rock.
static func tree(f: Forms, kind: String, c: Dictionary, s: float, salt: int) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = salt
	var leaf: Color = c["leaf"]
	var dark: Color = c["leaf_low"]
	var bark: Color = c["bark"]
	var seg := 5 if f.flat else 10
	match kind:
		"round":
			f.limb([Vector3(0, -0.3, 0), Vector3(0.05 * s, s * 0.45, 0)], [s * 0.06, s * 0.035], [_low(c, bark), bark], seg, 1.0, false)
			for i in 5:
				var off := Vector3(rng.randf_range(-1, 1), rng.randf_range(-0.3, 0.6), rng.randf_range(-1, 1)) * s * 0.2
				var r := s * rng.randf_range(0.2, 0.3)
				f.ball(Vector3(0, s * 0.68, 0) + off, Vector3(r, r * 0.85, r), leaf.lerp(c.get("leaf_hi", leaf), rng.randf()), dark, seg, 6)
		"cypress":
			var pts := []
			var radii := []
			var cols := []
			for i in 8:
				var t := i / 7.0
				pts.append(Vector3(sin(t * 5.0 + salt) * 0.05 * s, t * s, cos(t * 4.0 + salt) * 0.05 * s))
				radii.append(s * 0.13 * sin(lerpf(0.12, 1.0, t) * PI) + 0.02)
				cols.append(dark.lerp(leaf, t))
			f.along = true
			f.limb(pts, radii, cols, seg, 1.0, false)
			f.along = false
		"pine":
			f.limb([Vector3(0, -0.3, 0), Vector3(0, s * 0.3, 0)], [s * 0.04], bark, 4, 1.0, false)
			for i in 3:
				var y := s * (0.18 + 0.26 * i)
				var r := s * (0.26 - 0.06 * i)
				f.lathe([[r, y, dark], [0.0, y + s * 0.36, leaf]], seg)
		"poplar":
			f.limb([Vector3(0, -0.3, 0), Vector3(0, s * 0.3, 0)], [s * 0.03], bark, 4, 1.0, false)
			f.ball(Vector3(0, s * 0.58, 0), Vector3(s * 0.14, s * 0.44, s * 0.14), leaf, dark, seg, 7)
		"spire":
			for i in 3:
				var way := Vector3(rng.randf_range(-0.3, 0.3), 1.0, rng.randf_range(-0.3, 0.3)).normalized()
				var h := s * rng.randf_range(0.5, 1.0)
				f.limb([Vector3(i * 0.2 * s - 0.2 * s, -0.3, 0), way * h], [s * 0.1, 0.0], [dark, leaf], 4, 1.0, false)
		"rock":
			f.ball(Vector3(0, s * 0.25, 0), Vector3(s * 0.6, s * 0.45, s * 0.5), c["rock"], _low(c, c["rock"]), 6, 4)
