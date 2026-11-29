extends "res://dev/styles/cel/stage.gd"
## Cel, take four: blue hour. Painterly cel with no line at all: three tones with soft borders, shade turned
## deep blue, a pale rim from the moon round every form, lanterns and elixir glowing through a bloom, a sky
## graded from an ember at the horizon to indigo with streaks of cloud and stars, the hill graded by height and
## fading into the air. Slight round-headed grinners with long ears, a tall slender knight, clockwork carousels.

const TITLE := "blue hour"
const IDEA := "Painterly cel with no line at all: three soft-edged tones, shade turned deep blue, a pale moonlit rim round every form, lanterns and elixir glowing, a sky graded from a last ember to indigo with streaks and stars, the hill graded by height and sinking into the air. Slight long-eared grinners, a tall slender knight, clockwork carousels hung with lanterns."
const BUILD := "To build: smooth meshes with tidy normals for the rim, one three-tone material, lantern and blast lights that join the ramp (the sketch shades for the moon alone), bloom (about 0.4 ms), a sky shader. Nothing is drawn on the screen, so nothing swims; without lines, figures against the dark hill lean on the rim to read."

const PAL := {skin = Color("b6c9e8"), hair = Color("1c1f3f"), shirt = Color("e9e4f2"), stripe = Color("9a94c2"),
	braces = Color("7a3f6a"), shorts = Color("3c2f6b"), mouth = Color("a8325a"), eye = Color("fff0a0"),
	wood = Color("d8b8a0"), armour = Color("7f8fd9"), brass = Color("f0c468"), tabard = Color("a8325a"),
	plume = Color("f0c468"), steel = Color("e6ecff"), oak = Color("7a5a5a"), red = Color("a8325a"),
	elixir = Color("8dffb0"), copper = Color("c9785a"), roof = Color("2f6a7f"), stone = Color("8a8fb0"),
	lantern = Color("ffd98a"), dark = Color("1c1f3f")}
const GRINNER := {head = 0.19, squash = 1.0, leg = 0.32, girth = 0.1, chest = 0.75, arm = 0.5, limb = 0.03,
	hunch = 0.26, grin = 0.75, ears = 3.2, nose = 0.9, eyes = 0.3, claws = 0.06, stripes = 2, teeth = 5}
const KNIGHT := {head = 0.06, leg = 0.58, shoulder = 0.1, waist = 0.046, limb = 0.018, flare = 3.0, skirt = 1.3,
	crest = 2.0, sword = 1.4, key = 1.3, pauldron = 0.9}


func _build() -> void:
	var pal := BASE.merged(PAL, true)
	var look := {bands = 3, edge = 0.08, spread = 0.4, soft = 0.07, lit = Color("f2f0ff"), shade = Color("3f4fa0"),
		shade_add = Color("05061a"), rim = Color("7f9fe0"), rim_at = 0.7, rim_lit = 0.0}
	var turf := look.merged({ground = true, rim = Color.BLACK, edge = 0.1, spread = 0.3, patch_tint = Color("c4d0f0"),
		patch_size = 6.0, patch_share = 0.3}, true)
	env.glow_enabled = true
	env.glow_hdr_threshold = 0.82
	env.glow_intensity = 1.1
	env.glow_bloom = 0.12
	sun.rotation_degrees = Vector3(-30, 228, 0)
	sun.shadow_blur = 1.5
	add_mesh(ground(60.0, 0.5, func(at: Vector3, _n: Vector3) -> Color:
		return Color("3f5fa8").lerp(Color("6fd0b0"), clampf(at.y / Siege.HILL, 0.0, 1.0))), material(CEL, turf))
	plain(material(CEL, turf.merged({tint = Color("3f5fa8")})))
	figures(pal, GRINNER, KNIGHT, "carousel", material(CEL, look))

	var dress := Blockout.new()
	dress.flat = 1.0
	tufts(dress, 900, 30.0, 3, Vector2(0.025, 0.42), [Color("4f8fb0"), Color("3f6fa8"), Color("a8e8d0")], 5)
	puffs(dress, Color("f4fff0"), pal.elixir, Color("b6c9e8"), 26)
	add_mesh(dress.mesh(Blockout.Mode.SMOOTH, 20), material(CEL, look.merged({shade = Color("2f9f8a"),
		rim = Color.BLACK}, true)))

	post(FINISH, {zenith = Color("0c1445"), horizon = Color("3a4aa6"), haze = Color("d98a72"), mist = Color("2f3f8f"), misty = 1.0,
		sunward = Vector3(sun.basis.z.x, 0.13, sun.basis.z.z),
		disc = Color("fff8e0"), disc_size = 0.03, halo = Color("26305a"), halo_size = 0.5, stars = 0.9, clouds = 3,
		cloud_lit = Color("f0a890"), cloud_shade = Color("5a4f9a"), cover = 0.5, air = Vector2(35, 260)})
