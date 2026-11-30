extends Style
## Pulp: a comic page at sundown. Everything lit is printed in three tones, full light, half light and solid spot
## black wherever a shadow falls or a surface turns from the low sun, with a hot orange rim down the dark side, by
## one material (styles/pulp/figure.gdshader) on its own brutish grinner, built by tools/pulp, on buttes beyond the
## walls, arrows and bombs, and on the realistic knight and towers, which keep their models for now, each finish
## repainted as one flat colour. The ground is mustard earth with olive patches, flecked with ink, the grass tufts
## of ink blades, the sky flat red bands printed with dots over two ranges of mesas, and blasts spiked green stars,
## balls of flame and cream puffs, each ringed in ink.
##
## Over the view goes the lens, ink lines where depth breaks and surfaces crease, their weight swelling and
## thinning by what each surface writes into its roughness; over the picture goes the page. The noise everything
## is printed with is one small texture laid in each surface's own space, never over the screen, so it holds as
## the view moves. No sky light and no haze: the light is all printed, and far off is printed as flatly as near.
## Only what burns hot glows past the page's white: the rim, the flash's heart and the fire's, and sparks. A blow
## throws spot-black ichor in fat drops, and hot orange sparks and chips of wood off the knight.

const FOLDER_OWN := "res://styles/pulp/"
const GRINNER := "res://assets/models/pulp_grinner.glb"
## Degrees the sun stands above the horizon and round from north.
const SUN := Vector2(24.0, 148.0)
const INK := Color(0.043, 0.039, 0.063)
## How far one grinner's skin strays from the next's, and the cloth each may wear over its own.
const VARIES := 0.14
const CLOTHS: Array[Color] = [Color(1.0, 1.0, 1.0), Color(1.0, 0.86, 0.72), Color(0.82, 0.9, 1.0), Color(1.0, 0.8, 0.8),
	Color(0.9, 1.0, 0.82)]
## A realistic finish repainted: its saturation pushed by SATURATES, its value drawn this far toward RAISED.
const SATURATES := 1.1
const RAISED := 0.92
const RAISES := 0.5
const BUTTES := 24
## Buttes stand from just outside the walls to where the land gives way to the plain, and leave the sun clear by
## this many degrees round the horizon.
const BEYOND := Vector2(96.0, 140.0)
const SUN_CLEAR := 14.0
const BUTTE := Color(0.86, 0.42, 0.30)
const WOOD := Color(0.9, 0.66, 0.4)
const STEEL := Color(0.78, 0.84, 0.92)
const FLETCH := Color(0.86, 0.19, 0.17)
const ELIXIR := Color(0.6, 1.0, 0.34)
const PRINT := 256
## The glow round what burns past white, and how far past it a blast's hottest burns.
const GLOW := 0.6
const BLOOM := 0.7
const SPARK := Color(1.0, 0.36, 0.08)

static var _noise: ImageTexture

var _paints := {}
var _sprays := {}
var _rng := RandomNumberGenerator.new()


func _init() -> void:
	title = "Pulp"
	_rng.seed = 11


func figure(realistic: PackedScene) -> PackedScene:
	return load(GRINNER) if Style.kind(realistic) == &"grinner" else realistic


func air(env: Environment, sun: DirectionalLight3D) -> void:
	sun.rotation_degrees = Vector3(-SUN.x, SUN.y, 0.0)
	var look := _shaded("sky.gdshader")
	look.set_shader_parameter("sun", sun.basis.z)
	var sky := Sky.new()
	sky.sky_material = look
	sky.radiance_size = Sky.RADIANCE_SIZE_32
	env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color.BLACK
	env.ambient_light_energy = 0.0
	env.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED
	env.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	env.tonemap_white = 1.0
	env.fog_enabled = false  # the plain the land gives way to is printed: styles/pulp/ground.gdshader
	env.adjustment_enabled = false
	sun.light_color = Color.WHITE
	sun.light_energy = 1.0
	sun.light_angular_distance = 0.0
	sun.shadow_opacity = 1.0
	sun.shadow_blur = 0.6
	sun.shadow_normal_bias = 2.0
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS
	sun.directional_shadow_max_distance = 60.0


func haze(_realistic: float) -> float:
	return 0.0


## Glow only past the page's white, keeping its hue, and none spread over the page.
func glow(air: Environment) -> void:
	air.glow_enabled = true
	air.glow_intensity = GLOW
	air.glow_bloom = 0.0
	air.glow_hdr_threshold = 1.0
	air.glow_hdr_scale = 1.0
	air.glow_blend_mode = Environment.GLOW_BLEND_MODE_ADDITIVE


