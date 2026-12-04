class_name Bombs
extends MultiMeshInstance3D
## Every bomb in the air in a scene, drawn as one mesh in one call. over() finds the scene's or makes it; loose()
## throws one, and when `most` are up the oldest goes.
##
## A bomb flies under gravity, tumbling, its middle followed by a ray each frame, and trails wisps of fume. Where
## it meets what stops missiles (Layers.stops_missiles), or the Hurtbox of a living foe of its side, it bursts in
## the scene's Blasts, which does the harm.

const GROUP := &"bombs"
## Seconds a bomb may fly.
const FLIES := 12.0
## Radians a second it tumbles, and seconds between its wisps.
const TUMBLES := Vector2(3.0, 7.0)
const WISP_EVERY := 0.05
## Metres out from what a bomb meets that it bursts: clear of a wall, so the blast finds the ground below.
const BURSTS_OFF := 0.05

## How many bombs may be up at once.
@export var most := 24

var _flights: Array[Flight] = []
var _next := 0
var _ray := PhysicsRayQueryParameters3D.new()
var _rng := RandomNumberGenerator.new()
var _blasts: Blasts
var _thrown := 0


class Flight:
	var slot := 0
	var at := Vector3.ZERO
	var velocity := Vector3.ZERO
	var lands := Vector3.ZERO
	var side := &""
	var damage := 0.0
	var radius := 0.0
	var knock := 0.0
	var axis := Vector3.RIGHT
	var tumble := 0.0
	var age := 0.0
	var wisp := 0.0
	var passed: Array[RID] = []


## The scene's bombs, made of `mesh` beside the topmost Node3D above `near` if there are none yet.
static func over(near: Node3D, mesh: Mesh) -> Bombs:
	return Shared.of(near, GROUP, func() -> Node:
		var bombs := Bombs.new()
		bombs.name = "Bombs"
		bombs._build(mesh)
		return bombs)


## The green elixir a bomb holds, as a lobber tower's retort glows with it.
static func elixir() -> ShaderMaterial:
	return Looks.elixir(Color(0.01, 0.16, 0.03), Color(0.42, 1.0, 0.30))


func _build(mesh: Mesh) -> void:
	top_level = true
	layers = Layers.CHARACTERS
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	material_override = elixir()
	multimesh = MultiMesh.new()
	multimesh.transform_format = MultiMesh.TRANSFORM_3D
	multimesh.mesh = mesh
	multimesh.instance_count = most
	multimesh.custom_aabb = Shared.EVERYWHERE
	for slot in most:
		_hide(slot)
	_ray.collide_with_areas = true
	_ray.collision_mask = Layers.SCENERY | Layers.HURTBOXES
	_rng.seed = 11
	Style.now().dress(self, GROUP)


func _ready() -> void:
	_blasts = Blasts.over(self)


## Throws a bomb from `from` at `velocity` for a tower of `side`, to come down about `lands`. Its blast does up to
## `damage` within `radius` metres and knocks foes up to `knock` metres back.
func loose(from: Vector3, velocity: Vector3, lands: Vector3, side: StringName, damage: float, radius: float, knock: float) -> void:
	var f := Flight.new()
	f.slot = _next
	_next = (_next + 1) % most
	_flights = _flights.filter(func(other: Flight) -> bool: return other.slot != f.slot)
	f.at = from
	f.velocity = velocity
	f.lands = lands
	f.side = side
	f.damage = damage
	f.radius = radius
	f.knock = knock
	f.axis = Vector3(_rng.randf_range(-1.0, 1.0), _rng.randf_range(-0.3, 0.3), _rng.randf_range(-1.0, 1.0)).normalized()
	f.tumble = _rng.randf_range(TUMBLES.x, TUMBLES.y)
	_thrown += 1
	_flights.append(f)
	_draw(f)


## Whether a bomb in the air is to come down within `within` metres of `point`, along the ground.
func falling_near(point: Vector3, within: float) -> bool:
	for f in _flights:
		if ((f.lands - point) * Vector3(1, 0, 1)).length() < within:
			return true
	return false


## Prints how many bombs are in the air and how many have been thrown.
func census() -> void:
	print("bombs: %d flying, %d thrown" % [_flights.size(), _thrown])


func _process(dt: float) -> void:
	var space := get_world_3d().direct_space_state
	for i in range(_flights.size() - 1, -1, -1):
		if not _fly(_flights[i], dt, space):
			_hide(_flights[i].slot)
			_flights.remove_at(i)


func _hide(slot: int) -> void:
	multimesh.set_instance_transform(slot, Shared.NOWHERE)


func _draw(f: Flight) -> void:
	multimesh.set_instance_transform(f.slot, Transform3D(Basis(f.axis, f.tumble * f.age), f.at))


## Moves a bomb one step along its arc, bursting it on what it meets. Says whether it flies on.
func _fly(f: Flight, dt: float, space: PhysicsDirectSpaceState3D) -> bool:
	f.age += dt
	if f.age > FLIES:
		return false
	f.velocity.y -= Ballistics.GRAVITY * dt
	var to := f.at + f.velocity * dt
	_ray.from = f.at
	_ray.to = to
	_ray.exclude = f.passed
	for tries in 4:
		var met := space.intersect_ray(_ray)
		if not met:
			break
		var box := met.collider as Hurtbox
		var bursts := box.health.side != f.side and box.health.alive() if box else Layers.stops_missiles(met.collider)
		if bursts:
			_blasts.burst(met.position + met.normal * BURSTS_OFF, f.side, f.damage, f.radius, f.knock)
			return false
		f.passed.append(met.rid)
		_ray.exclude = f.passed
	f.at = to
	f.wisp -= dt
	if f.wisp <= 0.0:
		f.wisp = WISP_EVERY
		_blasts.wisp(f.at, f.velocity)
	_draw(f)
	return true
