class_name Tower
extends Node3D
## A tower that shoots for its `side`: the model of its kind, which it aims and whose clips it plays. It stands
## where it is put, facing along its +Z, blocks whoever walks into it and stands in figures' way (Obstacles). It is
## one of her buildings (Layers.BUILDING_GROUP).
##
## It keeps a target, the nearest foe within `reach` that it _wants() and that its missile's arc reaches past the
## ground and whatever else stops missiles (Layers.stopping), turns its turret and tips its cradle to the arc that
## will carry a missile thrown at `speed` to where the foe will be, and once it bears plays Loose, shot after shot
## while it bears. As a Loose passes its marker `loose`, _loose() throws the missile, strayed off its aim by about
## `scatter`. A kind of tower extends this with its model, its missile's `speed` and arc, and those two functions,
## and dresses the model in the towers' livery and in what _own_looks() gives.
##
## The model (tools/tower/import_tower.gd) has the bones `turret`, turned about the upright, `cradle`, tipped
## about its left from the elevation it is made at, and `muzzle`, where missiles leave along its y; the clips
## Loose and Idle; and a mesh `missile`. The Style in use may bring its own scene of the kind, which has those
## too, on any rig. A model whose cradle takes the tip only as it shoots, as a trebuchet's arm swings through the
## lob and lies back cocked between throws, marks its Loose with `tips`, where the tip begins to come in,
## `tipped`, where all of it has, and `untipped`, where it has gone again; its cradle stays as made while Idle.

const TURRET := &"turret"
const CRADLE := &"cradle"
const MUZZLE := &"muzzle"
const MISSILE := "missile"
const LOOSE := &"Loose"
const IDLE := &"Idle"
const LOOSED := &"loose"
const TIP_MARKS: Array[StringName] = [&"tips", &"tipped", &"untipped"]
## Seconds between looks round for a nearer foe.
const LOOK_EVERY := 0.4
## Radians off its aim within which it shoots.
const BEARS := deg_to_rad(3.0)
## How quickly it takes up a target's change of pace, a second.
const HEED := 4.0
## Metres nearer another foe must be before it leaves the one it has.
const KEEPS := 2.0
## The straight pieces a missile's arc is tried in against the ground, and the share of the arc tried: short of
## the ground the foe stands on.
const ARC := 4
const SHORT := 0.9

@export var model: PackedScene
@export var side := &"knight"
## The nearest and the farthest it shoots, in metres along the ground.
@export var reach := Vector2(3.5, 30.0)
## Degrees below and above level its cradle tips.
@export var elevation := Vector2(-35.0, 35.0)
## Radians a second its turret turns and its cradle tips.
@export var turns := 2.8
@export var tips := 1.8
## Metres a second its missile leaves at, and whether by the high arc.
@export var speed := 34.0
@export var lofted := false
## Degrees a missile may stray from its aim.
@export var scatter := 0.7
## How fast its clips play: 1 shoots as fast as Loose is long.
@export var haste := 1.0
## Degrees its cradle kicks up at a shot, and the seconds the kick takes to die away.
@export var kick := 1.0
@export var settles := 0.12
## Its body, for blocking: an upright block this many metres either side of its middle, square to the way it
## faces, and this tall.
@export var span := 0.82
@export var tall := 2.5
## The foe it shoots at, a Health.
var target: Health

var _figure: Node3D
var _skel: Skeleton3D
var _clips: AnimationPlayer
var _bones := {}
var _rests := {}
var _axes := {}
var _yaw := 0.0
var _pitch := 0.0
var _made := 0.0  ## radians above level its muzzle points as the model is made
var _kicked := 0.0
var _look := 0.0
var _was := -1.0
var _stood := Vector3.ZERO
var _drift := Vector3.ZERO
var _bearing := false
var _tip_marks := PackedFloat32Array()  ## the seconds of Loose's TIP_MARKS, if it has them
var _body := StaticBody3D.new()
var _footprint: Footprint
var _sight := PhysicsRayQueryParameters3D.new()
## What every tower wears, by the names their builds give materials: the hall's crimson and brass on oiled oak.
static var _livery: Dictionary[String, Material] = {}
## What each kind wears of its own, by kind, as its _own_looks() gives it.
static var _own := {}


