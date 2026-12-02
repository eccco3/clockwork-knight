class_name Blasts
extends MultiMeshInstance3D
## Every green alchemical blast in a scene, drawn in one call. over() finds the scene's or makes it; burst() sets
## one off, and wisp() leaves a puff of fume behind a flying bomb.
##
## A blast is a flash, balls of green fire that cool to soot, smoke that rises, a haze that lies on the ground for
## seconds, and sparks: each a puff, a quad that faces the camera. A puff is written once, when it is thrown, into
## the next of `most` places, and lives out its life in shaders/blast.gdshader, whose header says how; a frame
## costs only the telling of the time, to its material and to any pass a style draws after it. A blast also takes
## the next of `lights` lamps for a moment, and at once harms every living fighter within its radius that is not
## of its side: wholly within FULL of it, less toward its edge, shoving each away from its middle.

const GROUP := &"blasts"
const SHADER := preload("res://shaders/blast.gdshader")
enum Kind { FLASH, FIRE, SMOKE, HAZE, SPARK, WISP }
## The share of a blast's radius within which it does all its harm.
const FULL := 0.35
## How high a foe's middle is taken to stand.
const MIDDLE := 0.6
## How far below a blast the ground is looked for.
const GROUND := 4.0
## A lamp's colour, its energy at the flash, its range in radii and the seconds it takes to die.
const LAMP := Color(0.45, 1.0, 0.38)
const GLARE := 6.0
const SHINES := 3.5
const DIES := 0.5
## How many puffs of each kind a blast throws at `richness` 1, beside its one flash.
const FIRES := 5
const SMOKES := 4
const HAZES := 3
const SPARKS := 10
## Seconds a blast's blow holds a foe still.
const STOP := 0.03

## How many puffs are kept.
@export var most := 1024
## How many blasts may light the scene at once: none makes them cheaper.
@export var lights := 3
## Scales how many puffs a blast throws.
@export var richness := 1.0

var _now := 0.0
var _next := 0
var _lamps: Array[OmniLight3D] = []
var _lit: Array[float] = []
var _lamp := 0
var _rng := RandomNumberGenerator.new()
var _ground := PhysicsRayQueryParameters3D.new()
var _burst := 0
var _struck := 0
var _felled := 0


## The scene's blasts, made beside the topmost Node3D above `near` if there are none yet.
static func over(near: Node3D) -> Blasts:
	return Shared.of(near, GROUP, func() -> Node:
		var blasts := Blasts.new()
		blasts.name = "Blasts"
		return blasts)


func _ready() -> void:
	top_level = true
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var billows := FastNoiseLite.new()
	billows.seed = 5
	billows.frequency = 0.03
	billows.fractal_octaves = 3
	var picture := billows.get_seamless_image(128, 128)
	picture.generate_mipmaps()
	var look := ShaderMaterial.new()
	look.shader = SHADER
	look.set_shader_parameter("billows", ImageTexture.create_from_image(picture))
	var air := get_world_3d().environment
	look.set_shader_parameter("thins", air.fog_density if air and air.fog_enabled else 0.0)
	material_override = look
	var quad := QuadMesh.new()
	multimesh = MultiMesh.new()
	multimesh.transform_format = MultiMesh.TRANSFORM_3D
	multimesh.use_colors = true
	multimesh.use_custom_data = true
	multimesh.mesh = quad
	multimesh.instance_count = most
	multimesh.custom_aabb = AABB(Vector3.ONE * -2000.0, Vector3.ONE * 4000.0)
	for slot in most:
		multimesh.set_instance_custom_data(slot, Color(-1000.0, 1.0, 0.0, 0.0))
	for k in lights:
		var lamp := OmniLight3D.new()
		lamp.light_color = LAMP
		lamp.light_energy = 0.0
		lamp.visible = false
		lamp.shadow_enabled = false
		add_child(lamp)
		_lamps.append(lamp)
		_lit.append(0.0)
	_ground.collision_mask = Layers.SCENERY
	_rng.seed = 13
	Style.now().dress(self, GROUP)


