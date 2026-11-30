extends Style
## Gouache dusk: opaque matt paint in flat tones, backlit by a low sun. Everything is lit in three tones, violet
## shade, pale half light and orange sun, with an orange rim round what stands against the light, by one material
## (styles/gouache_dusk/figure.gdshader) on its own grinner, lank and stooping, built by tools/gouache_dusk, on
## poplars beyond the walls, arrows and bombs, and on the realistic knight and towers, which keep their models
## for now, each finish repainted as one flat colour. The ground is teal in contour bands, the grass wisps that
## catch the sun at their tips, the sky brushed in level dabs over three ranges of matte hills, and blasts opaque
## dabs that break up like dry brush.
##
## The brushwork is one small texture laid in each surface's own space, never over the screen, so it holds as
## the view moves. Over the screen goes only a vignette. No glow and no sky light: the light is all painted, the
## haze of distance too, as thick as HAZES of the fog each scene asks for. A blow throws dabs of wine-dark ichor,
## the sun's orange in short strokes off the knight's metal, and chips of her wood.

const FOLDER_OWN := "res://styles/gouache_dusk/"
const GRINNER := "res://assets/models/gouache_dusk_grinner.glb"
## Degrees the sun stands above the horizon and round from north.
const SUN := Vector2(13.0, 148.0)
const SUNLIGHT := Color(1.0, 0.72, 0.46)
const HAZE := Color(0.86, 0.56, 0.58)
const DUSK := Color(0.30, 0.27, 0.52)
const VIGNETTE := Color(0.14, 0.07, 0.28, 0.3)
## How far one grinner's colours stray from the next's.
const VARIES := 0.1
## A realistic finish repainted: this share of its saturation, its value drawn this far toward RAISED.
const MUTED := 0.85
const RAISED := 0.86
const RAISES := 0.5
const POPLARS := 120
## Poplars stand from just outside the walls to where the haze takes them.
const BEYOND := Vector2(94.0, 136.0)
const POPLAR := Color(0.16, 0.2, 0.36)
const WOOD := Color(0.82, 0.58, 0.42)
const STEEL := Color(0.84, 0.9, 0.97)
const FLETCH := Color(0.86, 0.2, 0.26)
const ELIXIR := Color(0.45, 1.0, 0.3)
const BRUSH := 256
## The share of the fog a scene asks for that the painted haze lays on, measured as Environment.fog_density.
const HAZES := 0.34
## Ichor's wine, lit this much from within so it reads against the light.
const ICHOR := Color(0.52, 0.1, 0.3)
const ICHOR_GLOWS := 0.4
const SPARK := Color(1.0, 0.6, 0.28)

static var _strokes: ImageTexture

var _paints := {}
var _sprays := {}
var _thickens := 0.0034
var _rng := RandomNumberGenerator.new()


func _init() -> void:
	title = "Gouache dusk"
	_rng.seed = 9


func figure(realistic: PackedScene) -> PackedScene:
	return load(GRINNER) if Style.kind(realistic) == &"grinner" else realistic


func air(env: Environment, sun: DirectionalLight3D) -> void:
	sun.rotation_degrees = Vector3(-SUN.x, SUN.y, 0.0)
	var look := _shaded("sky.gdshader")
	look.set_shader_parameter("sun", sun.basis.z)
	look.set_shader_parameter("haze", HAZE)
	var sky := Sky.new()
	sky.sky_material = look
	sky.radiance_size = Sky.RADIANCE_SIZE_32
	env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = DUSK
	env.ambient_light_energy = 1.0
	env.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED
	env.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	env.tonemap_white = 1.0
	env.fog_enabled = false  # the haze is paint: styles/gouache_dusk/paint.gdshaderinc
	env.adjustment_contrast = 1.0
	env.adjustment_saturation = 1.06
	sun.light_color = SUNLIGHT
	sun.light_energy = 1.0
	sun.light_angular_distance = 0.0  # a sun of any width stipples a shadow's edge over the screen
	sun.shadow_opacity = 1.0
	sun.shadow_blur = 0.8
	sun.shadow_normal_bias = 2.0
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS  # long shadows stay shapes far down the hill
	sun.directional_shadow_max_distance = 60.0


