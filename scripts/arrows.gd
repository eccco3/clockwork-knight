class_name Arrows
extends MultiMeshInstance3D
## Every arrow loosed in a scene, flying, stuck or fallen, drawn as one mesh in one call. over() finds the scene's
## or makes it; loose() adds an arrow, and when `most` are out the oldest goes.
##
## An arrow flies under gravity, its tip followed by a ray each frame. In a foe's Hurtbox it strikes where
## Hurtbox.lodge() says, or flies on if that finds no flesh in its way; the blow lands and the arrow lodges there
## and rides the bone it struck, unless the foe carries CARRIED already or it glances, when it tumbles to the
## ground and lies. In the ground it sticks, or skids on if it came in flatter than SKIDS. Only arrows in flight
## and arrows lodged in figures cost anything a frame. The snake's needles (scripts/needles.gd) fly alike.

const GROUP := &"arrows"
## Metres an arrow sinks into flesh and into the ground.
const BITES := Vector2(0.05, 0.11)
const DIGS := Vector2(0.07, 0.16)
## The arrows a figure carries before more glance off it, and the share that glance anyway.
const CARRIED := 5
const GLANCES := 0.1
## Radians off the ground below which an arrow skids.
const SKIDS := deg_to_rad(11.0)
## A glancing arrow keeps this share of its speed, and tumbles at this many radians a second.
const BOUNCE := 0.16
const TUMBLE := 17.0
## Seconds an arrow may fly.
const FLIES := 8.0
const SHOVE := 0.05

## How many arrows are kept.
@export var most := 500

var _slots: Array = []
var _next := 0
var _flights: Array[Flight] = []
var _lodged: Array[Lodged] = []
var _ray := PhysicsRayQueryParameters3D.new()
var _rng := RandomNumberGenerator.new()
var _loosed := 0
var _struck := 0
var _grounded := 0


class Flight:
	var slot := 0
	var at := Vector3.ZERO  ## its tip
	var velocity := Vector3.ZERO
	var damage := 0.0
	var side := &""
	var meant: Health
	var passed: Array[RID] = []
	var tumbling := false
	var turn := Basis.IDENTITY
	var age := 0.0


class Lodged:
	var slot := 0
	var skeleton: Skeleton3D
	var bone := -1
	var figure: Node3D
	var health: Health
	var held := Transform3D.IDENTITY


## The scene's arrows, made of `mesh` beside the topmost Node3D above `near` if there are none yet.
static func over(near: Node3D, mesh: Mesh) -> Arrows:
	return Shared.of(near, GROUP, func() -> Node:
		var arrows := Arrows.new()
		arrows.name = "Arrows"
		arrows._build(mesh, GROUP)
		return arrows)


## Makes the mesh of `most` missiles of `mesh`, which the Style dresses as `kind`.
func _build(mesh: Mesh, kind: StringName) -> void:
	top_level = true
	process_priority = 100  # after the figures have moved their bones
	layers = Layers.CHARACTERS
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var look := StandardMaterial3D.new()
	look.vertex_color_use_as_albedo = true
	look.cull_mode = BaseMaterial3D.CULL_DISABLED
	look.roughness = 0.6
	material_override = look
	multimesh = MultiMesh.new()
	multimesh.transform_format = MultiMesh.TRANSFORM_3D
	multimesh.mesh = mesh
	multimesh.instance_count = most
	multimesh.custom_aabb = AABB(Vector3.ONE * -2000.0, Vector3.ONE * 4000.0)
	_slots.resize(most)
	for slot in most:
		_hide(slot)
	_ray.collide_with_areas = true
	_rng.seed = 7
	Style.now().dress(self, kind)


## Looses an arrow from `from` at `velocity`, for a tower of `side`, meant for `foe`.
func loose(from: Vector3, velocity: Vector3, damage: float, side: StringName, foe: Health) -> void:
	var f := Flight.new()
	f.slot = _take(f)
	f.at = from
	f.velocity = velocity
	f.damage = damage
	f.side = side
	f.meant = foe
	_loosed += 1
	_flights.append(f)
	_draw(f)


## How many arrows in flight are meant for `foe`.
func bound_for(foe: Health) -> int:
	var count := 0
	for f in _flights:
		if f.meant == foe and not f.tumbling:
			count += 1
	return count


## Lets go of `foe` as if it had been freed: the arrows lodged in it go, and those flying are meant for nobody.
## For a crowd that puts its fallen away to reuse them.
func let_go(foe: Health) -> void:
	for i in range(_lodged.size() - 1, -1, -1):
		var l := _lodged[i]
		if l.health == foe:
			if l.slot >= 0:
				_drop(l.slot)
			_lodged.remove_at(i)
	for f in _flights:
		if f.meant == foe:
			f.meant = null


## Prints how many arrows are flying and how many ride on figures, and of all loosed how many struck a figure and
## how many came to the ground.
func census() -> void:
	print("arrows: %d flying, %d lodged; %d loosed, %d struck, %d grounded" % [_flights.size(), _lodged.size(), _loosed, _struck,
			_grounded])


func _process(dt: float) -> void:
	var space := get_world_3d().direct_space_state
	for i in range(_flights.size() - 1, -1, -1):
		var f := _flights[i]
		if f.slot < 0 or not _fly(f, dt, space):
			_flights.remove_at(i)
	for i in range(_lodged.size() - 1, -1, -1):
		var l := _lodged[i]
		if l.slot < 0:
			_lodged.remove_at(i)
		elif not is_instance_valid(l.figure) or not l.figure.is_inside_tree():
			_drop(l.slot)
			_lodged.remove_at(i)
		else:
			multimesh.set_instance_transform(l.slot, _carrier(l) * l.held)


