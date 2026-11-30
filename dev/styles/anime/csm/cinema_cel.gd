extends Style
## Cinema cel, after Chainsaw Man (MAPPA, 2022): figures drawn in thin warm ink over one hard shade, in front of
## painted, line-free ground and sky, graded flat and cool as film, through long lenses held by hand. README.md
## holds what the look was taken from.
##
## Its figures are its own, built by tools/anime/csm on the realistic rigs: a devil of a grinner, the knight as
## the show would draw her, and towers of scaffold and tarp. Their drawings change twelve times a second, the
## mob's eight, while they travel smoothly; their lines and tones are fixed to their surfaces. Blasts are drawn
## effects (blast.gdshader), arrows and bombs come from the towers' models, and utility poles stand beyond the
## hill.

const HERE := "res://dev/styles/anime/csm/"
const MODELS := HERE + "models/"
## The drawings a second: the knight's and the mob's.
const ON_TWOS := 12.0
const ON_THREES := 8.0

## The sun's turn in degrees, its light, and the flat cool light of the shade.
const SUN := Vector3(-34.0, 158.0, 0.0)
const SUNLIGHT := Color(1.0, 0.9, 0.76)
const SUN_ENERGY := 0.62
const SHADE := Color(0.5, 0.54, 0.64)
## The flash of a blast on what stands near it.
const BLAST_LIGHT := Color(1.0, 0.62, 0.3)
## The haze everything is painted into with distance, the sky's horizon: none within the first of HAZES metres,
## then up to its z share by the second.
const HAZE := Color(0.8, 0.83, 0.84)
const HAZES := Vector3(22.0, 150.0, 0.55)
## The grade, in the screen's colours: the share of saturation kept, the cool black and warm white the picture
## is drawn between, and the cooling of the shadows and warming of the lights round the middle.
const SATURATION := 0.84
const BLACK := Color(0.04, 0.065, 0.075)
const WHITE := Color(0.95, 0.93, 0.88)
const SPLIT := 0.035
const LUT := 32
## Utility poles beyond the hill, along lines given by a point and a heading in degrees, every so many metres.
const POLE_LINES := [[Vector2(0.0, -46.0), 8.0], [Vector2(54.0, 0.0), 94.0]]
const POLE_EVERY := 31.0
const POLE_SAG := 0.7
## Heaps of cumulus all round the horizon, each of puffs along its base and more climbing it.
const HEAPS := 6
const BASE_PUFFS := 6
const CLIMBING := 12

static var _grade: ImageTexture3D

var _scenes := {}
var _looks := {}
var _rng := RandomNumberGenerator.new()


func _init() -> void:
	title = "Cinema cel"
	_rng.seed = 7


func figure(realistic: PackedScene) -> PackedScene:
	var kind := Style.kind(realistic)
	if not _scenes.has(kind):
		_scenes[kind] = _figure(kind, realistic)
	return _scenes[kind]


func air(env: Environment, sun: DirectionalLight3D) -> void:
	sun.rotation_degrees = SUN
	sun.light_color = SUNLIGHT
	sun.light_energy = SUN_ENERGY
	sun.light_angular_distance = 0.0
	sun.shadow_opacity = 1.0
	sun.shadow_blur = 1.0
	sun.directional_shadow_max_distance = 50.0
	sun.directional_shadow_split_1 = 0.25
	var look := _shaded("sky.gdshader")
	look.set_shader_parameter("sun_way", sun.basis.z)
	look.set_shader_parameter("horizon", HAZE)
	var puffs := _heaps()
	look.set_shader_parameter("puffs", puffs)
	look.set_shader_parameter("count", puffs.size())
	var sky := Sky.new()
	sky.sky_material = look
	sky.radiance_size = Sky.RADIANCE_SIZE_32
	env.background_mode = Environment.BG_SKY
	env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = SHADE
	env.ambient_light_energy = 1.0
	env.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED
	env.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	env.tonemap_white = 1.0
	env.glow_enabled = true  # the lens's diffusion: light bleeds a little over what stands against it
	env.glow_intensity = 0.32
	env.glow_bloom = 0.0
	env.glow_hdr_threshold = 0.78
	env.glow_hdr_scale = 1.0
	env.glow_blend_mode = Environment.GLOW_BLEND_MODE_SCREEN
	env.fog_enabled = false  # the haze is painted: haze.gdshaderinc
	env.adjustment_enabled = true
	env.adjustment_contrast = 1.0
	env.adjustment_saturation = 1.0
	env.adjustment_color_correction = _graded()


