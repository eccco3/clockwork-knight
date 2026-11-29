extends Style
## A sketch of the siege after Jujutsu Kaisen's look on television: see README.md. Not in res://styles, so not on
## T's round until siege.gd adds it.
##
## Its own figures (models/, built by tools/anime/jjk) wear one cel paint and an ink hull; the hill is painted
## over the realistic scans; the night sky, the cedars beyond the walls and the grass are painted; blasts are cel
## effects timed on twos; a near blast cuts to impact frames; the figures animate on twos.

const TITLE := "Jujutsu Kaisen sketch"
const FOLDER_OWN := "res://dev/styles/anime/jjk/"
const MODELS := FOLDER_OWN + "models/jjk_%s.glb"
const KINDS: Array[StringName] = [&"grinner", &"knight", &"arrow_tower", &"lobber_tower"]
## Degrees the moon stands above the horizon and round from north, and the bearing of the red glow low on the far
## side, as from a town burning beyond the hills: the knight's view at the start has the moon on its right and the
## glow on its left, so every figure is split between a cold edge and a red one.
const MOON := Vector2(30.0, 100.0)
const EMBER := Vector2(5.0, 262.0)
const MOONLIGHT := Color(0.80, 0.86, 0.70)
const SHADE := Color(0.40, 0.44, 0.66)
## How far one grinner's colours stray from the next's.
const VARIES := 0.07
## A blast's light on the figures: how strong at the flash and how soon it dies.
const FLASH := 6.0
const FLASH_DIES := 0.35
## Impact frames: the frames each is held (two, on twos), how near the camera a blast must burst to cut to them,
## and the seconds before another blast may.
const IMPACT := [1.0, 0.0, 1.0]
const IMPACT_NEAR := 16.0
const IMPACT_REST := 2.5
## A fallen curse lies this long before it is eaten away to ash, over ASHES seconds.
const LIES := 0.7
const ASHES := 1.6
const CEDARS := 160
const BEYOND := Vector2(96.0, 150.0)
const BRUSH := 256

static var _brush_tex: ImageTexture

var _cel: ShaderMaterial
var _glow: ShaderMaterial
var _finish: ShaderMaterial
var _rng := RandomNumberGenerator.new()


func _init() -> void:
	title = TITLE
	_rng.seed = 7


## The way to the moon, and to the red glow.
static func moon() -> Vector3:
	return Basis.from_euler(Vector3(deg_to_rad(-MOON.x), deg_to_rad(MOON.y), 0.0)).z


static func ember() -> Vector3:
	return Basis.from_euler(Vector3(deg_to_rad(-EMBER.x), deg_to_rad(EMBER.y), 0.0)).z


func figure(realistic: PackedScene) -> PackedScene:
	var kind := Style.kind(realistic)
	return load(MODELS % kind) if kind in KINDS else realistic


func air(env: Environment, sun: DirectionalLight3D) -> void:
	sun.rotation_degrees = Vector3(-MOON.x, MOON.y, 0.0)
	var look := _shaded("sky.gdshader")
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
	env.fog_enabled = false  # the haze is painted into the ground, the grass and the sky
	env.glow_enabled = true
	env.glow_intensity = 0.7
	env.glow_bloom = 0.0
	env.glow_hdr_threshold = 1.05
	env.glow_blend_mode = Environment.GLOW_BLEND_MODE_SCREEN
	env.adjustment_enabled = false
	sun.light_color = MOONLIGHT
	sun.light_energy = 1.3
	sun.light_specular = 0.0
	sun.light_angular_distance = 0.0
	sun.shadow_enabled = true
	sun.shadow_opacity = 1.0
	sun.shadow_blur = 0.0
	sun.shadow_normal_bias = 2.0
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS
	sun.directional_shadow_max_distance = 60.0


func ground(scanned: ShaderMaterial) -> Material:
	var land := _shaded("ground.gdshader")
	for given: String in ["mud_albedo", "moss_albedo", "mud_height", "moss_height", "moss_map", "map_size", "moss_edge"]:
		land.set_shader_parameter(given, scanned.get_shader_parameter(given))
	return land


