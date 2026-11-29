extends "res://dev/styles/cel/stage.gd"
## Cel, take two: the funnies. A Saturday-morning cartoon: one flat colour a part and only the cast shadow and
## a sliver of form shadow, plainly darkened, a fat black hull line of even weight, candy colours, a banded
## turquoise sky with flat-bottomed puffs and scalloped far hills, daisies in the turf. Squat, big-headed,
## big-handed grinners, a chibi knight, towers that are casks on legs.

const TITLE := "the funnies"
const IDEA := "A Saturday-morning cartoon: flat candy colour, shadows only plainly darkened, a fat even black outline, a banded turquoise sky with flat-bottomed puffs and scalloped hills, daisies in the turf. Squat big-headed grinners, a chibi knight, towers that are brass-hooped casks on legs with a toy crossbow or a spring spoon."
const BUILD := "To build: chunky meshes of 2-4k triangles with fat round forms the thick line can wrap, a hull shell per figure (about 0.2 ms), one flat material, squash-and-stretch clips; no screen pass. The line holds in motion; thin parts (claws, bowstrings) need thickening or the hull swallows them."

const PAL := {skin = Color("a5e65a"), hair = Color("3b1f5c"), shirt = Color("fff3c4"), stripe = Color("ff9f1c"),
	braces = Color("3b1f5c"), shorts = Color("7b3fc4"), mouth = Color("d7263d"), eye = Color("ffffff"),
	wood = Color("ffcf99"), armour = Color("3fc1f0"), brass = Color("ffd23f"), tabard = Color("f72585"),
	plume = Color("f72585"), steel = Color("f4fbff"), oak = Color("d98a3d"), red = Color("f72585"),
	elixir = Color("9dff6a"), dark = Color("3b1f5c"), rope = Color("fff3c4")}
const GRINNER := {head = 0.24, squash = 0.9, wide = 1.2, leg = 0.2, girth = 0.19, chest = 0.9, arm = 0.36,
	limb = 0.06, taper = 0.95, hunch = 0.08, grin = 1.25, teeth = 4, eyes = 0.3, hands = 2.0, stripes = 3,
	claws = 0.04, ears = 1.6}
const KNIGHT := {head = 0.15, leg = 0.34, shoulder = 0.15, waist = 0.1, limb = 0.045, flare = 1.9, crest = 1.2,
	sword = 0.95, sword_wide = 2.6, pauldron = 1.3, key = 1.4}
const INK := Color("241433")


func _build() -> void:
	var pal := BASE.merged(PAL, true)
	var look := {bands = 2, edge = 0.03, soft = 0.004, lit = Color("ffffff"), shade = Color("a9a4bd")}
	var turf := look.merged({ground = true, patch_share = 0.0})
	sun.rotation_degrees = Vector3(-58, 118, 0)
	sun.shadow_blur = 0.0
	sun.shadow_normal_bias = 3.0
	add_mesh(ground(60.0, 0.25, func(at: Vector3, _n: Vector3) -> Color:
		return Color("a2e052").lerp(Color("e4f582"), floorf(clampf(at.y / Siege.HILL, 0.0, 0.99) * 4.0 + 0.4) / 4.0)),
		material(CEL, turf))
	plain(material(CEL, turf.merged({tint = Color("a2e052")})))
	figures(pal, GRINNER, KNIGHT, "cask", material(CEL, look), material(HULL, {width = 4.2, ink = INK, thin = 0.42,
		near = 9.0}))

	var dress := Blockout.new()
	dress.flat = 1.0
	tufts(dress, 260, 30.0, 2, Vector2(0.05, 0.2), [Color("3f9e3a")], 5)
	var rng := RandomNumberGenerator.new()
	rng.seed = 8
	for at in spots(170, 28.0, 12):
		var up := (Vector3.UP + Vector3(rng.randf_range(-0.4, 0.4), 0, rng.randf_range(-0.4, 0.4))).normalized()
		dress.card(at + Vector3(0, 0.1, 0), up, Blockout.star(0.11, 0.06, 6), 0.0, Color("ffffff"))
		dress.card(at + Vector3(0, 0.1, 0) + up * 0.01, up, Blockout.disc(0.035, 8), 0.0, pal.brass)
	puffs(dress, Color("fbffd0"), pal.elixir, Color("ffffff"), 14)
	add_mesh(dress.mesh(Blockout.Mode.SMOOTH, 20), material(CEL, look.merged({shade = Color("6fd66a")}, true)))
	var smoke := Blockout.new()
	puffs(smoke, INK, INK, INK, 0)
	add_mesh(hull_of(smoke.mesh(Blockout.Mode.SMOOTH, 20)), material(HULL, {width = 4.2, ink = INK, thin = 0.42,
		near = 9.0}), Transform3D.IDENTITY, false)

	post(FINISH, {zenith = Color("19a7c9"), horizon = Color("7fdde0"), haze = Color("d8f7ea"), steps = 5.0, clouds = 1,
		cloud_lit = Color("ffffff"), cloud_shade = Color("c9eef2"), cover = 0.55, hills = 0.075,
		hill_near = Color("6fc94a"), hill_far = Color("8fd9a0"), air = Vector2(120, 900)})
