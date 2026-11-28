extends "res://dev/styles/paper_ink_kit/stage.gd"
## Engraving, take three: chiaroscuro. A night drawing on blue-grey paper in three tones: pen hatching for the
## dark, the paper for the middle, white heightening where the moon strikes, thin washes of rust and green,
## doubled sketchy outlines. The grinners are top-heavy, long-armed and stooped; the elixir is the one bright
## thing on the sheet.

const INK := preload("ink.gdshader")
const PLATE := preload("plate.gdshader")

const BLACK := Color("14161b")
const PAL := {
	skin = Color("cfd3d6"), hair = Color("2d2f36"), shirt = Color("e3e1d6"), stripe = Color("6f7480"),
	braces = Color("2d2f36"), shorts = Color("4a4d57"), teeth = Color("ffffff"), mouth = Color("8c3b30"),
	eye = Color("ffffff"), pupil = Color("14161b"),
	wood = Color("c9ab8a"), armour = Color("5a6478"), brass = Color("d9b25a"), tabard = Color("6f9a72"),
	steel = Color("dfe5ea"), plume = Color("b4543f"),
	oak = Color("b89a7c"), red = Color("b4543f"), elixir = Color("9dffa6"), copper = Color("c98558"),
	rope = Color("d8d0b8"), dark = Color("3a3d47"),
}
const GRINNER := {head = 0.13, squash = 0.95, wide = 1.05, leg = 0.3, girth = 0.15, chest = 1.35, arm = 0.6,
	limb = 0.04, taper = 0.85, hunch = 0.55, grin = 1.0, claws = 0.09, hands = 1.9, teeth = 7, eyes = 0.15,
	shoulder = 1.15, reach = 0.35, stripes = 0}
const KNIGHT := {head = 0.075, leg = 0.5, flare = 2.1, shoulder = 0.13, waist = 0.062, limb = 0.026, crest = 1.5,
	sword = 1.15, pauldron = 1.35}
const TOWER := {chunk = 1.15, gear = 1.2}


func _build() -> void:
	var look := {mode = 2, pixels = 6.0, wash = 0.4, local = 0.45, dim = 0.1, white = 1.0, gain = 1.9, ink = BLACK}
	var figures := material(INK, look)
	env.background_color = Color.WHITE
	sun.rotation_degrees = Vector3(-27, 238, 0)
	sun.shadow_blur = 0.8

	var patches := FastNoiseLite.new()
	patches.frequency = 0.07
	var turf := func(at: Vector3, _n: Vector3) -> Color:
		return Color("a9b7a6").lerp(Color("7f8f88"), smoothstep(-0.2, 0.3, patches.get_noise_2d(at.x, at.z)))
	add_mesh(ground(60.0, 1.0, turf), material(INK, look.merged({local = 0.0, shade = 0.75}, true)))
	var far := PlaneMesh.new()
	far.size = Vector2(3000, 3000)
	add_mesh(far, material(INK, look.merged({wash = 0.0}, true)), Transform3D(Basis.IDENTITY, Vector3(0, -0.05, 0)), false)
	cast(PAL, GRINNER, KNIGHT, TOWER, figures, Blockout.Mode.SMOOTH, 20)

	var dress := Blockout.new()
	dress.flat = 1.0
	tufts(dress, 1500, 28.0, 3, Vector2(0.014, 0.32), [Color(BLACK, 1.0), Color("0a0a0a")], 5)
	tufts(dress, 500, 28.0, 2, Vector2(0.012, 0.3), [Color.WHITE], 9)
	burst(dress, [PAL.elixir.darkened(0.25), PAL.elixir, Color.WHITE], Color.WHITE, 60, Color("9aa0a8"), 12)
	add_mesh(dress.mesh(Blockout.Mode.SMOOTH, 16), figures)

	post(PLATE, {paper = Color("8496a6"), ink = BLACK, line = 1.3, wobble = 2.5, inner = 0.5, doubled = true,
		sky = 2, laid = 0.3, foxing = 0.5, sunward = Vector3(sun.basis.z.x, 0.1, sun.basis.z.z),
		air = Vector2(40, 110)})
