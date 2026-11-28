extends Node
## Renders the hand-painted, impasto and faceted style sketches. For each take in takes.gd it builds the siege
## (the hill, the knight on its summit, seven towers, sixty waddlers and two blasts) as blockouts in the take's
## own proportions, colours, ground, sky, light and screen treatment, and photographs it from cameras every
## take shares. tools\styles\paint_kit.ps1 runs it hidden, with a time limit, and lays out the contact sheets.
##
##   python -I dev/quiet.py --path . res://dev/styles/paint_kit/sketch.tscn --resolution 320x180 --
##       [take=<id or style>[,...]] [views=wide,grinner,knight,blast] [out=res://dev/shots/styles]
##
## Writes <out>/<style>/<take>_<view>.png at 1920x1080 and prints each figure's triangles.

const Forms := preload("res://dev/styles/paint_kit/forms.gd")
const Land := preload("res://dev/styles/paint_kit/land.gd")
const Figures := preload("res://dev/styles/paint_kit/figures.gd")
const Takes := preload("res://dev/styles/paint_kit/takes.gd")
const SURFACE := preload("res://dev/styles/paint_kit/surface.gdshader")
const SKY := preload("res://dev/styles/paint_kit/sky.gdshader")
const EDGES := preload("res://dev/styles/paint_kit/edges.gdshader")
const FILTER := preload("res://dev/styles/paint_kit/filter.gdshader")
const FINISH := preload("res://dev/styles/paint_kit/finish.gdshader")

const SIZE := Vector2i(1920, 1080)
const VIEWS := ["wide", "grinner", "knight", "blast"]
## The wide camera: degrees round the hill from +Z towards +X, metres from the summit's foot and up, its aim.
const WIDE := [40.0, 31.0, 9.5, Vector3(0.0, 3.3, 0.0), 40.0]
const KNIGHT_TURN := 20.0
const BLASTS := [[62.0, 8.0, 0.12, 3.0], [300.0, 12.5, 0.8, 2.6]]  ## degrees round, metres out, age, size
const POSES := [{"stride": 0.5}, {"stride": -0.5}, {"stride": 0.3, "reach": 1.25, "out": 0.25},
	{"stride": -0.25, "reach": 1.6, "out": 0.5, "crouch": 0.3}]

var _args := {}
var _stage: SubViewport
var _passes: Array[SubViewport] = []
var _rects: Array[TextureRect] = []
var _camera: Camera3D
var _scene: Node3D
var _spots := {}


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		var i := a.find("=")
		if i > 0:
			_args[a.substr(0, i)] = a.substr(i + 1)
	RenderingServer.directional_shadow_atlas_set_size(8192, true)
	_stage = SubViewport.new()
	_stage.size = SIZE
	_stage.own_world_3d = true
	_stage.msaa_3d = Viewport.MSAA_4X
	_stage.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(_stage)
	_camera = Camera3D.new()
	_camera.near = 0.1
	_camera.far = 3000.0
	_stage.add_child(_camera)
	var source := _stage
	for shader in [FILTER, FINISH]:
		var vp := SubViewport.new()
		vp.size = SIZE
		vp.disable_3d = true
		vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
		add_child(vp)
		var rect := TextureRect.new()
		rect.texture = source.get_texture()
		rect.size = SIZE
		rect.material = ShaderMaterial.new()
		rect.material.shader = shader
		vp.add_child(rect)
		_passes.append(vp)
		_rects.append(rect)
		source = vp
	var wanted: PackedStringArray = _args.get("take", "").split(",", false)
	var views: PackedStringArray = _args.get("views", ",".join(VIEWS)).split(",", false)
	var out: String = _args.get("out", "res://dev/shots/styles")
	for take: Dictionary in Takes.all():
		if not wanted.is_empty() and not (take["id"] in wanted or take["style"] in wanted):
			continue
		_build(take)
		await _settle(8)
		var folder := ProjectSettings.globalize_path("%s/%s" % [out, take["style"]])
		DirAccess.make_dir_recursive_absolute(folder)
		for view in views:
			var spot: Array = _spots[view]
			_camera.fov = spot[2]
			_camera.look_at_from_position(spot[0], spot[1])
			await _settle(6)
			await RenderingServer.frame_post_draw
			var path := "%s/%s_%s.png" % [folder, take["id"], view]
			print("sketch: ", path, " -> ", error_string(_passes[-1].get_texture().get_image().save_png(path)))
	get_tree().quit()


