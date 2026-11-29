extends "res://dev/styles/cel/stage.gd"
## Anime, take one: grit, after the rendering of Chainsaw Man's 2022 television series. Animation shot like
## live action: thin lines in each surface's own darkened colour, two tones under a low sun, a dulled natural
## palette, and the rest done in the lens: diffusion, shallow focus, vignette, grain. Lean, plainly built
## figures; towers of scaffold pipe, planks and tarpaulin.

const AnimeTowers := preload("towers.gd")

const TITLE := "grit, after Chainsaw Man (television, 2022)"
const IDEA := "Animation shot like live action. Lines stay thin and take each surface's own darkened colour, so figures read as people, not drawings; two tones only, the shade cool and not far below the light, under a low hazy sun with a warm edge down the dark side; a dulled, natural palette. The lens does the rest: diffusion round every bright thing, shallow focus on close shots, vignette and film grain. Gaunt, plainly built grinners, a knight of ordinary build, towers of scaffold pipe, planks and tarpaulin; the blast is a leaning column of smoke over a core that blooms."
const BUILD := "To build: figures near realistic proportion with clean silhouettes (hull lines show every lump), one two-tone material with rim, a hull per figure (their vertices again), painted sky and ground textures, hand-shaped smoke meshes for blasts; one screen pass for grade, vignette and grain (about 0.2 ms), the engine's glow (about 0.4 ms) and depth of field in close shots only (0.5 ms). Estimate 3 to 3.5 ms GPU on the worst mob, unmeasured. Everything rides the surfaces and holds; grain is redrawn each film frame by design."

const PAL := {skin = Color("93a892"), hair = Color("2e2c2f"), shirt = Color("c9c0aa"), stripe = Color("a59c88"),
	braces = Color("5a3b34"), shorts = Color("4d4b55"), mouth = Color("7a2e2c"), eye = Color("d9c56a"), teeth = Color("e6dfc8"),
	wood = Color("b89a78"), armour = Color("5f7389"), brass = Color("a88f52"), tabard = Color("8c3b34"),
	plume = Color("8c3b34"), steel = Color("b4b9bd"), oak = Color("7a6650"), red = Color("a2473c"),
	elixir = Color("a4e88c"), iron = Color("70767a"), dark = Color("2a2a2e"), rope = Color("b5ab90"),
	roof = Color("3f6a7c"), copper = Color("8a5f48"), lantern = Color("ffe2a6")}
const GRINNER := {head = 0.105, wide = 0.95, leg = 0.46, girth = 0.085, chest = 1.2, arm = 0.52, limb = 0.024,
	taper = 0.6, hunch = 0.38, grin = 0.85, teeth = 9, claws = 0.075, hands = 1.4, shoulder = 1.15, reach = 0.42,
	eyes = 0.13, stripes = 0, hairline = 0.25}
const KNIGHT := {head = 0.06, leg = 0.54, shoulder = 0.105, waist = 0.05, limb = 0.021, pauldron = 0.95,
	crest = 0.8, sword = 1.1, flare = 1.5, key = 0.9}


