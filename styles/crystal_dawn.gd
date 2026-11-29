extends Style
## Crystal dawn: few, large, confident facets in flat colour under a low pastel sun. Everything it brings wears one
## flat-shaded material of point colours (styles/crystal_dawn/facet.gdshader): its own grinner, cut by
## tools/crystal_dawn; grass shards; pines and crystals beyond the walls; arrows, bombs and blasts recut as
## crystals. The scene's ground keeps its shape and is shaded as big triangles (ground.gdshader). The knight and
## the towers keep their realistic models for now, their finishes flattened to matt pastel.
##
## It draws nothing over the screen, and no glow: the light is the sun, the sky and the blasts' lamps.

const FOLDER_OWN := "res://styles/crystal_dawn/"
const GRINNER := "res://assets/models/crystal_dawn_grinner.glb"
## Degrees the sun stands above the horizon and round from north: low, for long shadows.
const SUN := Vector2(21.0, -52.0)
const SUNLIGHT := Color(1.0, 0.84, 0.68)
const HAZE := Color(1.0, 0.82, 0.74)
## The ground's triangles: metres along a side, and the share of it a corner strays.
const CELL := 2.8
const RAGGED := 0.3
## How far one grinner's colours stray from the next's.
const VARIES := 0.07
const PINES := 110
const CRYSTALS := 46
## Trees and crystals stand from just outside the walls to where the haze takes them.
const BEYOND := Vector2(94.0, 185.0)
const WOOD := Color(0.96, 0.76, 0.56)
const STEEL := Color(0.84, 0.9, 0.97)
const CORAL := Color(1.0, 0.42, 0.36)
const ELIXIR := Color(0.45, 1.0, 0.3)
## The colour of a blast's lamp, dim enough that flat colour under it stays colour.
const LAMP := Color(0.1, 0.3, 0.08)
const PINE := [Color(0.3, 0.62, 0.56), Color(0.24, 0.5, 0.54), Color(0.2, 0.4, 0.52)]
const BARK := Color(0.5, 0.4, 0.45)
const ROCK := [Color(0.7, 0.68, 0.8), Color(0.62, 0.74, 0.86), Color(0.86, 0.72, 0.82)]

var _facets: ShaderMaterial
var _land: ShaderMaterial
var _rng := RandomNumberGenerator.new()


func _init() -> void:
	title = "Crystal dawn"
	_rng.seed = 5


func figure(realistic: PackedScene) -> PackedScene:
	return load(GRINNER) if Style.kind(realistic) == &"grinner" else realistic


func air(env: Environment, sun: DirectionalLight3D) -> void:
	var look := ShaderMaterial.new()
	look.shader = load(FOLDER_OWN + "sky.gdshader")
	sun.rotation_degrees = Vector3(-SUN.x, SUN.y, 0.0)
	look.set_shader_parameter("sun", sun.basis.z)
	var sky := Sky.new()
	sky.sky_material = look
	sky.radiance_size = Sky.RADIANCE_SIZE_32
	sky.process_mode = Sky.PROCESS_MODE_QUALITY
	env.sky = sky
	env.ambient_light_energy = 0.55
	env.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED
	env.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	env.tonemap_white = 1.0
	env.glow_enabled = false
	env.fog_light_color = HAZE
	env.fog_light_energy = 1.0
	env.fog_sky_affect = 0.0
	env.fog_aerial_perspective = 0.5
	env.adjustment_contrast = 1.06
	env.adjustment_saturation = 1.15
	sun.light_color = SUNLIGHT
	sun.light_energy = 1.25
	sun.light_angular_distance = 0.6
	sun.shadow_opacity = 1.0
	sun.shadow_blur = 0.5
	sun.directional_shadow_max_distance = 55.0


func ground(_scanned: ShaderMaterial) -> Material:
	_land = ShaderMaterial.new()
	_land.shader = load(FOLDER_OWN + "ground.gdshader")
	_land.set_shader_parameter("cell", CELL)
	return _land


func tuft(_blades: ArrayMesh) -> Mesh:
	var rng := RandomNumberGenerator.new()
	rng.seed = 6
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for shard in 3:
		var turn := Basis(Vector3.UP, shard * TAU / 3.0 + rng.randf_range(-0.5, 0.5))
		var at := turn * Vector3(0.05, 0.0, 0.0)
		var tall := rng.randf_range(0.3, 0.52) * (1.0 if shard == 0 else 0.7)
		var tip := at + turn * Vector3(rng.randf_range(0.04, 0.14), tall, rng.randf_range(-0.05, 0.05))
		var wide := turn * Vector3(0.0, 0.0, rng.randf_range(0.03, 0.045))
		var r := rng.randf()
		for point: Array in [[at - wide, 0.0], [at + wide, 0.0], [tip, 1.0]]:
			st.set_uv(Vector2(r, point[1]))
			st.add_vertex(point[0])
	var look := ShaderMaterial.new()
	look.shader = load(FOLDER_OWN + "grass.gdshader")
	st.set_material(look)
	return st.commit()