func _settle(frames: int) -> void:
	for i in frames:
		await get_tree().process_frame


func _material(uniforms: Dictionary, shader: Shader = SURFACE) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = shader
	for key: String in uniforms:
		m.set_shader_parameter(key, uniforms[key])
	return m


func _forms(take: Dictionary) -> Forms:
	var f := Forms.new()
	var form: Dictionary = take.get("form", {})
	f.flat = form.get("flat", false)
	f.detail = form.get("detail", 1.0)
	f.jitter = form.get("jitter", 0.0)
	f.wobble = form.get("wobble", 0.0)
	return f


func _place(mesh: Mesh, at: Vector3, turn: float, scale := 1.0, shadow := true) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	mi.transform = Transform3D(Basis(Vector3.UP, turn).scaled(Vector3(scale, scale, scale)), at)
	if not shadow:
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_scene.add_child(mi)
	return mi


static func _way(degrees: float, elevation := 0.0) -> Vector3:
	var a := deg_to_rad(degrees)
	var e := deg_to_rad(elevation)
	return Vector3(sin(a) * cos(e), sin(e), cos(a) * cos(e))


func _build(take: Dictionary) -> void:
	if _scene:
		_stage.remove_child(_scene)
		_scene.queue_free()
	_scene = Node3D.new()
	_stage.add_child(_scene)
	var c: Dictionary = take["pal"]
	var land := Land.new()
	var ground: Dictionary = take["ground"]
	land.steps = ground.get("steps", 0.0)
	var mat := _material(take["surface"])
	var sun_way := _way(WIDE[0] + take["sun"].x, take["sun"].y)

	var sky_uniforms: Dictionary = take["sky"].duplicate()
	sky_uniforms["orb_dir"] = _way(WIDE[0] + take["orb"].x, take["orb"].y) if take.has("orb") else sun_way
	var sky := Sky.new()
	sky.sky_material = _material(sky_uniforms, SKY)
	var env := Environment.new()
	env.background_mode = Environment.BG_SKY
	env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color.BLACK
	env.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	var glow: Dictionary = take.get("glow", {})
	env.glow_enabled = not glow.is_empty()
	env.glow_intensity = glow.get("intensity", 0.6)
	env.glow_bloom = glow.get("bloom", 0.0)
	env.glow_hdr_threshold = glow.get("threshold", 1.0)
	env.glow_blend_mode = Environment.GLOW_BLEND_MODE_SCREEN
	var spread := [0.0, 0.7, 1.0, 0.35, 0.0, 0.0, 0.0]
	for level in spread.size():
		env.set_glow_level(level, spread[level])
	var world := WorldEnvironment.new()
	world.environment = env
	_scene.add_child(world)
	var sun := DirectionalLight3D.new()
	sun.transform = Transform3D(Basis.looking_at(-sun_way, Vector3.UP), Vector3.ZERO)
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 130.0
	sun.shadow_blur = take.get("shadow_blur", 1.0)
	sun.shadow_normal_bias = 1.5
	_scene.add_child(sun)

	var g := _forms(take)
	g.wobble = 0.0
	var low: Color = ground["low"]
	var high: Color = ground["high"]
	var dirt: Color = ground["dirt"]
	var tones: Array = ground.get("tones", [])
	var paint := func(at: Vector3, n: Vector3) -> Color:
		var col := low.lerp(high, clampf(at.y / Land.HILL, 0.0, 1.0))
		if not tones.is_empty():
			var pick := sin(at.x * 12.9898 + at.z * 78.233) * 43758.5453
			col = col.lerp(tones[int((pick - floorf(pick)) * tones.size())], ground.get("tone_amt", 0.5))
		var worn := 1.0 - smoothstep(1.2, 2.6, Vector2(at.x, at.z).length())
		for site in land.sites():
			worn = maxf(worn, 1.0 - smoothstep(1.4, 2.8, Vector2(at.x - site[0].x, at.z - site[0].z).length()))
		col = col.lerp(dirt, worn * ground.get("worn", 0.8))
		col = col.lerp(ground.get("steep", dirt), (1.0 - smoothstep(0.55, 0.8, n.y)) * ground.get("steep_amt", 0.0))
		return col.lerp(ground.get("far", col), smoothstep(40.0, 200.0, Vector2(at.x, at.z).length()))
	land.ground(g, paint, ground.get("cell", 0.6), ground.get("ragged", 0.0))
	var ground_uniforms: Dictionary = take["surface"].duplicate()
	ground_uniforms["rim_gain"] = 0.0
	ground_uniforms.merge(ground.get("surface", {}), true)
	ground_uniforms["ground"] = true
	_place(g.mesh(_material(ground_uniforms)), Vector3.ZERO, 0.0, 1.0, false)

	var summit := land.on(0.0, 0.0)
	var poses: Array[Mesh] = []
	for pose: Dictionary in POSES:
		var f := _forms(take)
		Figures.grinner(f, take["grinner"], c, pose)
		poses.append(f.mesh(mat))
	var rng := RandomNumberGenerator.new()
	rng.seed = 3
	var pack := land.waddlers()
	for k in pack.size():
		var at: Vector3 = pack[k][0]
		var close := at.distance_to(summit) < 5.5
		_place(poses[(2 + k % 2) if close else k % 2], at, pack[k][1] + rng.randf_range(-0.25, 0.25), rng.randf_range(0.94, 1.06))
	var f := _forms(take)
	Figures.knight(f, take["knight"], c)
	var knight_turn := deg_to_rad(WIDE[0] + take.get("knight_turn", KNIGHT_TURN))
	_place(f.mesh(mat), summit, knight_turn)
	var counts := "grinner %d, knight %d" % [poses[0].get_faces().size() / 3, f.triangles()]
	for kind: StringName in [&"arrow", &"lobber"]:
		f = _forms(take)
		Figures.tower(f, take["tower"], c, kind, 0.35)
		counts += ", %s tower %d" % [kind, f.triangles()]
		var mesh := f.mesh(mat)
		for site in land.sites():
			if site[2] == kind:
				_place(mesh, site[0], site[1])
				if take.has("lantern"):
					_lantern(take, site[0] + Vector3(0.0, take["tower"].get("deck", 2.5) - 0.55, 0.0))
	print("sketch: ", take["id"], ": ", counts)

	var cam_way := _way(WIDE[0])
	var cam_at: Vector3 = cam_way * WIDE[1] + Vector3(0.0, WIDE[2], 0.0)
	var burst := Vector3.ZERO
	for spec in BLASTS:
		var at: Vector3 = _way(spec[0]) * spec[1]
		at = land.on(at.x, at.z)
		f = _forms(take)
		Figures.blast(f, take.get("blast", {}), c, spec[3], spec[2], 5 + int(spec[0]))
		_place(f.mesh(mat), at, 0.0, 1.0, take.get("blast", {}).get("shadow", true))
		if spec[2] < 0.5:
			burst = at
			var lamp := OmniLight3D.new()
			lamp.position = at + Vector3(0.0, spec[3] * 0.5, 0.0)
			lamp.light_color = c["blast_fire"]
			lamp.light_energy = take.get("blast", {}).get("light", 4.0)
			lamp.omni_range = spec[3] * 2.6
			_scene.add_child(lamp)
	if take.has("props"):
		var far_uniforms: Dictionary = take["surface"].duplicate()
		far_uniforms["rim_gain"] = 0.0
		far_uniforms.merge(take["props"].get("surface", {}), true)
		_props(take, land, _material(far_uniforms), cam_at)
	if take.has("edges"):
		var quad := MeshInstance3D.new()
		var q := QuadMesh.new()
		q.size = Vector2(2.0, 2.0)
		quad.mesh = q
		quad.material_override = _material(take["edges"], EDGES)
		quad.custom_aabb = AABB(Vector3.ONE * -1e5, Vector3.ONE * 2e5)
		quad.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		_scene.add_child(quad)
	for i in 2:
		var uniforms: Dictionary = take.get(["filter", "finish"][i], {})
		_rects[i].material = _material(uniforms, [FILTER, FINISH][i])

	# the close shot is of a waddler on the slope whose face the take's light suits
	var facing := deg_to_rad(WIDE[0] + take["sun"].x + take.get("portrait_turn", 0.0))
	var portrait: Array = pack[0]
	var best := -2.0
	for spot in pack:
		var out := Vector2(spot[0].x, spot[0].z).length()
		if out > 8.5 and out < 17.0 and not land.terraced(spot[0].x, spot[0].z, 2.0) and cos(spot[1] - facing) > best:
			best = cos(spot[1] - facing)
			portrait = spot
	# from along the slope, so that the camera keeps above ground and the sky stands behind it
	var beside: Vector3 = portrait[0] + Basis(Vector3.UP, portrait[1]) * Vector3(1.6, 0.0, 1.7)
	beside.y = maxf(land.height(beside.x, beside.z) + 0.62, portrait[0].y + 0.5)
	var to_cam := (cam_at - burst).normalized()
	_spots = {
		"wide": [cam_at, WIDE[3], WIDE[4]],
		"grinner": [beside, portrait[0] + Vector3(0.0, 0.74, 0.0), 37.0],
		"knight": [summit + Basis(Vector3.UP, knight_turn) * Vector3(-1.2, 1.2, 4.3), summit + Vector3(0.0, 1.2, 0.0), 36.0],
		"blast": [burst + Vector3(to_cam.x, 0.0, to_cam.z).normalized() * 9.5 + Vector3(0.0, 2.6, 0.0), burst + Vector3(0.0, 1.5, 0.0), 44.0],
	}
	if take.has("grass"):
		_grass(take, land, ground_uniforms, [beside, _spots["knight"][0]])