func ground(scanned: ShaderMaterial) -> Material:
	var land := _shaded("ground.gdshader")
	for given: String in ["mud_albedo", "moss_albedo", "mud_height", "moss_height", "moss_map", "noise", "map_size", "moss_edge"]:
		land.set_shader_parameter(given, scanned.get_shader_parameter(given))
	return land


func tuft(blades: ArrayMesh) -> Mesh:
	var grass := _shaded("grass.gdshader")
	grass.set_shader_parameter("range", blades.surface_get_material(0).get_shader_parameter("range"))
	var mesh := blades.duplicate() as ArrayMesh
	mesh.surface_set_material(0, grass)
	return mesh


func dress(made: Node3D, kind: StringName) -> void:
	match kind:
		&"grinner":
			var tint := Vector3.ONE * _rng.randf_range(0.93, 1.04)
			for mesh in _wear(made, "grinner_paint.png"):
				mesh.set_instance_shader_parameter(&"tint", tint)
		&"knight":
			var body := made.find_child("Knight", true, false) as MeshInstance3D
			body.material_override = _look("knight_paint.png")
		&"arrow_tower", &"lobber_tower":
			_wear(made, kind + "_paint.png")
		&"arrows":
			(made as GeometryInstance3D).material_override = _look("arrow_tower_paint.png")
		&"bombs":
			(made as GeometryInstance3D).material_override = _look("lobber_tower_paint.png")
		&"blasts":
			var given := (made as GeometryInstance3D).material_override as ShaderMaterial
			var look := _shaded("blast.gdshader")
			look.set_shader_parameter("billows", given.get_shader_parameter("billows"))
			look.set_shader_parameter("sun_way", Basis.from_euler(SUN * PI / 180.0).z)
			(made as GeometryInstance3D).material_override = look
			for lamp: OmniLight3D in made.find_children("*", "OmniLight3D", true, false):
				lamp.light_color = BLAST_LIGHT
		&"outdoors":
			if made.has_method(&"height"):
				_string_poles(made)
			var hand := Handheld.new()
			hand.name = "Handheld"
			made.add_child(hand)


## The style's own scene of a figure of `kind`, its drawings held as the show holds them.
func _figure(kind: StringName, realistic: PackedScene) -> PackedScene:
	var made: Node
	var fps := ON_TWOS
	match kind:
		&"grinner":
			made = (load(MODELS + "grinner.glb") as PackedScene).instantiate()
			fps = ON_THREES
		&"knight":
			made = realistic.instantiate()
			_reclothe(made, load(MODELS + "knight.glb"))
		&"arrow_tower", &"lobber_tower":
			made = (load(MODELS + kind + ".glb") as PackedScene).instantiate()
		_:
			made = realistic.instantiate()
	for player: AnimationPlayer in made.find_children("*", "AnimationPlayer", true, false):
		_hold(player, fps)
	made.scene_file_path = ""
	var packed := PackedScene.new()
	packed.pack(made)
	made.free()
	return packed


## Takes the realistic figure's meshes off its skeleton and puts on those of `own`, a model on a copy of that
## skeleton, bound to its bones by name.
func _reclothe(made: Node, own: PackedScene) -> void:
	var skeleton: Skeleton3D = made.find_children("*", "Skeleton3D", true, false)[0]
	for worn: Node in skeleton.get_children():
		if worn is MeshInstance3D:
			skeleton.remove_child(worn)
			worn.free()
	var dressed := own.instantiate()
	for part: MeshInstance3D in dressed.find_children("*", "MeshInstance3D", true, false):
		var theirs := part.get_node(part.skeleton) as Skeleton3D
		var skin := Skin.new()
		for i in part.skin.get_bind_count():
			var bone := part.skin.get_bind_name(i)
			if bone == &"":
				bone = theirs.get_bone_name(part.skin.get_bind_bone(i))
			skin.add_named_bind(bone, skeleton.get_bone_global_rest(skeleton.find_bone(bone)).affine_inverse())
		var on := MeshInstance3D.new()
		on.name = part.name
		on.mesh = part.mesh
		on.skin = skin
		skeleton.add_child(on)
		on.owner = made
		on.skeleton = NodePath("..")
	dressed.free()


## Gives `player` copies of its clips that hold each drawing for 1 / fps seconds; the root still travels smoothly.
func _hold(player: AnimationPlayer, fps: float) -> void:
	for name: StringName in player.get_animation_library_list():
		var given := player.get_animation_library(name)
		var held := AnimationLibrary.new()
		for clip: StringName in given.get_animation_list():
			held.add_animation(clip, _held(given.get_animation(clip), fps))
		player.remove_animation_library(name)
		player.add_animation_library(name, held)


