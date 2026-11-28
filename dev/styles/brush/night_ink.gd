extends "res://dev/styles/paper_ink_kit/stage.gd"
## Brush, take three: night ink. Heavy brush and spot blacks under a low moon: whatever the moon does not strike
## is filled solid black with a dry, ragged edge, the rest is flat dull colour, the sky an indigo wash round a
## bare-paper moon, and only eyes, teeth, moonlit grass and the elixir are bright. The figures are hulking:
## broad stooped grinners with huge clawed hands, a heavy-shouldered knight, stout towers.

const WASH := preload("wash.gdshader")
const POST := preload("brush_post.gdshader")

const BLACK := Color("0c0d12")
const PAL := {
	skin = Color("c8cfc6"), hair = Color("16171d"), shirt = Color("d9d2bb"), stripe = Color("6a6f78"),
	braces = Color("1d1e25"), shorts = Color("3b4254"), teeth = Color("ffffff"), mouth = Color("a3352c"),
	eye = Color("ffffff"), pupil = Color("0c0d12"),
	wood = Color("c5a67c"), armour = Color("59688a"), brass = Color("d8ae4e"), tabard = Color("4f8f68"),
	steel = Color("dfe6ec"), plume = Color("b8402f"),
	oak = Color("a8855c"), red = Color("b8402f"), elixir = Color("7dff8e"), copper = Color("bd7a4b"),
	rope = Color("d5c9a6"), dark = Color("2b2c36"),
}
const GRINNER := {head = 0.15, squash = 0.9, wide = 1.1, leg = 0.3, girth = 0.17, chest = 1.45, arm = 0.58,
	limb = 0.05, taper = 0.9, hunch = 0.5, grin = 1.15, claws = 0.11, hands = 2.1, teeth = 6, eyes = 0.16,
	shoulder = 1.2, reach = 0.4, stripes = 0}
const KNIGHT := {head = 0.08, leg = 0.47, flare = 2.4, shoulder = 0.15, waist = 0.075, limb = 0.034, crest = 1.6,
	sword = 1.3, sword_wide = 2.0, pauldron = 1.7}
const TOWER := {chunk = 1.6, gear = 1.3, base = 1.2, top = 0.8, tiers = [0.7, 1.7]}


func _build() -> void:
	var look := {wash_light = 0.85, wash_mid = 0.9, glaze = BLACK, glaze_mid = 0.0, glaze_deep = 1.0, to_mid = 0.5,
		to_deep = 0.3, soft = 0.015, ragged = 0.3, dry = 0.75, gain = 1.8}
	var figures := material(WASH, look)
	env.background_color = Color.WHITE
	sun.rotation_degrees = Vector3(-24, 238, 0)
	sun.shadow_blur = 0.4

	var patches := FastNoiseLite.new()
	patches.frequency = 0.06
	var turf := func(at: Vector3, _n: Vector3) -> Color:
		return Color("4f7285").lerp(Color("3f5c66"), smoothstep(-0.2, 0.3, patches.get_noise_2d(at.x, at.z)))
	add_mesh(ground(60.0, 1.0, turf), material(WASH, look.merged({ground = true, facing = 0.3, to_deep = 0.3,
		dry = 0.2, ragged = 0.1}, true)))
	var far := PlaneMesh.new()
	far.size = Vector2(3000, 3000)
	add_mesh(far, material(WASH, {wash_light = 0.0, wash_mid = 0.0, glaze = Color("3c5a70"), glaze_mid = 1.0,
		glaze_deep = 1.0, to_mid = 2.0, to_deep = 2.0}), Transform3D(Basis.IDENTITY, Vector3(0, -0.05, 0)), false)
	cast(PAL, GRINNER, KNIGHT, TOWER, figures, Blockout.Mode.SMOOTH, 16)

	var dress := Blockout.new()
	dress.flat = 1.0
	tufts(dress, 900, 27.0, 4, Vector2(0.03, 0.42), [BLACK], 5)
	tufts(dress, 500, 27.0, 3, Vector2(0.02, 0.36), [Color.WHITE], 9)
	burst(dress, [PAL.elixir.darkened(0.3), PAL.elixir, Color.WHITE], Color.WHITE, 50, Color("56606e"), 10)
	add_mesh(dress.mesh(Blockout.Mode.SMOOTH, 12), figures)

	post(POST, {paper = Color("e4dcc6"), ink = BLACK, line = 3.0, taper = 0.9, dry = 0.7, bleed = 3.0, pool = 0.4,
		bloom = 0.3, tooth = 0.6, splatter = 1.0, sky = 2, sky_high = Color("1d2a52"), sky_low = Color("56789a"),
		sunward = Vector3(sun.basis.z.x, 0.1, sun.basis.z.z), mist = Vector2(5000, 9000)})
