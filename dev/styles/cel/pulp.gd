extends "res://dev/styles/cel/stage.gd"
## Cel, take three: pulp. A comic page at sundown: three tones, the darkest solid black, so shadows are spot
## blacks; a hot orange rim along the dark side; ink lines found from depth and creases, their weight varying
## along the form; a sky in flat bands of red printed with dots. Brutish knuckle-walking grinners, a
## broad-shouldered knight, riveted iron tripods.

const TITLE := "pulp"
const IDEA := "A comic page at sundown: three tones with the darkest solid black, so every shadow is a spot black; a hot orange rim down the dark side; ink lines from depth and creases, their weight varying along the form; a sky in flat red bands printed with dots. Brutish long-armed grinners, a broad knight, riveted iron tripods behind gun shields."
const BUILD := "To build: meshes with hard creases where the ink should fall, one three-tone material with rim, a depth-and-normal line pass (about 0.3 ms), a sky shader with dots laid by direction. The lines and their weight ride the surfaces and hold; one-pixel lines shimmer on distant figures unless thinned out by distance, as here."

const PAL := {skin = Color("86c2ac"), hair = Color("20222e"), shirt = Color("efe3c2"), stripe = Color("b9ad8c"),
	braces = Color("20222e"), shorts = Color("6a2c3e"), mouth = Color("b81f2a"), eye = Color("ffd23f"),
	wood = Color("d9a066"), armour = Color("3f78b8"), brass = Color("f2a52c"), tabard = Color("c9302c"),
	plume = Color("f2a52c"), steel = Color("b9c7d6"), oak = Color("8a5a3a"), red = Color("c9302c"),
	elixir = Color("a8ff5c"), iron = Color("4d566e"), dark = Color("20222e")}
const GRINNER := {head = 0.15, wide = 1.1, leg = 0.3, girth = 0.16, chest = 1.25, arm = 0.6, limb = 0.046,
	hunch = 0.6, grin = 1.05, teeth = 9, claws = 0.11, hands = 1.9, shoulder = 1.3, reach = 0.35, eyes = 0.14,
	stripes = 0, hairline = 0.3}
const KNIGHT := {head = 0.064, leg = 0.52, shoulder = 0.155, waist = 0.062, limb = 0.03, pauldron = 1.4,
	crest = 1.7, sword = 1.3, sword_wide = 1.7, flare = 1.7, key = 1.1}
const INK := Color("0b0a10")


func _build() -> void:
	var pal := BASE.merged(PAL, true)
	var look := {bands = 3, edge = 0.02, spread = 0.45, soft = 0.004, lit = Color("fff2d6"), shade = INK,
		rim = Color("ff8a2a"), rim_at = 0.62, rim_lit = -0.7}
	var turf := look.merged({ground = true, spread = 0.22, rim = Color.BLACK,
		patch_tint = Color("9fc7b0"), patch_size = 5.0, patch_share = 0.35}, true)
	sun.rotation_degrees = Vector3(-27, 128, 0)
	sun.shadow_blur = 0.0
	sun.shadow_normal_bias = 3.0
	add_mesh(ground(60.0, 0.5, func(_at: Vector3, _n: Vector3) -> Color: return Color("c9b24a")), material(CEL, turf))
	plain(material(CEL, turf.merged({tint = Color("c9b24a")})))
	figures(pal, GRINNER, KNIGHT, "tripod", material(CEL, look))

	var dress := Blockout.new()
	dress.flat = 1.0
	tufts(dress, 700, 30.0, 4, Vector2(0.04, 0.34), [INK], 5)
	burst(dress, [Color("1f7a3a"), pal.elixir, Color("fbffcf")], INK, 30, Color("f4ead2"), 8)
	add_mesh(dress.mesh(Blockout.Mode.SMOOTH, 12), material(CEL, look))

	post(FINISH, {zenith = Color("3a1d5c"), horizon = Color("e2452c"), haze = Color("ffb23f"), steps = 6.0,
		sunward = Vector3(sun.basis.z.x, 0.1, sun.basis.z.z), disc = Color("fff3b0"), disc_size = 0.085, halo = Color("3a1a00"), halo_size = 0.6,
		dots = 70.0, dot_ink = Color("8a1626"), clouds = 3, cloud_lit = Color("ffd27a"), cloud_shade = Color("4a1f4f"),
		cover = 0.5, air = Vector2(150, 1200), line = 1.7, ink = INK, crease = 1.0, wobble = 0.55})