func _lantern(take: Dictionary, at: Vector3) -> void:
	var lamp := OmniLight3D.new()
	lamp.position = at
	lamp.light_color = take["lantern"]["col"]
	lamp.light_energy = take["lantern"].get("energy", 3.0)
	lamp.omni_range = take["lantern"].get("range", 7.0)
	_scene.add_child(lamp)
	var f := Forms.new()
	f.finish = Forms.GLOWING
	f.ball(Vector3.ZERO, Vector3(0.13, 0.17, 0.13), take["lantern"]["col"], null, 8, 5)
	_place(f.mesh(_material(take["surface"])), at, 0.0, 1.0, false)


## Tufts over the hill and its foot, none within reach of a close camera in `lenses`.
func _grass(take: Dictionary, land: Land, uniforms: Dictionary, lenses: Array) -> void:
	var grass: Dictionary = take["grass"]
	var f := _forms(take)
	f.jitter = 0.0
	f.wobble = 0.0
	Figures.tuft(f, grass["kind"], grass["root"], grass["tip"], 11)
	var blade_uniforms := uniforms.duplicate()
	blade_uniforms["ground"] = false
	blade_uniforms["patch_amt"] = 0.0
	blade_uniforms["dab_freq"] = 0.0
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.mesh = f.mesh(_material(blade_uniforms))
	var spots: Array[Transform3D] = []
	var tints := PackedColorArray()
	var rng := RandomNumberGenerator.new()
	rng.seed = 19
	var clumps := FastNoiseLite.new()
	clumps.seed = 77
	clumps.frequency = grass.get("clump", 0.12)
	var cell := 1.0 / sqrt(grass.get("per_m2", 1.0))
	var reach: float = grass.get("reach", 44.0)
	var vary: Color = grass.get("vary", Color(0.8, 0.9, 0.7))
	var x := -reach
	while x < reach:
		var z := -reach
		while z < reach:
			var at := Vector2(x + rng.randf() * cell, z + rng.randf() * cell)
			z += cell
			var thick := clumps.get_noise_2d(at.x, at.y) * 0.5 + 0.5
			if at.length() < 1.3 or land.terraced(at.x, at.y, -0.5) or rng.randf() > lerpf(grass.get("thin", 0.35), 1.0, thick):
				continue
			if at.length() > 30.0 and rng.randf() < smoothstep(30.0, reach, at.length()) * 0.7:
				continue
			if lenses.any(func(lens: Vector3) -> bool: return Vector2(lens.x - at.x, lens.z - at.y).length() < 1.5):
				continue
			var s: float = grass.get("tall", 0.3) * rng.randf_range(0.7, 1.3) * lerpf(0.8, 1.25, thick)
			var basis := Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3(s, s * rng.randf_range(0.8, 1.2), s))
			if grass.get("lean", false):
				basis = Basis(Vector3(-at.y, 0.0, at.x).normalized(), 0.5) * basis
			spots.append(Transform3D(basis, land.on(at.x, at.y)))
			tints.append(Color.WHITE.lerp(vary, rng.randf() * 0.6 + thick * 0.4))
		x += cell
	mm.instance_count = spots.size()
	for i in spots.size():
		mm.set_instance_transform(i, spots[i])
		mm.set_instance_color(i, tints[i])
	var mmi := MultiMeshInstance3D.new()
	mmi.multimesh = mm
	mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_scene.add_child(mmi)
	print("sketch: ", take["id"], ": ", spots.size(), " tufts of ", f.triangles(), " triangles")