func haze(realistic: float) -> float:
	_thickens = realistic * HAZES
	for look: ShaderMaterial in _paints.values():
		look.set_shader_parameter("thickens", _thickens)
	return realistic


func glow(air: Environment) -> void:
	air.glow_enabled = false


func ground(scanned: ShaderMaterial) -> Material:
	var land := _shaded("ground.gdshader")
	for given: String in ["moss_map", "map_size", "moss_edge"]:
		land.set_shader_parameter(given, scanned.get_shader_parameter(given))
	return land


func tuft(_blades: ArrayMesh) -> Mesh:
	const SEG := 3
	var rng := RandomNumberGenerator.new()
	rng.seed = 12
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for wisp in 13:
		var turn := Basis(Vector3.UP, wisp * TAU / 13.0 * 3.0 + rng.randf_range(-0.4, 0.4))
		var at := turn * Vector3(rng.randf_range(0.01, 0.2), 0.0, 0.0)
		var tall := rng.randf_range(0.3, 0.8)
		var lean := rng.randf_range(0.05, 0.3) * tall
		var wide := turn * Vector3(0.0, 0.0, rng.randf_range(0.009, 0.016))
		var r := rng.randf()
		var row := []
		for k in SEG + 1:
			var t := float(k) / SEG
			var middle := at + turn * Vector3(lean * t * t, tall * t * (1.0 - 0.2 * t), 0.0)
			row.append([middle - wide * (1.0 - t), middle + wide * (1.0 - t), t])
		for k in SEG:
			for corner: Array in [[k, 0], [k, 1], [k + 1, 1], [k, 0], [k + 1, 1], [k + 1, 0]]:
				st.set_uv(Vector2(r, row[corner[0]][2]))
				st.add_vertex(row[corner[0]][corner[1]])
	st.set_material(_shaded("grass.gdshader"))
	return st.commit()


func overlay() -> ShaderMaterial:
	var film := ShaderMaterial.new()
	film.shader = load(FOLDER_OWN + "vignette.gdshader")
	film.set_shader_parameter("colour", VIGNETTE)
	return film


func dress(made: Node3D, kind: StringName) -> void:
	match kind:
		&"grinner":
			var tint := Color.WHITE.lerp(Color.from_hsv(_rng.randf(), 0.6, 1.0), VARIES) * _rng.randf_range(0.9, 1.05)
			for mesh: MeshInstance3D in made.find_children("*", "MeshInstance3D", true, false):
				mesh.material_override = _paint()
				mesh.set_instance_shader_parameter(&"tint", tint)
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
			bombs.material_override = _flat(ELIXIR, 0.7)
		&"blasts":
			var blasts := made as Blasts
			var look := _shaded("blast.gdshader")
			look.set_shader_parameter("sun", Basis.from_euler(Vector3(deg_to_rad(-SUN.x), deg_to_rad(SUN.y), 0.0)).z)
			blasts.material_override = look
		&"ichor", &"sparks", &"splinters":
			_spray(made as Burst, kind)
		&"outdoors":
			for land: MeshInstance3D in made.get_node("Ground").find_children("*", "MeshInstance3D", true, false):
				land.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF  # at this sun the land is shaded by how it faces
			_plant(made)


## A material of one of the style's shaders, given its brush.
func _shaded(shader: String) -> ShaderMaterial:
	var look := ShaderMaterial.new()
	look.shader = load(FOLDER_OWN + shader)
	look.set_shader_parameter("brush", _brush())
	look.set_shader_parameter("thickens", _thickens)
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


## Dresses a spray a blow throws in paint, each kind's mesh and look made once: fewer, fatter dabs of ichor drawn
## out along their flight and half lit from within, strokes of the sun's orange wholly so, chips of the knight's wood.
func _spray(burst: Burst, kind: StringName) -> void:
	if not _sprays.has(kind):
		match kind:
			&"ichor":
				var dab := SphereMesh.new()
				dab.radius = 0.018
				dab.height = 0.07
				dab.radial_segments = 6
				dab.rings = 3
				_sprays[kind] = [dab, _flat(ICHOR, ICHOR_GLOWS), 0.55]
			&"sparks":
				var stroke := BoxMesh.new()
				stroke.size = Vector3(0.012, 0.09, 0.012)
				_sprays[kind] = [stroke, _flat(SPARK, 1.0), 0.6]
			_:
				var chip := BoxMesh.new()
				chip.size = Vector3(0.013, 0.04, 0.006)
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
			mesh.set_surface_override_material(s, _flat(_dusk(early.lerp(worn.get_shader_parameter("color_late"), 0.3)), 0.0,
					worn if painted else null))
		elif worn is ShaderMaterial and worn.shader == Looks.SURFACE:
			mesh.set_surface_override_material(s, _flat(_dusk(worn.get_shader_parameter("albedo"))))
		elif worn is StandardMaterial3D:
			mesh.set_surface_override_material(s, _flat(_dusk(worn.albedo_color)))