func _held(clip: Animation, fps: float) -> Animation:
	var out := clip.duplicate(true) as Animation
	var steps := ceili(clip.length * fps - 0.001)
	for t in out.get_track_count():
		var type := out.track_get_type(t)
		if type not in [Animation.TYPE_ROTATION_3D, Animation.TYPE_POSITION_3D, Animation.TYPE_SCALE_3D]:
			continue
		if out.track_get_path(t).get_concatenated_subnames() == "root":
			continue
		for k in range(out.track_get_key_count(t) - 1, -1, -1):
			out.track_remove_key(t, k)
		out.track_set_interpolation_type(t, Animation.INTERPOLATION_NEAREST)
		for k in steps + 1:
			var at := minf(k / fps, clip.length)
			match type:
				Animation.TYPE_ROTATION_3D:
					out.rotation_track_insert_key(t, at, clip.rotation_track_interpolate(t, at))
				Animation.TYPE_POSITION_3D:
					out.position_track_insert_key(t, at, clip.position_track_interpolate(t, at))
				_:
					out.scale_track_insert_key(t, at, clip.scale_track_interpolate(t, at))
	return out


## A material of one of the take's shaders, hazed as they all are.
func _shaded(shader: String) -> ShaderMaterial:
	var look := ShaderMaterial.new()
	look.shader = load(HERE + shader)
	look.set_shader_parameter("haze", HAZE)
	look.set_shader_parameter("hazes", HAZES)
	return look


## Puts the look painted by `paint` on every mesh of `made` that is drawn, and returns those meshes.
func _wear(made: Node, paint: String) -> Array[MeshInstance3D]:
	var worn: Array[MeshInstance3D] = []
	for mesh: MeshInstance3D in made.find_children("*", "MeshInstance3D", true, false):
		if mesh.cast_shadow != GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY:
			mesh.material_override = _look(paint)
			worn.append(mesh)
	return worn


## The material of a figure painted by `paint`, a chart in MODELS, with its ink line.
func _look(paint: String, ink := Color(0.165, 0.10, 0.08)) -> ShaderMaterial:
	if not _looks.has(paint):
		var look := _shaded("figure.gdshader")
		look.set_shader_parameter("paint", load(MODELS + paint))
		var hull := _shaded("hull.gdshader")
		hull.set_shader_parameter("ink", ink)
		look.next_pass = hull
		_looks[paint] = look
	return _looks[paint]


## Flat paint from the colours on a mesh's points, shaded as the figures are, without ink: the background's.
func _painted() -> ShaderMaterial:
	if not _looks.has(&"points"):
		var look := _shaded("figure.gdshader")
		look.set_shader_parameter("points", true)
		look.set_shader_parameter("shade", SHADE)
		look.set_shader_parameter("rim", 0.0)
		_looks[&"points"] = look
	return _looks[&"points"]


## The heaps of cumulus standing on the horizon all round, as the sky shader's puffs: a row along the base, then
## the rest climbing it evenly, narrowing, each resting on those under it.
func _heaps() -> PackedVector4Array:
	var rng := RandomNumberGenerator.new()
	rng.seed = 31
	var puffs := PackedVector4Array()
	for heap in HEAPS:
		var az := (heap + rng.randf_range(-0.3, 0.3)) * TAU / HEAPS
		var base := rng.randf_range(0.004, 0.03)
		var wide := rng.randf_range(0.16, 0.32)
		var tall := wide * rng.randf_range(0.45, 0.8)
		for k in BASE_PUFFS + CLIMBING:
			var up := 0.0 if k < BASE_PUFFS else (k - BASE_PUFFS + rng.randf_range(0.15, 0.85)) / CLIMBING
			var r := wide * lerpf(0.16, 0.1, up) * rng.randf_range(0.85, 1.15)
			var x := az + rng.randf_range(-0.45, 0.45) * wide * pow(1.0 - up, 0.8)
			puffs.append(Vector4(wrapf(x, -PI, PI), base + r * 0.4 + up * tall, r, base))
	return puffs


