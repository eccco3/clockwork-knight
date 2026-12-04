class_name ClockworkCore
extends Node3D
## The clockwork core, the tower the knight defends: a great clock, its works open to the weather (Folio's is
## tools/folio/core.py). It stands where it is put, its door to its +Z, and joins GROUP, where of() finds it, and
## Layers.BUILDING_GROUP.
## Whatever walks to it makes for approach(), and whatever walks past it goes round it as way_round() says. Whatever
## lays the ground levels it out to `radius`, the reach of its court of flagstones, and leaves bare() clear of grass.
##
## Its body is solid to the knight, the grinners and what flies (Layers.SOLID_GROUP), but for its open works storey,
## which missiles fly through between the posts. Its works turn while it is in view, each bone about its own length as
## the model's skeleton's extras say (tools/folio/build_core.py): wheels spin, the pendulum swings, and on its dials
## the hands tell `time`, the run's, as a tower clock does, from twelve as the run begins.

const GROUP := &"clockwork_core"
const MODEL := preload("res://assets/models/folio_core.glb")
## How far its ground's edge wanders in and out, as a share of `radius`.
const RAGGED := 0.1
## Metres clear of its plinth that approach() leaves by default: a grinner's girth and a little.
const CLEAR := 0.6
## Metres beyond its plinth, besides their own girth, that way_round() turns what goes round it at its corners.
const ROUNDS := 0.4

var radius := 4.0
## Seconds since the run began.
var time := 0.0

var _plinth := 2.5  ## its body's half width at the ground
var _tall := 0.0
var _skeleton: Skeleton3D
var _seen := VisibleOnScreenNotifier3D.new()
var _turning: Array[Turning] = []


## A bone of its works, and the radians it has turned about its length by a time, in seconds, as `turned` gives them.
class Turning:
	var bone := -1
	var rest := Quaternion.IDENTITY
	var turned: Callable

	func _init(skeleton: Skeleton3D, named: String, by: Callable) -> void:
		bone = skeleton.find_bone(named)
		rest = skeleton.get_bone_rest(bone).basis.get_rotation_quaternion()
		turned = by


func _init() -> void:
	var model := MODEL.instantiate()
	model.name = "Model"
	add_child(model)
	_skeleton = model.find_children("*", "Skeleton3D")[0]
	var extras: Dictionary = model.find_children("*").filter(func(n: Node) -> bool: return n.has_meta(&"extras"))[0].get_meta(&"extras")
	radius = extras["court"]
	_tall = extras["tall"]
	_rig(extras)
	_build_body(extras["solids"], extras["posts"])
	_seen.aabb = AABB(Vector3(-radius, 0.0, -radius), Vector3(radius * 2.0, _tall, radius * 2.0))
	add_child(_seen)


func _ready() -> void:
	add_to_group(GROUP)
	add_to_group(Layers.BUILDING_GROUP)
	Style.now().dress(self, &"clockwork_core")


func _process(delta: float) -> void:
	time += delta
	if not _seen.is_on_screen():
		return
	for turning in _turning:
		_skeleton.set_bone_pose_rotation(turning.bone, turning.rest * Quaternion(Vector3.UP, turning.turned.call(time)))


## The core of the scene `within` is in, if it has one.
static func of(within: Node) -> ClockworkCore:
	return within.get_tree().get_first_node_in_group(GROUP) as ClockworkCore


## The round to leave bare of grass about where it stands in its parent, as Outdoors.clearing() has it: its court,
## with no trodden fringe.
func bare() -> Array[Vector3]:
	return [Outdoors.clearing(position, radius, RAGGED, 1.0)]


## The top of its armillary, in the world.
func top() -> Vector3:
	return to_global(Vector3.UP * _tall)


## Whether `at`, in the world, lies within `clear` metres of its plinth, whatever its height.
func covers(at: Vector3, clear := 0.0) -> bool:
	var here := _plan(at)
	return maxf(absf(here.x), absf(here.y)) < _plinth + clear


## Where to walk to from `from` to reach it: the nearest place on its ground, in the world, `clear` metres out
## from its plinth, or within it if `clear` is negative.
func approach(from: Vector3, clear := CLEAR) -> Vector3:
	var half := _plinth + clear
	var at := _out_of(_plan(from), half).clamp(-Vector2.ONE * half, Vector2.ONE * half)
	return to_global(Vector3(at.x, 0.0, at.y))