func ground(scanned: ShaderMaterial) -> Material:
	var land := _shaded("ground.gdshader")
	for given: String in ["moss_map", "map_size", "moss_edge"]:
		land.set_shader_parameter(given, scanned.get_shader_parameter(given))
	return land


## A tuft of seven sharp blades of ink, splayed and bent outward.
func tuft(_blades: ArrayMesh) -> Mesh:
	const BLADES := 7
	var rng := RandomNumberGenerator.new()
	rng.seed = 21
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for blade in BLADES:
		var turn := Basis(Vector3.UP, blade * TAU / BLADES * 3.0 + rng.randf_range(-0.35, 0.35))
		var at := turn * Vector3(rng.randf_range(0.0, 0.05), 0.0, 0.0)
		var tall := rng.randf_range(0.08, 0.3)
		var lean := rng.randf_range(0.3, 0.75) * tall
		var wide := turn * Vector3(0.0, 0.0, rng.randf_range(0.009, 0.016))
		var r := rng.randf()
		var middle := at + turn * Vector3(lean * 0.3, tall * 0.55, 0.0)
		var tip := at + turn * Vector3(lean, tall, 0.0)
		var points := [[at - wide, 0.0], [at + wide, 0.0], [middle + wide * 0.55, 0.55], [middle - wide * 0.55, 0.55],
			[tip, 1.0]]
		for corner: int in [0, 1, 2, 0, 2, 3, 3, 2, 4]:
			st.set_uv(Vector2(r, points[corner][1]))
			st.add_vertex(points[corner][0])
	st.set_material(_shaded("grass.gdshader"))
	return st.commit()


func lens() -> ShaderMaterial:
	var glass := ShaderMaterial.new()
	glass.shader = load(FOLDER_OWN + "lines.gdshader")
	glass.render_priority = Material.RENDER_PRIORITY_MAX
	return glass


func overlay() -> ShaderMaterial:
	return _shaded("paper.gdshader")


func dress(made: Node3D, kind: StringName) -> void:
	match kind:
		&"grinner":
			var skin := Color.WHITE.lerp(Color.from_hsv(_rng.randf(), 0.6, 1.0), VARIES) * _rng.randf_range(0.92, 1.05)
			var cloth := CLOTHS[_rng.randi() % CLOTHS.size()]
			for mesh: MeshInstance3D in made.find_children("*", "MeshInstance3D", true, false):
				mesh.material_override = _paint()
				mesh.set_instance_shader_parameter(&"skin", skin)
				mesh.set_instance_shader_parameter(&"cloth", cloth)
		&"knight", &"arrow_tower", &"lobber_tower":
			for mesh: MeshInstance3D in made.find_children("*", "MeshInstance3D", true, false):
				_repaint(mesh)
		&"arrows":
			var arrows := made as Arrows
			arrows.multimesh.mesh = _arrow(arrows.multimesh.mesh.get_aabb())
			arrows.material_override = _paint()
		&"bombs":
			var bombs := made as Bombs
			var flask := SphereMesh.new()
			flask.radius = bombs.multimesh.mesh.get_aabb().get_longest_axis_size() * 0.5
			flask.height = flask.radius * 2.0
			flask.radial_segments = 10
			flask.rings = 5
			bombs.multimesh.mesh = flask
			bombs.material_override = _flat(ELIXIR, 0.5)
		&"blasts":
			var blasts := made as Blasts
			var look := _shaded("blast.gdshader")
			look.set_shader_parameter("sun", Basis.from_euler(Vector3(deg_to_rad(-SUN.x), deg_to_rad(SUN.y), 0.0)).z)
			look.set_shader_parameter("bloom", BLOOM)
			blasts.material_override = look
		&"ichor", &"sparks", &"splinters":
			_spray(made as Burst, kind)
		&"outdoors":
			for land: MeshInstance3D in made.get_node("Ground").find_children("*", "MeshInstance3D", true, false):
				land.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF  # a hill's own shade would hide what climbs it
			_raise_buttes(made)


## A material of one of the style's shaders, given its noise.
func _shaded(shader: String) -> ShaderMaterial:
	var look := ShaderMaterial.new()
	look.shader = load(FOLDER_OWN + shader)
	look.set_shader_parameter("print", _print())
	return look


## The paint of whatever brings its colours on its points.
func _paint() -> ShaderMaterial:
	if not _paints.has(&"points"):
		_paints[&"points"] = _shaded("figure.gdshader")
	return _paints[&"points"]


