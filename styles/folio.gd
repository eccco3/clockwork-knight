extends Style
## Folio: a drawn and tinted plate, muted flat colour keyed to one deep blue. Everything lit is painted in two tones,
## lit and one soft blue-grey shade, and hatched in the shade by a pen whose strokes lie along each surface's own
## coordinates (styles/folio/ink.gdshaderinc); over the whole view the lens inks contours, folds and the meetings of
## parts in uneven lines (styles/folio/lens.gdshader). One material (styles/folio/figure.gdshader) paints its own
## grinner and scuttler, drawn after the realistic ones, and its towers, half-timbered follies, the lumber node's
## grove, a lumberyard's woodshed and its clockwork lumberjacks, the metal node's ores, camps' chests and grinner
## pits, all built by tools/folio, its round trees, arrows and bombs, and the realistic knight, which keeps her
## model, each finish repainted from the palette and her face and eyes by its variant styles/folio/face.gdshader,
## which lights her face as one smooth egg. The ground is a sage meadow in flat patches, the grass a few pen flicks
## to a tuft, the sky a wash with rows of inked clouds and far hills, blasts opaque puffs and the needles' steam
## black strokes that wear away into flecks, which the lens inks round. The haze of distance is the paper showing
## through, as thick as HAZES of the fog each scene asks for. A blow spatters blue-black ink for ichor, and flicks
## brass sparks and chips of wood off the knight, each inked round by the lens.
##
## No glow and no sky light: the light is all drawn. Over the screen go only the ink and a faint vignette.

const FOLDER_OWN := "res://styles/folio/"
const GRINNER := "res://assets/models/folio_grinner.glb"
const SCUTTLER := "res://assets/models/folio_scuttler.glb"
## Its own towers, by the realistic towers' kinds: half-timbered follies built by tools/folio/build_tower.py.
const TOWERS := {
	&"arrow_tower": "res://assets/models/folio_arrow_tower.glb",
	&"lobber_tower": "res://assets/models/folio_lobber_tower.glb",
}
## Degrees the sun stands above the horizon and round from north.
const SUN := Vector2(34.0, 125.0)
## The ground's shade begins while it still faces the sun this much, so the hill's far flank lies in it.
const GROUND_TERMINATOR := 0.36
const DEEP := Color(0.17, 0.23, 0.42)
const VIGNETTE := Color(0.17, 0.23, 0.42, 0.16)
## How far one grinner's colours stray from the next's.
const VARIES := 0.08
## The realistic finishes by name, repainted: each colour and its part's number for the lens.
const PALETTE := {
	"wood_dark": DEEP, "lacquer": DEEP, "wood_light": Color(0.83, 0.70, 0.50), "wood": Color(0.80, 0.67, 0.48),
	"wood_face": Color(0.89, 0.79, 0.64), "brass": Color(0.84, 0.68, 0.33), "brass_dark": Color(0.58, 0.46, 0.27),
	"copper": Color(0.80, 0.52, 0.37), "steel": Color(0.70, 0.74, 0.80), "leather": Color(0.47, 0.36, 0.29),
	"cloth": Color(0.68, 0.33, 0.27), "pennant": Color(0.70, 0.31, 0.26), "fletch": Color(0.70, 0.31, 0.26),
	"cord": Color(0.87, 0.81, 0.67), "eye": Color(0.12, 0.13, 0.20), "glow": Color(0.72, 0.92, 0.55),
}
const GLOWING := {"glow": 0.65}
## Finishes drawn as part of another, the lens drawing no line where they meet: the eyes, of the face.
const JOINED := {"eye": "wood_face"}
## The realistic knight's face as it is lit, the egg of its broad form: its middle and half axes where her face's
## paint is placed (x to her left, y back, z up, from between her eyes). Lit as sculpted, her eyelids, nose and
## lips fold into ink lines and break the shade up, a mask from afar; her paint and her eyes' irises draw them.
const FACE_FORM: Array[Vector3] = [Vector3(0.0, 0.005, -0.03), Vector3(0.08, 0.088, 0.115)]
## Round trees stand in a square band, from just outside the walls (Outdoors.WALL) to where the page fades: their
## nearest and farthest distance beyond them.
const TREES := 190
const BEYOND := Vector2(4.0, 30.0)
## The forms they come in, each a metre tall: the lobes of its crown, each a middle and its half width and half
## height, and its trunk's height, and the green of its leaves. A round crown, a poplar's tall oval, an oak's broad
## clump of lobes, a crown with a smaller one on it, and a young tree's small crown high on its trunk.
const FORMS := [
	{"lobes": [[Vector3(0.0, 0.62, 0.0), Vector2(0.36, 0.34)]], "trunk": 0.4, "green": Color(0.50, 0.58, 0.42)},
	{"lobes": [[Vector3(0.0, 0.6, 0.0), Vector2(0.19, 0.4)]], "trunk": 0.32, "green": Color(0.45, 0.54, 0.40)},
	{"lobes": [[Vector3(0.0, 0.52, 0.0), Vector2(0.31, 0.26)], [Vector3(-0.23, 0.46, 0.06), Vector2(0.19, 0.16)],
			[Vector3(0.22, 0.48, -0.07), Vector2(0.21, 0.18)], [Vector3(0.04, 0.68, 0.08), Vector2(0.21, 0.16)]], "trunk": 0.34,
			"green": Color(0.53, 0.60, 0.40)},
	{"lobes": [[Vector3(0.0, 0.5, 0.0), Vector2(0.31, 0.29)], [Vector3(0.08, 0.74, -0.04), Vector2(0.2, 0.2)]], "trunk": 0.3,
			"green": Color(0.48, 0.57, 0.45)},
	{"lobes": [[Vector3(0.0, 0.79, 0.0), Vector2(0.21, 0.2)]], "trunk": 0.64, "green": Color(0.55, 0.61, 0.44)},
]
const TRUNK := Color(0.48, 0.38, 0.30)
const SHAFT := Color(0.83, 0.71, 0.52)
const HEAD := Color(0.62, 0.67, 0.76)
const ELIXIR := Color(0.72, 0.92, 0.55)
const GRAIN := 256
## The share of the fog a scene asks for that the paper's haze lays on, measured as Environment.fog_density.
const HAZES := 0.55
const ICHOR := Color(0.13, 0.15, 0.29)