## Trees, stones, far hills and clouds, all outside where she fights.
func _props(take: Dictionary, land: Land, mat: Material, cam_at: Vector3) -> void:
	var props: Dictionary = take["props"]
	var c: Dictionary = take["pal"]
	var f := _forms(take)
	var rng := RandomNumberGenerator.new()
	rng.seed = props.get("seed", 5)
	for spec in props.get("trees", []):
		var made := 0
		while made < spec["count"]:
			var a := rng.randf() * TAU
			var r := sqrt(rng.randf_range(spec.get("from", 31.0) ** 2, spec.get("to", 150.0) ** 2))
			var at := land.on(sin(a) * r, cos(a) * r)
			var beside := Vector2(at.x - cam_at.x, at.z - cam_at.z)
			var between := absf(angle_difference(a, deg_to_rad(WIDE[0]))) < 0.5 and r < 70.0
			made += 1
			if beside.length() < 9.0 or between:
				continue
			f.at(at, Basis(Vector3.UP, rng.randf() * TAU))
			Figures.tree(f, spec["kind"], c, spec["tall"] * rng.randf_range(0.7, 1.3), rng.randi())
			f.pop()
	for spec in props.get("hills", []):
		for i in spec["count"]:
			var a: float = TAU * (i + rng.randf() * 0.7) / spec["count"]
			var r: float = spec["far"] * rng.randf_range(0.85, 1.2)
			var wide: float = spec["wide"] * rng.randf_range(0.6, 1.3)
			var col: Color = spec["col"]
			f.ball(Vector3(sin(a) * r, -2.0, cos(a) * r), Vector3(wide, spec["tall"] * rng.randf_range(0.5, 1.2), wide * 0.7),
				col.lightened(0.08), col.darkened(0.1), 14, 6, 0.5, 1.0)
	if props.has("clouds"):
		var spec: Dictionary = props["clouds"]
		f.finish = spec.get("finish", Forms.MATTE)
		for i in spec["count"]:
			var a := rng.randf() * TAU
			var r := rng.randf_range(60.0, 260.0)
			var at := Vector3(sin(a) * r, rng.randf_range(38.0, 70.0), cos(a) * r)
			for j in 4:
				var s: float = spec.get("size", 9.0) * rng.randf_range(0.5, 1.0)
				f.ball(at + Vector3(rng.randf_range(-1.2, 1.2) * s, rng.randf_range(-0.1, 0.3) * s, rng.randf_range(-0.6, 0.6) * s),
					Vector3(s, s * 0.6, s * 0.8), spec["col"], spec["low"], 7, 4)
		f.finish = Forms.MATTE
	_place(f.mesh(mat), Vector3.ZERO, 0.0, 1.0, props.get("shadow", true))
