extends "res://dev/styles/paper_ink_kit/stage.gd"
## Engraving, take two: woodcut. A chapbook broadside: thick wandering key lines, shade cut in a few coarse
## bands or left solid black, flat muted washes printed out of register on buff paper inside a ruled border,
## a rayed sun and scalloped clouds. The figures are squat and naive: big heads, big hands, stout towers.

const INK := preload("ink.gdshader")
const PLATE := preload("plate.gdshader")

const BLACK := Color("18120d")
const PAL := {
	skin = Color("dedbc9"), hair = Color("2a2522"), shirt = Color("f3e9cb"), stripe = Color("7d7767"),
	braces = Color("2a2522"), shorts = Color("6b563f"), teeth = Color("fffbe8"), mouth = Color("b33a2b"),
	eye = Color("fffbe8"), pupil = Color("18120d"),
	wood = Color("d0a06a"), armour = Color("8195ab"), brass = Color("dba842"), tabard = Color("5f9150"),
	steel = Color("d5dde2"), plume = Color("b33a2b"),
	oak = Color("c2935a"), red = Color("b33a2b"), elixir = Color("86cf5c"), copper = Color("cc7740"),
	rope = Color("e6d7a8"), dark = Color("3a2f28"),
}
const GRINNER := {head = 0.21, squash = 0.9, wide = 1.15, leg = 0.24, girth = 0.17, chest = 0.95, arm = 0.4,
	limb = 0.055, taper = 0.9, hunch = 0.12, grin = 1.15, claws = 0.05, hands = 1.9, teeth = 5, eyes = 0.2,
	stripes = 0}
const KNIGHT := {head = 0.11, leg = 0.4, flare = 2.3, skirt = 1.0, shoulder = 0.14, waist = 0.085, limb = 0.036,
	crest = 1.3, sword_wide = 2.2, pauldron = 1.2}
const TOWER := {chunk = 2.0, gear = 1.5, shield = 1.4, flag = 1.4, base = 1.2, top = 0.85, tiers = [0.7, 1.7],
	bow = 1.15}


func _build() -> void:
	var look := {mode = 1, pitch = 0.04, pixels = 13.0, wash = 1.0, local = 0.2, dim = 0.3, ink = BLACK}
	var figures := material(INK, look)
	var land := material(INK, look.merged({ground = true, pitch = 0.16, local = 0.0, shade = 0.9, lift = 0.9,
		across = Vector2(way(FACING).x, way(FACING).z)}, true))
	env.background_color = Color.WHITE
	sun.rotation_degrees = Vector3(-48, 150, 0)
	sun.shadow_blur = 0.3

	var patches := FastNoiseLite.new()
	patches.frequency = 0.06
	var turf := func(at: Vector3, _n: Vector3) -> Color:
		return Color("b4c377").lerp(Color("dcc47a"), smoothstep(-0.1, 0.25, patches.get_noise_2d(at.x, at.z)))
	add_mesh(ground(60.0, 1.0, turf), land)
	var far := PlaneMesh.new()
	far.size = Vector2(3000, 3000)
	add_mesh(far, material(INK, look.merged({ground = true, shade = 0.0, wash = 0.25}, true)),
		Transform3D(Basis.IDENTITY, Vector3(0, -0.05, 0)), false)
	cast(PAL, GRINNER, KNIGHT, TOWER, figures, Blockout.Mode.SMOOTH, 16)

	var dress := Blockout.new()
	dress.flat = 1.0
	tufts(dress, 900, 28.0, 3, Vector2(0.03, 0.3), [BLACK], 5)
	burst(dress, [PAL.elixir, Color("e6e58a"), Color("fffbe8")], BLACK, 34, Color("e9e2cc"), 9)
	add_mesh(dress.mesh(Blockout.Mode.SMOOTH, 12), figures)

	post(PLATE, {paper = Color("e6d5ab"), ink = BLACK, line = 2.6, wobble = 2.0, inner = 1.0, sky = 1,
		sky_wash = Color("a9c4c9"), laid = 0.4, foxing = 0.8, shift = Vector2(5, -4), border = 30.0,
		sunward = Vector3(-way(FACING).x + 0.25, 0.42, -way(FACING).z), air = Vector2(80, 400)})
