class_name Lumberjack
extends Node3D
## A clockwork lumberjack (tools/folio/build_lumberjack.py) that its Lumberyard (scripts/lumberyard.gd) sends about.
## go() walks it over the ground to a place, heading where its yard's toward() says and steering round whatever its
## obstacles() are, and turns it to a way before it is `arrived`; chop() swings its axe until it is sent elsewhere,
## `struck` at every blow, as its clip Chop passes the marker `hit`; while `carrying` it walks with a log in its
## arms. Otherwise it idles, the key in its back turning. stance() says where to stand to strike a trunk. It is
## small and solid: the knight bumps into it and the grinners keep clear of it.
##
## Its model's skeleton extras give `strike`, where the axe's bit strikes, `edge`, the way it cuts, and `speed`,
## the walk's. Its animation advances at its Cadence.

signal arrived
signal struck(at: Vector3)

const MODEL := preload("res://assets/models/folio_lumberjack.glb")
const TURNS := 8.0  ## radians a second it turns at most
const BLEND := 0.18  ## seconds one clip takes to blend into the next
const KEEP_OFF := 0.3  ## metres it keeps from an obstacle's edge
const HEED := 0.4  ## metres beyond that within which it steers round one
const BODY := Vector2(0.2, 0.9)  ## its body's radius and height

var carrying := false

var _anim: AnimationPlayer
var _cadence := Cadence.new()
var _speed := 0.6
var _strike := Vector3(0.25, 0.32, 0.47)
var _edge := Vector3(-0.45, 0.0, 0.89)
var _hit := 0.58
var _to := Vector3.INF
var _face := Vector3.ZERO
var _turning := false
var _chopping := false


func _ready() -> void:
	var model := MODEL.instantiate()
	add_child(model)
	_anim = model.find_child("AnimationPlayer")
	_anim.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	for node in model.find_children("*"):
		if node.has_meta(&"extras") and (node.get_meta(&"extras") as Dictionary).has("strike"):
			var extras: Dictionary = node.get_meta(&"extras")
			_strike = Vector3(extras["strike"][0], extras["strike"][1], extras["strike"][2])
			_edge = Vector3(extras["edge"][0], extras["edge"][1], extras["edge"][2])
			_speed = float(extras["speed"])
	_hit = _anim.get_animation(&"Chop").get_marker_time(&"hit")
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
	Style.now().dress(self, &"lumberjack")
	_anim.play(&"Idle")


## Where to stand, and facing how, for its axe to strike a trunk `radius` thick standing at `trunk` from `side`,
## the level way from the trunk toward where it stands.
func stance(trunk: Vector3, radius: float, side: Vector3) -> Transform3D:
	var d := Vector2(_strike.x, _strike.z) + Vector2(_edge.x, _edge.z).normalized() * radius
	var turn := Basis(Vector3.UP, atan2(side.x, side.z) + PI - atan2(d.x, d.y))
	return Transform3D(turn, trunk - turn * Vector3(d.x, 0.0, d.y))


## Walks to `to`, then turns to face `face` if it is given, and says it has arrived.
func go(to: Vector3, face := Vector3.ZERO) -> void:
	_to = to
	_face = face
	_turning = false
	_chopping = false


## Swings its axe where it stands until sent elsewhere.
func chop() -> void:
	_to = Vector3.INF
	_turning = false
	_chopping = true


## Stands idle where it is.
func rest() -> void:
	_to = Vector3.INF
	_turning = false
	_chopping = false


func walking() -> bool:
	return _to != Vector3.INF


func _process(dt: float) -> void:
	if _to != Vector3.INF:
		_walk(dt)
	elif _turning and _turn_to(_face, dt) < 0.04:
		_turning = false
		arrived.emit()
	var clip := &"Idle"
	if _to != Vector3.INF:
		clip = &"Carry" if carrying else &"Walk"
	elif _chopping:
		clip = &"Chop"
	if _anim.current_animation != clip:
		_anim.play(clip, BLEND)
	var step := _cadence.step(self, dt)
	if step > 0.0:
		var before := _anim.current_animation_position
		_anim.advance(step)
		var after := _anim.current_animation_position
		if clip == &"Chop" and (before < _hit and _hit <= after or after < before and (_hit > before or _hit <= after)):
			struck.emit(global_transform * _strike)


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
	var yard := get_parent()
	var aim: Vector3 = yard.call(&"toward", here, _to) if yard and yard.has_method(&"toward") else _to
	var head := Vector3(aim.x - here.x, 0.0, aim.z - here.z)
	var way := _steer(here, head.normalized() if head.length() > 1e-3 else off / far)
	_turn_to(way, dt)
	here += way * minf(_speed * dt, far)
	here.y = _ground(here)
	global_position = here


## The way to go to head along `want`, turned aside round whatever of its yard's obstacles lies ahead, less so as
## it nears its goal.
func _steer(here: Vector3, want: Vector3) -> Vector3:
	var yard := get_parent()
	if not yard or not yard.has_method(&"obstacles"):
		return want
	var push := Vector3.ZERO
	for o: Vector3 in yard.call(&"obstacles"):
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


func _ground(at: Vector3) -> float:
	var yard := get_parent()
	if yard and yard.has_method(&"ground"):
		return yard.call(&"ground", at)
	return at.y