## A tuft of seven flat blades, fanned and leaning outward, each a tapering strip of three pieces.
func tuft(_blades: ArrayMesh) -> Mesh:
	const SEG := 3
	var rng := RandomNumberGenerator.new()
	rng.seed = 12
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for k in 7:
		var turn := Basis(Vector3.UP, k * TAU / 7.0 * 3.0 + rng.randf_range(-0.4, 0.4))
		var at := turn * Vector3(rng.randf_range(0.0, 0.08), 0.0, 0.0)
		var tall := rng.randf_range(0.14, 0.42)
		var lean := rng.randf_range(0.2, 0.7) * tall
		var wide := turn * Vector3(0.0, 0.0, rng.randf_range(0.012, 0.022))
		var r := rng.randf()
		var row := []
		for s in SEG + 1:
			var t := float(s) / SEG
			var middle := at + turn * Vector3(lean * t * t, tall * t, 0.0)
			row.append([middle - wide * (1.0 - t), middle + wide * (1.0 - t), t])
		for s in SEG:
			for corner: Array in [[s, 0], [s, 1], [s + 1, 1], [s, 0], [s + 1, 1], [s + 1, 0]]:
				st.set_uv(Vector2(r, row[corner[0]][2]))
				st.add_vertex(row[corner[0]][corner[1]])
	st.set_material(_shaded("grass.gdshader"))
	return st.commit()


func overlay() -> ShaderMaterial:
	if _finish == null:
		_finish = ShaderMaterial.new()
		_finish.shader = load(FOLDER_OWN + "finish.gdshader")
	return _finish


func dress(made: Node3D, kind: StringName) -> void:
	match kind:
		&"grinner":
			paint(made)
			var tint := Color.WHITE.lerp(Color.from_hsv(_rng.randf(), 0.5, 1.0), VARIES) * _rng.randf_range(0.92, 1.04)
			for mesh: MeshInstance3D in made.find_children("*", "MeshInstance3D", true, false):
				mesh.set_instance_shader_parameter(&"tint", tint)
			var curse := made.get_parent() as Grinner
			if curse:
				curse.health.died.connect(_exorcise.bind(curse, made).unbind(1))
				curse.visibility_changed.connect(func() -> void:
					if curse.visible:
						_ash(made, 0.0))
		&"knight":
			paint(made)
			for skeleton: Node in made.find_children("*", "Skeleton3D", true, false):
				skeleton.add_child(Hold.new())
		&"arrow_tower", &"lobber_tower":
			paint(made)
		&"arrows":
			var arrows := made as MultiMeshInstance3D
			arrows.multimesh.mesh = _arrow(arrows.multimesh.mesh.get_aabb())
			arrows.material_override = cel()
		&"bombs":
			var bombs := made as MultiMeshInstance3D
			var orb := SphereMesh.new()
			orb.radius = bombs.multimesh.mesh.get_aabb().get_longest_axis_size() * 0.45
			orb.height = orb.radius * 2.0
			orb.radial_segments = 10
			orb.rings = 6
			bombs.multimesh.mesh = orb
			bombs.material_override = _orb()
		&"blasts":
			var blasts := made as MultiMeshInstance3D
			blasts.material_override = _shaded("blast.gdshader")
			for lamp: OmniLight3D in blasts.find_children("*", "OmniLight3D", true, false):
				lamp.light_color = Color(0.55, 0.4, 1.0)
			var watch := Watch.new()
			watch.style = self
			watch.blasts = blasts
			blasts.add_child(watch)
		&"outdoors":
			for fill: Node in made.find_children("Fill", "OmniLight3D", true, false):
				(fill as OmniLight3D).visible = false  # the knight's lantern-warm fill would light the painted ground
			_plant(made)
			var twos := Twos.new()
			twos.name = "OnTwos"
			made.add_child(twos)


## The cel paint every drawn thing shares, its outline drawn after it.
func cel() -> ShaderMaterial:
	if _cel == null:
		var hull := ShaderMaterial.new()
		hull.shader = load(FOLDER_OWN + "hull.gdshader")
		hull.set_shader_parameter("moon", moon())
		_cel = ShaderMaterial.new()
		_cel.shader = load(FOLDER_OWN + "figure.gdshader")
		_cel.set_shader_parameter("moon", moon())
		_cel.set_shader_parameter("ember", ember())
		_cel.next_pass = hull
	return _cel


