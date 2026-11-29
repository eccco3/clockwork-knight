extends Style
## Copperplate: the game as an engraving. Black line on cream laid paper and nothing else but the elixir's green.
## Lines ring every form, swell in the shade and cross in the dark, keep a steady spacing on screen at any
## distance and hold to what they are cut on; the ground is cut in sections, the sky ruled round a rayed sun.
##
## Every surface writes its light and its lines instead of a colour (copperplate/ink.gdshaderinc) and the lens
## prints them (plate.gdshader), so any number of lamps shade the engraving. What is drawn after the lens draws
## on the finished print: a blast's cut shapes (blast.gdshader) and the green its lamp casts (glow.gd).
##
## The grinner is the style's own (tools/copperplate), ruled along its own parts by figure.gdshader. The knight
## and the towers are still the realistic models, ruled across their grain by solid.gdshader.

const SHADERS := "res://styles/copperplate/"
const GRINNER := "res://assets/models/copperplate_grinner.glb"
## The realistic figures whose builds store their grain space, which solid.gdshader rules them by.
const GRAINED: Array[StringName] = [&"knight", &"arrow_tower", &"lobber_tower"]
const SUN := Vector3(-36.0, 150.0, 0.0)
const BLADES := 7
const SEGMENTS := 5
## The lens draws first of all that draws on the print; the glows tint it and the blasts cover both.
const LENS_FIRST := -20
const GLOW_NEXT := 10
const BLAST_LAST := 20

var _sunward := Vector3.UP
var _grain: ImageTexture
var _looks := {}


func _init() -> void:
	title = "Copperplate"


func figure(realistic: PackedScene) -> PackedScene:
	return load(GRINNER) if Style.kind(realistic) == &"grinner" and ResourceLoader.exists(GRINNER) else realistic


func air(air: Environment, sun: DirectionalLight3D) -> void:
	air.background_mode = Environment.BG_COLOR
	air.background_color = Color.BLACK
	air.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	air.ambient_light_color = Color.BLACK
	air.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED
	air.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	air.tonemap_white = 1.0
	air.glow_enabled = false
	air.fog_enabled = false
	air.adjustment_enabled = false
	sun.rotation_degrees = SUN
	sun.light_color = Color.WHITE
	sun.light_energy = 1.7
	sun.light_angular_distance = 1.5
	sun.shadow_opacity = 1.0
	sun.shadow_blur = 1.0
	sun.directional_shadow_max_distance = 60.0
	_sunward = sun.basis.z


func ground(scanned: ShaderMaterial) -> Material:
	var cut := _material("ground")
	for given in ["moss_map", "map_size", "moss_edge"]:
		cut.set_shader_parameter(given, scanned.get_shader_parameter(given))
	cut.set_shader_parameter("grain", _noise())
	return cut


## A fan of a few long strokes, each blade its middle line for grass.gdshader to widen.
func tuft(_blades: ArrayMesh) -> Mesh:
	var rng := RandomNumberGenerator.new()
	rng.seed = 4
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for blade in BLADES:
		var a := rng.randf() * TAU
		var out := Vector3(cos(a), 0.0, sin(a))
		var base := out * sqrt(rng.randf()) * 0.06
		var tall := rng.randf_range(0.16, 0.5)
		var lean := rng.randf_range(0.2, 1.0) * tall * 0.7
		var side := out.rotated(Vector3.UP, PI * 0.5 + rng.randf_range(-0.5, 0.5))
		var half := rng.randf_range(0.004, 0.007)
		for i in SEGMENTS + 1:
			var t := float(i) / SEGMENTS
			for edge: float in [-1.0, 1.0]:
				st.set_uv(Vector2(edge, t))
				st.set_uv2(Vector2(half, 0.0))
				st.set_normal(side)
				st.add_vertex(base + out * lean * t * t + Vector3.UP * tall * t * (1.0 - 0.25 * lean / tall * t))
		for i in SEGMENTS:
			var k := blade * (SEGMENTS + 1) * 2 + i * 2
			for q: int in [k, k + 1, k + 2, k + 1, k + 3, k + 2]:
				st.add_index(q)
	var strokes := st.commit()
	strokes.custom_aabb = AABB(Vector3(-0.5, 0.0, -0.5), Vector3(1.0, 0.7, 1.0))
	strokes.surface_set_material(0, _material("grass"))
	return strokes


