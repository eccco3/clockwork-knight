extends RefCounted
## Folio's great hall, dressed over the realistic one (scenes/hall.tscn) by styles/folio.gd. Every surface is
## repainted from PAINTS by the name of its realistic finish in styles/folio/room.gdshader, which reads the baked
## lamps itself, and their light as each throws it from a sheet drawn once by styles/folio/lamplight.gdshader:
## the renderer's lightmap, reflections, fog, glow and ambient go, and the lamps kept live only to
## light figures go with them, since Folio's figures take only its own light. Figures here stand in a drawn key
## from where Folio's sun stands outdoors, so the knight is lit and hatched as she is on the hill. The chandeliers'
## pairs stay to draw her shadow on the floor, coloured as room.gdshader knows them, and the hearth's light stays
## live, flickering, in flat warm steps. Flames are cut paper (styles/folio/flame.gdshader), windows pale washes
## leaded in ink (styles/folio/pane.gdshader), sparks brass flicks.

const OWN := "res://styles/folio/"
## The realistic finishes by name, without hall_: a colour, or a dictionary of room.gdshader's settings.
const PAINTS := {
	"wood_beam": Color(0.55, 0.40, 0.30), "wood_floor": Color(0.74, 0.57, 0.40), "wood_panel": Color(0.63, 0.46, 0.33),
	"wood_dark": Color(0.47, 0.35, 0.29), "wood_red": Color(0.60, 0.36, 0.29), "wood_oak": Color(0.68, 0.52, 0.36),
	"wood_table": Color(0.80, 0.65, 0.47), "wood_roof": Color(0.52, 0.40, 0.32), "bark": Color(0.48, 0.38, 0.30),
	"endgrain": Color(0.82, 0.69, 0.50), "plaster": Color(0.94, 0.89, 0.77), "stone": Color(0.82, 0.76, 0.63),
	"stone_flag": Color(0.74, 0.72, 0.66), "mortar": Color(0.62, 0.58, 0.52), "iron": Color(0.25, 0.27, 0.36),
	"pewter": Color(0.68, 0.70, 0.74), "brass": Color(0.84, 0.68, 0.33), "paper": Color(0.93, 0.89, 0.77),
	"hessian": Color(0.77, 0.67, 0.49), "rope": Color(0.80, 0.70, 0.51),
	"wax": {"colour": Color(0.96, 0.92, 0.81), "glow": 0.18},
	"ember": {"colour": Color(0.24, 0.20, 0.24), "embers": 0.5, "embers_scale": 1.3},
	"log_burn": {"colour": Color(0.30, 0.24, 0.24), "embers": 0.2, "embers_scale": 0.5},
}
## Live lights a figure's shadow is drawn by: a blue that room.gdshader tells from the hearth's warmth.
const PAIRED := Color(0.72, 0.82, 1.0)
const SPARK := Color(0.98, 0.82, 0.45)
## Metres the hearth's live light reaches.
const FIRE_REACH := 6.5
## Metres to a cell of the lamps' light, and how many of its slices lie in a row of the sheet.
const LAMP_CELL := 0.2
const LAMP_ACROSS := 8


static func dress(style, hall: Node3D) -> void:
	_air(hall.get_node("WorldEnvironment") as WorldEnvironment)
	for probe in hall.find_children("*", "ReflectionProbe", true, false):
		probe.queue_free()
	var meshes := hall.get_node("Geometry").find_children("*", "MeshInstance3D", true, false)
	var room: AABB = meshes[0].global_transform * meshes[0].get_aabb()
	for mesh: MeshInstance3D in meshes:
		room = room.merge(mesh.global_transform * mesh.get_aabb())
	var light := _lamplight(hall, room)
	_lamps(hall)
	_key(style, hall)
	light.merge(_bake(hall.get_node("LightmapGI") as LightmapGI))
	var paints := {}
	for mesh: MeshInstance3D in meshes:
		for s in mesh.mesh.get_surface_count():
			var realistic := mesh.get_active_material(s)
			if realistic == null:
				continue
			var named := realistic.resource_name.trim_prefix("hall_")
			if not paints.has(named):
				paints[named] = _room(style, named, realistic, light)
			mesh.set_surface_override_material(s, paints[named])
	_fire(hall)
	_windows(hall)