func dress(made: Node3D, kind: StringName) -> void:
	match kind:
		&"grinner":
			var tint := Color.WHITE.lerp(Color.from_hsv(_rng.randf(), 0.5, 1.0), VARIES) * _rng.randf_range(0.95, 1.03)
			for mesh: MeshInstance3D in made.find_children("*", "MeshInstance3D", true, false):
				mesh.material_override = _facet()
				mesh.set_instance_shader_parameter(&"tint", tint)
		&"knight", &"arrow_tower", &"lobber_tower":
			for mesh: MeshInstance3D in made.find_children("*", "MeshInstance3D", true, false):
				_flatten(mesh)
		&"arrows":
			var arrows := made as Arrows
			arrows.multimesh.mesh = _arrow(arrows.multimesh.mesh.get_aabb())
			arrows.material_override = _facet()
		&"bombs":
			var bombs := made as Bombs
			var room := bombs.multimesh.mesh.get_aabb()
			bombs.multimesh.mesh = _solid(ELIXIR, Transform3D(Basis.from_scale(Vector3.ONE * room.get_longest_axis_size() * 0.5),
					Vector3.ZERO))
			var lit := _facet().duplicate() as ShaderMaterial
			lit.set_shader_parameter("glow", 1.4)
			bombs.material_override = lit
		&"blasts":
			var blasts := made as Blasts
			blasts.multimesh.mesh = _puff()
			var look := ShaderMaterial.new()
			look.shader = load(FOLDER_OWN + "blast.gdshader")
			blasts.material_override = look
			blasts.richness = 1.5
			for lamp: OmniLight3D in blasts.find_children("*", "OmniLight3D", true, false):
				lamp.light_color = LAMP
		&"outdoors":
			_survey(made)
			_plant(made)


## The one material everything of the style's own wears.
func _facet() -> ShaderMaterial:
	if _facets == null:
		_facets = ShaderMaterial.new()
		_facets.shader = load(FOLDER_OWN + "facet.gdshader")
	return _facets


## Flattens a realistic figure's finishes: no grain, gloss or metal, its colours paled toward the dawn's.
func _flatten(mesh: MeshInstance3D) -> void:
	for s in mesh.mesh.get_surface_count():
		var worn := mesh.get_active_material(s)
		if worn is ShaderMaterial and worn.shader in [Looks.WOOD, Looks.SURFACE]:
			var matt := worn.duplicate() as ShaderMaterial
			for gone: String in ["ring_contrast", "fiber_strength", "pore_strength", "figure_strength", "bump", "coat",
					"metallic", "tarnish", "streak", "roughness_var"]:
				matt.set_shader_parameter(gone, 0.0)
			for rough: String in ["roughness", "roughness_min", "roughness_max", "paint_roughness"]:
				matt.set_shader_parameter(rough, 1.0)
			if worn.shader == Looks.WOOD:
				var early: Color = worn.get_shader_parameter("color_early")
				var late: Color = worn.get_shader_parameter("color_late")
				for name: String in ["color_early", "color_late"]:
					matt.set_shader_parameter(name, _pale(early.lerp(late, 0.3)))
			elif worn.get_shader_parameter("albedo") is Color:
				matt.set_shader_parameter("albedo", _pale(worn.get_shader_parameter("albedo")))
			mesh.set_surface_override_material(s, matt)
		elif worn is StandardMaterial3D:
			var matt := worn.duplicate() as StandardMaterial3D
			matt.albedo_color = _pale(matt.albedo_color)
			matt.roughness = 1.0
			matt.metallic = 0.0
			matt.metallic_specular = 0.0
			matt.normal_enabled = false
			mesh.set_surface_override_material(s, matt)


func _pale(colour: Color) -> Color:
	return Color.from_hsv(colour.h, colour.s * 0.5, lerpf(colour.v, 1.0, 0.72), colour.a)