## Where something `girth` round, going from `from` to `to` in the world, heads next: straight for `to`, unless its
## plinth stands between them, when for the corner it first turns at the shorter way round. It keeps `girth` clear
## of the plinth, and its corners ROUNDS beyond that.
func way_round(from: Vector3, to: Vector3, girth: float) -> Vector3:
	var keep := _plinth + girth
	var here := _out_of(_plan(from), keep)
	var goal := _out_of(_plan(to), keep)
	if _clear(here, goal, keep):
		return to
	var out := keep + ROUNDS
	var corners: Array[Vector2] = [Vector2(out, out), Vector2(-out, out), Vector2(-out, -out), Vector2(out, -out)]
	var shortest := INF
	var first := Vector2.ZERO
	for i in corners.size():
		if not _clear(here, corners[i], keep):
			continue
		for way in [1, -1]:
			var j := i
			var length := here.distance_to(corners[i])
			for turn in corners.size() - 1:
				if _clear(corners[j], goal, keep):
					break
				var next := posmod(j + way, corners.size())
				length += corners[j].distance_to(corners[next])
				j = next
			length += corners[j].distance_to(goal)
			if length < shortest:
				shortest = length
				first = corners[i]
	return to_global(Vector3(first.x, 0.0, first.y)) if shortest < INF else to


## Poses each bone of its works by the motion the extras give it.
func _rig(extras: Dictionary) -> void:
	for named: String in extras["spins"]:
		var rate: float = extras["spins"][named]
		_turning.append(Turning.new(_skeleton, named, func(t: float) -> float: return rate * t))
	for named: String in extras["swings"]:
		var most := deg_to_rad(extras["swings"][named][0])
		var period: float = extras["swings"][named][1]
		_turning.append(Turning.new(_skeleton, named, func(t: float) -> float: return most * sin(TAU * t / period)))
	var takes: float = extras["tick_takes"]
	for named: String in extras["ticks"]:
		var step := deg_to_rad(extras["ticks"][named][0])
		var every: float = extras["ticks"][named][1]
		_turning.append(Turning.new(_skeleton, named, func(t: float) -> float:
			var ticks := floorf(t / every)
			return step * (ticks + smoothstep(0.0, takes, t - ticks * every))))


## Its body: the `solids`, boxes about its upright middle, each [half width, foot, top], and the works' four `posts`,
## [how far out, half width, foot, top].
func _build_body(solids: Array, posts: Array) -> void:
	var body := StaticBody3D.new()
	body.name = "Body"
	body.collision_layer = Layers.SCENERY | Layers.CHARACTERS
	body.collision_mask = 0
	body.add_to_group(Layers.SOLID_GROUP)
	for solid: Array in solids:
		body.add_child(_box(Vector3.ZERO, solid[0], solid[1], solid[2]))
	for corner: Vector2 in [Vector2(1, 1), Vector2(-1, 1), Vector2(-1, -1), Vector2(1, -1)]:
		body.add_child(_box(Vector3(corner.x, 0.0, corner.y) * posts[0], posts[1], posts[2], posts[3]))
	_plinth = solids[0][0]
	add_child(body)


## A square box about `middle`, `half` its width either way, from `foot` to `top`.
func _box(middle: Vector3, half: float, foot: float, top: float) -> CollisionShape3D:
	var box := BoxShape3D.new()
	box.size = Vector3(half * 2.0, top - foot, half * 2.0)
	var shape := CollisionShape3D.new()
	shape.shape = box
	shape.position = middle + Vector3.UP * (foot + top) * 0.5
	return shape


## Where `at`, in the world, lies on its ground: along its own x and z.
func _plan(at: Vector3) -> Vector2:
	var here := to_local(at)
	return Vector2(here.x, here.z)


## `plan`, a place on its ground, moved out to the nearest edge of the square `half` either way of its middle if it
## lies within.
static func _out_of(plan: Vector2, half: float) -> Vector2:
	if maxf(absf(plan.x), absf(plan.y)) >= half:
		return plan
	if absf(plan.x) > absf(plan.y):
		plan.x = half if plan.x > 0.0 else -half
	else:
		plan.y = half if plan.y > 0.0 else -half
	return plan


## Whether the straight way from `a` to `b`, places on its ground, keeps out of the square `half` either way of its
## middle.
static func _clear(a: Vector2, b: Vector2, half: float) -> bool:
	var way := b - a
	var enters := 0.0
	var leaves := 1.0
	for axis in 2:
		if absf(way[axis]) < 1e-6:
			if absf(a[axis]) >= half:
				return true
			continue
		var near := (-half - a[axis]) / way[axis]
		var far := (half - a[axis]) / way[axis]
		enters = maxf(enters, minf(near, far))
		leaves = minf(leaves, maxf(near, far))
	return enters >= leaves