## The grade as a table from the screen's colour to the graded one.
static func _graded() -> ImageTexture3D:
	if _grade == null:
		var layers: Array[Image] = []
		for b in LUT:
			var data := PackedByteArray()
			data.resize(LUT * LUT * 3)
			for g in LUT:
				for r in LUT:
					var c := _graded_colour(Vector3(r, g, b) / (LUT - 1.0))
					var at := (g * LUT + r) * 3
					for i in 3:
						data[at + i] = clampi(roundi(c[i] * 255.0), 0, 255)
			layers.append(Image.create_from_data(LUT, LUT, false, Image.FORMAT_RGB8, data))
		_grade = ImageTexture3D.new()
		_grade.create(Image.FORMAT_RGB8, LUT, LUT, LUT, false, layers)
	return _grade


static func _graded_colour(c: Vector3) -> Vector3:
	var luma := c.dot(Vector3(0.2126, 0.7152, 0.0722))
	var drained := Vector3.ONE * luma + (c - Vector3.ONE * luma) * SATURATION
	var cool := 1.0 - smoothstep(0.0, 0.55, luma)
	var warm := smoothstep(0.45, 1.0, luma)
	var split := (Vector3(-0.8, 0.1, 0.7) * cool + Vector3(0.7, 0.15, -0.8) * warm) * SPLIT * sin(PI * clampf(luma, 0.0, 1.0))
	var black := Vector3(BLACK.r, BLACK.g, BLACK.b)
	var white := Vector3(WHITE.r, WHITE.g, WHITE.b)
	return black + (white - black) * (drained + split)


## Concrete utility poles in lines beyond the hill, with their wires sagging between them: flat paint, no ink,
## and the wires thin dark lines.
func _string_poles(scene: Node3D) -> void:
	var stand := MultiMesh.new()
	stand.transform_format = MultiMesh.TRANSFORM_3D
	stand.mesh = _pole()
	var placed: Array[Transform3D] = []
	var lines: Array = []
	for line: Array in POLE_LINES:
		var way := Vector2.from_angle(deg_to_rad(line[1]))
		var row: Array[Transform3D] = []
		for k in range(-3, 4):
			var at: Vector2 = line[0] + way * (k * POLE_EVERY + _rng.randf_range(-2.0, 2.0))
			if absf(at.x) > Outdoors.WALL + 30.0 or absf(at.y) > Outdoors.WALL + 30.0:
				continue
			var lean := Basis(Vector3(way.x, 0.0, way.y), _rng.randf_range(-0.012, 0.012))
			row.append(Transform3D(lean * Basis(Vector3.UP, -atan2(way.y, way.x)),
					Vector3(at.x, scene.call(&"height", at.x, at.y) - 0.1, at.y)))
		placed.append_array(row)
		lines.append(row)
	stand.instance_count = placed.size()
	for k in placed.size():
		stand.set_instance_transform(k, placed[k])
	var poles := MultiMeshInstance3D.new()
	poles.name = "Poles"
	poles.multimesh = stand
	poles.material_override = _painted()
	scene.add_child(poles)
	var wires := MeshInstance3D.new()
	wires.name = "Wires"
	wires.mesh = _wires(lines)
	wires.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	wires.material_override = _shaded("wire.gdshader")
	scene.add_child(wires)


## Where a pole's wires hang from, on its own axes.
const HOLDS := [Vector3(0.0, 9.3, -0.85), Vector3(0.0, 9.3, 0.0), Vector3(0.0, 9.3, 0.85),
	Vector3(0.0, 8.45, -0.6), Vector3(0.0, 8.45, 0.6)]


## A concrete pole ten metres tall, wires running along its x: two steel arms across the top, a transformer
## drum and the steps up its side.
func _pole() -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var concrete := Color(0.66, 0.64, 0.6).srgb_to_linear()
	var steel := Color(0.34, 0.34, 0.35).srgb_to_linear()
	var drum := Color(0.52, 0.56, 0.52).srgb_to_linear()
	_column(st, Vector3.ZERO, 0.16, 0.12, 10.0, 8, concrete)
	_box(st, Vector3(0.0, 9.25, 0.0), Vector3(0.12, 0.1, 2.0), steel)
	_box(st, Vector3(0.0, 8.4, 0.0), Vector3(0.12, 0.1, 1.5), steel)
	for hold: Vector3 in HOLDS:
		_column(st, hold, 0.035, 0.03, 0.1, 6, Color(0.85, 0.84, 0.8).srgb_to_linear())
	_column(st, Vector3(0.0, 6.9, 0.36), 0.26, 0.26, 0.75, 10, drum)
	_box(st, Vector3(0.0, 7.65, 0.36), Vector3(0.3, 0.05, 0.3), steel)
	for k in 9:
		_box(st, Vector3(0.0, 2.2 + k * 0.42, 0.2 if k % 2 == 0 else -0.2), Vector3(0.03, 0.03, 0.2), steel)
	st.generate_normals()
	return st.commit()