static var _grain: ImageTexture

var _figures := {}
var _paints := {}
var _parts := {}
var _sprays := {}
var _land: ShaderMaterial
var _thickens := 0.0055
var _rng := RandomNumberGenerator.new()


func _init() -> void:
	title = "Folio"
	_rng.seed = 11


func figure(realistic: PackedScene) -> PackedScene:
	var own := _own(Style.kind(realistic))
	return own if own else realistic


## Its own scene of a figure of `kind`, if tools/folio has built one, held once looked up: a siege brings a grinner
## in every frame, and a scene that nothing holds is loaded afresh from the disk each time.
func _own(kind: StringName) -> PackedScene:
	if not _figures.has(kind):
		var path: String = {&"grinner": GRINNER, &"scuttler": SCUTTLER}.get(kind, TOWERS.get(kind, ""))
		_figures[kind] = load(path) if ResourceLoader.exists(path) else null
	return _figures[kind]


func air(env: Environment, sun: DirectionalLight3D) -> void:
	sun.rotation_degrees = Vector3(-SUN.x, SUN.y, 0.0)
	var look := ShaderMaterial.new()
	look.shader = load(FOLDER_OWN + "sky.gdshader")
	var sky := Sky.new()
	sky.sky_material = look
	sky.radiance_size = Sky.RADIANCE_SIZE_32
	env.background_mode = Environment.BG_SKY
	env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.62, 0.67, 0.84)
	env.ambient_light_energy = 0.6
	env.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED
	env.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	env.tonemap_exposure = 1.0
	env.tonemap_white = 1.0
	env.fog_enabled = false  # the haze is the paper: styles/folio/ink.gdshaderinc
	env.adjustment_enabled = false
	sun.light_color = Color.WHITE
	sun.light_energy = 1.0
	sun.light_angular_distance = 0.0  # a sun of any width stipples a shadow's edge over the screen
	sun.shadow_opacity = 1.0
	sun.shadow_blur = 0.6
	sun.shadow_normal_bias = 2.0
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS
	sun.directional_shadow_max_distance = 70.0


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
	land.set_shader_parameter("grain", _noise())
	land.set_shader_parameter("terminator", GROUND_TERMINATOR)
	_land = land
	return land