func _dusk(colour: Color) -> Color:
	return Color.from_hsv(colour.h, colour.s * MUTED, lerpf(colour.v, RAISED, RAISES))


## The brush every shader of the style paints with: flat dabs in red, paper tooth in green, soft blotches in blue.
func _brush() -> ImageTexture:
	if _strokes == null:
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
		_strokes = ImageTexture.create_from_image(picture)
	return _strokes


## Stands poplars round the scene, beyond its walls: dark flames against the haze.
func _plant(scene: Node3D) -> void:
	if not scene.has_method(&"height"):
		return
	var rng := RandomNumberGenerator.new()
	rng.seed = 77
	var stand := MultiMesh.new()
	stand.transform_format = MultiMesh.TRANSFORM_3D
	stand.mesh = _poplar()
	stand.instance_count = POPLARS
	for k in POPLARS:
		var far := sqrt(lerpf(BEYOND.x * BEYOND.x, BEYOND.y * BEYOND.y, rng.randf()))
		var a := rng.randf() * TAU
		var at := Vector3(sin(a) * far, 0.0, cos(a) * far)
		at.y = scene.call(&"height", at.x, at.z) - 0.2
		var tall := rng.randf_range(9.0, 17.0)
		var wide := tall * rng.randf_range(0.85, 1.2)  # near enough even that its normals stay true
		stand.set_instance_transform(k, Transform3D(Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3(wide, tall, wide)), at))
	var shown := MultiMeshInstance3D.new()
	shown.name = "Poplars"
	shown.multimesh = stand
	shown.material_override = _flat(POPLAR)
	shown.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	scene.add_child(shown)


## A poplar one metre tall: a thin trunk under a flame of leaves.
func _poplar() -> ArrayMesh:
	const SIDES := 8
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var rings := [[0.0, 0.07], [0.16, 0.06], [0.16, 0.3], [0.3, 0.5], [0.5, 0.46], [0.75, 0.3], [0.92, 0.13], [1.0, 0.0]]
	for ring: Array in rings:
		for s in SIDES:
			var a := TAU * s / SIDES
			var bulge: float = ring[1] * 0.21 * (1.0 + 0.16 * sin(a * 3.0 + ring[0] * 9.0))
			st.set_normal(Vector3(cos(a), 0.1, sin(a)).normalized())
			st.set_uv(Vector2(a * 0.2, ring[0]) * 14.0)
			st.add_vertex(Vector3(cos(a) * bulge, ring[0], sin(a) * bulge))
	for r in rings.size() - 1:
		for s in SIDES:
			var a := r * SIDES + s
			var b := r * SIDES + (s + 1) % SIDES
			for corner: int in [a, b, a + SIDES, b, b + SIDES, a + SIDES]:
				st.add_index(corner)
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
		quad.call(out * 0.012 - Vector3(0, 0, 0.1 * long), -out * 0.012 - Vector3(0, 0, 0.1 * long),
				-out * 0.012 - Vector3(0, 0, long), out * 0.012 - Vector3(0, 0, long), WOOD)
		quad.call(Vector3.ZERO, out * 0.035 - Vector3(0, 0, 0.14 * long), Vector3(0, 0, -0.1 * long),
				-out * 0.035 - Vector3(0, 0, 0.14 * long), STEEL)
		quad.call(out * 0.04 - Vector3(0, 0, long), -out * 0.04 - Vector3(0, 0, long),
				-out * 0.012 - Vector3(0, 0, 0.76 * long), out * 0.012 - Vector3(0, 0, 0.76 * long), FLETCH)
	st.generate_normals()
	return st.commit()