## Lays the ground's ragged grid of triangles over `scene` and tells the ground's shader each corner's height.
func _survey(scene: Node3D) -> void:
	if _land == null or not scene.has_method(&"height"):
		return
	var rng := RandomNumberGenerator.new()
	rng.seed = 31
	var half := Outdoors.HALF
	var rise := CELL * 0.866
	var rows := int(2.0 * half / rise) + 3
	var cols := int(2.0 * half / CELL + 0.5 * rows) + 3
	var origin := Vector2(-half - 0.5 * rows * CELL - CELL, -half - rise)
	var corners := PackedFloat32Array()
	corners.resize(rows * cols * 4)
	for j in rows:
		for i in cols:
			var x := origin.x + (i + 0.5 * j + rng.randf_range(-RAGGED, RAGGED)) * CELL
			var z := origin.y + (j + rng.randf_range(-RAGGED, RAGGED)) * rise
			var k := (j * cols + i) * 4
			corners[k] = x
			corners[k + 1] = scene.call(&"height", x, z)
			corners[k + 2] = z
			corners[k + 3] = rng.randf()
	var lattice := Image.create_from_data(cols, rows, false, Image.FORMAT_RGBAF, corners.to_byte_array())
	_land.set_shader_parameter("lattice", ImageTexture.create_from_image(lattice))
	_land.set_shader_parameter("origin", origin)


## Stands pines and crystals round the scene, beyond its walls.
func _plant(scene: Node3D) -> void:
	if not scene.has_method(&"height"):
		return
	var rng := RandomNumberGenerator.new()
	rng.seed = 77
	for kind: Array in [[_pine(), PINES, Vector2(5.0, 9.5), "Pines"], [_outcrop(), CRYSTALS, Vector2(1.2, 3.6), "Crystals"]]:
		var stand := MultiMesh.new()
		stand.transform_format = MultiMesh.TRANSFORM_3D
		stand.mesh = kind[0]
		stand.instance_count = kind[1]
		for k: int in kind[1]:
			var far := sqrt(lerpf(BEYOND.x * BEYOND.x, BEYOND.y * BEYOND.y, rng.randf()))
			var a := rng.randf() * TAU
			var at := Vector3(sin(a) * far, 0.0, cos(a) * far)
			at.y = scene.call(&"height", at.x, at.z) - 0.1
			var tall := rng.randf_range(kind[2].x, kind[2].y)
			stand.set_instance_transform(k, Transform3D(Basis(Vector3.UP, rng.randf() * TAU).scaled(
					Vector3(tall, tall * rng.randf_range(0.85, 1.2), tall)), at))
		var shown := MultiMeshInstance3D.new()
		shown.name = kind[3]
		shown.multimesh = stand
		shown.material_override = _facet()
		shown.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		scene.add_child(shown)


## A crystal's faces as triangles of points on the unit sphere: twenty, each with a point `stands` out on it
## (none if 0), the point last.
func _crystal(stands: float) -> Array:
	var g := (1.0 + sqrt(5.0)) * 0.5
	var corners: Array[Vector3] = []
	for a: float in [-1.0, 1.0]:
		for b: float in [-g, g]:
			corners.append_array([Vector3(0, a, b).normalized(), Vector3(a, b, 0).normalized(), Vector3(b, 0, a).normalized()])
	var near := INF
	for i in range(1, corners.size()):
		near = minf(near, corners[0].distance_to(corners[i]) * 1.01)
	var faces := []
	for i in corners.size():
		for j in range(i + 1, corners.size()):
			for k in range(j + 1, corners.size()):
				var a := corners[i]
				var b := corners[j]
				var c := corners[k]
				if a.distance_to(b) > near or b.distance_to(c) > near or a.distance_to(c) > near:
					continue
				if (b - a).cross(c - a).dot(a + b + c) > 0.0:
					var swap := b
					b = c
					c = swap
				if stands <= 0.0:
					faces.append([a, b, c])
				else:
					var tip := (a + b + c).normalized() * stands
					faces.append_array([[a, b, tip], [b, c, tip], [c, a, tip]])
	return faces


## A mesh of a crystal `at`, each face one shade of `colour`; added to `into` if given.
func _solid(colour: Color, at: Transform3D, into: SurfaceTool = null) -> ArrayMesh:
	var st := into if into else SurfaceTool.new()
	if into == null:
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var n := 0
	for face: Array in _crystal(0.0):
		st.set_color(colour * (0.82 + 0.32 * fmod(n * 0.618, 1.0)))
		for corner: Vector3 in face:
			st.add_vertex(at * corner)
		n += 1
	return null if into else st.commit()