func tuft(_blades: ArrayMesh) -> Mesh:
	const SEG := 3
	const STROKES := 6
	var rng := RandomNumberGenerator.new()
	rng.seed = 31
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for k in STROKES:
		var turn := Basis(Vector3.UP, k * TAU / STROKES * 2.0 + rng.randf_range(-0.5, 0.5))
		var at := turn * Vector3(rng.randf_range(0.0, 0.07), 0.0, 0.0)
		var tall := rng.randf_range(0.16, 0.4)
		var lean := rng.randf_range(0.15, 0.5) * tall
		var wide := turn * Vector3(0.0, 0.0, rng.randf_range(0.007, 0.012))
		var r := rng.randf()
		var row := []
		for j in SEG + 1:
			var t := float(j) / SEG
			var middle := at + turn * Vector3(lean * t * t, tall * t * (1.0 - 0.15 * t), 0.0)
			row.append([middle - wide * (1.0 - t * 0.9), middle + wide * (1.0 - t * 0.9), t])
		for j in SEG:
			for corner: Array in [[j, 0], [j, 1], [j + 1, 1], [j, 0], [j + 1, 1], [j + 1, 0]]:
				st.set_uv(Vector2(r, row[corner[0]][2]))
				st.add_vertex(row[corner[0]][corner[1]])
	st.set_material(_shaded("grass.gdshader"))
	return st.commit()


func lens() -> ShaderMaterial:
	var glass := _shaded("lens.gdshader")
	glass.render_priority = Material.RENDER_PRIORITY_MAX - 2  # before what fades: fade()
	return glass


func overlay() -> ShaderMaterial:
	var film := ShaderMaterial.new()
	film.shader = load(FOLDER_OWN + "vignette.gdshader")
	film.set_shader_parameter("colour", VIGNETTE)
	return film


func dress(made: Node3D, kind: StringName) -> void:
	if kind in TOWERS and _own(kind):
		_built(made)
		return
	match kind:
		&"grinner", &"scuttler", &"folio_snake":
			if not _own(kind) and kind != &"folio_snake":
				for mesh: MeshInstance3D in made.find_children("*", "MeshInstance3D", true, false):
					_repaint(mesh)
				return
			var tint := Color.WHITE.lerp(Color.from_hsv(_rng.randf(), 0.5, 1.0), VARIES) * _rng.randf_range(0.94, 1.04)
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
		&"needles":
			var black := Needles.BLACK.srgb_to_linear()
			black.a = _part("needle")
			(made as Needles).multimesh.mesh = Needles.shaped(black)
			(made as Needles).material_override = _paint()
		&"steam":
			var steam := _shaded("steam.gdshader")
			steam.set_shader_parameter("black", Needles.BLACK)
			steam.set_shader_parameter("thinned", DEEP)
			steam.set_shader_parameter("part", _part("needle"))
			(made as Steam).material_override = steam
		&"bombs":
			var bombs := made as Bombs
			var flask := SphereMesh.new()
			flask.radius = bombs.multimesh.mesh.get_aabb().get_longest_axis_size() * 0.5
			flask.height = flask.radius * 2.0
			flask.radial_segments = 10
			flask.rings = 5
			bombs.multimesh.mesh = flask
			bombs.material_override = _flat(ELIXIR, 0.5, _part("bomb"))
		&"blasts":
			var blasts := made as Blasts
			blasts.multimesh.mesh = BoxMesh.new()  # a puff on its front face, a pool of haze within it
			var pools := _shaded("haze.gdshader")
			pools.render_priority = Material.RENDER_PRIORITY_MIN  # on the ground, under anything else seen through
			var look := _shaded("blast.gdshader")
			look.next_pass = pools
			blasts.material_override = look
		&"ichor", &"sparks", &"splinters":
			_spray(made as Burst, kind)
		&"outdoors":
			for land: MeshInstance3D in made.get_node("Ground").find_children("*", "MeshInstance3D", true, false):
				land.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF  # the land is shaded by how it faces
			_plant(made)
		&"hall":
			load(FOLDER_OWN + "hall.gd").dress(self, made)
		&"lumber_node":
			_built(made)
			_lay(&"earth", made.global_position, (made as LumberNode).radius, ResourceNode.RAGGED)
		&"tower_site":
			_lay(&"sand", made.global_position, (made as TowerSite).radius, TowerSite.RAGGED)
		&"lumberyard", &"lumberjack":
			_built(made)
		&"metal_node":
			_built(made)
			_lay(&"earth", made.global_position, MetalNode.OUT * 0.95, ResourceNode.RAGGED)
		&"mine", &"miner", &"chest":
			_built(made)
		&"grinner_pit":
			_built(made)
			_lay(&"earth", made.global_position, GrinnerPit.TRODDEN, GrinnerPit.RAGGED)
		&"clockwork_core":
			_built(made)
			_lay(&"earth", made.global_position, (made as ClockworkCore).radius, ClockworkCore.RAGGED)