## Paint of one `colour`, lit from within by `glow`; `face` is a realistic face's material, whose paint it keeps.
func _flat(colour: Color, glow := 0.0, face: ShaderMaterial = null) -> ShaderMaterial:
	var key := [colour, glow, face]
	if not _paints.has(key):
		var look := _shaded("figure.gdshader")
		look.set_shader_parameter("points", false)
		look.set_shader_parameter("colour", colour)
		look.set_shader_parameter("glow", glow)
		if face:
			for given: String in ["paint_tex", "paint_origin", "paint_size"]:
				look.set_shader_parameter(given, face.get_shader_parameter(given))
		_paints[key] = look
	return _paints[key]


## Dresses a spray a blow throws in print, each kind's mesh and look made once: fewer, fatter drops of spot black
## drawn out along their flight, which the lens rings and the rim catches; hot orange sparks, burning past
## white and never ringed (styles/pulp/spark.gdshader); chips of the knight's wood.
func _spray(burst: Burst, kind: StringName) -> void:
	if not _sprays.has(kind):
		match kind:
			&"ichor":
				var drop := SphereMesh.new()
				drop.radius = 0.017
				drop.height = 0.075
				drop.radial_segments = 6
				drop.rings = 3
				_sprays[kind] = [drop, _flat(INK), 0.55]
			&"sparks":
				var streak := BoxMesh.new()
				streak.size = Vector3(0.012, 0.09, 0.012)
				var hot := ShaderMaterial.new()
				hot.shader = load(FOLDER_OWN + "spark.gdshader")
				hot.set_shader_parameter("colour", SPARK)
				hot.set_shader_parameter("bloom", BLOOM)
				_sprays[kind] = [streak, hot, 0.7]
			_:
				var chip := BoxMesh.new()
				chip.size = Vector3(0.012, 0.038, 0.006)
				_sprays[kind] = [chip, _flat(WOOD), 1.0]
	burst.mesh = _sprays[kind][0]
	burst.material_override = _sprays[kind][1]
	burst.amount = maxi(roundi(burst.amount * _sprays[kind][2]), 1)


## Repaints a realistic figure's wood, metal, leather and cloth as flat colour, each finish its own.
func _repaint(mesh: MeshInstance3D) -> void:
	for s in mesh.mesh.get_surface_count():
		var worn := mesh.get_active_material(s)
		if worn is ShaderMaterial and worn.shader == Looks.WOOD:
			var early: Color = worn.get_shader_parameter("color_early")
			var painted: bool = worn.get_shader_parameter("paint_size") is Vector3 and worn.get_shader_parameter("paint_size").x > 0.0
			mesh.set_surface_override_material(s, _flat(_inked(early.lerp(worn.get_shader_parameter("color_late"), 0.3)), 0.0,
					worn if painted else null))
		elif worn is ShaderMaterial and worn.shader == Looks.SURFACE:
			mesh.set_surface_override_material(s, _flat(_inked(worn.get_shader_parameter("albedo"))))
		elif worn is StandardMaterial3D:
			mesh.set_surface_override_material(s, _flat(_inked(worn.albedo_color)))


## A realistic colour as a comic prints it: bolder and brighter.
func _inked(colour: Color) -> Color:
	return Color.from_hsv(colour.h, minf(colour.s * SATURATES, 1.0), lerpf(colour.v, RAISED, RAISES))


## The noise every shader of the style prints with: slow wandering in red, paper tooth in green, broad blotches
## in blue.
func _print() -> ImageTexture:
	if _noise == null:
		var wander := FastNoiseLite.new()
		wander.seed = 6
		wander.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
		wander.frequency = 0.03
		wander.fractal_octaves = 2
		var tooth := FastNoiseLite.new()
		tooth.seed = 8
		tooth.frequency = 0.25
		tooth.fractal_octaves = 2
		var blotch := FastNoiseLite.new()
		blotch.seed = 15
		blotch.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
		blotch.frequency = 0.012
		blotch.fractal_octaves = 3
		var layers: Array[PackedByteArray] = []
		for noise: FastNoiseLite in [wander, tooth, blotch]:
			layers.append(noise.get_seamless_image(PRINT, PRINT, false, false, 0.15, true).get_data())
		var mixed := PackedByteArray()
		mixed.resize(PRINT * PRINT * 3)
		for k in PRINT * PRINT:
			mixed[k * 3] = layers[0][k]
			mixed[k * 3 + 1] = layers[1][k]
			mixed[k * 3 + 2] = layers[2][k]
		var picture := Image.create_from_data(PRINT, PRINT, false, Image.FORMAT_RGB8, mixed)
		picture.generate_mipmaps()
		_noise = ImageTexture.create_from_image(picture)
	return _noise