func _ready() -> void:
	add_to_group(Layers.CHARACTER_GROUP)
	_figure = Style.now().figure(model).instantiate()
	add_child(_figure)
	for v: VisualInstance3D in _figure.find_children("*", "VisualInstance3D", true, false):
		v.layers = Layers.CHARACTERS
	_skel = _figure.find_children("*", "Skeleton3D", true, false)[0]
	_clips = _figure.find_children("*", "AnimationPlayer", true, false)[0]
	_clips.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	_clips.play(IDLE)
	for bone: StringName in [TURRET, CRADLE, MUZZLE]:
		_bones[bone] = _skel.find_bone(bone)
		_rests[bone] = _skel.get_bone_rest(_bones[bone]).basis.get_rotation_quaternion()
	var stands := _skel.get_bone_global_rest(_bones[TURRET]).basis
	_axes[TURRET] = (stands.inverse() * Vector3.UP).normalized()
	_axes[CRADLE] = (_skel.get_bone_global_rest(_bones[CRADLE]).basis.inverse() * Vector3.RIGHT).normalized()
	_made = asin(clampf(_skel.get_bone_global_rest(_bones[MUZZLE]).basis.y.normalized().y, -1.0, 1.0))
	_pitch = clampf(_made, deg_to_rad(elevation.x), deg_to_rad(elevation.y))
	var loose := _clips.get_animation(LOOSE)
	if loose.has_marker(TIP_MARKS[0]):
		for mark in TIP_MARKS:
			_tip_marks.append(loose.get_marker_time(mark))
	_look = randf() * LOOK_EVERY
	_body.name = "Body"
	_body.collision_layer = Layers.SCENERY | Layers.CHARACTERS
	_body.collision_mask = 0
	var block := BoxShape3D.new()
	block.size = Vector3(span * 2.0, tall, span * 2.0)
	var shape := CollisionShape3D.new()
	shape.shape = block
	shape.position.y = tall * 0.5
	_body.add_child(shape)
	add_child(_body)
	_footprint = Footprint.box_of(self, Vector2.ONE * span)
	Obstacles.stand(self, [_footprint])
	_sight.collision_mask = Layers.SCENERY
	_dress()


func _enter_tree() -> void:
	add_to_group(Layers.BUILDING_GROUP)


## The place `clear` metres out from its body, as Layers.BUILDING_GROUP has it.
func approach(from: Vector3, clear: float) -> Vector3:
	return _footprint.toward(from, clear, global_position.y)


## The mesh of the missile its model brings.
func missile() -> Mesh:
	return (_figure.find_child(MISSILE, true, false) as MeshInstance3D).mesh


## Dresses the model in the towers' livery and in its kind's own looks, by name, and then as the Style in use has it.
func _dress() -> void:
	var kind := Style.kind(model)
	if not _own.has(kind):
		_own[kind] = _own_looks()
	if _livery.is_empty():
		_livery = {
			"wood": Looks.oiled_wood(Color(0.50, 0.335, 0.185), Color(0.29, 0.175, 0.09)),
			"wood_dark": Looks.oiled_wood(Color(0.20, 0.125, 0.07), Color(0.09, 0.055, 0.035)),
			"lacquer": Looks.lacquered_wood(Color(0.46, 0.065, 0.050), Color(0.33, 0.042, 0.038)),
			"brass": Looks.brass(Color(0.90, 0.70, 0.34)),
			"steel": Looks.steel(Color(0.70, 0.71, 0.74), Color(0.36, 0.36, 0.38)),
			"pennant": Looks.wool(Color(0.50, 0.06, 0.05), Color(0.38, 0.06, 0.05)),
		}
	var looks := _livery.merged(_own[kind])
	for mesh: MeshInstance3D in _figure.find_children("*", "MeshInstance3D", true, false):
		Looks.dress(mesh, looks)
	Style.now().dress(_figure, kind)


## The materials its kind wears besides the livery, by the names its build gives them.
func _own_looks() -> Dictionary[String, Material]:
	return {}


## Whether `foe` is worth a missile. A kind of tower may pass over foes already done for.
func _wants(_foe: Health) -> bool:
	return true


## Throws its missile from `from` at `velocity`, strayed already, meant for `foe`.
func _loose(_from: Vector3, _velocity: Vector3, _foe: Health) -> void:
	pass


func _process(dt: float) -> void:
	if not is_instance_valid(target) or not target.is_inside_tree():
		target = null
	_look -= dt
	if _look <= 0.0 or (target and not target.alive()):
		_look = LOOK_EVERY
		_choose_target()
	_bearing = false
	if target:
		_aim(dt)
	_kicked = maxf(_kicked - dt * kick / settles, 0.0)
	_play(dt)
	_skel.set_bone_pose_rotation(_bones[TURRET], _rests[TURRET] * Quaternion(_axes[TURRET], _yaw))
	var tip := (_made - _pitch) * _tipping()
	_skel.set_bone_pose_rotation(_bones[CRADLE], _rests[CRADLE] * Quaternion(_axes[CRADLE], tip - deg_to_rad(_kicked)))


