extends "res://dev/styles/paper_ink_kit/stage.gd"
## Papercraft, take two: shadowbox. Bold coloured card cut flat and stacked or slotted: the hill is a stack of
## contour layers with pale cut edges and pinked fringes of grass, every figure is flat cards slotted through
## each other with big round heads, the sunset sky is layers of cut cloud round a rayed paper sun, the low sun
## rakes long shadows across the layers, and a blast is stacked stars.

const PAPER := preload("paper.gdshader")
const POST := preload("paper_post.gdshader")

const PAL := {
	skin = Color("e7e1f3"), hair = Color("1b1a2b"), shirt = Color("fff6dc"), stripe = Color("8f8aa8"),
	braces = Color("2b2d42"), shorts = Color("2b2d42"), teeth = Color("ffffff"), mouth = Color("d7263d"),
	eye = Color("ffffff"), pupil = Color("1b1a2b"),
	wood = Color("f3c58f"), armour = Color("27306b"), brass = Color("f6b93b"), tabard = Color("1f9d6d"),
	steel = Color("dfe7ee"), plume = Color("e63946"),
	oak = Color("8c4f2b"), red = Color("e63946"), elixir = Color("7dff8a"), copper = Color("e07a3f"),
	rope = Color("f3e2b8"), dark = Color("3a2433"),
}
const FOOT := Color("1c5b5f")
const TOP := Color("cfe05c")
const STEP := 0.45
const GRINNER := {head = 0.2, squash = 0.95, wide = 1.12, leg = 0.27, girth = 0.15, chest = 0.9, arm = 0.42,
	limb = 0.05, taper = 0.9, hunch = 0.16, grin = 1.1, claws = 0.055, hands = 1.5, stripes = 0, teeth = 5,
	eyes = 0.21}
const KNIGHT := {leg = 0.46, flare = 2.6, skirt = 1.1, shoulder = 0.12, waist = 0.07, limb = 0.03, crest = 1.4,
	sword = 1.1, sword_wide = 2.0, key = 1.2, pauldron = 1.1, head = 0.09}
const TOWER := {chunk = 1.9, gear = 1.4, shield = 1.3, flag = 1.3, base = 1.3, top = 0.8, tiers = [0.6, 1.8], bow = 1.1}


func _build() -> void:
	var card := material(PAPER, {grain = 0.12, sheets = 0.12, backlight = 0.5, glow = 0.8})
	env.background_color = FOOT
	env.ambient_light_color = Color("8f83c9")
	env.ambient_light_energy = 0.7
	env.ssao_enabled = true
	env.ssao_radius = 0.9
	env.ssao_intensity = 2.6
	sun.rotation_degrees = Vector3(-21, 232, 0)
	sun.light_color = Color("ffd6a0")
	sun.light_energy = 1.25
	sun.shadow_blur = 0.3

	var layer := func(at: Vector3, n: Vector3) -> Color:
		var c := FOOT.lerp(TOP, clampf(at.y / Siege.HILL, 0.0, 1.0))
		if roundi(at.y / STEP) % 2 == 1:
			c = c.darkened(0.07)
		return c.lerp(Color("fff4d6"), 0.55) if n.y < 0.7 else c
	add_mesh(ground(26.0, 0.25, layer, false, 0.0, STEP), card)
	var far := PlaneMesh.new()
	far.size = Vector2(3000, 3000)
	add_mesh(far, material(PAPER, {tint = FOOT, grain = 0.0}), Transform3D(Basis.IDENTITY, Vector3(0, -0.02, 0)), false)
	var fill := DirectionalLight3D.new()
	fill.rotation_degrees = Vector3(-30, FACING + 25.0, 0)
	fill.light_color = Color("ff9fb0")
	fill.light_energy = 0.4
	add_child(fill)

	cast(PAL, GRINNER, KNIGHT, TOWER, card, Blockout.Mode.SLOTTED, 28)

	var dress := Blockout.new()
	var rng := RandomNumberGenerator.new()
	rng.seed = 11
	for level in range(1, 13):
		var a := rng.randf()
		while a < TAU:
			var lo := 0.0
			var hi := 30.0
			for i in 14:
				var mid := (lo + hi) * 0.5
				if height(sin(a) * mid, cos(a) * mid) > (level - 0.35) * STEP:
					lo = mid
				else:
					hi = mid
			var at := Vector3(sin(a) * (lo - 0.14), level * STEP, cos(a) * (lo - 0.14))
			var clear := lo > 1.2 and rng.randf() < 0.62
			for site in sites:
				clear = clear and site.origin.distance_to(at) > 2.4
			if clear:
				var fringe := PackedVector2Array([Vector2(-0.6, 0), Vector2(0.6, 0)])
				for tooth in 8:
					fringe.append(Vector2(0.6 - (tooth + 0.5) * 0.15, rng.randf_range(0.16, 0.3)))
					fringe.append(Vector2(0.6 - (tooth + 1.0) * 0.15, 0.04))
				dress.card(at, Vector3(sin(a), 0, cos(a)), fringe, 0.0,
					FOOT.lerp(TOP, clampf(level * STEP / Siege.HILL + rng.randf_range(-0.25, 0.05), 0.0, 1.0)))
			a += 1.35 / maxf(lo, 1.5)
	_blast(dress, rng)
	add_mesh(dress.mesh(Blockout.Mode.SLOTTED, 16), card)

	post(POST, {crease = 0.0, seam = 0.55, backdrop = 1, high = Color("ffd98a"), layer_a = Color("54265c"),
		layer_b = Color("c94f6d"), layer_c = Color("f59e5b"), disc = Color("fff6cf"),
		sunward = Vector3(sun.basis.z.x, 0.115, sun.basis.z.z), vignette = 0.35, warmth = 0.4})


func _blast(b: Blockout, rng: RandomNumberGenerator) -> void:
	var c := blast_at + Vector3(0, 1.4, 0)
	var tints := [Color("17694a"), Color("37c866"), Color("c9f55f"), Color("fffbe0")]
	for turn in 3:
		var facing := Basis(Vector3.UP, turn * PI / 3.0 + 0.3)
		for k in 4:
			var r := 2.4 - k * 0.55
			b.flat = 1.0 if k >= 2 else 0.0
			for side: float in ([0.0] if k == 0 else [1.0, -1.0]):
				b.plate(Transform3D(facing, c + facing.z * side * k * 0.07), Blockout.star(r, r * 0.58, 9 + k * 2,
					k * 0.35), 0.0, tints[k])
	b.flat = 0.0
	for k in 46:
		var dir := Vector3(rng.randf_range(-1, 1), rng.randf_range(-0.1, 1), rng.randf_range(-1, 1)).normalized()
		b.card(c + dir * rng.randf_range(2.3, 3.6), Vector3(rng.randf_range(-1, 1), rng.randf_range(-0.3, 0.3),
			rng.randf_range(-1, 1)), Blockout.disc(rng.randf_range(0.06, 0.15), 8), 0.0, tints[1 + k % 3])
