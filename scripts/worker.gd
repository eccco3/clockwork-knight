class_name Worker
extends Node3D
## What Folio's clockwork workers share (tools/folio/build_worker.py), the lumberjack (scripts/lumberjack.gd) and the
## miner (scripts/miner.gd), each sent about by the Works that winds it up, its parent. go() walks it over the Works'
## ground() to a place, heading where its toward() says and steering round its obstacles(), and turns it to a way
## before it is `arrived`; while it `waits` it stands idle on the way. work() plays a clip of its work where it
## stands: a looping one until it is sent elsewhere, any other once, `done` as it ends. Otherwise it idles, the key in
## its back turning. Its own script hears in _mark() each marker a clip passes, and finds with _stance_for() where to
## stand to strike something. It is small and solid: the knight bumps into it and the grinners keep clear of it.
##
## Its model's skeleton extras give `speed`, the walk's, and what its own script reads with _extra(). Its animation
## advances at its Cadence.

signal arrived
signal done(clip: StringName)

const TURNS := 8.0  ## radians a second it turns at most
const BLEND := 0.18  ## seconds one clip takes to blend into the next
const KEEP_OFF := 0.3  ## metres it keeps from an obstacle's edge
const HEED := 0.4  ## metres beyond that within which it steers round one
const BODY := Vector2(0.2, 0.9)  ## its body's radius and height

## Whether it stands idle on its way, still bound where go() sent it.
var waits := false

var _model: PackedScene
var _kind: StringName
var _works: Works
var _anim: AnimationPlayer
var _skeleton: Skeleton3D
var _cadence := Cadence.new()
var _extras := {}
var _marks := {}  ## each clip's markers, by name, and their seconds
var _speed := 0.6
var _to := Vector3.INF
var _face := Vector3.ZERO
var _turning := false
var _work := &""
var _ended := &""


## A worker wearing `model`, which the Style dresses as `kind`.
func _init(model: PackedScene, kind: StringName) -> void:
	_model = model
	_kind = kind


func _ready() -> void:
	_works = get_parent() as Works
	var model := _model.instantiate()
	add_child(model)
	_anim = model.find_child("AnimationPlayer")
	_anim.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	_anim.animation_finished.connect(func(clip: StringName) -> void: _ended = clip)
	_skeleton = model.find_children("*", "Skeleton3D")[0]
	for node in model.find_children("*"):
		if node.has_meta(&"extras") and (node.get_meta(&"extras") as Dictionary).has("speed"):
			_extras = node.get_meta(&"extras")
	_speed = float(_extras.get("speed", _speed))
	for clip: String in _anim.get_animation_list():
		var animation := _anim.get_animation(clip)
		var marks := {}
		for mark: String in animation.get_marker_names():
			marks[StringName(mark)] = animation.get_marker_time(mark)
		_marks[StringName(clip)] = marks
	var body := AnimatableBody3D.new()
	body.sync_to_physics = false
	body.collision_layer = Layers.CHARACTERS
	body.collision_mask = 0
	var capsule := CapsuleShape3D.new()
	capsule.radius = BODY.x
	capsule.height = BODY.y
	var shape := CollisionShape3D.new()
	shape.shape = capsule
	shape.position.y = BODY.y * 0.5
	body.add_child(shape)
	add_child(body)
	Style.now().dress(self, _kind)
	_anim.play(&"Idle")


## The skeleton extra `named` as a Vector3, or `otherwise` if it has none.
func _extra(named: StringName, otherwise: Vector3) -> Vector3:
	var given: Array = _extras.get(String(named), [])
	return Vector3(given[0], given[1], given[2]) if given.size() == 3 else otherwise


## Where to stand, and facing how, for the point `reach` off it, level in its own frame (x aside, y ahead), to come
## to `at` from `side`, the level way from `at` toward where it stands.
func _stance_for(at: Vector3, reach: Vector2, side: Vector3) -> Transform3D:
	var turn := Basis(Vector3.UP, atan2(side.x, side.z) + PI - atan2(reach.x, reach.y))
	return Transform3D(turn, at - turn * Vector3(reach.x, 0.0, reach.y))