## Bursts at `at` for a tower of `side`: does up to `damage` within `radius` metres of it, and knocks foes up
## to `knock` metres back.
func burst(at: Vector3, side: StringName, damage: float, radius: float, knock: float) -> void:
	_burst += 1
	_harm(at, side, damage, radius, knock)
	_ground.from = at + Vector3.UP * 0.5
	_ground.to = at + Vector3.DOWN * GROUND
	var found := get_world_3d().direct_space_state.intersect_ray(_ground)
	var floor_at: Vector3 = found.position if found else at
	var normal: Vector3 = found.normal if found else Vector3.UP
	var level := normal.dot(floor_at)
	var middle := at + normal * 0.3 * radius
	_puff(Kind.FLASH, middle, Vector3.ZERO, Vector3(0.8 * radius, 2.0 * radius, 1.0), 0.14, normal, -1e6)
	for k in _count(FIRES):
		var way := _upward(normal, 0.9)
		_puff(Kind.FIRE, middle + way * 0.18 * radius, way * _rng.randf_range(2.0, 5.0) * radius / 3.0,
				Vector3(0.45, _rng.randf_range(0.95, 1.25), 3.0) * radius, _rng.randf_range(0.55, 0.9), normal, level,
				1.5, 4.0, _rng.randf_range(-0.9, 0.9))
	for k in _count(SMOKES):
		var way := _upward(normal, 0.7)
		_puff(Kind.SMOKE, middle + way * 0.25 * radius, way * _rng.randf_range(1.0, 2.6) * radius / 3.0,
				Vector3(0.6, _rng.randf_range(1.3, 1.7), 2.0) * radius, _rng.randf_range(2.4, 3.6), normal, level,
				0.7, 1.6, _rng.randf_range(-0.4, 0.4), 0.07)
	for k in _count(HAZES):
		var along := _upward(normal, 1.0).slide(normal).normalized()
		_puff(Kind.HAZE, floor_at + normal * 0.25 * radius + along * 0.3 * radius, along * 0.6,
				Vector3(0.9, _rng.randf_range(1.7, 2.1), 2.5) * radius, _rng.randf_range(6.0, 8.0), normal, level,
				0.02, 0.8, 0.0, 0.12)
	for k in _count(SPARKS):
		_puff(Kind.SPARK, middle, _upward(normal, 1.0) * _rng.randf_range(4.0, 11.0), Vector3(0.16, 0.04, 1.0),
				_rng.randf_range(0.45, 1.0), normal, -1e6, -Ballistics.GRAVITY, 1.2)
	if lights > 0:
		var lamp := _lamps[_lamp]
		lamp.global_position = at + normal * 0.25 * radius
		lamp.omni_range = SHINES * radius
		lamp.visible = true
		_lit[_lamp] = DIES
		_lamp = (_lamp + 1) % lights


## Leaves a puff of fume at `at` behind a bomb flying at `velocity`.
func wisp(at: Vector3, velocity: Vector3) -> void:
	var aside := Vector3(_rng.randf_range(-1.0, 1.0), _rng.randf_range(-1.0, 1.0), _rng.randf_range(-1.0, 1.0)) * 0.3
	_puff(Kind.WISP, at, velocity * 0.12 + aside, Vector3(0.14, 0.42, 2.0), 0.6, Vector3.UP, -1e6, 0.5, 3.0,
			_rng.randf_range(-1.5, 1.5))


## Prints how many blasts have burst, how many blows they have landed and how many foes those felled.
func census() -> void:
	print("blasts: %d burst, %d struck, %d felled" % [_burst, _struck, _felled])


func _process(dt: float) -> void:
	_now += dt
	var look := material_override as ShaderMaterial
	while look:
		look.set_shader_parameter("now", _now)
		look = look.next_pass as ShaderMaterial
	for k in lights:
		if _lit[k] > 0.0:
			_lit[k] = maxf(_lit[k] - dt, 0.0)
			_lamps[k].light_energy = GLARE * pow(_lit[k] / DIES, 2.0)
			_lamps[k].visible = _lit[k] > 0.0


func _count(puffs: int) -> int:
	return roundi(puffs * richness)


## A unit way within the half of space that `normal` points into, no nearer the ground than `flat` allows.
func _upward(normal: Vector3, flat: float) -> Vector3:
	var way := Vector3(_rng.randf_range(-1.0, 1.0), _rng.randf_range(-1.0, 1.0), _rng.randf_range(-1.0, 1.0)).normalized()
	way += normal * (1.0 - flat - minf(way.dot(normal), 0.0) * 2.0)
	return way.normalized()


## Writes a puff of `kind`, thrown from `at` at `velocity`: `grows` holds its size as it is born and as it dies, in
## metres, and the power by which it hurries to grow; it lasts `life` seconds from `delay` seconds hence, fades
## out where it meets the ground, the plane `level` along `normal`, rises at `lift` metres a second squared, loses
## its speed at `drag` a second and turns at `spin` radians a second.
func _puff(kind: Kind, at: Vector3, velocity: Vector3, grows: Vector3, life: float, normal: Vector3, level: float,
		lift := 0.0, drag := 0.0, spin := 0.0, delay := 0.0) -> void:
	multimesh.set_instance_transform(_next, Transform3D(Basis(velocity, grows, normal), at))
	multimesh.set_instance_color(_next, Color(lift, drag, spin, level))
	multimesh.set_instance_custom_data(_next, Color(_now + delay, life, kind, _rng.randf()))
	_next = (_next + 1) % most


func _harm(at: Vector3, side: StringName, damage: float, radius: float, knock: float) -> void:
	for foe: Health in get_tree().get_nodes_in_group(Health.FIGHTERS):
		if foe.side == side or not foe.alive():
			continue
		var middle := foe.figure().global_position + Vector3.UP * MIDDLE
		var far := middle.distance_to(at)
		if far > radius:
			continue
		var share := 1.0 - smoothstep(FULL * radius, radius, far)
		var away := (middle - at) * Vector3(1, 0, 1)
		var hit := Hit.new()
		hit.damage = damage * share
		hit.way = away.normalized() if away.length_squared() > 0.0001 else Vector3.FORWARD.rotated(Vector3.UP, _rng.randf() * TAU)
		hit.at = middle - hit.way * 0.15
		hit.shove = knock * share
		hit.stop = STOP
		if foe.take(hit):
			_struck += 1
			_felled += int(not foe.alive())
