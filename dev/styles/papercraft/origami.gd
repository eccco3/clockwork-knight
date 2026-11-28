extends "res://dev/styles/paper_ink_kit/stage.gd"
## Papercraft, take one: origami. Everything is folded from few sheets of pale paper under a soft studio light:
## pointed limbs, wedge chests, a cone-skirted knight, a hill of big creased facets on a seamless paper sweep,
## clouds hung on threads, and a blast that is a spiked paper star.

const PAPER := preload("paper.gdshader")
const POST := preload("paper_post.gdshader")

const PAL := {
	skin = Color("d3cfdb"), hair = Color("2f3038"), shirt = Color("f6efdc"), stripe = Color("9aa3b5"),
	braces = Color("3a3d4b"), shorts = Color("474a5c"), teeth = Color("ffffff"), mouth = Color("b8242f"),
	eye = Color("ffffff"), pupil = Color("1e1e24"),
	wood = Color("e0c08f"), armour = Color("2f3c63"), brass = Color("e0ad38"), tabard = Color("3f9a62"),
	steel = Color("d3dbe2"), plume = Color("cf3a2e"),
	oak = Color("c79a63"), red = Color("cf3a2e"), elixir = Color("74e07f"), copper = Color("d0804d"),
	rope = Color("ece2c6"), dark = Color("3b3540"),
}
const GREENS: Array[Color] = [Color("c9dfbd"), Color("b5d2a6"), Color("d8e9cb"), Color("a9c99b")]
const SWEEP := Color("e9ece8")
const BACK := Color("dfe5e6")
const GRINNER := {head = 0.15, squash = 0.92, wide = 1.1, leg = 0.37, girth = 0.115, chest = 1.2, arm = 0.5,
	limb = 0.036, taper = 0.12, hunch = 0.42, grin = 0.95, claws = 0.1, hands = 1.2, stripes = 0, teeth = 6,
	eyes = 0.2}
const KNIGHT := {leg = 0.54, flare = 2.9, skirt = 1.25, shoulder = 0.125, waist = 0.055, crest = 1.7, sword = 1.25,
	sword_wide = 1.5, key = 1.0, pauldron = 1.2, head = 0.07}
const TOWER := {chunk = 1.35, gear = 1.25, shield = 1.2, flag = 1.25, base = 1.25, bow = 1.1}


func _build() -> void:
	var paper := material(PAPER, {grain = 0.22, sheets = 0.06, backlight = 0.3, glow = 0.55})
	env.background_color = SWEEP
	env.ambient_light_color = Color("dfe6f2")
	env.ambient_light_energy = 0.5
	env.ssao_enabled = true
	env.ssao_radius = 1.4
	env.ssao_intensity = 2.4
	sun.rotation_degrees = Vector3(-38, 150, 0)
	sun.light_color = Color("fff3df")
	sun.light_energy = 0.9
	sun.shadow_blur = 0.5

	var hill := func(at: Vector3, _n: Vector3) -> Color:
		var k := Blockout.randf_from(int(at.x * 7.0) + int(at.z * 13.0) * 31)
		var green: Color = GREENS[int(k * GREENS.size()) % GREENS.size()].lerp(Color("eef2d8"), at.y / 9.0)
		return green.lerp(SWEEP, smoothstep(21.0, 30.0, Vector2(at.x, at.z).length()))
	add_mesh(ground(46.0, 2.3, hill, true, 1.3), paper)
	var far := PlaneMesh.new()
	far.size = Vector2(1600, 1600)
	add_mesh(far, material(PAPER, {tint = SWEEP, grain = 0.0}), Transform3D(Basis.IDENTITY, Vector3(0, -0.03, 0)), false)

	cast(PAL, GRINNER, KNIGHT, TOWER, paper, Blockout.Mode.FACETED, 6, 0.004)

	var dress := Blockout.new()
	var rng := RandomNumberGenerator.new()
	rng.seed = 3
	for at in spots(1700, 25.0, 5):
		for blade in 4:
			var h := rng.randf_range(0.12, 0.3)
			var w := rng.randf_range(0.03, 0.05)
			dress.card(at + Vector3(rng.randf_range(-0.12, 0.12), 0, rng.randf_range(-0.12, 0.12)),
				Vector3(rng.randf_range(-1, 1), 0, rng.randf_range(-1, 1)),
				PackedVector2Array([Vector2(-w, 0), Vector2(w, 0), Vector2(rng.randf_range(-0.07, 0.07), h)]), 0.0,
				[Color("7fb46a"), Color("96c47c"), Color("5f9c58"), Color("e6d98a")][rng.randi() % 4])
	for cloud in [[-14.0, 15.0, -6.0, 3.2], [9.0, 16.5, -13.0, 2.6], [20.0, 14.0, 4.0, 2.2], [-3.0, 17.5, 10.0, 2.0]]:
		var at := Vector3(cloud[0], cloud[1], cloud[2])
		for puff in 5:
			var r: float = cloud[3] * rng.randf_range(0.4, 0.75)
			dress.ball(at + Vector3((puff - 2) * cloud[3] * 0.42, rng.randf_range(-0.2, 0.3), rng.randf_range(-0.4, 0.4)),
				Vector3(r, r * 0.72, r * 0.8), Color("fbfaf6"))
		dress.tube(at, at + Vector3(0, 30, 0), 0.012, 0.012, Color("c9c4bb"), 3)
	_blast(dress, rng)
	add_mesh(dress.mesh(Blockout.Mode.FACETED, 7, 0.02), paper)

	post(POST, {crease = 0.4, seam = 0.4, backdrop = 0, low = BACK, high = Color("c9d6de"), vignette = 0.3, sweep = Vector2(60, 150)})


func _blast(b: Blockout, rng: RandomNumberGenerator) -> void:
	var c := blast_at + Vector3(0, 1.1, 0)
	for k in 46:
		var dir := Vector3(rng.randf_range(-1, 1), rng.randf_range(-0.25, 1), rng.randf_range(-1, 1)).normalized()
		var long := rng.randf_range(0.9, 2.1)
		b.flat = 1.0 if k % 3 == 0 else 0.0
		b.tube(c + dir * 0.15, c + dir * long, rng.randf_range(0.16, 0.34), 0.0,
			[Color("f7ffe6"), Color("74e07f"), Color("c9f38f"), Color("2f9a57")][k % 4], 4)
	b.flat = 0.0
	for k in 60:
		var dir := Vector3(rng.randf_range(-1, 1), rng.randf_range(-0.1, 1), rng.randf_range(-1, 1)).normalized()
		var s := rng.randf_range(0.06, 0.16)
		b.card(c + dir * rng.randf_range(1.6, 3.2), Vector3(rng.randf_range(-1, 1), rng.randf_range(-1, 1), rng.randf_range(-1, 1)),
			PackedVector2Array([Vector2(-s, 0), Vector2(s, 0), Vector2(0, s * 1.8)]), 0.0,
			[Color("74e07f"), Color("ffffff"), Color("c9f38f")][k % 3])


func frame(cam: Camera3D, view: String) -> void:
	var far: float = cam.position.distance_to(views()[view][1])
	var lens := CameraAttributesPractical.new()
	lens.dof_blur_far_enabled = true
	lens.dof_blur_far_distance = far * 1.5
	lens.dof_blur_far_transition = far * 1.5
	lens.dof_blur_near_enabled = true
	lens.dof_blur_near_distance = far * 0.55
	lens.dof_blur_near_transition = far * 0.3
	lens.dof_blur_amount = 0.045
	cam.attributes = lens
