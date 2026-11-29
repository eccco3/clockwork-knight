extends "res://dev/styles/cel/stage.gd"
## Cel, take one: broadcast noon. Television anime: two hard tones, the shadow turned towards violet instead of
## darkened, a thin hull line in each part's own darkened colour, painted patches on the turf and hard-edged
## cumulus in a deep blue sky. Lanky grinners, a long-legged heroic knight, round stone keeps.

const TITLE := "broadcast noon"
const IDEA := "Television anime at midday: two hard tones with violet shadows, thin outlines in each part's own darkened colour, turf painted in flat patches, hard-edged cumulus. Lanky big-eared grinners, a long-legged heroic knight, round stone keeps with tiled cones or trebuchets."
const BUILD := "To build: meshes with authored normals so the terminator falls cleanly on faces, a hull shell per figure (roughly doubles their vertex work, about 0.2 ms with the siege's sixty), one two-tone material, a sky shader; no screen pass. Nothing swims. Cheapest of the five beside take two."

const GRINNER := {head = 0.12, leg = 0.46, girth = 0.09, chest = 0.8, arm = 0.52, limb = 0.028, hunch = 0.36,
	grin = 0.95, ears = 2.6, nose = 0.55, claws = 0.075, eyes = 0.22, stripes = 3, teeth = 6}
const KNIGHT := {head = 0.062, leg = 0.56, shoulder = 0.125, waist = 0.054, limb = 0.022, flare = 2.3, crest = 1.5,
	sword = 1.25, key = 1.0, pauldron = 1.2}


func _build() -> void:
	var look := {bands = 2, edge = 0.05, soft = 0.008, lit = Color("fff7e8"), shade = Color("8f93d6"),
		shade_add = Color("05050f")}
	var turf := look.merged({ground = true, edge = 0.64, patch_tint = Color("bfe8a4"), patch_size = 3.5,
		patch_share = 0.4}, true)
	sun.rotation_degrees = Vector3(-50, 150, 0)
	sun.shadow_blur = 0.2
	sun.shadow_normal_bias = 3.0
	add_mesh(ground(60.0, 0.5, func(at: Vector3, _n: Vector3) -> Color:
		return Color("7fcf52").lerp(Color("b2ea6c"), clampf(at.y / Siege.HILL, 0.0, 1.0))), material(CEL, turf))
	plain(material(CEL, turf.merged({tint = Color("7fcf52")})))
	figures(BASE, GRINNER, KNIGHT, "keep", material(CEL, look),
		material(HULL, {width = 1.7, own = 1.0, own_dark = 0.22, thin = 0.5}))

	var dress := Blockout.new()
	dress.flat = 1.0
	tufts(dress, 800, 30.0, 3, Vector2(0.035, 0.26), [Color("4fae45"), Color("4fae45"), Color("d4f48a")], 5)
	puffs(dress, Color("f6ffd6"), Color("8dff8f"), Color("f1f6ee"), 22)
	add_mesh(dress.mesh(Blockout.Mode.SMOOTH, 20), material(CEL, look.merged({shade = Color("7fd69a")}, true)))

	post(FINISH, {zenith = Color("2a66d2"), horizon = Color("84bff2"), haze = Color("d4ebfb"), clouds = 2,
		cloud_lit = Color("ffffff"), cloud_shade = Color("b4c6ec"), cover = 0.47, air = Vector2(70, 600)})
