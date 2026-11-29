extends "res://dev/styles/paper_ink_kit/stage.gd"
## Engraving, take one: copperplate. Black ink on cream laid paper and nothing else but the elixir's green:
## fine lines ring every form, swell in the shade and cross in the dark, the hill is cut in sections, the sky
## is ruled and its clouds left bare. The figures are gaunt and gothic: long-limbed grinners, a slender plumed
## knight, spindly towers.

const INK := preload("ink.gdshader")
const PLATE := preload("plate.gdshader")

const BLACK := Color("1b1612")
const PAL := {
	skin = Color("e8e8e8"), hair = Color("303030"), shirt = Color("f6f6f6"), stripe = Color("8c8c8c"),
	braces = Color("3c3c3c"), shorts = Color("555555"), teeth = Color("ffffff"), mouth = Color("3a3a3a"),
	eye = Color("ffffff"), pupil = Color("111111"),
	wood = Color("d8d8d8"), armour = Color("6e6e6e"), brass = Color("c4c4c4"), tabard = Color("909090"),
	steel = Color("f0f0f0"), plume = Color("7a7a7a"),
	oak = Color("bdbdbd"), red = Color("767676"), elixir = Color("7fe08a"), copper = Color("9c9c9c"),
	rope = Color("d0d0d0"), dark = Color("404040"),
}
const GRINNER := {head = 0.105, squash = 1.15, wide = 0.86, leg = 0.47, girth = 0.085, chest = 1.2, arm = 0.56,
	limb = 0.024, taper = 0.6, hunch = 0.5, grin = 0.95, claws = 0.11, hands = 1.3, stripes = 0, teeth = 8,
	eyes = 0.14, ears = 1.3, shoulder = 1.2}
const KNIGHT := {head = 0.064, leg = 0.55, flare = 1.8, skirt = 1.5, shoulder = 0.105, waist = 0.05, limb = 0.021,
	crest = 2.2, sword = 1.3}
const TOWER := {chunk = 0.8, gear = 1.1, base = 1.0, top = 0.62, flag = 1.3}


func _build() -> void:
	var look := {mode = 0, pitch = 0.011, pixels = 4.0, wash = 0.0, local = 0.6, ink = BLACK}
	var figures := material(INK, look)
	var land := material(INK, look.merged({ground = true, pitch = 0.045, local = 0.25, shade = 0.72, lift = 0.9,
		across = Vector2(way(FACING).x, way(FACING).z)}, true))
	env.background_color = Color.WHITE
	sun.rotation_degrees = Vector3(-34, 150, 0)
	sun.shadow_blur = 0.6

	var patches := FastNoiseLite.new()
	patches.frequency = 0.07
	var turf := func(at: Vector3, _n: Vector3) -> Color:
		return Color.from_hsv(0, 0, 0.74 + 0.22 * patches.get_noise_2d(at.x, at.z))
	add_mesh(ground(60.0, 1.0, turf), land)
	var far := PlaneMesh.new()
	far.size = Vector2(3000, 3000)
	add_mesh(far, land, Transform3D(Basis.IDENTITY, Vector3(0, -0.05, 0)), false)
	cast(PAL, GRINNER, KNIGHT, TOWER, figures, Blockout.Mode.SMOOTH, 20)

	var dress := Blockout.new()
	dress.flat = 1.0
	tufts(dress, 2600, 30.0, 4, Vector2(0.012, 0.3), [BLACK], 5,
		func(at: Vector3) -> bool: return patches.get_noise_2d(at.x, at.z) < 0.15)
	dress.flat = 0.0
	burst(dress, [PAL.elixir.lerp(Color.WHITE, 0.3), Color.WHITE], BLACK, 50, Color.WHITE, 16)
	add_mesh(dress.mesh(Blockout.Mode.SMOOTH, 16), figures)

	post(PLATE, {paper = Color("efe5cd"), ink = BLACK, line = 1.2, inner = 0.5, sky = 0, laid = 1.0, foxing = 0.5,
		sunward = sun.basis.z})
