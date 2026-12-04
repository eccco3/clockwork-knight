class_name Crane
extends Node3D
## A mine's clockwork crane (tools/folio/pithead.py), on the plinth that is its parent: a post whose jib swings over
## the pit, a drum and a sheave that turn as its rope winds, and on the rope the kibble, a tub hung in a bail.
##
## It lets the kibble down onto the pit's floor under the jib's tip, where it `rests`, and `landed` says so. Miners
## lob lumps into it: make_room() keeps a place in it for each on its way, catch() takes it in. Once it holds HOLDS,
## and none is on its way or about to be thrown, it winds the kibble up clear of the ore bin's walls, swings it SWING
## degrees round over the bin and tips it, `poured` giving up the lumps as they fall out, then swings back and lets it
## down again. A mine works it each frame with work().

signal landed
signal poured(lumps: Array[Node3D])

enum { DOWN, WINDING_UP, SWINGING_OUT, TIPPING, SWINGING_BACK, LETTING_DOWN }

const HOLDS := 4
## Degrees round it swings the kibble from over the pit to over the bin.
const SWING := 100.0
## Degrees a second it swings, metres a second it winds, metres the kibble clears the bin's walls by; radians it tips
## the kibble, seconds it takes to tip it, and seconds it holds it tipped before righting it.
const SLEWS := 45.0
const WINDS := 0.5
const CLEARS := 0.1
const TIP := 2.2
const TIPS := 0.55
const TIPPED := 0.5

## Where the kibble rests on the pit's floor, in the world.
var rests := Vector3.ZERO
## Where the rope leaves the sheave, in the plinth's frame.
var hang := Vector3.ZERO
## A lump's radius, to pack them in the kibble.
var lump_radius := 0.055

var _drum: Node3D
var _sheave: Node3D
var _rope: Node3D
var _kibble: Node3D
var _tub: Node3D
var _turns := Vector2(0.064, 0.065)  ## the drum's and the sheave's radii at the rope
var _hook := 0.29  ## from the rope's end down to the kibble's pivots
var _tub_size := Vector3(0.16, 0.09, 0.15)  ## the kibble's bottom under its pivots, its mouth over them, its radius
var _state := SWINGING_BACK
var _since := 0.0  ## seconds in its state
var _from := 0.0  ## where its state's motion began: degrees swung, or metres of rope
var _slew := SWING
var _long := 0.0  ## metres of rope out
var _down := 0.0  ## with the kibble on the pit's floor
var _up := 0.0  ## and wound up over the bin
var _load: Array[Node3D] = []
var _bound := 0  ## lumps on their way into it


## Puts up its parts out of `model`, swung round over the bin, the kibble resting on `ground`, a Callable that gives
## the ground's height under a point.
func put_up(model: Node, ground: Callable) -> void:
	add_child(Works.shown(model, "crane"))
	var crane := Works.extras(model, "crane")
	_drum = _pivot(model, "drum", Works.vector(crane, "drum"))
	_sheave = _pivot(model, "sheave", Works.vector(crane, "sheave"))
	_turns = Vector2(float(crane.get("drum_radius", _turns.x)), float(crane.get("sheave_radius", _turns.y)))
	hang = Works.vector(crane, "hang")
	_rope = _pivot(model, "rope", hang)
	_kibble = Node3D.new()
	_kibble.name = "Kibble"
	add_child(_kibble)
	_kibble.add_child(Works.shown(model, "bail"))
	_tub = Works.shown(model, "kibble")
	_tub.name = "Tub"
	_kibble.add_child(_tub)
	var tub := Works.extras(model, "kibble")
	_hook = float(tub.get("hook", _hook))
	_tub_size = Vector3(float(tub.get("bottom", _tub_size.x)), float(tub.get("mouth", _tub_size.y)),
			float(tub.get("radius", _tub_size.z)))
	rotation.y = deg_to_rad(_slew)
	var below := (get_parent() as Node3D).global_transform * Vector3(hang.x, 0.0, hang.z)
	rests = Vector3(below.x, ground.call(below), below.z)


## A node at `at` holding the model's part `named`, to turn about it.
func _pivot(model: Node, named: String, at: Vector3) -> Node3D:
	var pivot := Works.shown(model, named)
	pivot.position = at
	add_child(pivot)
	return pivot