## Puts every mesh of `made` in the cel paint.
func paint(made: Node3D) -> void:
	for mesh: MeshInstance3D in made.find_children("*", "MeshInstance3D", true, false):
		mesh.material_override = cel()


## Cuts to impact frames for a blow or blast at `at`, as seen by the camera in use.
func impact(at: Vector3, viewport: Viewport) -> void:
	var camera := viewport.get_camera_3d()
	if camera == null or _finish == null:
		return
	var focus := Vector2(0.5, 0.5)
	if not camera.is_position_behind(at):
		focus = camera.unproject_position(at) / viewport.get_visible_rect().size
	_finish.set_shader_parameter("focus", focus)
	_finish.set_shader_parameter("seed", _rng.randf() * 100.0)
	var player := viewport.get_tree().get_first_node_in_group("player")
	if player and player.get("camera"):
		player.camera.shake(0.6)
	var cuts := Cuts.new()
	cuts.finish = _finish
	viewport.get_tree().root.add_child(cuts)


## Lights the figures from a blast at `at`, dying away over FLASH_DIES.
func flash(at: Vector3, strength: float) -> void:
	cel().set_shader_parameter("flash", Vector4(at.x, at.y + 1.0, at.z, strength))


## The curse falls, lies a moment and is eaten away to black ash that drifts up.
func _exorcise(curse: Grinner, made: Node3D) -> void:
	var tween := curse.create_tween()
	tween.tween_interval(LIES)
	tween.tween_callback(func() -> void: _flakes(curse))
	tween.tween_method(func(t: float) -> void: _ash(made, t), 0.0, 1.0, ASHES)


func _ash(made: Node3D, t: float) -> void:
	for mesh: MeshInstance3D in made.find_children("*", "MeshInstance3D", true, false):
		mesh.set_instance_shader_parameter(&"ash", t)


## Black flakes that rise off a curse as it goes.
func _flakes(curse: Grinner) -> void:
	var flakes := CPUParticles3D.new()
	var quad := QuadMesh.new()
	quad.size = Vector2(0.05, 0.05)
	flakes.mesh = quad
	flakes.material_override = _ink_flake()
	flakes.amount = 28
	flakes.lifetime = 1.8
	flakes.one_shot = true
	flakes.explosiveness = 0.15
	flakes.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	flakes.emission_box_extents = Vector3(0.3, 0.45, 0.3)
	flakes.position = Vector3(0, 0.5, 0)
	flakes.direction = Vector3.UP
	flakes.spread = 25.0
	flakes.gravity = Vector3(0.3, 1.2, 0.0)
	flakes.initial_velocity_min = 0.2
	flakes.initial_velocity_max = 0.8
	flakes.angular_velocity_min = -200.0
	flakes.angular_velocity_max = 200.0
	flakes.scale_amount_min = 0.5
	flakes.scale_amount_max = 1.4
	flakes.particle_flag_align_y = false
	flakes.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	flakes.finished.connect(flakes.queue_free)
	curse.add_child(flakes)
	flakes.emitting = true


func _ink_flake() -> StandardMaterial3D:
	var ink := StandardMaterial3D.new()
	ink.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	ink.albedo_color = Color(0.02, 0.015, 0.04)
	ink.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	ink.cull_mode = BaseMaterial3D.CULL_DISABLED
	return ink


## A bomb: an orb of energy, glowing violet in an ink rim.
func _orb() -> ShaderMaterial:
	if _glow == null:
		_glow = ShaderMaterial.new()
		_glow.shader = load(FOLDER_OWN + "orb.gdshader")
	return _glow