## Fades a figure out in see-through paint (styles/folio/fading.gdshader) inked round by its own rim
## (rim.gdshader), for the lens inks only what the view leaves whole; at 0 it wears its own paint again.
func fade(made: Node3D, gone: float) -> void:
	for shown: MeshInstance3D in made.find_children("*", "MeshInstance3D", true, false):
		if shown.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY:
			continue
		var fading := shown.has_meta(&"folio_own")
		if gone <= 0.0:
			if fading:
				var own: Array = shown.get_meta(&"folio_own")
				for s in own.size():
					shown.set_surface_override_material(s, own[s])
				shown.remove_meta(&"folio_own")
			continue
		if not fading:
			var paints: Array[Material] = []
			for s in shown.mesh.get_surface_count():
				paints.append(shown.get_surface_override_material(s))
				shown.set_surface_override_material(s, _fading(shown.get_active_material(s)))
			shown.set_meta(&"folio_own", paints)
		shown.set_instance_shader_parameter(&"fade", gone)


## The see-through paint of `paint`, one of the style's figure paints or else its paint on points, made once: drawn
## after the lens, so that the lines of what stands behind fade behind it, its rim after it.
func _fading(paint: Material) -> ShaderMaterial:
	var painted: Shader = load(FOLDER_OWN + "figure.gdshader")
	var own: ShaderMaterial = paint if paint is ShaderMaterial and (paint as ShaderMaterial).shader == painted else _paint()
	var key := [&"fading", own]
	if not _paints.has(key):
		var faded := ShaderMaterial.new()
		faded.shader = load(FOLDER_OWN + "fading.gdshader")
		for given: Dictionary in painted.get_shader_uniform_list():
			faded.set_shader_parameter(given["name"], own.get_shader_parameter(given["name"]))
		faded.render_priority = Material.RENDER_PRIORITY_MAX - 1
		var rim := _shaded("rim.gdshader")
		rim.render_priority = Material.RENDER_PRIORITY_MAX
		faded.next_pass = rim
		_paints[key] = faded
		_paints[[&"rim", own]] = rim
	return _paints[key]


## Lays a round of `kind`, darkened earth or sand, `radius` round `at` on the ground, its edge wandering `ragged`
## of that, as the ground's shader draws it.
func _lay(kind: StringName, at: Vector3, radius: float, ragged: float) -> void:
	if _land == null:
		return
	var had: Variant = _land.get_shader_parameter(kind + "_rounds")
	var rounds: PackedVector4Array = had if had is PackedVector4Array else PackedVector4Array()
	rounds.append(Vector4(at.x, at.z, radius, ragged))
	_land.set_shader_parameter(kind + "_rounds", rounds)
	_land.set_shader_parameter(kind + "_count", rounds.size())


## The way to the sun, in the world.
func _sunward() -> Vector3:
	return Basis.from_euler(Vector3(deg_to_rad(-SUN.x), deg_to_rad(SUN.y), 0.0)).z


## A material of one of the style's shaders, told where the sun is.
func _shaded(shader: String) -> ShaderMaterial:
	var look := ShaderMaterial.new()
	look.shader = load(FOLDER_OWN + shader)
	look.set_shader_parameter("sun_way", _sunward())
	look.set_shader_parameter("thickens", _thickens)
	return look


## The renderer's roughness limiter as figure.gdshader takes it: its amount, none when it is off, and its limit.
func _limiter() -> Vector2:
	const AT := "rendering/anti_aliasing/screen_space_roughness_limiter/"
	if not ProjectSettings.get_setting(AT + "enabled", true):
		return Vector2(0.0, 0.0)
	return Vector2(ProjectSettings.get_setting(AT + "amount", 0.25), ProjectSettings.get_setting(AT + "limit", 0.18))


## The paint of whatever brings its colours and parts on its points.
func _paint() -> ShaderMaterial:
	if not _paints.has(&"points"):
		var look := _shaded("figure.gdshader")
		look.set_shader_parameter("limiter", _limiter())
		_paints[&"points"] = look
	return _paints[&"points"]


