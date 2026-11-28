extends "res://dev/styles/paper_ink_kit/stage.gd"
## Papercraft, take three: cardboard. A model built on a hobby desk at night: a mound of crumpled kraft paper
## patched with green tissue on a cutting mat, towers of corrugated board with foil gears, grinners that are
## squat painted tubes with strip limbs pinned by brads, raffia grass, a tissue pompom for a blast, all in the
## pool of one warm desk lamp.

const PAPER := preload("paper.gdshader")
const POST := preload("paper_post.gdshader")
const MAT := preload("mat.gdshader")

const PAL := {
	skin = Color("d9d2c4"), hair = Color("26221f"), shirt = Color("ece5d3"), stripe = Color("5e5a55"),
	braces = Color("2c2826"), shorts = Color("3b3632"), teeth = Color("fffdf2"), mouth = Color("a8281f"),
	eye = Color("fffdf2"), pupil = Color("1a1714"),
	wood = Color("c9a070"), armour = Color("2c3654"), brass = Color("e6b53c"), tabard = Color("2f8052"),
	steel = Color("d2d9df"), plume = Color("c23a2b"),
	oak = Color("bd9060"), red = Color("b93426"), elixir = Color("62ff80"), copper = Color("c9743e"),
	rope = Color("dccb9d"), dark = Color("3b302a"),
}
const KRAFT: Array[Color] = [Color("cdb087"), Color("c2a47a"), Color("d6ba92"), Color("b89a70")]
const TISSUE: Array[Color] = [Color("7fa868"), Color("94b878"), Color("6c985c")]
const GRINNER := {tubes = true, strips = true, head = 0.2, squash = 0.78, leg = 0.17, girth = 0.2, chest = 1.0,
	arm = 0.4, limb = 0.045, taper = 1.0, hunch = 0.06, grin = 1.2, claws = 0.05, stripes = 4, hands = 1.1,
	eyes = 0.2, teeth = 6, shoulder = 1.0}
const KNIGHT := {head = 0.085, leg = 0.43, flare = 3.0, skirt = 1.3, shoulder = 0.12, waist = 0.07, limb = 0.03,
	crest = 1.2, sword_wide = 1.8, key = 1.3, pauldron = 0.9}
const TOWER := {chunk = 1.7, gear = 1.35, shield = 1.25, flag = 1.2, base = 1.3, top = 0.8, tiers = [0.7, 1.7]}


func _build() -> void:
	var kraft := material(PAPER, {grain = 0.5, sheets = 0.1, backlight = 0.15, glow = 1.3, flecks = 1.0})
	var board := material(PAPER, {grain = 0.4, sheets = 0.12, backlight = 0.0, glow = 1.3, flecks = 0.6, ridges = 1.0})
	env.background_color = Color("0b0908")
	env.ambient_light_color = Color("4a5f80")
	env.ambient_light_energy = 0.8
	env.ssao_enabled = true
	env.ssao_radius = 1.0
	env.ssao_intensity = 3.0
	env.glow_enabled = true
	env.glow_intensity = 0.5
	env.glow_bloom = 0.05
	sun.rotation_degrees = Vector3(-50, 165, 0)
	sun.light_color = Color("ffcf8f")
	sun.light_energy = 1.9
	sun.shadow_blur = 1.6

	var crumple := FastNoiseLite.new()
	crumple.frequency = 0.11
	var mound := func(at: Vector3, _n: Vector3) -> Color:
		var k := Blockout.randf_from(int(at.x * 9.0) + int(at.z * 7.0) * 53)
		if crumple.get_noise_2d(at.x, at.z) + (k - 0.5) * 0.2 > 0.02 and absf(at.x) < 23.0 and absf(at.z) < 23.0:
			return TISSUE[int(k * 31.0) % TISSUE.size()]
		return KRAFT[int(k * 17.0) % KRAFT.size()]
	add_mesh(ground(24.5, 0.9, mound, true, 0.7), kraft)
	var desk := PlaneMesh.new()
	desk.size = Vector2(900, 900)
	add_mesh(desk, material(MAT), Transform3D(Basis.IDENTITY, Vector3(0, -0.04, 0)), false)

	cast(PAL, GRINNER, KNIGHT, TOWER, board)

	var dress := Blockout.new()
	var rng := RandomNumberGenerator.new()
	rng.seed = 19
	for at in spots(1500, 23.0, 5, func(at: Vector3) -> bool: return crumple.get_noise_2d(at.x, at.z) > -0.12):
		for strand in 5:
			var h := rng.randf_range(0.2, 0.5)
			var lean := rng.randf_range(-0.2, 0.2)
			dress.card(at + Vector3(rng.randf_range(-0.1, 0.1), 0, rng.randf_range(-0.1, 0.1)),
				Vector3(rng.randf_range(-1, 1), 0, rng.randf_range(-1, 1)),
				PackedVector2Array([Vector2(-0.012, 0), Vector2(0.012, 0), Vector2(lean * 0.5 + 0.012, h * 0.6),
					Vector2(lean + 0.01, h), Vector2(lean - 0.01, h), Vector2(lean * 0.5 - 0.012, h * 0.6)]), 0.0,
				[Color("c9b458"), Color("8ba04f"), Color("d8c877"), Color("6f8f45")][rng.randi() % 4])
	_blast(dress, rng)
	add_mesh(dress.mesh(Blockout.Mode.FACETED, 6, 0.03), kraft)

	post(POST, {crease = 0.22, seam = 0.5, backdrop = 0, low = Color("0d0a08"), high = Color("050404"),
		sweep = Vector2(110, 260), pool = Vector2(21, 55), vignette = 0.5, warmth = 0.6})


func _blast(b: Blockout, rng: RandomNumberGenerator) -> void:
	var c := blast_at + Vector3(0, 1.3, 0)
	var tints := [Color("3fae5a"), Color("8be06a"), Color("d6f79a"), Color("f4ffe0")]
	for k in 90:
		var dir := Vector3(rng.randf_range(-1, 1), rng.randf_range(-0.3, 1), rng.randf_range(-1, 1)).normalized()
		var long := rng.randf_range(1.0, 1.9)
		var wide := rng.randf_range(0.25, 0.5)
		var held := Blockout.aim(c, c + dir)
		b.flat = 0.6 if k % 2 == 0 else 0.0
		b.plate(Transform3D(held.basis * Basis(Vector3.UP, rng.randf() * TAU), c + dir * 0.2), PackedVector2Array([
			Vector2(-wide * 0.3, 0), Vector2(wide * 0.3, 0), Vector2(wide, long * 0.8), Vector2(wide * 0.5, long),
			Vector2(0, long * 0.86), Vector2(-wide * 0.5, long), Vector2(-wide, long * 0.8)]), 0.0, tints[k % 4])
	b.flat = 0.0
	for k in 14:
		var dir := Vector3(rng.randf_range(-1, 1), rng.randf_range(0.2, 1), rng.randf_range(-1, 1)).normalized()
		var last := c + dir * 1.6
		for link in 9:
			var next := last + dir * 0.2 + Vector3(sin(link * 1.3 + k), -0.04 * link, cos(link * 1.3 + k)) * 0.14
			b.beam(last, next, 0.05, 0.004, tints[(k + 1) % 4])
			last = next
