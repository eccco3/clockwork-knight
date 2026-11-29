extends "res://dev/styles/cel/stage.gd"
## Anime, take two: curse, after the rendering of Jujutsu Kaisen's television series. Drawn hard: black
## outlines of uneven weight, two tones with the shade sunk to indigo and a knife-edge highlight, saturated
## accents against a dark dusk. Its blast is effects animation: black ink shapes rimmed in neon, slashes and
## forked bolts. Long-limbed, sharp figures; towers as black iron spires.

const AnimeTowers := preload("towers.gd")

const TITLE := "curse, after Jujutsu Kaisen (television, 2020 and 2023)"
const IDEA := "Drawn hard and lit for menace. Black outlines swell and thin along every silhouette and crease; two tones, the shade sunk to deep indigo behind a hard edge, with a knife-edge highlight on the lit side; saturated reds, cobalt and brass burn against a dark magenta dusk under a moon. The blast is effects animation: black ink stars, slashes and forked bolts rimmed in neon green round a white core. Gaunt wedge-chested grinners with great claws, a long-legged knight with a long blade, towers as black iron spires on four talons with lanterns and banners."
const BUILD := "To build: figures in exaggerated long-limbed proportion with hard creases where ink should fall, one two-tone material with highlight, a hull per figure, a depth-and-normal line pass (about 0.3 ms), effects as animated cut meshes with a neon hull and glow (about 0.4 ms while blasts fly), a sky shader. Estimate 3 ms GPU on the worst mob, unmeasured. Lines and their weight ride the surfaces and hold; one-pixel lines on far figures are thinned to stop shimmer. Impacts would add two-frame inverted flashes, not shown."

const PAL := {skin = Color("8fe0c4"), hair = Color("16131f"), shirt = Color("ece6f2"), stripe = Color("b9b2c8"),
	braces = Color("d1243a"), shorts = Color("2f2a52"), mouth = Color("c2182e"), eye = Color("ffe14d"),
	wood = Color("efd2a8"), armour = Color("3558d6"), brass = Color("f5b93a"), tabard = Color("e02a3c"),
	plume = Color("e02a3c"), steel = Color("eef4ff"), oak = Color("4a3a52"), red = Color("e02a3c"),
	elixir = Color("5dff96"), iron = Color("3a3658"), plaster = Color("efe8dc"), lantern = Color("ffc861"),
	dark = Color("16131f"), rope = Color("d8d0e0")}
const GRINNER := {head = 0.12, wide = 1.25, squash = 0.85, leg = 0.43, girth = 0.07, chest = 1.75, shoulder = 1.45,
	arm = 0.64, limb = 0.021, taper = 0.4, hunch = 0.55, grin = 1.15, teeth = 11, claws = 0.17, hands = 1.7,
	reach = 0.5, eyes = 0.2, ears = 2.4, stripes = 0, hairline = 0.4}
const KNIGHT := {head = 0.056, leg = 0.58, shoulder = 0.125, waist = 0.042, limb = 0.018, pauldron = 1.35,
	crest = 2.0, sword = 1.6, sword_wide = 0.85, flare = 2.6, skirt = 1.25, key = 1.2}
const INK := Color("0a0814")


func _build() -> void:
	var pal := BASE.merged(PAL, true)
	var look := {bands = 2, edge = 0.1, soft = 0.003, lit = Color("eaf0ff"), shade = Color("5a4fa0"),
		shade_add = Color("05030f"), rim = Color("9fb6ff"), rim_at = 0.8, rim_lit = 1.0, flat_gain = 2.2}
	var turf := look.merged({ground = true, edge = 0.3, rim = Color.BLACK, patch_tint = Color("8fc4b0"),
		patch_size = 6.0, patch_share = 0.4}, true)
	sun.rotation_degrees = Vector3(-32, 118, 0)
	sun.shadow_blur = 0.0
	sun.shadow_normal_bias = 3.0
	add_mesh(ground(60.0, 0.5, func(_at: Vector3, _n: Vector3) -> Color: return Color("2c6a5c")), material(CEL, turf))
	plain(material(CEL, turf.merged({tint = Color("2c6a5c")})))
	figures(pal, GRINNER, KNIGHT, AnimeTowers.spire, material(CEL, look),
		material(HULL, {width = 2.6, thin = 0.3, ink = INK}))

	var grass := Blockout.new()
	grass.flat = 1.0
	tufts(grass, 900, 30.0, 3, Vector2(0.03, 0.42), [INK, INK, Color("1f5a50")], 5)
	add_mesh(grass.mesh(Blockout.Mode.SMOOTH, 8), material(CEL, look.merged({flat_gain = 1.0}, true)),
		Transform3D.IDENTITY, false)
	_ink_blast(pal.elixir, look)

	env.glow_enabled = true
	env.glow_intensity = 0.8
	env.glow_hdr_threshold = 1.1
	env.glow_blend_mode = Environment.GLOW_BLEND_MODE_SCREEN
	post(FINISH, {zenith = Color("0d0b2e"), horizon = Color("3a2a8c"), haze = Color("9a3d86"),
		sunward = Vector3(sun.basis.z.x, 0.42, sun.basis.z.z), disc = Color("f4f0ff"), disc_size = 0.05,
		halo = Color("1a1a40"), halo_size = 0.5, stars = 0.7, clouds = 2, cloud_lit = Color("c2609a"),
		cloud_shade = Color("2c2466"), cover = 0.42, air = Vector2(120, 1100), line = 1.5, ink = INK, crease = 1.0,
		wobble = 0.85, saturation = 1.12, contrast = 1.08, vignette = 0.3})