## The hall's air as Folio draws it: no sky, fog, glow, occlusion or grading, the tone left as painted.
static func _air(world: WorldEnvironment) -> void:
	var env := world.environment
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.17, 0.23, 0.42)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_DISABLED
	env.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED
	env.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	env.tonemap_exposure = 1.0
	env.tonemap_white = 1.0
	env.ssao_enabled = false
	env.ssil_enabled = false
	env.glow_enabled = false
	env.volumetric_fog_enabled = false
	env.fog_enabled = false
	env.adjustment_enabled = false


## Frees the lamps kept live only to light figures and colours the chandeliers' pairs; the hearth stays.
static func _lamps(hall: Node3D) -> void:
	for l: Light3D in hall.find_children("*", "Light3D", true, false):
		if l.is_in_group(Hall.SHADOW_LIGHTS):
			l.light_color = PAIRED
			l.light_cull_mask = Layers.SCENERY
		elif l.is_in_group(Hall.CHARACTER_LIGHTS):
			l.queue_free()


## The drawn light figures stand in, from where Folio's sun stands; it lights only them and only they shadow it.
static func _key(style, hall: Node3D) -> void:
	var key := DirectionalLight3D.new()
	key.name = "Key"
	key.rotation_degrees = Vector3(-style.SUN.x, style.SUN.y, 0.0)
	key.light_cull_mask = Layers.CHARACTERS
	key.light_angular_distance = 0.0
	key.shadow_enabled = true
	key.shadow_caster_mask = Layers.CHARACTERS
	key.shadow_opacity = 1.0
	key.shadow_blur = 0.6
	key.shadow_normal_bias = 2.0
	key.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	key.directional_shadow_max_distance = 14.0
	hall.add_child(key)


## The baked lamps' own light through `room` with nothing in its way, as room.gdshader's settings: a sheet of the
## room's level slices that styles/folio/lamplight.gdshader draws once, and where the sheet lies. The lamps are
## the lights that shine all round, but for the hearth's and the chandeliers' cancelling halves: the windows'
## daylight is the bake's alone.
static func _lamplight(hall: Node3D, room: AABB) -> Dictionary:
	var lamps := PackedVector4Array()
	var falls := PackedVector2Array()
	for l: OmniLight3D in hall.find_children("*", "OmniLight3D", true, false):
		if l.light_negative or l.light_bake_mode == Light3D.BAKE_DYNAMIC:
			continue
		var at := l.global_position
		lamps.append(Vector4(at.x, at.y, at.z, l.light_energy * l.light_color.get_luminance()))
		falls.append(Vector2(l.omni_range, l.omni_attenuation))
	var cells := Vector3i((room.size / LAMP_CELL).ceil())
	var drawn := ShaderMaterial.new()
	drawn.shader = load(OWN + "lamplight.gdshader")
	drawn.set_shader_parameter("count", lamps.size())
	drawn.set_shader_parameter("lamps", lamps)
	drawn.set_shader_parameter("falls", falls)
	drawn.set_shader_parameter("from", room.position)
	drawn.set_shader_parameter("cell", room.size / Vector3(cells))
	drawn.set_shader_parameter("slice", Vector2(cells.x, cells.z))
	drawn.set_shader_parameter("across", float(LAMP_ACROSS))
	var sheet := SubViewport.new()
	sheet.name = "Lamplight"
	sheet.size = Vector2i(cells.x * LAMP_ACROSS, cells.z * ceili(float(cells.y) / LAMP_ACROSS))
	sheet.disable_3d = true
	sheet.use_hdr_2d = true
	sheet.transparent_bg = true
	sheet.render_target_update_mode = SubViewport.UPDATE_ONCE
	var page := ColorRect.new()
	page.size = sheet.size
	page.material = drawn
	sheet.add_child(page)
	hall.add_child(sheet)
	return {
		&"lamplight": sheet.get_texture(), &"lamp_from": room.position, &"lamp_cell": room.size / Vector3(cells),
		&"lamp_cells": Vector3(cells), &"lamp_across": float(LAMP_ACROSS),
	}


