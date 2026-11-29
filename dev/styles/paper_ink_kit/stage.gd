extends Node3D
## The siege laid out for a style sketch: the hill of dev/siege.gd without the outdoors' rolling relief, its seven
## tower sites, sixty waddlers already climbing at the knight on the summit, one blast, and the views every take
## is photographed from. A take extends this, overrides _build() and fills the stage through the helpers below;
## dev/styles/paper_ink_kit/sketch.tscn photographs it.

const Blockout := preload("blockout.gd")
const Figures := preload("figures.gd")

## How near her and how far the waddlers stand: later in the siege than its start, so the summit is menaced.
const SCATTER := Vector2(4.5, 23.0)
const FACING := 35.0  ## degrees round the hill the wide view looks from; she faces forty more, into the light

var env := Environment.new()
var sun := DirectionalLight3D.new()
var knight_at := Transform3D.IDENTITY
var sites: Array[Transform3D] = []
var lobbers: Array[bool] = []
var waddlers: Array[Transform3D] = []
var blast_at := Vector3.ZERO
var close := 0  ## the waddler the close view looks at
var triangles := {}

var _rim := FastNoiseLite.new()
var _hummocks := FastNoiseLite.new()
var _terraces: Array[Vector3] = []


func _ready() -> void:
	_rim.seed = 23
	_rim.frequency = 0.4
	_rim.fractal_type = FastNoiseLite.FRACTAL_NONE
	_hummocks.seed = 29
	_hummocks.frequency = 1.0 / 6.0
	_hummocks.fractal_octaves = 2
	_lay_out()
	env.background_mode = Environment.BG_COLOR
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	var world := WorldEnvironment.new()
	world.environment = env
	add_child(world)
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 110.0
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS
	add_child(sun)
	_build()


func _build() -> void:
	pass


## Lets a take set the lens for a view, its depth of field say.
func frame(_cam: Camera3D, _view: String) -> void:
	pass


## Each view's camera position, the point it looks at and its field of view.
func views() -> Dictionary:
	var w := waddlers[close].origin
	var uphill := (knight_at.origin - w) * Vector3(1, 0, 1)
	uphill = uphill.normalized()
	var k := knight_at.origin
	var pair := (sites[0].origin + sites[1].origin) * 0.5
	return {
		wide = [way(FACING) * 41.0 + Vector3(0, 11.0, 0), Vector3(0, 2.6, 0), 40.0],
		grinner = [w + uphill * 2.5 + uphill.cross(Vector3.UP) * 1.0 + Vector3(0, 1.5, 0), w + Vector3(0, 0.85, 0), 36.0],
		knight = [k + knight_at.basis * Vector3(2.6, 0.75, 3.6), k + Vector3(0, 1.08, 0), 36.0],
		towers = [way(47.0) * 24.0 + Vector3(0, 6.0, 0), pair + Vector3(0, 2.3, 0), 40.0],
		blast = [way(86.0) * 21.5 + Vector3(0, 3.6, 0), blast_at + Vector3(0, 1.3, 0), 40.0],
	}


static func way(degrees: float) -> Vector3:
	return Vector3(sin(deg_to_rad(degrees)), 0.0, cos(deg_to_rad(degrees)))


func height(x: float, z: float) -> float:
	var t := minf(Vector2(x, z).length() / _foot(x, z), 1.0)
	var h := Siege.HILL * (0.5 + 0.5 * cos(PI * t)) + _hummocks.get_noise_2d(x, z) * Siege.HUMMOCKS * sin(PI * t)
	for at in _terraces:
		h = lerpf(h, at.y, 1.0 - smoothstep(Siege.TERRACE, Siege.TERRACE + Siege.TERRACE_BLEND,
			Vector2(x - at.x, z - at.z).length()))
	return h


func on_ground(x: float, z: float) -> Vector3:
	return Vector3(x, height(x, z), z)


func _foot(x: float, z: float) -> float:
	var dir := Vector2(x, z).normalized() * 3.0
	return Siege.FOOT * (1.0 + Siege.FOOT_WOBBLE * _rim.get_noise_2d(dir.x, dir.y))