func _build() -> void:
	var pal := BASE.merged(PAL, true)
	var look := {bands = 2, edge = 0.02, soft = 0.03, lit = Color("fff1dc"), shade = Color("8d8aa3"),
		rim = Color("5a4028"), rim_at = 0.7, rim_lit = -0.8, flat_gain = 1.6}
	var turf := look.merged({ground = true, rim = Color.BLACK, patch_tint = Color("b9b98c"), patch_size = 7.0,
		patch_share = 0.4}, true)
	sun.rotation_degrees = Vector3(-19, 136, 0)
	sun.shadow_blur = 1.5
	sun.shadow_normal_bias = 3.0
	add_mesh(ground(60.0, 0.5, func(_at: Vector3, _n: Vector3) -> Color: return Color("8d8a58")), material(CEL, turf))
	plain(material(CEL, turf.merged({tint = Color("8d8a58")})))
	figures(pal, GRINNER, KNIGHT, AnimeTowers.gantry, material(CEL, look),
		material(HULL, {width = 1.3, thin = 0.35, own = 1.0, own_dark = 0.3}))

	var grass := Blockout.new()
	grass.flat = 1.0
	tufts(grass, 2600, 32.0, 5, Vector2(0.02, 0.3), [Color("6c7044"), Color("7f7c4c"), Color("9a925e"), Color("575c3a")], 5)
	add_mesh(grass.mesh(Blockout.Mode.SMOOTH, 8), material(CEL, look.merged({flat_gain = 1.0}, true)),
		Transform3D.IDENTITY, false)
	var smoke := Blockout.new()
	_smoke(smoke, Color("d9ffb4"), Color("b9c2a6"), Color("7f7d74"))
	add_mesh(smoke.mesh(Blockout.Mode.SMOOTH, 20), material(CEL, look.merged({shade = Color("6f8a7a"), soft = 0.08,
		rim = Color("2c4a26"), flat_gain = 2.6}, true)))

	env.glow_enabled = true
	env.glow_intensity = 0.7
	env.glow_bloom = 0.06
	env.glow_hdr_threshold = 0.95
	env.glow_blend_mode = Environment.GLOW_BLEND_MODE_SCREEN
	post(FINISH, {zenith = Color("71849a"), horizon = Color("c9b49e"), haze = Color("ecd9bb"),
		sunward = Vector3(sun.basis.z.x, 0.16, sun.basis.z.z), disc = Color("fff6dc"), disc_size = 0.03,
		halo = Color("4a3a22"), halo_size = 0.9, clouds = 3, cloud_lit = Color("f6e3c6"), cloud_shade = Color("8b8997"),
		cover = 0.55, air = Vector2(50, 520), saturation = 0.8, contrast = 1.0, cast = Color("fff6ea"),
		toe = Color("0b0d12"), vignette = 0.45, grain = 0.05})


## The blast as smoke: a low skirt rolling out along the ground, a column leaning downwind into a head, the lit
## core low inside it and short embers thrown clear.
func _smoke(b: Blockout, core: Color, pale: Color, dark: Color) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 6
	var c := blast_at
	b.flat = 1.0
	b.ball(c + Vector3(0, 0.7, 0), Vector3(1.0, 0.8, 1.0), core)
	b.flat = 0.0
	for k in 14:
		var a := TAU * k / 14.0 + rng.randf_range(-0.2, 0.2)
		var r := rng.randf_range(1.3, 2.3)
		b.ball(c + Vector3(sin(a) * r, rng.randf_range(0.25, 0.6), cos(a) * r), Vector3.ONE * rng.randf_range(0.5, 0.85),
			dark if k % 3 == 0 else pale)
	for k in 22:
		var t := k / 21.0
		var lean := Vector3(0.9, 0, 0.4) * t * t * 1.6
		var wide := lerpf(0.75, 1.5, smoothstep(0.45, 1.0, t))
		b.ball(c + lean + Vector3(rng.randf_range(-1, 1) * wide * 0.7, 1.0 + t * 3.6, rng.randf_range(-1, 1) * wide * 0.7),
			Vector3.ONE * rng.randf_range(0.55, 0.95) * lerpf(0.8, 1.25, t), dark if k % 4 == 1 else pale)
	b.flat = 1.0
	var from := c + Vector3(0, 0.7, 0)
	for k in 46:
		var dir := Vector3(rng.randf_range(-1, 1), rng.randf_range(0.05, 1), rng.randf_range(-1, 1)).normalized()
		var far := rng.randf_range(1.6, 4.2)
		b.tube(from + dir * far, from + dir * (far + rng.randf_range(0.08, 0.3)), 0.022, 0.0, core, 4)
	b.flat = 0.0


func frame(cam: Camera3D, view: String) -> void:
	var lens := CameraAttributesPractical.new()
	lens.dof_blur_far_enabled = view in ["grinner", "knight"]
	lens.dof_blur_far_distance = 7.0
	lens.dof_blur_far_transition = 16.0
	lens.dof_blur_amount = 0.05
	cam.attributes = lens