## The blast as cut ink: black stars on crossed cards round a white core, crescent slashes, forked bolts and
## flying shards, all flat black; a hull in `neon` rims every shape.
func _ink_blast(neon: Color, look: Dictionary) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 11
	var c := blast_at + Vector3(0, 1.3, 0)
	var ink := Blockout.new()
	ink.flat = 1.0
	for turn in 3:
		var facing := Basis(Vector3.UP, turn * PI / 3.0 + 0.2)
		ink.plate(Transform3D(facing, c), Blockout.star(2.5, 0.85, 9, turn * 0.5), 0.0, INK)
	for k in 7:
		var facing := Basis(Vector3.UP, rng.randf() * TAU) * Basis(Vector3.RIGHT, rng.randf_range(-0.9, 0.9)) \
			* Basis(Vector3.BACK, rng.randf() * TAU)
		ink.plate(Transform3D(facing, c), _crescent(rng.randf_range(2.2, 3.4), rng.randf_range(1.2, 2.2),
			rng.randf_range(0.18, 0.4)), 0.0, INK)
	for k in 6:
		var dir := Vector3(rng.randf_range(-1, 1), rng.randf_range(0.0, 1), rng.randf_range(-1, 1)).normalized()
		var at := c + dir * 1.2
		for i in 5:
			var next := at + (dir + Vector3(rng.randf_range(-1, 1), rng.randf_range(-1, 1), rng.randf_range(-1, 1)) * 0.75) * 0.62
			ink.tube(at, next, 0.09 - i * 0.017, 0.073 - i * 0.017, INK, 4)
			if i == 2:
				ink.tube(at, at + (next - at).rotated(Vector3.UP, 1.0) * 1.3, 0.04, 0.0, INK, 4)
			at = next
	for k in 26:
		var dir := Vector3(rng.randf_range(-1, 1), rng.randf_range(-0.05, 1), rng.randf_range(-1, 1)).normalized()
		var from := rng.randf_range(2.6, 4.4)
		ink.tube(c + dir * from, c + dir * (from + rng.randf_range(0.25, 0.9)), rng.randf_range(0.03, 0.09), 0.0, INK, 3)
	var cut := ink.mesh(Blockout.Mode.SMOOTH, 8)
	add_mesh(cut, material(CEL, look.merged({flat_gain = 1.0}, true)), Transform3D.IDENTITY, false)
	add_mesh(hull_of(cut), material(HULL, {width = 5.0, thin = 0.6, near = 20.0, ink = neon, gain = 2.6}),
		Transform3D.IDENTITY, false)

	var core := Blockout.new()
	core.flat = 1.0
	for turn in 3:
		var facing := Basis(Vector3.UP, turn * PI / 3.0 + 0.2)
		for side: float in [1.0, -1.0]:
			core.plate(Transform3D(facing, c + facing.z * side * 0.05), Blockout.star(1.5, 0.5, 9, turn * 0.5 + 0.3), 0.0, neon)
			core.plate(Transform3D(facing, c + facing.z * side * 0.1), Blockout.star(0.9, 0.3, 7, turn * 0.5), 0.0, Color.WHITE)
	add_mesh(core.mesh(Blockout.Mode.SMOOTH, 8), material(CEL, look.merged({flat_gain = 3.0}, true)),
		Transform3D.IDENTITY, false)


## A brush slash: an arc `sweep` radians round at radius r, `thick` at its middle and pointed at both ends.
static func _crescent(r: float, sweep: float, thick: float) -> PackedVector2Array:
	var poly := PackedVector2Array()
	for i in 13:
		poly.append(Vector2.from_angle(sweep * (i / 12.0 - 0.5)) * r)
	for i in range(11, 0, -1):
		poly.append(Vector2.from_angle(sweep * (i / 12.0 - 0.5)) * (r - thick * sin(PI * i / 12.0)))
	return poly
