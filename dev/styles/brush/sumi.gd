extends "res://dev/styles/paper_ink_kit/stage.gd"
## Brush, take one: sumi. Black ink on warm paper, mostly left bare: each figure a few tapering strokes and one
## grey wash, the hill a single graded wash rising out of mist, hills washed in behind, a red sun and a seal.
## Vermilion is kept for the flags and the grins, green for the elixir. The figures are lank and calligraphic.

const WASH := preload("wash.gdshader")
const POST := preload("brush_post.gdshader")

const BLACK := Color("15161b")
const RED := Color("d2452f")
const PAL := {
	skin = Color("e9e9e4"), hair = Color("1c1d24"), shirt = Color("f5f5f0"), stripe = Color("9a9ba0"),
	braces = Color("2a2c33"), shorts = Color("3b3d46"), teeth = Color("ffffff"), mouth = RED,
	eye = Color("ffffff"), pupil = Color("15161b"),
	wood = Color("dcd9d0"), armour = Color("4b4e58"), brass = Color("bcb9ad"), tabard = Color("a2a5ab"),
	steel = Color("eeeeea"), plume = RED,
	oak = Color("aeaba2"), red = RED, elixir = Color("6fd67c"), copper = Color("94918a"),
	rope = Color("d6d3ca"), dark = Color("33353c"),
}
const GRINNER := {head = 0.12, leg = 0.46, girth = 0.09, chest = 0.9, arm = 0.58, limb = 0.02, taper = 0.25,
	hunch = 0.5, grin = 1.05, claws = 0.12, hands = 1.0, teeth = 6, eyes = 0.12, stripes = 0}
const KNIGHT := {head = 0.066, leg = 0.56, flare = 2.6, skirt = 1.6, shoulder = 0.1, waist = 0.045, limb = 0.018,
	crest = 2.4, sword = 1.45, pauldron = 0.8}
const TOWER := {chunk = 0.7, base = 1.05, top = 0.6, flag = 1.6}


func _build() -> void:
	var look := {wash_light = 0.04, wash_mid = 0.5, vivid = 1.3, glaze = BLACK, glaze_mid = 0.22, glaze_deep = 0.8,
		to_mid = 0.5, to_deep = 0.16, soft = 0.09, ragged = 0.3, dry = 0.5}
	var figures := material(WASH, look)
	env.background_color = Color.WHITE
	sun.rotation_degrees = Vector3(-36, 150, 0)
	sun.shadow_blur = 2.0

	var turf := func(at: Vector3, _n: Vector3) -> Color:
		return Color("c6cab9").lerp(Color("eceee6"), smoothstep(16.0, 34.0, Vector2(at.x, at.z).length()))
	add_mesh(ground(60.0, 1.0, turf), material(WASH, look.merged({ground = true, wash_light = 0.0, wash_mid = 0.75,
		glaze_mid = 0.1, glaze_deep = 0.45, to_mid = 0.62, soft = 0.14}, true)))
	var far := PlaneMesh.new()
	far.size = Vector2(3000, 3000)
	add_mesh(far, material(WASH, {wash_light = 0.0, wash_mid = 0.0, glaze_mid = 0.0, glaze_deep = 0.0}),
		Transform3D(Basis.IDENTITY, Vector3(0, -0.05, 0)), false)
	cast(PAL, GRINNER, KNIGHT, TOWER, figures, Blockout.Mode.SMOOTH, 16)

	var dress := Blockout.new()
	dress.flat = 1.0
	tufts(dress, 800, 26.0, 4, Vector2(0.022, 0.5), [BLACK, Color("3a3c44")], 5)
	burst(dress, [PAL.elixir, Color("c5f0c0"), Color.WHITE], BLACK, 46, Color("d9d9d4"), 7)
	add_mesh(dress.mesh(Blockout.Mode.SMOOTH, 12), figures)

	post(POST, {paper = Color("efe6d2"), ink = BLACK, line = 2.6, taper = 1.0, dry = 0.6, bleed = 5.0, pool = 0.5,
		bloom = 0.35, tooth = 0.5, splatter = 0.6, sky = 0, orb = RED, seal = true,
		sunward = Vector3(-way(FACING).x - 0.35, 0.09, -way(FACING).z), mist = Vector2(52, 110)})