## An arrow as long as the realistic one, its tip at the origin and flying along +Z: a pale shaft, a steel head and
## crossed red vanes, in the cel paint (colour on its points, kind and lean in its UVs as kit.py lays them).
func _arrow(room: AABB) -> ArrayMesh:
	var long := maxf(-room.position.z, 0.5)
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var quad := func(a: Vector3, b: Vector3, c: Vector3, d: Vector3, colour: Color) -> void:
		st.set_color(Color(sqrt(colour.r), sqrt(colour.g), sqrt(colour.b), 0.0))
		st.set_uv(Vector2(0.1, 0.5))
		for corner: Vector3 in [a, b, c, a, c, d, a, c, b, a, d, c]:
			st.add_vertex(corner)
	for k in 2:
		var out := Vector3(cos(PI * 0.5 * k), sin(PI * 0.5 * k), 0.0)
		quad.call(out * 0.014 - Vector3(0, 0, 0.1 * long), -out * 0.014 - Vector3(0, 0, 0.1 * long),
				-out * 0.014 - Vector3(0, 0, long), out * 0.014 - Vector3(0, 0, long), Color(0.92, 0.88, 0.80))
		quad.call(Vector3.ZERO, out * 0.04 - Vector3(0, 0, 0.14 * long), Vector3(0, 0, -0.1 * long),
				-out * 0.04 - Vector3(0, 0, 0.14 * long), Color(0.85, 0.92, 1.0))
		quad.call(out * 0.05 - Vector3(0, 0, long), -out * 0.05 - Vector3(0, 0, long),
				-out * 0.014 - Vector3(0, 0, 0.74 * long), out * 0.014 - Vector3(0, 0, 0.74 * long), Color(0.85, 0.08, 0.12))
	st.generate_normals()
	return st.commit()


## A material of one of the sketch's shaders, given its brush and the two lights.
func _shaded(shader: String) -> ShaderMaterial:
	var look := ShaderMaterial.new()
	look.shader = load(FOLDER_OWN + shader)
	look.set_shader_parameter("daub", _brush())
	look.set_shader_parameter("moon", moon())
	look.set_shader_parameter("ember", ember())
	return look


## The brush the painted shaders share: flat dabs in red, paper tooth in green, soft blotches in blue.
func _brush() -> ImageTexture:
	if _brush_tex == null:
		var dabs := FastNoiseLite.new()
		dabs.seed = 4
		dabs.noise_type = FastNoiseLite.TYPE_CELLULAR
		dabs.cellular_return_type = FastNoiseLite.RETURN_CELL_VALUE
		dabs.cellular_jitter = 1.0
		dabs.frequency = 0.045
		dabs.fractal_type = FastNoiseLite.FRACTAL_NONE
		dabs.domain_warp_enabled = true
		dabs.domain_warp_amplitude = 9.0
		dabs.domain_warp_frequency = 0.03
		var tooth := FastNoiseLite.new()
		tooth.seed = 8
		tooth.frequency = 0.22
		tooth.fractal_octaves = 2
		var blotch := FastNoiseLite.new()
		blotch.seed = 15
		blotch.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
		blotch.frequency = 0.014
		blotch.fractal_octaves = 3
		var layers: Array[PackedByteArray] = []
		for noise: FastNoiseLite in [dabs, tooth, blotch]:
			layers.append(noise.get_seamless_image(BRUSH, BRUSH, false, false, 0.15, true).get_data())
		var mixed := PackedByteArray()
		mixed.resize(BRUSH * BRUSH * 3)
		for k in BRUSH * BRUSH:
			mixed[k * 3] = layers[0][k]
			mixed[k * 3 + 1] = layers[1][k]
			mixed[k * 3 + 2] = layers[2][k]
		var picture := Image.create_from_data(BRUSH, BRUSH, false, Image.FORMAT_RGB8, mixed)
		picture.generate_mipmaps()
		_brush_tex = ImageTexture.create_from_image(picture)
	return _brush_tex


## Stands cedars round the scene beyond its walls: dark spires against the haze.
func _plant(scene: Node3D) -> void:
	if not scene.has_method(&"height"):
		return
	var rng := RandomNumberGenerator.new()
	rng.seed = 77
	var stand := MultiMesh.new()
	stand.transform_format = MultiMesh.TRANSFORM_3D
	stand.mesh = _cedar()
	stand.instance_count = CEDARS
	for k in CEDARS:
		var far := sqrt(lerpf(BEYOND.x * BEYOND.x, BEYOND.y * BEYOND.y, rng.randf()))
		var a := rng.randf() * TAU
		var at := Vector3(sin(a) * far, 0.0, cos(a) * far)
		at.y = scene.call(&"height", at.x, at.z) - 0.3
		var tall := rng.randf_range(14.0, 26.0)
		var wide := tall * rng.randf_range(0.8, 1.1)
		stand.set_instance_transform(k, Transform3D(Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3(wide, tall, wide)), at))
	var shown := MultiMeshInstance3D.new()
	shown.name = "Cedars"
	shown.multimesh = stand
	var bark := _shaded("ground.gdshader")
	bark.set_shader_parameter("tree", true)
	shown.material_override = bark
	shown.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	scene.add_child(shown)