func lens() -> ShaderMaterial:
	var plate := _material("plate")
	plate.render_priority = LENS_FIRST
	plate.set_shader_parameter("sunward", _sunward)
	return plate


func dress(made: Node3D, kind: StringName) -> void:
	match kind:
		&"outdoors":
			pass
		&"blasts":
			_dress_blasts(made as Blasts)
		&"bombs":
			(made as GeometryInstance3D).material_override = _shared(&"wash", "wash", {})
		&"arrows":
			(made as GeometryInstance3D).material_override = _shared(&"arrow", "solid", {"own": false, "pale": 0.45})
		_:
			var own := made.scene_file_path == GRINNER
			for mesh: MeshInstance3D in made.find_children("*", "MeshInstance3D", true, false):
				if own:
					mesh.material_override = _shared(&"figure", "figure", {})
				else:
					for s in mesh.mesh.get_surface_count():
						mesh.set_surface_override_material(s, _engraved(mesh.get_active_material(s), kind in GRAINED))


## Blasts as cut shapes on the print, and under each of their lamps the green it casts.
func _dress_blasts(blasts: Blasts) -> void:
	var cut := _material("blast")
	cut.render_priority = BLAST_LAST
	cut.set_shader_parameter("billows", (blasts.material_override as ShaderMaterial).get_shader_parameter("billows"))
	blasts.material_override = cut
	var cast := _material("glow")
	cast.render_priority = GLOW_NEXT
	for lamp in blasts.get_children():
		if lamp is OmniLight3D:
			var glow: MeshInstance3D = load(SHADERS + "glow.gd").new()
			glow.material_override = cast
			lamp.add_child(glow)


## The engraved look that stands for a realistic material `was`: the elixir a wash, anything else ruled lines as
## pale as its colour, with a bare highlight if it is metal. `grained` says the mesh stores its grain space.
func _engraved(was: Material, grained: bool) -> Material:
	var key := [was, grained]
	if not _looks.has(key):
		var colour := Color(0.5, 0.5, 0.5)
		var shine := 0.0
		var paint := was as ShaderMaterial
		if paint and paint.shader == Looks.ELIXIR:
			_looks[key] = _shared(&"wash", "wash", {})
			return _looks[key]
		if paint and paint.shader == Looks.EYE:
			colour = Color(0.02, 0.02, 0.02)
		elif paint and paint.get_shader_parameter("albedo") != null:
			colour = paint.get_shader_parameter("albedo")
			shine = 0.7 if paint.shader == Looks.SURFACE and paint.get_shader_parameter("metallic") == null else 0.0
		elif paint and paint.get_shader_parameter("color_early") != null:
			colour = (paint.get_shader_parameter("color_early") as Color).lerp(paint.get_shader_parameter("color_late"), 0.5)
		elif was is BaseMaterial3D:
			colour = (was as BaseMaterial3D).albedo_color
		var look := _material("solid")
		look.set_shader_parameter("own", grained)
		look.set_shader_parameter("pale", clampf(0.32 + 0.7 * sqrt(colour.get_luminance()), 0.3, 1.0))
		look.set_shader_parameter("shine", shine)
		_looks[key] = look
	return _looks[key]


func _shared(key: StringName, shader: String, parameters: Dictionary) -> ShaderMaterial:
	if not _looks.has(key):
		var look := _material(shader)
		for parameter: String in parameters:
			look.set_shader_parameter(parameter, parameters[parameter])
		_looks[key] = look
	return _looks[key]


func _material(shader: String) -> ShaderMaterial:
	var material := ShaderMaterial.new()
	material.shader = load(SHADERS + shader + ".gdshader")
	return material


## Slow tiling noise that leads the ground's lines astray and breaks them.
func _noise() -> ImageTexture:
	if _grain == null:
		var slow := FastNoiseLite.new()
		slow.seed = 9
		slow.frequency = 1.0 / 40.0
		var tile := slow.get_seamless_image(256, 256, false, false, 0.1, true)
		tile.generate_mipmaps()
		_grain = ImageTexture.create_from_image(tile)
	return _grain