func _lay_out() -> void:
	for spec in Siege.TOWERS:
		var dir := way(spec[0])
		var at := dir * (acos(2.0 * spec[1] - 1.0) / PI * _foot(dir.x, dir.z))
		at.y = height(at.x, at.z)
		_terraces.append(at)
		sites.append(Transform3D(Basis(Vector3.UP, atan2(dir.x, dir.z)), at))
		lobbers.append(spec[2] == Siege.LOBBER)
	knight_at = Transform3D(Basis(Vector3.UP, deg_to_rad(FACING + 40.0)), on_ground(0, 0))
	var rng := RandomNumberGenerator.new()
	rng.seed = 41
	for k in Siege.WADDLERS:
		var r := sqrt(lerpf(SCATTER.x * SCATTER.x, SCATTER.y * SCATTER.y, (k + 0.5) / Siege.WADDLERS))
		var a := k * Siege.GOLDEN + rng.randf_range(-0.3, 0.3)
		var at := Vector3(sin(a), 0, cos(a)) * r
		for site in sites:
			var off := (at - site.origin) * Vector3(1, 0, 1)
			if off.length() < 2.2:
				at += off.normalized() * (2.2 - off.length())
		waddlers.append(Transform3D(Basis(Vector3.UP, atan2(-at.x, -at.z) + rng.randf_range(-0.25, 0.25)),
			on_ground(at.x, at.z)))
	var want := way(FACING + 6.0) * 8.5
	for k in waddlers.size():
		if waddlers[k].origin.distance_to(want) < waddlers[close].origin.distance_to(want):
			close = k
	var b := way(64.0) * 15.5
	blast_at = on_ground(b.x, b.z)


func material(shader: Shader, params := {}) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = shader
	for key in params:
		m.set_shader_parameter(key, params[key])
	return m


func add_mesh(mesh: Mesh, mat: Material, xf := Transform3D.IDENTITY, shadows := true) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	mi.material_override = mat
	mi.transform = xf
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if shadows \
		else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mi)
	return mi


## Stands the figures: the knight, each kind of tower, and the waddlers taking `grinners` in turn.
func stand(knight: Mesh, arrow: Mesh, lobber: Mesh, grinners: Array[Mesh], mat: Material) -> void:
	add_mesh(knight, mat, knight_at)
	for i in sites.size():
		add_mesh(lobber if lobbers[i] else arrow, mat, sites[i])
	for k in waddlers.size():
		add_mesh(grinners[k % grinners.size()], mat, waddlers[k])


## Builds every figure from a palette and each one's proportions, and stands them.
func cast(pal: Dictionary, grinner: Dictionary, knight: Dictionary, tower: Dictionary, mat: Material,
		mode := Blockout.Mode.SMOOTH, seg := 16, jitter := 0.0) -> void:
	var made: Array[Mesh] = []
	var names := ["knight", "arrow", "lobber", "grinner", "grinner", "grinner", "grinner"]
	for k in names.size():
		var b := Blockout.new()
		match k:
			0: Figures.knight(b, pal, knight)
			1: Figures.tower(b, pal, tower, false)
			2: Figures.tower(b, pal, tower, true)
			_: Figures.grinner(b, pal, grinner, (k - 3) * 1.6)
		made.append(b.mesh(mode, seg, jitter))
		triangles[names[k]] = b.triangles()
	stand(made[0], made[1], made[2], made.slice(3), mat)


## Tufts of `blades` tapering blades each, up to size.x wide and size.y tall, as cards in `b`.
func tufts(b: Blockout, count: int, radius: float, blades: int, size: Vector2, colours: Array[Color], seed := 5,
		keep := Callable()) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = seed
	for at in spots(count, radius, seed, keep):
		for blade in blades:
			var h := size.y * rng.randf_range(0.45, 1.0)
			var w := size.x * rng.randf_range(0.6, 1.0)
			var lean := rng.randf_range(-0.45, 0.45) * h
			b.card(at + Vector3(rng.randf_range(-0.1, 0.1), 0, rng.randf_range(-0.1, 0.1)),
				Vector3(rng.randf_range(-1, 1), 0, rng.randf_range(-1, 1)), PackedVector2Array([Vector2(-w, 0),
				Vector2(w, 0), Vector2(lean * 0.45 + w * 0.7, h * 0.6), Vector2(lean, h),
				Vector2(lean * 0.45 - w * 0.7, h * 0.6)]), 0.0, colours[rng.randi() % colours.size()])


