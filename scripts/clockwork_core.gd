class_name ClockworkCore
extends Node3D
## The clockwork core, the tower the knight defends: a great clock, its works open to the weather (Folio's is
## tools/folio/core.py). It stands where it is put, its door to its +Z, and joins GROUP, where of() finds it.
## Whatever walks to it makes for approach(). Whatever lays the ground levels it out to `radius`, the reach of
## its court of flagstones, and leaves bare() clear of grass.
##
## Its body is solid to the knight, the grinners and what flies. Its works turn while it is in view, each bone
## about its own length as the model's skeleton's extras say (tools/folio/build_core.py): wheels spin, the pendulum
## swings, the long hands tick the seconds of a minute and the short ones go once round in ten minutes.

const GROUP := &"clockwork_core"
const MODEL := preload("res://assets/models/folio_core.glb")
## How far its ground's edge wanders in and out, as a share of `radius`.
const RAGGED := 0.1
## Metres clear of its plinth that approach() leaves by default: a grinner's girth and a little.
const CLEAR := 0.6

enum { SPINS, SWINGS, TICKS }

var radius := 4.0
## Seconds its works have run.
var time := 0.0

var _plinth := 2.5  ## its body's half width at the ground
var _skeleton: Skeleton3D
var _seen := VisibleOnScreenNotifier3D.new()
## Each bone that turns: its number, its rest, how it moves and that motion's two numbers.
var _turning: Array[Array] = []
var _tick_takes := 0.2


func _init() -> void:
	var model := MODEL.instantiate()
	model.name = "Model"
	add_child(model)
	_skeleton = model.find_children("*", "Skeleton3D")[0]
	var extras: Dictionary = model.find_children("*").filter(func(n: Node) -> bool: return n.has_meta(&"extras"))[0].get_meta(&"extras")
	radius = extras["court"]
	_tick_takes = extras["tick_takes"]
	for how: int in [SPINS, SWINGS, TICKS]:
		var said: Dictionary = extras[["spins", "swings", "ticks"][how]]
		for bone: String in said:
			var k := _skeleton.find_bone(bone)
			var given: Array = said[bone] if said[bone] is Array else [said[bone], 0.0]
			_turning.append([k, _skeleton.get_bone_rest(k).basis.get_rotation_quaternion(), how, float(given[0]), float(given[1])])
	var body := StaticBody3D.new()
	body.name = "Body"
	body.collision_layer = Layers.SCENERY | Layers.CHARACTERS
	body.collision_mask = 0
	for solid: Array in extras["solids"]:
		var box := BoxShape3D.new()
		box.size = Vector3(solid[0] * 2.0, solid[2] - solid[1], solid[0] * 2.0)
		var shape := CollisionShape3D.new()
		shape.shape = box
		shape.position.y = (solid[1] + solid[2]) * 0.5
		body.add_child(shape)
	_plinth = extras["solids"][0][0]
	add_child(body)
	_seen.aabb = AABB(Vector3(-radius, 0.0, -radius), Vector3(radius * 2.0, extras["tall"], radius * 2.0))
	add_child(_seen)


func _ready() -> void:
	add_to_group(GROUP)
	Style.now().dress(self, &"clockwork_core")


func _process(delta: float) -> void:
	time += delta
	if not _seen.is_on_screen():
		return
	for turn in _turning:
		_skeleton.set_bone_pose_rotation(turn[0], turn[1] * Quaternion(Vector3.UP, _turned(turn[2], turn[3], turn[4])))


## The core of the scene `within` is in, if it has one.
static func of(within: Node) -> ClockworkCore:
	return within.get_tree().get_first_node_in_group(GROUP) as ClockworkCore


## The round to leave bare of grass about where it stands in its parent, as Outdoors.clearing() has it: its court,
## with no trodden fringe.
func bare() -> Array[Vector3]:
	return [Outdoors.clearing(position, radius, RAGGED, 1.0)]


## Whether `at`, in the world, lies within `clear` metres of its plinth, whatever its height.
func covers(at: Vector3, clear := 0.0) -> bool:
	var here := to_local(at)
	return maxf(absf(here.x), absf(here.z)) < _plinth + clear


## Where to walk to from `from` to reach it: the nearest place on its ground, in the world, `clear` metres out
## from its plinth.
func approach(from: Vector3, clear := CLEAR) -> Vector3:
	var half := _plinth + clear
	var at := to_local(from)
	at.y = 0.0
	if maxf(absf(at.x), absf(at.z)) >= half:
		at.x = clampf(at.x, -half, half)
		at.z = clampf(at.z, -half, half)
	elif absf(at.x) > absf(at.z):
		at.x = half if at.x > 0.0 else -half
	else:
		at.z = half if at.z > 0.0 else -half
	return to_global(at)


## Radians a bone has turned about its length by now.
func _turned(how: int, a: float, b: float) -> float:
	match how:
		SPINS:
			return a * time
		SWINGS:
			return deg_to_rad(a) * sin(TAU * time / b)
	var ticks := time / b
	return deg_to_rad(a) * (floorf(ticks) + smoothstep(0.0, _tick_takes, ticks - floorf(ticks)))