## The share of its tip that its cradle takes now: all of it, unless Loose has TIP_MARKS.
func _tipping() -> float:
	if _tip_marks.is_empty():
		return 1.0
	if _clips.current_animation != LOOSE:
		return 0.0
	var now := _clips.current_animation_position
	return smoothstep(_tip_marks[0], _tip_marks[1], now) - smoothstep(_tip_marks[1], _tip_marks[2], now)


func _choose_target() -> void:
	var was := target
	var found := []
	for foe: Health in get_tree().get_nodes_in_group(Health.FIGHTERS):
		if foe.side == side or not foe.alive():
			continue
		var far := ((foe.figure().global_position - global_position) * Vector3(1, 0, 1)).length()
		if far > reach.x and far < reach.y and _wants(foe):
			found.append([far - (KEEPS if foe == was else 0.0), foe])
	found.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0])
	target = null
	for nearest: Array in found:
		if _reaches(nearest[1]):
			target = nearest[1]
			break
	if target and target != was:
		_stood = target.figure().global_position
		_drift = Vector3.ZERO


## Where a missile should strike `foe`.
func _mark(foe: Health) -> Vector3:
	return Hurtbox.mark_on(foe)


## Whether its cradle tips far enough for the arc to `foe`, and that arc meets nothing on the way that stops
## missiles.
func _reaches(foe: Health) -> bool:
	var from := _pivot()
	var to := _mark(foe)
	var velocity := Ballistics.launch(from, to, speed, lofted)
	var tipped := rad_to_deg(asin(clampf(velocity.y / speed, -1.0, 1.0)))
	if velocity == Vector3.ZERO or tipped < elevation.x or tipped > elevation.y:
		return false
	var takes := Ballistics.flight(from, to, velocity)
	var space := get_world_3d().direct_space_state
	_sight.exclude = []
	_sight.from = from
	for k in range(1, ARC + 1):
		var t := takes * SHORT * k / ARC
		_sight.to = from + velocity * t + Vector3.DOWN * 0.5 * Ballistics.GRAVITY * t * t
		if Layers.stopping(space, _sight):
			return false
		_sight.from = _sight.to
	return true


## Turns and tips toward the arc that reaches the target where it will be, and says whether it bears.
func _aim(dt: float) -> void:
	var stands := target.figure().global_position
	_drift = _drift.lerp((stands - _stood) / maxf(dt, 0.001), minf(HEED * dt, 1.0))
	_stood = stands
	var velocity := Ballistics.intercept(_pivot(), _mark(target), _drift, speed, lofted)
	if velocity == Vector3.ZERO:
		return
	var way := global_basis.inverse() * velocity.normalized()
	var yaw := atan2(way.x, way.z)
	var pitch := clampf(asin(clampf(way.y, -1.0, 1.0)), deg_to_rad(elevation.x), deg_to_rad(elevation.y))
	_yaw = rotate_toward(_yaw, yaw, turns * dt)
	_pitch = move_toward(_pitch, pitch, tips * dt)
	_bearing = absf(angle_difference(_yaw, yaw)) < BEARS and absf(_pitch - asin(clampf(way.y, -1.0, 1.0))) < BEARS


func _pivot() -> Vector3:
	return _skel.global_transform * _skel.get_bone_global_pose(_bones[CRADLE]).origin


## Plays Idle until it bears, then Loose over and over, and shoots as each passes its marker.
func _play(dt: float) -> void:
	var step := dt * haste
	if _clips.current_animation != LOOSE:
		if not _bearing:
			_clips.advance(step)
			return
		_begin()
	var clip := _clips.get_animation(LOOSE)
	var over := _clips.current_animation_position + step - clip.length
	if over >= 0.0:
		step = over
		if not _bearing:
			_clips.play(IDLE)
			_clips.advance(step)
			return
		# the next shot begins where this one ran over, so shots keep their beat
		_begin()
	var mark := clip.get_marker_time(LOOSED) if clip.has_marker(LOOSED) else 0.0
	var now := _clips.current_animation_position + step
	if _was < mark and now >= mark and target:
		_shoot()
	_was = now
	_clips.advance(step)


func _begin() -> void:
	_clips.play(LOOSE)
	_clips.seek(0.0, true)
	_was = -1.0


func _shoot() -> void:
	var muzzle := _skel.global_transform * _skel.get_bone_global_pose(_bones[MUZZLE])
	var velocity := Ballistics.intercept(muzzle.origin, _mark(target), _drift, speed, lofted)
	if velocity == Vector3.ZERO:
		velocity = muzzle.basis.y.normalized() * speed
	_kicked = kick
	_loose(muzzle.origin, Ballistics.stray(velocity, deg_to_rad(scatter) * 0.5), target)