## Paints a figure the style built on its points, the finish its build called `folio_glow` lit from within.
func _built(made: Node3D) -> void:
	if not _paints.has(&"glowing"):
		_paints[&"glowing"] = _paint().duplicate()
		_paints[&"glowing"].set_shader_parameter("glow", 0.5)
	for mesh: MeshInstance3D in made.find_children("*", "MeshInstance3D", true, false):
		for s in mesh.mesh.get_surface_count():
			var named := mesh.mesh.surface_get_material(s)
			var glows := named != null and named.resource_name == "folio_glow"
			mesh.set_surface_override_material(s, _paints[&"glowing" if glows else &"points"])


## The number a part called `named` bears for the lens, a new one for each name.
func _part(named: String) -> float:
	if not _parts.has(named):
		_parts[named] = 0.45 + 0.038 * (_parts.size() % 13)
	return _parts[named]


## Paint of one `colour`, lit from within by `glow`, of the part numbered `part`, laid along a realistic figure's
## grain; `face` is a realistic face's material, whose paint it keeps and which is lit as FACE_FORM, and `eye` a
## realistic eye's angles round its gaze, its iris's, painted in `colour` on white, and its upper lid's. Faces and
## eyes are drawn by face.gdshader, which only they pay for.
func _flat(colour: Color, glow: float, part: float, face: ShaderMaterial = null, eye := Vector2.ZERO) -> ShaderMaterial:
	var key := [colour, glow, part, face, eye]
	if not _paints.has(key):
		var look := _shaded("face.gdshader" if face or eye.x > 0.0 else "figure.gdshader")
		look.set_shader_parameter("points", false)
		look.set_shader_parameter("grain", true)
		look.set_shader_parameter("colour", colour)
		look.set_shader_parameter("glow", glow)
		look.set_shader_parameter("part", part)
		look.set_shader_parameter("limiter", _limiter())
		if eye.x > 0.0:
			look.set_shader_parameter("eye", eye)
		if face:
			for given: String in ["paint_tex", "paint_origin", "paint_size"]:
				look.set_shader_parameter(given, face.get_shader_parameter(given))
			look.set_shader_parameter("form_middle", FACE_FORM[0])
			look.set_shader_parameter("form_size", FACE_FORM[1])
		_paints[key] = look
	return _paints[key]


## Dresses a spray a blow throws in ink and paint, each kind's mesh and look made once, each its own part so the
## lens inks it round: fewer, fatter drops of blue-black ink drawn out along their flight, brass flicks half lit
## from within, chips of the knight's wood. Their strokes lie along the mesh's own UV.
func _spray(burst: Burst, kind: StringName) -> void:
	if not _sprays.has(kind):
		var mesh: PrimitiveMesh
		var colour: Color = PALETTE["wood"]
		var shines := 0.0
		var share := 1.0
		match kind:
			&"ichor":
				var drop := SphereMesh.new()
				drop.radius = 0.018
				drop.height = 0.07
				drop.radial_segments = 6
				drop.rings = 3
				mesh = drop
				colour = ICHOR
				share = 0.55
			&"sparks":
				mesh = BoxMesh.new()
				(mesh as BoxMesh).size = Vector3(0.008, 0.065, 0.008)
				colour = PALETTE["brass"]
				shines = 0.6
				share = 0.6
			_:
				mesh = BoxMesh.new()
				(mesh as BoxMesh).size = Vector3(0.013, 0.04, 0.006)
		var look := _shaded("figure.gdshader")
		look.set_shader_parameter("points", false)
		look.set_shader_parameter("colour", colour)
		look.set_shader_parameter("glow", shines)
		look.set_shader_parameter("part", _part(kind))
		look.set_shader_parameter("limiter", _limiter())
		_paints[kind] = look
		_sprays[kind] = [mesh, look, share]
	burst.mesh = _sprays[kind][0]
	burst.material_override = _sprays[kind][1]
	burst.amount = maxi(roundi(burst.amount * _sprays[kind][2]), 1)