## A cedar one metre tall: a bare trunk under tiers of drooping boughs narrowing to a spire.
func _cedar() -> ArrayMesh:
	const SIDES := 9
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var rings := [[0.0, 0.03], [0.22, 0.03], [0.2, 0.17], [0.33, 0.1], [0.31, 0.16], [0.46, 0.08], [0.44, 0.13],
		[0.6, 0.06], [0.58, 0.1], [0.74, 0.045], [0.72, 0.07], [0.88, 0.025], [1.0, 0.0]]
	for ring: Array in rings:
		for s in SIDES:
			var a := TAU * s / SIDES
			var r: float = ring[1] * (1.0 + 0.18 * sin(a * 3.0 + ring[0] * 11.0))
			st.set_normal(Vector3(cos(a), 0.35, sin(a)).normalized())
			st.add_vertex(Vector3(cos(a) * r, ring[0], sin(a) * r))
	for r in rings.size() - 1:
		for s in SIDES:
			var a := r * SIDES + s
			var b := r * SIDES + (s + 1) % SIDES
			for corner: int in [a, b, a + SIDES, b, b + SIDES, a + SIDES]:
				st.add_index(corner)
	return st.commit()


## Watches a scene's Blasts: lights the figures from each as it bursts, and cuts to impact frames for one near the
## camera, no more often than IMPACT_REST.
class Watch extends Node:
	var style  # jjk.gd
	var blasts: Node
	var _seen := 0
	var _since := 99.0
	var _lit := 0.0
	var _at := Vector3.ZERO

	func _process(dt: float) -> void:
		_since += dt
		var burst: int = blasts.get("_burst")
		if burst != _seen:
			_seen = burst
			var mm := (blasts as MultiMeshInstance3D).multimesh
			var slot: int = (blasts.get("_next") + mm.instance_count - 1) % mm.instance_count
			for back in 40:
				var s := (slot - back + mm.instance_count) % mm.instance_count
				if int(mm.get_instance_custom_data(s).b + 0.5) == 0:
					_at = mm.get_instance_transform(s).origin
					break
			_lit = 1.0
			var camera := get_viewport().get_camera_3d()
			if camera and _since > IMPACT_REST and camera.global_position.distance_to(_at) < IMPACT_NEAR \
					and not camera.is_position_behind(_at):
				_since = 0.0
				style.impact(_at, get_viewport())
		if _lit > 0.0:
			_lit = maxf(_lit - dt / FLASH_DIES, 0.0)
			style.flash(_at, FLASH * _lit * _lit)


## Impact frames: holds the finish's cut for two frames each, as IMPACT has them, then lets go and goes.
class Cuts extends Node:
	var finish: ShaderMaterial
	var _frame := 0

	func _process(_dt: float) -> void:
		var cut := _frame / 2
		if cut >= IMPACT.size():
			finish.set_shader_parameter("impact", 0.0)
			queue_free()
			return
		finish.set_shader_parameter("impact", 1.0)
		finish.set_shader_parameter("flip", IMPACT[cut])
		_frame += 1


## Animates the figures on twos, as the show does, as near as sixty frames a second allow: Cadence steps every
## grinner every fourth frame wherever it stands. Lets go when the scene goes.
class Twos extends Node:
	func _enter_tree() -> void:
		Cadence.near = 0.0
		Cadence.far = 0.0

	func _exit_tree() -> void:
		Cadence.near = Cadence.NEAR
		Cadence.far = Cadence.FAR


## Holds the knight's pose for TWOS frames at a time, as Cadence does the grinners': the pose she takes on the
## first frame of each four stays on the frames between, while she still travels smoothly.
class Hold extends SkeletonModifier3D:
	const TWOS := 4
	var _poses: Array[Transform3D] = []

	func _process_modification_with_delta(_delta: float) -> void:
		var skeleton := get_skeleton()
		var count := skeleton.get_bone_count()
		if _poses.size() != count or Engine.get_process_frames() % TWOS == 0:
			_poses.resize(count)
			for bone in count:
				_poses[bone] = skeleton.get_bone_pose(bone)
			return
		for bone in count:
			skeleton.set_bone_pose(bone, _poses[bone])