## Reckons how much rope is out with the kibble on the pit's floor, and wound up clear of the bin's walls, whose top
## stands at `walls` in the world; and hangs the kibble wound up, as it swings back to the pit.
func reckon_rope(walls: float) -> void:
	var from := (get_parent() as Node3D).global_transform * hang
	_down = from.y - (rests.y + _tub_size.x + _hook)
	_up = minf(from.y - (walls + CLEARS + _tub_size.x + _hook), _down)
	_long = _up
	_hang_kibble()
	_begin(SWINGING_BACK)


## Whether the kibble is on the pit's floor, waiting for lumps.
func waiting() -> bool:
	return _state == DOWN


## The kibble's round in the miners' way, (x, z, radius) in the world, while it is down or on its way down.
func in_the_way() -> Array[Vector3]:
	if _state in [DOWN, LETTING_DOWN]:
		return [Vector3(rests.x, rests.z, _tub_size.z + 0.04)]
	return []


## Keeps a place in the kibble for a lump on its way, after those it holds and those already on their way, and gives
## it, in the tub's frame.
func make_room() -> Vector3:
	var lies := _place(_load.size() + _bound)
	_bound += 1
	return lies


## Where `lies`, a place in the kibble, is in the world now.
func in_kibble(lies: Vector3) -> Vector3:
	return _tub.global_transform * lies


## Takes in `lump`, which was on its way, at `lies`, the place kept for it.
func catch(lump: Node3D, lies: Vector3) -> void:
	_bound -= 1
	lump.reparent(_tub)
	lump.position = lies
	_load.append(lump)


## One step of its work, `dt` seconds long; while a miner is `throwing`, the kibble stays down for its lump.
func work(dt: float, throwing: bool) -> void:
	_since += dt
	match _state:
		DOWN:
			if _load.size() >= HOLDS and _bound == 0 and not throwing:
				_begin(WINDING_UP)
		WINDING_UP, LETTING_DOWN:
			var to := _up if _state == WINDING_UP else _down
			var span := absf(to - _from) / WINDS
			var was := _long
			_long = lerpf(_from, to, smoothstep(0.0, 1.0, _since / maxf(span, 0.01)))
			_drum.rotate_x((was - _long) / _turns.x)
			_sheave.rotate_x((_long - was) / _turns.y)
			if _since >= span:
				_begin(SWINGING_OUT if _state == WINDING_UP else DOWN)
		SWINGING_OUT, SWINGING_BACK:
			var to := SWING if _state == SWINGING_OUT else 0.0
			var span := absf(to - _from) / SLEWS
			_slew = lerpf(_from, to, smoothstep(0.0, 1.0, _since / maxf(span, 0.01)))
			rotation.y = deg_to_rad(_slew)
			if _since >= span:
				_begin(TIPPING if _state == SWINGING_OUT else LETTING_DOWN)
		TIPPING:
			var tipped := smoothstep(0.0, TIPS, _since) - smoothstep(TIPS + TIPPED, 2.0 * TIPS + TIPPED, _since)
			_tub.rotation.x = TIP * tipped
			if _since >= TIPS * 0.7 and not _load.is_empty():
				poured.emit(_load.duplicate())
				_load.clear()
			if _since >= 2.0 * TIPS + TIPPED:
				_tub.rotation.x = 0.0
				_begin(SWINGING_BACK)
	_hang_kibble()


func _begin(state: int) -> void:
	_state = state
	_since = 0.0
	_from = _long if state in [WINDING_UP, LETTING_DOWN] else _slew
	if state == DOWN:
		landed.emit()


func _hang_kibble() -> void:
	_rope.scale.y = maxf(_long, 0.001)
	_kibble.position = hang - Vector3(0.0, _long + _hook, 0.0)


## Where the k-th lump lies in the kibble, in the tub's frame.
func _place(k: int) -> Vector3:
	var layer := floorf(k / 4.0)
	var a := TAU * (k % 4) / 4.0 + 0.8 * layer
	var r := _tub_size.z * 0.42
	return Vector3(cos(a) * r, -_tub_size.x + 0.03 + lump_radius * (0.8 + 1.1 * layer), sin(a) * r)