## Repaints a realistic figure's finishes from the palette, by the names its model gives them; a finish not in it
## keeps its own colour, muted.
func _repaint(mesh: MeshInstance3D) -> void:
	for s in mesh.mesh.get_surface_count():
		var named := mesh.mesh.surface_get_material(s)
		var worn := mesh.get_active_material(s)
		var name := named.resource_name if named else ""
		var face: ShaderMaterial = null
		if worn is ShaderMaterial and worn.shader == Looks.WOOD:
			var size: Variant = worn.get_shader_parameter("paint_size")
			face = worn if size is Vector3 and size.x > 0.0 else null
		var eye := Vector2.ZERO
		if worn is ShaderMaterial and worn.shader == Looks.EYE:
			eye = Vector2(worn.get_shader_parameter("iris_size"), worn.get_shader_parameter("lid_height"))
		var colour := Color.WHITE
		if PALETTE.has(name):
			colour = PALETTE[name]
		elif worn is ShaderMaterial and worn.shader == Looks.WOOD:
			colour = _muted(worn.get_shader_parameter("color_early"))
		elif worn is ShaderMaterial and worn.get_shader_parameter("albedo") is Color:
			colour = _muted(worn.get_shader_parameter("albedo"))
		elif worn is StandardMaterial3D:
			colour = _muted(worn.albedo_color)
		elif worn == null:
			continue
		mesh.set_surface_override_material(s, _flat(colour, GLOWING.get(name, 0.0), _part(JOINED.get(name, name)), face, eye))


## A realistic colour drawn toward the style's muted middle.
func _muted(colour: Color) -> Color:
	return Color.from_hsv(colour.h, colour.s * 0.6, lerpf(colour.v, 0.75, 0.6))


## The grain the ground's patches wander by: broad patches in red, fine ones in green, soft blotches in blue.
func _noise() -> ImageTexture:
	if _grain == null:
		var layers: Array[PackedByteArray] = []
		for setting: Array in [[3, 0.012, 3], [7, 0.06, 2], [15, 0.02, 3]]:
			var noise := FastNoiseLite.new()
			noise.seed = setting[0]
			noise.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
			noise.frequency = setting[1]
			noise.fractal_octaves = setting[2]
			layers.append(noise.get_seamless_image(GRAIN, GRAIN, false, false, 0.15, true).get_data())
		var mixed := PackedByteArray()
		mixed.resize(GRAIN * GRAIN * 3)
		for k in GRAIN * GRAIN:
			mixed[k * 3] = layers[0][k]
			mixed[k * 3 + 1] = layers[1][k]
			mixed[k * 3 + 2] = layers[2][k]
		var picture := Image.create_from_data(GRAIN, GRAIN, false, Image.FORMAT_RGB8, mixed)
		picture.generate_mipmaps()
		_grain = ImageTexture.create_from_image(picture)
	return _grain


## Stands round trees beyond the scene's walls, each of one of the FORMS, turned, leant and sized its own way, the
## trees of each form drawn in one call.
func _plant(scene: Node3D) -> void:
	if not scene.has_method(&"height"):
		return
	var rng := RandomNumberGenerator.new()
	rng.seed = 78
	var stands: Array[MultiMesh] = []
	var places: Array[Array] = []
	for form in FORMS.size():
		var stand := MultiMesh.new()
		stand.transform_format = MultiMesh.TRANSFORM_3D
		stand.use_colors = true
		stand.mesh = _tree(form)
		stands.append(stand)
		places.append([])
	for k in TREES:
		var far := sqrt(lerpf(pow(Outdoors.WALL + BEYOND.x, 2.0), pow(Outdoors.WALL + BEYOND.y, 2.0), rng.randf()))
		var at := Vector3(rng.randf_range(-far, far), 0.0, far).rotated(Vector3.UP, rng.randi() % 4 * PI * 0.5)
		at.y = scene.call(&"height", at.x, at.z) - 0.2
		var tall := rng.randf_range(6.5, 12.5)
		var wide := tall * rng.randf_range(0.8, 1.15)
		var stands_as := Basis(Vector3.UP, rng.randf() * TAU) * Basis(Vector3.RIGHT, rng.randf_range(-0.06, 0.06))
		var tint := Color(rng.randf_range(0.92, 1.06), rng.randf_range(0.95, 1.05), rng.randf_range(0.9, 1.04))
		places[rng.randi() % FORMS.size()].append([Transform3D(stands_as.scaled_local(Vector3(wide, tall, wide)), at), tint])
	var trees := Node3D.new()
	trees.name = "Trees"
	for form in FORMS.size():
		stands[form].instance_count = places[form].size()
		for k in places[form].size():
			stands[form].set_instance_transform(k, places[form][k][0])
			stands[form].set_instance_color(k, places[form][k][1])
		var shown := MultiMeshInstance3D.new()
		shown.multimesh = stands[form]
		shown.material_override = _paint()
		shown.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		trees.add_child(shown)
	scene.add_child(trees)


