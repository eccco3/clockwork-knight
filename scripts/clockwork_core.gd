class_name ClockworkCore
extends Node3D
## The clockwork core, the tower the knight defends: a great clock, its works open to the weather (Folio's is
## tools/folio/core.py). It stands where it is put, its door to its +Z, and joins GROUP, where of() finds it, and
## Layers.BUILDING_GROUP.
## Its plinth stands in figures' way (Obstacles), and whatever walks to it makes for approach(). Whatever lays the
## ground levels it out to `radius`, the reach of its court of flagstones, and leaves bare() clear of grass.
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

var radius := 4.0
## Seconds since the run began.
var time := 0.0

var _plinth := 2.5  ## its body's half width at the ground
var _footprint: Footprint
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
	_footprint = Footprint.box_of(self, Vector2.ONE * _plinth)
	Obstacles.stand(self, [_footprint])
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
	return _footprint.gap(Vector2(at.x, at.z)) < clear


## Where to walk to from `from` to reach it: the place on its ground, in the world, `clear` metres out from its
## plinth, or within it if `clear` is negative, on the way from its middle toward `from`.
func approach(from: Vector3, clear := CLEAR) -> Vector3:
	return _footprint.toward(from, clear, global_position.y)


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
