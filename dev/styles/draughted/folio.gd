extends "res://dev/styles/cel/stage.gd"
## Draughted: an illustrator's 3D, after the rendering of a 2025 puzzle game set in a shifting manor. Flat,
## slightly muted colour keyed to one deep blue, a single soft shadow tone, and over it a draughtsman's pen:
## dark outlines of uneven weight on every silhouette and crease, and loose hatching scribbled into the shade,
## both laid on the surfaces so they stay put. Even, overcast light. Storybook figures; half-timbered follies.

const TITLE := "folio"
const IDEA := "An illustrator's 3D: flat, slightly muted colour keyed to one deep blue, a single soft shadow tone under even light, and over it a draughtsman's pen: dark outlines of uneven weight on every silhouette and crease, loose hatching scribbled into the shade. Storybook figures; towers as half-timbered follies with a slate belvedere or a derrick."
const BUILD := "To build: meshes with deliberate hard edges and UVs laid so hatching follows the form (or hatch textures drawn by hand: that game's art director says its rooms use one shader and four textures), one material, a depth-and-normal line pass (about 0.3 ms). Hatching and line weight are anchored to surfaces and hold; hatching thins to flat tone with distance."

const PAL := {skin = Color("c2c9a6"), hair = Color("2b2a33"), shirt = Color("ebe3cc"), stripe = Color("b8ad92"),
	braces = Color("8a4a3c"), shorts = Color("6f5b4c"), mouth = Color("9a3a34"), eye = Color("f0dc8a"),
	wood = Color("d6b48a"), armour = Color("2f5ea6"), brass = Color("c9a44c"), tabard = Color("1f3f7a"),
	plume = Color("b04a3a"), steel = Color("d9dee0"), oak = Color("5c4838"), red = Color("b04a3a"),
	elixir = Color("9be07a"), copper = Color("b9774e"), roof = Color("44688c"), stone = Color("c4bca6"),
	stone_dark = Color("9a937f"), plaster = Color("ece3c9"), dark = Color("2b2a33"), rope = Color("d9cfae")}
const GRINNER := {head = 0.16, wide = 1.05, leg = 0.36, girth = 0.12, arm = 0.47, limb = 0.036, hunch = 0.3,
	grin = 0.9, ears = 1.6, nose = 0.45, eyes = 0.18, teeth = 6, stripes = 3}
const KNIGHT := {head = 0.076, leg = 0.5, shoulder = 0.118, waist = 0.062, limb = 0.025, flare = 2.2, crest = 1.2,
	key = 1.1, sword_wide = 1.2}
const INK := Color("1d1f2e")


func _build() -> void:
	var pal := BASE.merged(PAL, true)
	var look := {bands = 2, edge = 0.1, soft = 0.03, lit = Color("ffffff"), shade = Color("c0bccb"), hatch = 0.85,
		hatch_pitch = 0.05, hatch_ink = INK}
	var turf := look.merged({ground = true, edge = 0.5, hatch = 0.6, hatch_pitch = 0.11, patch_tint = Color("dfe6c4"),
		patch_size = 5.0, patch_share = 0.4}, true)
	sun.rotation_degrees = Vector3(-44, 160, 0)
	sun.shadow_blur = 0.6
	add_mesh(ground(60.0, 0.5, func(_at: Vector3, _n: Vector3) -> Color: return Color("a7b377")), material(CEL, turf))
	plain(material(CEL, turf.merged({tint = Color("a7b377")})))
	figures(pal, GRINNER, KNIGHT, "folly", material(CEL, look))

	var dress := Blockout.new()
	dress.flat = 1.0
	tufts(dress, 800, 30.0, 4, Vector2(0.018, 0.3), [INK, INK, Color("6f7f4a")], 5)
	puffs(dress, Color("f6fbe0"), pal.elixir, Color("ece3c9"), 20)
	add_mesh(dress.mesh(Blockout.Mode.SMOOTH, 20), material(CEL, look.merged({shade = Color("a9d9a0")}, true)))

	post(FINISH, {zenith = Color("8fb0c6"), horizon = Color("c9d8d6"), haze = Color("e9e4d0"), clouds = 1,
		cloud_lit = Color("f4efe0"), cloud_shade = Color("c2cdd0"), cover = 0.5, air = Vector2(60, 500), line = 1.9,
		ink = INK, crease = 1.0, wobble = 0.9})