## The bake as room.gdshader's settings: the lightmap and, by mesh, where in it each lies. The renderer stops
## applying it.
static func _bake(lightmap: LightmapGI) -> Dictionary:
	var bake := {}
	var data := lightmap.light_data
	if data == null:
		return bake
	var textures: Array = data.get("lightmap_textures")
	if textures.is_empty():
		return bake
	bake[&"baked"] = textures[0]
	var users: Array = data.get("user_data")
	for i in range(0, users.size(), 4):
		var mesh := lightmap.get_node_or_null(users[i]) as GeometryInstance3D
		if mesh == null:
			continue
		var rect: Rect2 = users[i + 1]
		mesh.set_instance_shader_parameter(&"baked_rect", Vector4(rect.position.x, rect.position.y, rect.size.x, rect.size.y))
		mesh.set_instance_shader_parameter(&"baked_slice", float(users[i + 2]))
	lightmap.light_data = null
	return bake


## The paint of a realistic finish called `named`, in the hall's `light`: room.gdshader's settings.
static func _room(style, named: String, realistic: Material, light: Dictionary) -> ShaderMaterial:
	var look: ShaderMaterial = style._shaded("room.gdshader")
	look.set_shader_parameter("part", style._part("hall_" + named))
	look.set_shader_parameter("limiter", style._limiter())
	for given: StringName in light:
		look.set_shader_parameter(given, light[given])
	var paint: Variant = PAINTS.get(named)
	if paint is Color:
		look.set_shader_parameter("colour", paint)
	elif paint is Dictionary:
		for given: String in paint:
			look.set_shader_parameter(given, paint[given])
	var std := realistic as StandardMaterial3D
	if realistic is ShaderMaterial and realistic.get_shader_parameter("pattern_tex") is Texture2D:
		look.set_shader_parameter("pattern", realistic.get_shader_parameter("pattern_tex"))
		look.set_shader_parameter("patterned", true)
	elif realistic is ShaderMaterial and realistic.get_shader_parameter("noise_tex") is Texture2D:
		look.set_shader_parameter("embers_tex", realistic.get_shader_parameter("noise_tex"))
	elif std and std.albedo_texture and paint == null:
		look.set_shader_parameter("pattern", std.albedo_texture)
		look.set_shader_parameter("patterned", true)
	elif std and std.vertex_color_use_as_albedo:
		look.set_shader_parameter("points", 1 if paint != null else 2 if std.vertex_color_is_srgb else 3)
	elif std and paint == null:
		look.set_shader_parameter("colour", style._muted(std.albedo_color))
	return look


## The hearth's flames cut from paper, its sparks brass flicks, and the candles' flames drawn round.
static func _fire(hall: Node3D) -> void:
	var fire := hall.get_node_or_null("Fire")
	if fire:
		var cut := {}
		for card: MeshInstance3D in fire.find_children("Flame*", "MeshInstance3D", false, false):
			var realistic := (card.mesh as QuadMesh).material as ShaderMaterial
			if not cut.has(realistic):
				var look := ShaderMaterial.new()
				look.shader = load(OWN + "flame.gdshader")
				for given: String in ["noise_tex", "speed", "seed", "lean"]:
					look.set_shader_parameter(given, realistic.get_shader_parameter(given))
				cut[realistic] = look
			card.material_override = cut[realistic]
		# its light reaches only the hearth's end of the hall, as room.gdshader steps it
		var key := fire.get_node_or_null("FireKey") as OmniLight3D
		if key:
			key.omni_range = FIRE_REACH
		var sparks := fire.get_node_or_null("Sparks") as GPUParticles3D
		if sparks:
			var flick := StandardMaterial3D.new()
			flick.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
			flick.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
			flick.billboard_keep_scale = true
			flick.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
			flick.alpha_scissor_threshold = 0.5
			flick.vertex_color_use_as_albedo = false
			flick.albedo_color = SPARK
			flick.roughness = 0.99
			sparks.material_override = flick
			sparks.amount = 24
	var candles := hall.get_node_or_null("CandleFlames") as GeometryInstance3D
	if candles:
		var drop := ShaderMaterial.new()
		drop.shader = load(OWN + "flame.gdshader")
		drop.set_shader_parameter("candle", true)
		candles.material_override = drop


## The windows as pale washes leaded in ink.
static func _windows(hall: Node3D) -> void:
	var windows := hall.get_node_or_null("Windows")
	if windows == null:
		return
	var wash := ShaderMaterial.new()
	wash.shader = load(OWN + "pane.gdshader")
	for glass: MeshInstance3D in windows.find_children("*", "MeshInstance3D", false, false):
		glass.material_override = wash
		glass.set_instance_shader_parameter(&"size", (glass.mesh as QuadMesh).size)
