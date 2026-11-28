extends "res://dev/styles/paper_ink_kit/stage.gd"
## Brush, take two: watercolour. A sunny illustrator's sheet: scratchy sepia line that breaks and wanders, bright
## washes that run past it, bloom and pool at their edges, violet glazes for shadow and the paper left white in
## the light, a wet blue sky. The figures are caricatures: pear-shaped grinners with big ears and noses on thin
## legs, a knight under a great plume, towers on splayed stilts.

const WASH := preload("wash.gdshader")
const POST := preload("brush_post.gdshader")

const SEPIA := Color("3a2a22")
const PAL := {
	skin = Color("c9d3c4"), hair = Color("3a3340"), shirt = Color("f2e6c4"), stripe = Color("c96a4a"),
	braces = Color("5a4636"), shorts = Color("6b6f9c"), teeth = Color("ffffff"), mouth = Color("c23a3a"),
	eye = Color("ffffff"), pupil = Color("2a2228"),
	wood = Color("e0b071"), armour = Color("6f86b5"), brass = Color("f0b93a"), tabard = Color("4fae6a"),
	steel = Color("cfe0ee"), plume = Color("e2483e"),
	oak = Color("c98a4b"), red = Color("e2483e"), elixir = Color("59e36e"), copper = Color("e08a4a"),
	rope = Color("e8d7a6"), dark = Color("5a4a5c"),
}
const GRINNER := {head = 0.16, squash = 0.85, wide = 1.2, leg = 0.42, girth = 0.14, chest = 0.68, arm = 0.5,
	limb = 0.022, taper = 0.7, hunch = 0.35, grin = 1.2, claws = 0.07, hands = 1.4, teeth = 9, eyes = 0.22,
	nose = 0.5, ears = 1.6, stripes = 4}
const KNIGHT := {head = 0.085, leg = 0.52, flare = 2.8, skirt = 0.9, shoulder = 0.1, waist = 0.05, limb = 0.018,
	crest = 2.6, sword = 1.2, pauldron = 1.4, key = 1.0}
const TOWER := {chunk = 0.9, gear = 1.5, base = 1.4, top = 0.6, flag = 1.5, shield = 1.2}


func _build() -> void:
	var look := {wash_light = 0.72, wash_mid = 1.0, glaze = Color("5a4ea6"), glaze_mid = 0.4, glaze_deep = 0.75,
		to_mid = 0.5, to_deep = 0.12, soft = 0.05, ragged = 0.3, leave = 0.9}
	var figures := material(WASH, look)
	env.background_color = Color.WHITE
	sun.rotation_degrees = Vector3(-44, 150, 0)
	sun.shadow_blur = 1.0

	var patches := FastNoiseLite.new()
	patches.frequency = 0.05
	var turf := func(at: Vector3, _n: Vector3) -> Color:
		return Color("8fc25a").lerp(Color("e3d667"), smoothstep(-0.25, 0.3, patches.get_noise_2d(at.x, at.z)))
	var land := material(WASH, look.merged({ground = true, wash_light = 0.8, leave = 2.0}, true))
	add_mesh(ground(60.0, 1.0, turf), land)
	var far := PlaneMesh.new()
	far.size = Vector2(3000, 3000)
	add_mesh(far, material(WASH, {wash_light = 0.0, wash_mid = 0.0, glaze_mid = 0.0, glaze_deep = 0.0}),
		Transform3D(Basis.IDENTITY, Vector3(0, -0.05, 0)), false)
	cast(PAL, GRINNER, KNIGHT, TOWER, figures, Blockout.Mode.SMOOTH, 16)

	var dress := Blockout.new()
	dress.flat = 1.0
	tufts(dress, 1500, 27.0, 4, Vector2(0.03, 0.38), [Color("4f8a3c"), Color("3f7448"), Color("86a83e")], 5,
		func(at: Vector3) -> bool: return patches.get_noise_2d(at.x, at.z) < 0.1)
	burst(dress, [PAL.elixir, Color("d8f57a"), Color.WHITE], SEPIA, 36, Color("d9d3e6"), 10)
	add_mesh(dress.mesh(Blockout.Mode.SMOOTH, 12), figures)

	post(POST, {paper = Color("f6f1e4"), ink = SEPIA, line = 1.9, taper = 0.5, dry = 0.5, bleed = 7.0, pool = 1.0,
		bloom = 0.6, tooth = 0.5, splatter = 0.3, sky = 1, sky_high = Color("3f8fd6"), sky_low = Color("f6ead0"),
		sunward = sun.basis.z, mist = Vector2(70, 260)})