## The blasts' puff: a crystal whose points the shader draws out. A point's normal is where it stands, or for
## a face's point the face's middle; UV.x is 1 on the points, UV.y a random number for each of the twenty faces.
func _puff() -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var n := 0
	for face: Array in _crystal(1.0):
		var random := fmod((n / 3) * 0.6180339, 1.0)
		for k in 3:
			st.set_normal(face[k])
			st.set_uv(Vector2(1.0 if k == 2 else 0.0, random))
			st.add_vertex(face[k])
		n += 1
	return st.commit()


## `sides` points round the origin, `r` from it, carried by `at`.
func _ring(sides: int, r: float, at: Transform3D, turn := 0.0) -> Array:
	var points := []
	for k in sides:
		points.append(at * Vector3(cos(TAU * k / sides + turn) * r, sin(TAU * k / sides + turn) * r, 0.0))
	return points


## Joins ring `a` to ring `b`, or to `b`'s one point, in shades of `colour`, facing outward.
func _band(st: SurfaceTool, a: Array, b: Array, colour: Color) -> void:
	var inside := Vector3.ZERO
	for point: Vector3 in a + b:
		inside += point / (a.size() + b.size())
	for k in a.size():
		var t := (k + 1) % a.size()
		st.set_color(colour * (0.84 + 0.3 * fmod(k * 0.618 + a.size() * 0.37, 1.0)))
		var faces := [[a[k], a[t], b[0]]] if b.size() == 1 else [[a[k], a[t], b[t]], [a[k], b[t], b[k]]]
		for face: Array in faces:
			var out: bool = (face[1] - face[0]).cross(face[2] - face[0]).dot((face[0] + face[1] + face[2]) / 3.0 - inside) > 0.0
			for point: Vector3 in ([face[0], face[2], face[1]] if out else face):
				st.add_vertex(point)


## An arrow as long as the realistic one, its tip at the origin and flying along +Z: a three-sided shaft, a
## crystal head and three coral vanes.
func _arrow(room: AABB) -> ArrayMesh:
	var long := maxf(-room.position.z, 0.5)
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var back := func(z: float) -> Transform3D: return Transform3D(Basis.IDENTITY, Vector3(0, 0, -z * long))
	var barbs := _ring(4, 0.032, back.call(0.1))
	_band(st, barbs, [Vector3.ZERO], STEEL)
	_band(st, barbs, [Vector3(0, 0, -0.15 * long)], STEEL * 0.82)
	_band(st, _ring(3, 0.011, back.call(1.0)), _ring(3, 0.011, back.call(0.12)), WOOD)
	for k in 3:
		var out := Vector3(cos(TAU * k / 3.0), sin(TAU * k / 3.0), 0.0) * 0.055
		var vane := [Vector3(0, 0, -long * 0.78), out + Vector3(0, 0, -long * 0.98), Vector3(0, 0, -long)]
		st.set_color(CORAL * (0.88 + 0.12 * k))
		for point: Vector3 in vane + [vane[0], vane[2], vane[1]]:
			st.add_vertex(point)
	return st.commit()


func _pine() -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var level := func(y: float) -> Transform3D: return Transform3D(Basis(Vector3.RIGHT, PI * 0.5), Vector3(0, y, 0))
	_band(st, _ring(4, 0.035, level.call(0.0)), [Vector3(0, 0.3, 0)], BARK)
	_band(st, _ring(5, 0.2, level.call(0.18), 0.2), [Vector3(0, 0.55, 0)], PINE[2])
	_band(st, _ring(5, 0.15, level.call(0.4), 0.9), [Vector3(0, 0.8, 0)], PINE[1])
	_band(st, _ring(5, 0.1, level.call(0.64), 0.4), [Vector3(0, 1.0, 0)], PINE[0])
	return st.commit()


func _outcrop() -> ArrayMesh:
	var rng := RandomNumberGenerator.new()
	rng.seed = 3
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for shard in 4:
		var lean := Basis.from_euler(Vector3(rng.randf_range(-0.5, 0.5), rng.randf() * TAU, rng.randf_range(-0.5, 0.5)))
		var tall := 1.0 if shard == 0 else rng.randf_range(0.35, 0.7)
		var aside := Vector3(rng.randf_range(-0.3, 0.3), 0.0, rng.randf_range(-0.3, 0.3)) * float(shard > 0)
		_solid(ROCK[shard % ROCK.size()], Transform3D(lean * Basis.from_scale(Vector3(0.2, tall * 0.5, 0.2)),
				aside + Vector3.UP * tall * 0.3), st)
	return st.commit()