## A tree of FORMS[`form`], one metre tall: a short trunk under its crown's lumpy lobes, painted on its points.
func _tree(form: int) -> ArrayMesh:
	const SIDES := 12
	const RINGS := 8
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var crown: Color = FORMS[form]["green"].srgb_to_linear()
	crown.a = _part("crown")
	var trunk := TRUNK.srgb_to_linear()
	trunk.a = _part("trunk")
	var lumps := FastNoiseLite.new()
	lumps.seed = 5 + form
	lumps.frequency = 2.2
	for lobe: Array in FORMS[form]["lobes"]:
		var centre: Vector3 = lobe[0]
		var size: Vector2 = lobe[1]
		var rows := []
		for r in RINGS + 1:
			var up := PI * float(r) / RINGS
			var row := []
			for s in SIDES:
				var round_ := TAU * float(s) / SIDES
				var way := Vector3(sin(up) * cos(round_), cos(up), sin(up) * sin(round_))
				var bulge := 1.0 + 0.16 * lumps.get_noise_3dv(way * 1.3 + centre * 3.0)
				row.append(centre + way * bulge * Vector3(size.x, size.y, size.x))
			rows.append(row)
		for r in RINGS:
			for s in SIDES:
				var t := (s + 1) % SIDES
				for corner: Vector3 in [rows[r][s], rows[r][t], rows[r + 1][t], rows[r][s], rows[r + 1][t], rows[r + 1][s]]:
					st.set_color(crown)
					st.set_normal(((corner - centre) / Vector3(size.x, size.y, size.x)).normalized())
					st.set_uv(Vector2(corner.x + corner.z, corner.y) * 1.4)
					st.add_vertex(corner)
	var high: float = FORMS[form]["trunk"]
	for s in 6:
		var a := TAU * s / 6.0
		var b := TAU * (s + 1) / 6.0
		var pa := Vector3(cos(a), 0.0, sin(a)) * 0.05
		var pb := Vector3(cos(b), 0.0, sin(b)) * 0.05
		for corner: Vector3 in [pa, pb, pb * 0.7 + Vector3.UP * high, pa, pb * 0.7 + Vector3.UP * high, pa * 0.7 + Vector3.UP * high]:
			st.set_color(trunk)
			st.set_normal(Vector3(corner.x, 0.0, corner.z).normalized())
			st.set_uv(Vector2(corner.x + corner.z, corner.y) * 1.4)
			st.add_vertex(corner)
	return st.commit()


## An arrow as long as the realistic one, its tip at the origin and flying along +Z: a pale shaft, a steel head
## and two crossed vanes, each its own part.
func _arrow(room: AABB) -> ArrayMesh:
	var long := maxf(-room.position.z, 0.5)
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var paints := {}
	for named: String in ["shaft", "head", "fletch"]:
		var c: Color = {"shaft": SHAFT, "head": HEAD, "fletch": PALETTE["fletch"]}[named].srgb_to_linear()
		c.a = _part("arrow_" + named)
		paints[named] = c
	var quad := func(a: Vector3, b: Vector3, c: Vector3, d: Vector3, colour: Color) -> void:
		st.set_color(colour)
		for corner: Vector3 in [a, b, c, a, c, d, a, c, b, a, d, c]:
			st.add_vertex(corner)
	for k in 2:
		var out := Vector3(cos(PI * 0.5 * k), sin(PI * 0.5 * k), 0.0)
		quad.call(out * 0.012 - Vector3(0, 0, 0.1 * long), -out * 0.012 - Vector3(0, 0, 0.1 * long),
				-out * 0.012 - Vector3(0, 0, long), out * 0.012 - Vector3(0, 0, long), paints["shaft"])
		quad.call(Vector3.ZERO, out * 0.035 - Vector3(0, 0, 0.14 * long), Vector3(0, 0, -0.1 * long),
				-out * 0.035 - Vector3(0, 0, 0.14 * long), paints["head"])
		quad.call(out * 0.04 - Vector3(0, 0, long), -out * 0.04 - Vector3(0, 0, long),
				-out * 0.012 - Vector3(0, 0, 0.76 * long), out * 0.012 - Vector3(0, 0, 0.76 * long), paints["fletch"])
	st.generate_normals()
	return st.commit()