## Walks to `to`, then turns to face `face` if it is given, and says it has arrived.
func go(to: Vector3, face := Vector3.ZERO) -> void:
	_to = to
	_face = face
	_turning = false
	_work = &""


## Plays its clip `clip` where it stands: if it loops, until it is sent elsewhere; if not, once.
func work(clip: StringName) -> void:
	_to = Vector3.INF
	_turning = false
	_work = clip


## Stands idle where it is.
func rest() -> void:
	_to = Vector3.INF
	_turning = false
	_work = &""


func walking() -> bool:
	return _to != Vector3.INF


## Hears that clip `clip` has passed its marker `mark`.
func _mark(_clip: StringName, _mark_name: StringName) -> void:
	pass


func _process(dt: float) -> void:
	if _to != Vector3.INF and not waits:
		_walk(dt)
	elif _turning and _turn_to(_face, dt) < 0.04:
		_turning = false
		arrived.emit()
	var clip := &"Idle"
	if _to != Vector3.INF and not waits:
		clip = &"Walk"
	elif _work != &"":
		clip = _work
	if _anim.current_animation != clip:
		_anim.play(clip, BLEND)
	var step := _cadence.step(self, dt)
	if step <= 0.0:
		return
	var before := _anim.current_animation_position
	var length := _anim.current_animation_length
	_ended = &""
	_anim.advance(step)
	var after := length if _ended == clip else _anim.current_animation_position
	var marks: Dictionary = _marks.get(clip, {})
	for mark: StringName in marks:
		var t: float = marks[mark]
		if before < t and t <= after or after < before and (t > before or t <= after):
			_mark(clip, mark)
	if _ended != &"" and _ended == _work:
		_work = &""
		done.emit(_ended)


func _walk(dt: float) -> void:
	var here := global_position
	var off := Vector3(_to.x - here.x, 0.0, _to.z - here.z)
	var far := off.length()
	if far < 0.03:
		_to = Vector3.INF
		if _face == Vector3.ZERO:
			arrived.emit()
		else:
			_turning = true
		return
	var aim := _works.toward(here, _to)
	var head := Vector3(aim.x - here.x, 0.0, aim.z - here.z)
	var way := _steer(here, head.normalized() if head.length() > 1e-3 else off / far)
	_turn_to(way, dt)
	here += way * minf(_speed * dt, far)
	here.y = _works.ground(here)
	global_position = here


## The way to go to head along `want`, turned aside round whatever of its Works' obstacles lies ahead, less so as it
## nears its goal.
func _steer(here: Vector3, want: Vector3) -> Vector3:
	var push := Vector3.ZERO
	for o: Vector3 in _works.obstacles():
		var away := Vector3(here.x - o.x, 0.0, here.z - o.y)
		var gap := away.length() - o.z
		if gap > KEEP_OFF + HEED:
			continue
		var from := away.normalized()
		if -from.dot(want) < -0.3:
			continue
		var round_it := Vector3(-from.z, 0.0, from.x)
		if round_it.dot(want) < 0.0:
			round_it = -round_it
		push += round_it * clampf(1.0 - gap / (KEEP_OFF + HEED), 0.0, 1.0) * 1.6 + from * maxf(KEEP_OFF - gap, 0.0) * 5.0
	var way := want + push * clampf(Vector2(_to.x - here.x, _to.z - here.z).length() / 0.6, 0.0, 1.0)
	way.y = 0.0
	return way.normalized() if way.length() > 1e-3 else want


## Turns toward `way` as fast as it may, and gives how far it still has to turn.
func _turn_to(way: Vector3, dt: float) -> float:
	var want := atan2(way.x, way.z)
	var left := wrapf(want - global_rotation.y, -PI, PI)
	global_rotation.y += clampf(left, -TURNS * dt, TURNS * dt)
	return absf(left)