## The next slot, whose arrow goes if it had one.
func _take(holder: RefCounted) -> int:
	var slot := _next
	_next = (_next + 1) % most
	if _slots[slot]:
		_slots[slot].slot = -1
	_slots[slot] = holder
	return slot


func _drop(slot: int) -> void:
	_slots[slot] = null
	_hide(slot)


func _hide(slot: int) -> void:
	multimesh.set_instance_transform(slot, Transform3D(Basis.from_scale(Vector3.ZERO), Vector3.DOWN * 1000.0))


func _draw(f: Flight) -> void:
	var way := f.velocity.normalized()
	multimesh.set_instance_transform(f.slot, Transform3D(f.turn * _along(way), f.at))


## A basis whose z runs along `way`.
func _along(way: Vector3) -> Basis:
	return Basis.looking_at(way, Vector3.RIGHT if absf(way.y) > 0.99 else Vector3.UP, true)


## Moves an arrow one step along its arc. Says whether it flies on.
func _fly(f: Flight, dt: float, space: PhysicsDirectSpaceState3D) -> bool:
	f.age += dt
	if f.age > FLIES:
		_drop(f.slot)
		return false
	f.velocity.y -= _pull(f) * dt
	var to := f.at + f.velocity * dt
	var way := f.velocity.normalized()
	_ray.from = f.at
	_ray.to = to
	_ray.exclude = f.passed
	_ray.collision_mask = Layers.SCENERY if f.tumbling else Layers.SCENERY | Layers.HURTBOXES
	for tries in 4:
		var met := space.intersect_ray(_ray)
		if not met:
			break
		var box := met.collider as Hurtbox
		# it flies between the timbers of whatever stands in figures' way, such as a tower
		if box == null and not (met.collider as CollisionObject3D).collision_layer & Layers.CHARACTERS:
			return _ground(f, met.position, met.normal, way)
		if box and box.health.side != f.side and box.health.alive() and _strike(f, box, met.position, way):
			return f.tumbling
		f.passed.append(met.rid)
		_ray.exclude = f.passed
	f.at = to
	if f.tumbling:
		f.turn = Basis(f.turn.x, TUMBLE * dt) * f.turn
	_draw(f)
	return true


## Lands an arrow's blow on a figure it has reached and lodges it there, or sends it tumbling. False if it
## finds no flesh in its way, or the figure lets the blow by.
func _strike(f: Flight, box: Hurtbox, entry: Vector3, way: Vector3) -> bool:
	var found := box.lodge(entry, way, _rng.randf_range(BITES.x, BITES.y))
	if found.is_empty():
		return false
	var hit := Hit.new()
	hit.damage = f.damage
	hit.at = found.at
	hit.way = (way * Vector3(1, 0, 1)).normalized()
	hit.shove = SHOVE
	if not box.health.take(hit):
		return false
	_struck += 1
	f.at = found.at
	var carried := 0
	for l in _lodged:
		if l.health == box.health and l.slot >= 0:
			carried += 1
	if carried >= CARRIED or _rng.randf() < GLANCES or not _lodges(found):
		_glance(f, -way)
		return true
	var l := Lodged.new()
	l.slot = f.slot
	l.skeleton = box.skeleton
	l.bone = found.bone
	l.figure = box.health.figure()
	l.health = box.health
	l.held = _carrier(l).affine_inverse() * Transform3D(_along(way), found.at)
	_slots[f.slot] = l
	_lodged.append(l)
	multimesh.set_instance_transform(l.slot, Transform3D(_along(way), found.at))
	return true


## How hard gravity pulls a missile down: always, on an arrow.
func _pull(_f: Flight) -> float:
	return Ballistics.GRAVITY


## Whether a missile may lodge where Hurtbox.lodge() `found` it: an arrow lodges anywhere.
func _lodges(_found: Dictionary) -> bool:
	return true


## What a lodged arrow rides: its bone, or its figure.
func _carrier(l: Lodged) -> Transform3D:
	if l.bone >= 0:
		return l.skeleton.global_transform * l.skeleton.get_bone_global_pose(l.bone)
	return l.figure.global_transform


## An arrow reaches the ground: it sticks, lies if it was tumbling, or skids on. Says whether it flies on.
func _ground(f: Flight, at: Vector3, normal: Vector3, way: Vector3) -> bool:
	if f.tumbling:
		var lies := (f.turn * _along(way)).z.slide(normal)
		if lies.length_squared() < 0.001:
			lies = normal.cross(Vector3.RIGHT)
		multimesh.set_instance_transform(f.slot, Transform3D(_along(lies.normalized()), at + normal * 0.012))
		_slots[f.slot] = null
		return false
	_grounded += 1
	if asin(clampf(-way.dot(normal), -1.0, 1.0)) < SKIDS:
		f.at = at + normal * 0.01
		_glance(f, normal)
		_draw(f)
		return true
	multimesh.set_instance_transform(f.slot, Transform3D(_along(way), at + way * _rng.randf_range(DIGS.x, DIGS.y)))
	_slots[f.slot] = null
	return false


## Sends an arrow tumbling away from what it struck, along `off`.
func _glance(f: Flight, off: Vector3) -> void:
	var speed := f.velocity.length() * BOUNCE
	var aside := Vector3(_rng.randf_range(-1.0, 1.0), _rng.randf_range(0.2, 1.0), _rng.randf_range(-1.0, 1.0))
	f.velocity = (f.velocity.bounce(off.normalized()).normalized() + aside * 0.6).normalized() * speed
	f.tumbling = true
	f.meant = null
	f.passed.clear()