## A blast as cut shapes round blast_at: stars in `tints` stacked on three crossed cards, the outermost first,
## `rays` spikes beyond them and `puffs` balls of smoke. The stars and spikes are flat colour.
func burst(b: Blockout, tints: Array, ray: Color, rays: int, puff: Color, puffs: int) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 2
	var c := blast_at + Vector3(0, 1.3, 0)
	b.flat = 0.0
	for k in puffs:
		var dir := Vector3(rng.randf_range(-1, 1), rng.randf_range(0.1, 1), rng.randf_range(-1, 1)).normalized()
		b.ball(c + dir * rng.randf_range(1.4, 2.4), Vector3.ONE * rng.randf_range(0.28, 0.6), puff)
	b.flat = 1.0
	for turn in 3:
		var facing := Basis(Vector3.UP, turn * PI / 3.0 + 0.3)
		for k in tints.size():
			var r := lerpf(2.3, 0.7, k / maxf(tints.size() - 1.0, 1.0))
			for side: float in ([0.0] if k == 0 else [1.0, -1.0]):
				b.plate(Transform3D(facing, c + facing.z * side * k * 0.08), Blockout.star(r, r * 0.5, 8 + k * 2,
					k * 0.4), 0.0, tints[k])
	for k in rays:
		var dir := Vector3(rng.randf_range(-1, 1), rng.randf_range(-0.1, 1), rng.randf_range(-1, 1)).normalized()
		b.tube(c + dir * 2.45, c + dir * rng.randf_range(2.9, 3.9), 0.035, 0.0, ray, 3)
	b.flat = 0.0


## A full-screen pass over the finished picture, reading its colour, depth and normals.
func post(shader: Shader, params := {}) -> ShaderMaterial:
	var quad := QuadMesh.new()
	quad.size = Vector2(2, 2)
	var mat := material(shader, params)
	mat.render_priority = 100
	var mi := add_mesh(quad, mat, Transform3D.IDENTITY, false)
	mi.extra_cull_margin = 16384.0
	return mat


## The hill as a mesh `extent` metres each way in cells of `step`, coloured by colour(position, normal).
## Faceted, each triangle is flat, one colour, its corners moved `jitter`; `terrace` cuts it into level layers.
func ground(extent: float, step: float, colour: Callable, faceted := false, jitter := 0.0, terrace := 0.0) -> ArrayMesh:
	var n := int(extent * 2.0 / step)
	var grid: Array[PackedVector3Array] = []
	for i in n + 1:
		var row := PackedVector3Array()
		for j in n + 1:
			var x := -extent + i * step
			var z := -extent + j * step
			if jitter > 0.0 and i > 0 and j > 0 and i < n and j < n:
				x += (Blockout.randf_from(i * 131 + j * 17) - 0.5) * jitter
				z += (Blockout.randf_from(i * 37 + j * 211) - 0.5) * jitter
			var h := height(x, z)
			row.append(Vector3(x, floorf(h / terrace + 0.35) * terrace if terrace > 0.0 else h, z))
		grid.append(row)
	var v := PackedVector3Array()
	var nm := PackedVector3Array()
	var c := PackedColorArray()
	var uv := PackedVector2Array()
	var uv2 := PackedVector2Array()
	for i in n:
		for j in n:
			var q := [grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]]
			var turn := (i + j) % 2 if faceted else 0
			for t in [[0, 1, 2], [0, 2, 3]]:
				var tri := [q[(t[0] + turn) % 4], q[(t[1] + turn) % 4], q[(t[2] + turn) % 4]]
				var flat: Vector3 = (tri[2] - tri[0]).cross(tri[1] - tri[0]).normalized()
				var seed := Blockout.randf_from(v.size())
				for p: Vector3 in tri:
					var normal := flat
					if not faceted and terrace <= 0.0:
						var e := step * 0.5
						normal = Vector3(height(p.x - e, p.z) - height(p.x + e, p.z), 2.0 * e,
							height(p.x, p.z - e) - height(p.x, p.z + e)).normalized()
					v.append(p)
					nm.append(normal)
					c.append(colour.call((tri[0] + tri[1] + tri[2]) / 3.0 if faceted else p, normal))
					uv.append(Vector2(p.x, p.z))
					uv2.append(Vector2(seed, 0.0))
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = v
	arrays[Mesh.ARRAY_NORMAL] = nm
	arrays[Mesh.ARRAY_COLOR] = c
	arrays[Mesh.ARRAY_TEX_UV] = uv
	arrays[Mesh.ARRAY_TEX_UV2] = uv2
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	return m


## `count` spots on the ground within `radius` of the summit, thinned where keep(spot) is false.
func spots(count: int, radius: float, seed := 7, keep := Callable()) -> Array[Vector3]:
	var rng := RandomNumberGenerator.new()
	rng.seed = seed
	var found: Array[Vector3] = []
	var eye: Vector3 = views().grinner[0]
	while found.size() < count:
		var a := rng.randf() * TAU
		var r := sqrt(rng.randf()) * radius
		var at := on_ground(sin(a) * r, cos(a) * r)
		var clear := Geometry3D.get_closest_point_to_segment(at, eye, waddlers[close].origin).distance_to(at) > 1.1
		for site in sites:
			clear = clear and site.origin.distance_to(at) > 1.6
		if clear and (not keep.is_valid() or keep.call(at)):
			found.append(at)
	return found