func _column(st: SurfaceTool, base: Vector3, r0: float, r1: float, tall: float, sides: int, colour: Color) -> void:
	st.set_color(Color(colour, 0.5))
	for s in sides:
		var a0 := TAU * s / sides
		var a1 := TAU * (s + 1) / sides
		var p := [base + Vector3(cos(a0) * r0, 0.0, sin(a0) * r0), base + Vector3(cos(a1) * r0, 0.0, sin(a1) * r0),
			base + Vector3(cos(a1) * r1, tall, sin(a1) * r1), base + Vector3(cos(a0) * r1, tall, sin(a0) * r1)]
		for i: int in [0, 1, 2, 0, 2, 3]:
			st.add_vertex(p[i])
		for i: Vector3 in [base + Vector3(0.0, tall, 0.0), p[3], p[2]]:
			st.add_vertex(i)


func _box(st: SurfaceTool, centre: Vector3, size: Vector3, colour: Color) -> void:
	st.set_color(Color(colour, 0.5))
	var h := size * 0.5
	for axis in 3:
		for sign: float in [-1.0, 1.0]:
			var n := Vector3.ZERO
			n[axis] = sign
			var u := Vector3.ZERO
			u[(axis + 1) % 3] = 1.0
			var v := n.cross(u)
			var c := centre + n * h[axis]
			var su := u * h[(axis + 1) % 3]
			var sv := v * h[(axis + 2) % 3]
			for corner: Vector3 in [c - su - sv, c + su + sv, c + su - sv, c - su - sv, c - su + sv, c + su + sv]:
				st.add_vertex(corner)


## The wires of each line of poles: a strip of points each, sagging between holds.
func _wires(lines: Array) -> ArrayMesh:
	const STEPS := 18
	var points := PackedVector3Array()
	var ways := PackedVector3Array()
	var sides := PackedVector2Array()
	var order := PackedInt32Array()
	for row: Array in lines:
		for k in row.size() - 1:
			for hold: Vector3 in HOLDS:
				var a: Vector3 = row[k] * hold
				var b: Vector3 = row[k + 1] * hold
				var sag := POLE_SAG * a.distance_to(b) / POLE_EVERY
				var first := points.size()
				for s in STEPS + 1:
					var t := float(s) / STEPS
					var at := a.lerp(b, t) + Vector3.DOWN * sag * 4.0 * t * (1.0 - t)
					var way := ((b - a) + Vector3.DOWN * sag * 4.0 * (1.0 - 2.0 * t)).normalized()
					for side: float in [-1.0, 1.0]:
						points.append(at)
						ways.append(way)
						sides.append(Vector2(side, 0.0))
				for s in STEPS:
					var i := first + s * 2
					order.append_array([i, i + 1, i + 2, i + 1, i + 3, i + 2])
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = points
	arrays[Mesh.ARRAY_NORMAL] = ways
	arrays[Mesh.ARRAY_TEX_UV] = sides
	arrays[Mesh.ARRAY_INDEX] = order
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	return mesh


## Holds whatever camera is in use as by hand on a long lens: it wanders a little about its aim, always, and the
## knight's own camera wears LENS, standing back to frame her as wide as its own lens did.
class Handheld extends Node:
	const LENS := 44.0
	const RIG_LENS := 58.0  ## scripts/camera_rig.gd's
	const WANDERS := Vector3(0.16, 0.2, 0.12)
	const PACE := 0.8

	var _clock := 0.0

	func _init() -> void:
		process_priority = 2000

	func _process(dt: float) -> void:
		_clock += dt * PACE
		var camera := get_viewport().get_camera_3d()
		if camera == null:
			return
		var rig := camera.get_parent() as CameraRig
		if rig:
			camera.fov = LENS
			var back := tan(deg_to_rad(RIG_LENS) * 0.5) / tan(deg_to_rad(LENS) * 0.5) - 1.0
			camera.global_position += camera.global_basis.z * rig._cam_dist * back
		var t := _clock
		var wander := Vector3(sin(t * 1.1) + 0.4 * sin(t * 2.9 + 1.0), sin(t * 0.9 + 2.0) + 0.4 * sin(t * 2.3 + 0.4),
				sin(t * 0.7 + 4.0)) * WANDERS * (PI / 180.0)
		camera.global_basis = camera.global_basis * Basis.from_euler(wander)
