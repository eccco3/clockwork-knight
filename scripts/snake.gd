class_name Snake
extends Enemy
## The snake (tools/folio/build_snake.py): an Enemy that slithers at its target until it is within reach of her
## needles and spits them from there. She has no other model, in any Style.
##
## spit() rears her up and spits VOLLEY needles (scripts/needles.gd) from her lips, evenly from the hit window's
## opening to its close, each straight at where her target is to be struck (Hurtbox.mark) when it flies, or
## straight ahead if the target stands more than AHEAD off it. She spits only while her lips see that mark past the
## ground, as the hill's brow hides it from her below: else she comes on. As she rears she shrugs blows off. She
## lies along the ground, leant to its slope, and turns only her whole coil, slowly.

const MODEL := preload("res://assets/models/folio_snake.glb")
## Four of the knight's sword blows fell her.
const HEALTH := 40.0
## Her body, for blocking others, as wide as the middle of her coils, and her Hurtbox round it, which holds the
## bone that missiles aim at (Hurtbox.mark) wherever her coils lie.
const GIRTH := 0.4
const HEIGHT := 0.9
const TURN := 1.2
## Her spit, as Enemy's `attacks`, and the harm each of its needles does: she spits from up to three times as far
## as a grinner pounces.
const ATTACKS := {&"Spit": {"reach": Vector2(0.0, 15.0), "rest": 3.0, "damage": 6.0, "track": 2.0, "lands": 0.0}}
const VOLLEY := 3
## Metres a second a needle flies, and radians it may stray from its aim.
const SPEED := 26.0
const STRAY := 0.012
## Radians off straight ahead past which she spits straight ahead, and misses.
const AHEAD := 0.6
## How quickly she leans to the ground's slope.
const LEANS := 6.0
const MOUTH := &"mouth"

var _needles: Needles
var _mouth := -1
var _spat := 0
var _lean := Vector3.UP
var _sight := PhysicsRayQueryParameters3D.new()


func _init() -> void:
	model = MODEL
	toughness = HEALTH
	girth = GIRTH
	tall = HEIGHT
	turning = TURN
	fall_turn = 0.0
	attacks = ATTACKS


func _ready() -> void:
	super()
	_mouth = _skel.find_bone(MOUTH)
	_needles = Needles.spat(self)
	_sight.collision_mask = Layers.SCENERY


func spit() -> void:
	_playback.travel(&"Spit")


func _may_start(_attack: StringName) -> bool:
	return _sees(_lips(), Hurtbox.mark_on(target))


## Whether a needle would fly straight from `from` to `to` without meeting the ground: it flies between the timbers
## of what stands in figures' way, as scripts/arrows.gd's do.
func _sees(from: Vector3, to: Vector3) -> bool:
	var space := get_world_3d().direct_space_state
	var passed: Array[RID] = []
	_sight.from = from
	_sight.to = to
	for tries in 4:
		_sight.exclude = passed
		var met := space.intersect_ray(_sight)
		if not met:
			return true
		if not (met.collider as CollisionObject3D).collision_layer & Layers.CHARACTERS:
			return false
		passed.append(met.rid)
	return true


func _lips() -> Vector3:
	return _skel.global_transform * _skel.get_bone_global_pose(_mouth).origin


## Spits each needle of the volley as its time comes. One whose time came between her steps, far off where she
## steps every few frames, starts as far along as it would have flown.
func _land_blows() -> void:
	if move() != &"Spit" or not health.alive():
		return
	var clip := _clips.get_animation(&"Spit")
	var now := _playback.get_current_play_position()
	var opens := clip.get_marker_time(HIT)
	var gap := (clip.get_marker_time(RECOVER) - opens) / VOLLEY
	if now < opens:
		_spat = 0
		return
	while _spat < mini(floori((now - opens) / gap + 0.5), VOLLEY):
		_spit_one(now - opens - (_spat + 0.5) * gap)
		_spat += 1


func _spit_one(late: float) -> void:
	var lips := _lips()
	var way := global_basis.z
	if target and target.alive():
		var to := (Hurtbox.mark_on(target) - lips).normalized()
		if to.dot(way) > cos(AHEAD):
			way = to
	var aside := way.cross(Vector3.UP).normalized()
	way = way.rotated(Vector3.UP, _rng.randfn(0.0, STRAY)).rotated(aside, _rng.randfn(0.0, STRAY))
	_needles.loose(lips + way * SPEED * late, way * SPEED, attacks[&"Spit"].damage, health.side, target)


## Travels as any Enemy, then leans her to the ground beneath.
func _travel(step: float) -> void:
	super(step)
	_lean = _lean.slerp(global_basis.inverse() * _floor, minf(LEANS * step, 1.0)).normalized()
	_figure.basis = Basis(Quaternion(Vector3.UP, _lean))