## Stands buttes round the scene, beyond its walls: flat-topped towers of red rock on the plain.
func _raise_buttes(scene: Node3D) -> void:
	if not scene.has_method(&"height"):
		return
	var rng := RandomNumberGenerator.new()
	rng.seed = 31
	var places: Array[Transform3D] = []
	for k in BUTTES:
		var far := sqrt(lerpf(BEYOND.x * BEYOND.x, BEYOND.y * BEYOND.y, rng.randf()))
		var a := (k + rng.randf_range(0.1, 0.9)) * TAU / BUTTES
		var tall := rng.randf_range(7.0, 20.0)
		var wide := tall * (rng.randf_range(0.35, 0.7) if rng.randf() < 0.7 else rng.randf_range(1.0, 2.0))
		if absf(angle_difference(a, deg_to_rad(SUN.y))) < deg_to_rad(SUN_CLEAR):
			continue
		var at := Vector3(sin(a) * far, 0.0, cos(a) * far)
		at.y = scene.call(&"height", at.x, at.z) - 0.5
		places.append(Transform3D(Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3(wide, tall, wide)), at))
	var stand := MultiMesh.new()
	stand.transform_format = MultiMesh.TRANSFORM_3D
	stand.mesh = _butte()
	stand.instance_count = places.size()
	for k in places.size():
		stand.set_instance_transform(k, places[k])
	var shown := MultiMeshInstance3D.new()
	shown.name = "Buttes"
	shown.multimesh = stand
	shown.material_override = _flat(BUTTE)
	shown.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	scene.add_child(shown)


## A butte one metre tall and about one wide: a skirt of scree under a sheer stem in ledges, and a flat cap.
func _butte() -> ArrayMesh:
	const SIDES := 9
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var rings := [[0.0, 0.62], [0.22, 0.4], [0.3, 0.3], [0.55, 0.28], [0.58, 0.25], [0.88, 0.23], [0.9, 0.26],
		[1.0, 0.25], [1.0, 0.0]]
	for r in rings.size() - 1:
		var low: Array = rings[r]
		var high: Array = rings[r + 1]
		for s in SIDES:
			var corners := []
			for side: int in [s, s + 1]:
				var a := TAU * side / SIDES
				var bulge := 1.0 + 0.12 * sin(a * 2.0 + 1.3) + 0.06 * sin(a * 5.0)
				corners.append(Vector3(cos(a) * low[1] * bulge, low[0], sin(a) * low[1] * bulge))
				corners.append(Vector3(cos(a) * high[1] * bulge, high[0], sin(a) * high[1] * bulge))
			for k: int in [0, 2, 3, 0, 3, 1]:
				st.set_uv(Vector2(corners[k].x + corners[k].z, corners[k].y) * 6.0)
				st.add_vertex(corners[k])
	st.generate_normals()
	return st.commit()


## An arrow as long as the realistic one, its tip at the origin and flying along +Z: a pale shaft, a steel head
## and two crossed vanes.
func _arrow(room: AABB) -> ArrayMesh:
	var long := maxf(-room.position.z, 0.5)
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var quad := func(a: Vector3, b: Vector3, c: Vector3, d: Vector3, colour: Color) -> void:
		st.set_color(colour)
		for corner: Vector3 in [a, b, c, a, c, d, a, c, b, a, d, c]:
			st.add_vertex(corner)
	for k in 2:
		var out := Vector3(cos(PI * 0.5 * k), sin(PI * 0.5 * k), 0.0)
		quad.call(out * 0.014 - Vector3(0, 0, 0.1 * long), -out * 0.014 - Vector3(0, 0, 0.1 * long),
				-out * 0.014 - Vector3(0, 0, long), out * 0.014 - Vector3(0, 0, long), WOOD)
		quad.call(Vector3.ZERO, out * 0.04 - Vector3(0, 0, 0.14 * long), Vector3(0, 0, -0.1 * long),
				-out * 0.04 - Vector3(0, 0, 0.14 * long), STEEL)
		quad.call(out * 0.045 - Vector3(0, 0, long), -out * 0.045 - Vector3(0, 0, long),
				-out * 0.014 - Vector3(0, 0, 0.76 * long), out * 0.014 - Vector3(0, 0, 0.76 * long), FLETCH)
	st.generate_normals()
	return st.commit()
