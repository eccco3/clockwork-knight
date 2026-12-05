class_name Enemy
extends Node3D
## An enemy: the model of its kind, whose own AnimationTree (built by tools/grinner/import_grinner.gd) blends its
## idle into its gait and plays its moves, and the travelling that their root motion does. Each kind extends this,
## says in its _init() how big and how tough it is and what attacks it makes, and lands their blows its own way
## (_land_blows): scripts/grinner.gd's claws and teeth, scripts/snake.gd's needles.
##
## An attack winds up first. flinch() cuts into whatever it is doing, unless it is shrugging blows off, as
## shrugging() says. striking() is true while an attack's hit window is open. die() cuts into anything and stays
## down.
##
## It fights `target`, by default the nearest foe within `sight`: it closes on it, round whatever stands between
## (Obstacles.way), until it is well within the reach of its attacks from close up, starts whichever attack is ready,
## in reach and faced, if its kind lets it (_may_start: else it comes on), each ready again a while after it ends,
## and never waits its turn behind other enemies. A blow makes it flinch, or, while it shrugs blows off or flinches
## already, only jolts its `jolted` bones. It keeps clear of other figures' bodies and stands on the ground beneath
## it. Once it lies dead and still it stops altogether. While resting, as a camp's members do (scripts/camp.gd), it
## seeks no foe but ambles about its home, round what stands there, and stands about there, until woken.
##
## While `raiding`, as a pit's grinners do (scripts/grinner_pit.gd), with no foe it falls on her buildings
## (Layers.BUILDING_GROUP): the one it has, or the nearest within `sight`, or else the clockwork core, which it makes
## for. It attacks a building's wall where it comes at it (approach) as it would a foe standing WALL beyond it, and
## keeps at it while no foe comes in sight, for none can yet be harmed. climb_out() has it climb out of the ground
## where it stands first.
##
## The Style in use may bring its own scene of the kind, on any rig. This script asks of it the AnimationTree
## described above with its clips' markers and root motion, and one Skeleton3D; where its bones are not the
## kind's own, the scene's root says so in metadata: `flesh` and `jolted`, as the kind's own say them, and
## `aimed`, the bone that missiles aim at (Hurtbox.mark).

const GAIT := &"parameters/Gait/blend_position"
const PLAYBACK := &"parameters/playback"
## The markers on its moves' clips: their hit window is open from HIT until RECOVER, and they shrug blows off
## from SHRUG until HEED, or until their end if they have no HEED.
const HIT := &"hit"
const RECOVER := &"recover"
const SHRUG := &"shrug"
const HEED := &"heed"

const SIDE := &"grinners"
const SIGHT := 18.0
## Seconds between looks round for a nearer foe.
const LOOK_EVERY := 0.5
## It closes in until its target is STAND_IN metres inside the reach of its attacks from close up, and stands its
## ground until the target is out of that reach.
const STAND_IN := 0.2
## How far off its target it may start an attack.
const FACING := 0.5
## Seconds after any attack before it starts the next.
const BREATHER := Vector2(0.35, 0.8)
## How it jolts when a blow does not make it flinch: radians a second a blow throws it, how stiffly it springs
## back and how soon it settles.
const JOLT := 5.5
const JOLT_SPRING := 180.0
const JOLT_DAMPING := 13.0
## Seconds a blow's shove lasts.
const SHOVE_TIME := 0.2
## Resting, it ambles at this share of its gait to a spot about its home, then stands there facing home for
## MILL_STANDS seconds, giving up on a spot it has not reached in MILL_GIVES_UP seconds.
const MILL_GAIT := 0.45
const MILL_STANDS := Vector2(3.0, 10.0)
const MILL_GIVES_UP := 6.0
## Metres beyond a building's wall that it reckons its reach to, as it reckons a foe's to her middle.
const WALL := 0.3
## Its kind's clip of climbing out of a pit's shaft (climb_out), and the marker on it by which it is up on the rim.
const CLIMB := &"Climb"
const OUT := &"out"
## Fallen, one of a crowd lies LIES seconds, then sinks SINK metres out of sight in SINKS seconds (bury).
const LIES := 5.0
const SINKS := 3.0
const SINK := 1.4

## Its kind's scene.
@export var model: PackedScene
## 0 stands idle, 1 goes at full pace.
@export_range(0.0, 1.0) var gait := 0.0:
	set(value):
		gait = value
		if _tree:
			_tree[GAIT] = gait
## How far off it sees foes. dev/siege.gd's waddlers, once awake, see the knight from across the land.
@export var sight := SIGHT
## While true it seeks no foe but mills about its home, as rest() has it, until wake().
var resting := false
## Whom it fights, a foe's Health. When it has none or that one dies, it takes the nearest foe within `sight`.
var target: Health
## Whether it falls on her buildings while it has no foe, and the building it falls on or makes for.
var raiding := false
var raided: Node3D
var health := Health.new()

## Each kind's own, set in its _init(): the harm it takes before it dies; its body, for blocking others and for
## taking blows, an upright capsule `girth` round and `tall` high, its Hurtbox `wider` still; radians a second it
## turns at its full pace, and the share of that it turns at standing; and radians a second it turns, as it falls,
## to face the blow that felled it.
var toughness := 30.0
var girth := 0.3
var tall := 1.25
var wider := 0.05
var turning := 2.2
var turning_standing := 0.35
var fall_turn := 12.0
## Each attack by move: from reach.x to reach.y metres away (centre to centre) it may start it, and again `rest`
## seconds (give or take a fifth) after it ends. While it winds up it turns after its target at `track` radians a
## second. A leap is stretched or shrunk to end `lands` metres short of where its target stands as it leaves the
## ground; 0 keeps the clip's own travel. Whatever else its blows need, the kind adds.
var attacks := {}
## The share of a jolt each bone takes, and its flesh for the missiles that lodge in it (Hurtbox.flesh): how far
## it runs along each bone, and its radius.
var jolted := {}
var flesh := {}

var _figure: Node3D
var _tree: AnimationTree
var _clips: AnimationPlayer
var _playback: AnimationNodeStateMachinePlayback
var _skel: Skeleton3D
var _cadence := Cadence.new()
var _body := AnimatableBody3D.new()
var _rng := RandomNumberGenerator.new()
var _clock := 0.0
var _look := 0.0
var _ready_at := {}
var _next_attack := 0.0
var _near := 0.0
var _warp := 1.0
var _stop := 0.0
var _shove := Vector3.ZERO
var _shove_t := 0.0
var _fall_yaw := NAN
var _jolt := Vector2.ZERO
var _jolt_rate := Vector2.ZERO
var _box: Hurtbox
var _clear := PhysicsShapeQueryParameters3D.new()
var _ground := PhysicsRayQueryParameters3D.new()
var _obstacles: Obstacles
var _course := Obstacles.Course.new()
## The ground's normal beneath it.
var _floor := Vector3.UP
var _home := Vector3.ZERO
var _roam := 0.0
var _mill_to := Vector3.INF
var _mill_left := 0.0
var _climbing := false


func _ready() -> void:
	add_to_group(Layers.CHARACTER_GROUP)
	_figure = Style.now().figure(model).instantiate()
	add_child(_figure)
	jolted = _figure.get_meta(&"jolted", jolted)
	for v: VisualInstance3D in _figure.find_children("*", "VisualInstance3D", true, false):
		v.layers = Layers.CHARACTERS
	_tree = _figure.get_node("AnimationTree")
	_tree.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	_clips = _tree.get_node(_tree.anim_player)
	_playback = _tree[PLAYBACK]
	_tree[GAIT] = gait
	_skel = _figure.find_children("*", "Skeleton3D", true, false)[0]
	for attack: StringName in attacks:
		if _clips.has_animation(attack) and attacks[attack].reach.x == 0.0:
			_near = maxf(_near, attacks[attack].reach.y)
	health.name = "Health"
	health.most = toughness
	health.side = SIDE
	add_child(health)
	health.hurt.connect(_on_hurt)
	health.died.connect(_on_died)
	_box = Hurtbox.new(health, girth + wider, tall)
	_box.flesh(_skel, _figure.get_meta(&"flesh", flesh))
	if _figure.has_meta(&"aimed"):
		_box.aim(_figure.get_meta(&"aimed"))
	add_child(_box)
	_body.name = "Body"
	_body.sync_to_physics = false
	_body.collision_layer = Layers.CHARACTERS
	_body.collision_mask = 0
	var capsule := CapsuleShape3D.new()
	capsule.radius = girth
	capsule.height = tall
	var shape := CollisionShape3D.new()
	shape.shape = capsule
	shape.position.y = tall * 0.5
	_body.add_child(shape)
	add_child(_body)
	var ball := SphereShape3D.new()
	ball.radius = girth
	_clear.shape = ball
	_clear.collision_mask = Layers.CHARACTERS
	_clear.exclude = [_body.get_rid()]
	_ground.collision_mask = Layers.SCENERY
	_obstacles = Obstacles.of(self)
	_rng.seed = hash(global_position)
	_look = _rng.randf() * LOOK_EVERY
	Style.now().dress(_figure, Style.kind(model))


## Thinks, animates and travels at its Cadence. Far away or out of view it steps every few frames, and a move
## asked for there begins up to three frames late. A blow landing on it or by it holds it still a moment.
func _process(dt: float) -> void:
	if _stop > 0.0:
		_stop -= dt
		return
	var step := _cadence.step(self, dt)
	if step <= 0.0:
		return
	_clock += step
	if _climbing:
		_climbed()
	if not health.alive():
		if not is_nan(_fall_yaw):
			rotation.y = rotate_toward(rotation.y, _fall_yaw, fall_turn * step)
	elif resting:
		_mill(step)
	else:
		_fight(step)
	_tree.advance(step)
	_travel(step)
	_jolt_body(step)
	_land_blows()
	if _lies_still():
		set_process(false)


## Puts it away for a crowd that reuses its figures, fallen or not yet fought: hidden and still, counted as dead
## and out of the fighters, with no body or hurtbox to meet and no arrows lodged in it, until revive().
func lay_by() -> void:
	visible = false
	set_process(false)
	health.left = 0.0
	health.remove_from_group(Health.FIGHTERS)
	_body.collision_layer = 0
	_box.collision_layer = 0
	var arrows := get_tree().get_first_node_in_group(Arrows.GROUP) as Arrows
	if arrows:
		arrows.let_go(health)


## Stands it up again where it is put, as a new one would stand there: whole, idle at the start of its gait with
## every attack ready, choosing its target afresh, with nothing owed of a pause, shove, jolt, fall or Cadence step.
func revive() -> void:
	health.left = health.most
	health.dodging = false
	health.add_to_group(Health.FIGHTERS)
	target = null
	_cadence.rest()
	_rng.seed = hash(global_position)
	_clock = 0.0
	_look = _rng.randf() * LOOK_EVERY
	_ready_at.clear()
	_next_attack = 0.0
	_warp = 1.0
	_stop = 0.0
	_shove = Vector3.ZERO
	_shove_t = 0.0
	_fall_yaw = NAN
	_jolt = Vector2.ZERO
	_jolt_rate = Vector2.ZERO
	resting = false
	raided = null
	_climbing = false
	_body.collision_layer = Layers.CHARACTERS
	_box.collision_layer = Layers.HURTBOXES
	gait = 0.0
	_playback.start(&"Gait")
	_tree.advance(0.0)
	visible = true
	set_process(true)


## Rests it about `home`, in the world, milling within `roam` metres of it and seeking no foe, until wake().
func rest(home: Vector3, roam: float) -> void:
	resting = true
	target = null
	_home = home
	_roam = roam
	_mill_to = Vector3.INF
	_mill_left = _rng.randf_range(0.0, MILL_STANDS.y)


## Ends its rest: it looks for a foe at once.
func wake() -> void:
	resting = false
	_look = 0.0


## Has it climb out of the ground where it stands, if its kind has the clip for it (CLIMB): out of the fighters, with
## no body or hurtbox to meet, until it is up on the rim.
func climb_out() -> void:
	if not _clips.has_animation(CLIMB):
		return
	_climbing = true
	health.remove_from_group(Health.FIGHTERS)
	_body.collision_layer = 0
	_box.collision_layer = 0
	_playback.start(CLIMB)
	_tree.advance(0.0)


## Has it, fallen, lie LIES seconds, sink SINK metres out of sight in SINKS seconds and be laid by, then calls
## `then`, if given.
func bury(then := Callable()) -> void:
	var rest := create_tween()
	rest.tween_interval(LIES)
	rest.tween_callback(set_process.bind(false))
	rest.tween_property(self, "position:y", -SINK, SINKS).as_relative()
	rest.tween_callback(lay_by)
	if then.is_valid():
		rest.tween_callback(then)


## Ends its climb once it is up on the rim, past the clip's OUT, or the climb is over.
func _climbed() -> void:
	if move() == CLIMB and not _within(OUT, &""):
		return
	_climbing = false
	health.add_to_group(Health.FIGHTERS)
	_body.collision_layer = Layers.CHARACTERS
	_box.collision_layer = Layers.HURTBOXES


func flinch() -> void:
	if _flinches():
		_playback.travel(&"Flinch")


func die() -> void:
	_playback.travel(&"Death")


## Whether it is dead, its fall played out and every shove and jolt spent.
func _lies_still() -> bool:
	return not health.alive() and move() == &"Death" and _shove_t <= 0.0 and _jolt == Vector2.ZERO \
		and _playback.get_current_play_position() >= _playback.get_current_length()


## The move being played, or &"Gait" while it stands or goes.
func move() -> StringName:
	return _playback.get_current_node()


## True from the start of an attack until its first marker.
func winding_up() -> bool:
	if not _clips.has_animation(move()):
		return false
	var clip := _clips.get_animation(move())
	return clip.get_marker_names().size() > 0 and clip.get_prev_marker(_playback.get_current_play_position()) == &""


## True while the hit window of an attack is open.
func striking() -> bool:
	return _within(HIT, RECOVER)


## True while a move shrugs blows off, taking them with only a jolt.
func shrugging() -> bool:
	return _within(SHRUG, HEED)


## Whether flinch() would cut in: not while it shrugs blows off, flinches already or lies dead.
func _flinches() -> bool:
	return not shrugging() and move() != &"Flinch" and move() != &"Death"


## True once the current move has passed its marker `opens`, until it passes `closes` or, without one, ends. A move
## fading back into the gait at its end is still the current move here.
func _within(opens: StringName, closes: StringName) -> bool:
	var playing := move()
	var now := _playback.get_current_play_position()
	if playing == &"Gait" and _playback.get_fading_from_node() != &"":
		playing = _playback.get_fading_from_node()
		now = _playback.get_fading_from_play_position()
	if not _clips.has_animation(playing):
		return false
	var clip := _clips.get_animation(playing)
	return clip.has_marker(opens) and now >= clip.get_marker_time(opens) \
		and (not clip.has_marker(closes) or now < clip.get_marker_time(closes))


## One step of fighting: keeps a target, closes on it and starts an attack when one is ready, in reach and faced,
## and while winding up turns after the target and aims its leap.
func _fight(step: float) -> void:
	_look -= step
	if _look <= 0.0 or (target and not target.alive()):
		_look = LOOK_EVERY
		_choose_target()
		if raiding and not target:
			_choose_raided()
	var to := Vector3.ZERO
	if target:
		to = (target.figure().global_position - global_position) * Vector3(1, 0, 1)
	elif raiding and is_instance_valid(raided):
		to = (raided.approach(global_position, -WALL) - global_position) * Vector3(1, 0, 1)
	var now := move()
	if now == &"Gait":
		_close_on(to, step)
	elif attacks.has(now) and winding_up() and to != Vector3.ZERO:
		var attack: Dictionary = attacks[now]
		_turn(to, attack.track, step)
		if attack.lands > 0.0:
			_warp = clampf((to.length() - attack.lands) / _travelled(now), 0.5, 1.25)


## One step of milling about its home: it stands a while turned to home, ambles to another spot within its roam,
## and stands again.
func _mill(step: float) -> void:
	_mill_left -= step
	if _mill_to == Vector3.INF:
		gait = move_toward(gait, 0.0, step * 2.0)
		var home := (_home - global_position) * Vector3(1, 0, 1)
		if home.length() > 0.5:
			_turn(home, turning * 0.3, step)
		if _mill_left <= 0.0:
			var a := _rng.randf() * TAU
			_mill_to = _home + Vector3(sin(a), 0.0, cos(a)) * _roam * sqrt(_rng.randf_range(0.25, 1.0))
			_mill_left = MILL_GIVES_UP
		return
	var to := (_mill_to - global_position) * Vector3(1, 0, 1)
	if to.length() < 0.45 or _mill_left <= 0.0:
		_mill_to = Vector3.INF
		_mill_left = _rng.randf_range(MILL_STANDS.x, MILL_STANDS.y)
		return
	gait = move_toward(gait, MILL_GAIT, step * 2.0)
	_turn(_heading(to, step), _turn_rate(), step)


func _choose_target() -> void:
	if target and target.alive() and global_position.distance_to(target.figure().global_position) < sight * 1.5:
		return
	target = null
	var nearest := sight
	for other: Health in get_tree().get_nodes_in_group(Health.FIGHTERS):
		var far := global_position.distance_to(other.figure().global_position)
		if other.alive() and health.foe(other) and far < nearest:
			nearest = far
			target = other


## Keeps the building it falls on; else takes the nearest of her buildings within `sight`, by its walls, or else
## the clockwork core.
func _choose_raided() -> void:
	var core := ClockworkCore.of(self)
	if is_instance_valid(raided) and raided.is_inside_tree() and raided != core:
		return
	raided = core
	var nearest := sight
	for building: Node3D in get_tree().get_nodes_in_group(Layers.BUILDING_GROUP):
		var far := global_position.distance_to(building.approach(global_position, 0.0))
		if building != core and far < nearest:
			nearest = far
			raided = building


## Goes at the target until it is well within reach, and starts whichever attack is ready, in reach and faced, if
## _may_start() lets it: else it comes on.
func _close_on(to: Vector3, step: float) -> void:
	if to == Vector3.ZERO:
		gait = move_toward(gait, 0.0, step * 2.0)
		return
	var far := to.length()
	var off := absf(angle_difference(rotation.y, atan2(to.x, to.z)))
	var held := false
	for attack: StringName in attacks:
		var reach: Vector2 = attacks[attack].reach
		if _clips.has_animation(attack) and far >= reach.x and far <= reach.y and off < FACING \
				and _clock >= _ready_at.get(attack, 0.0) and _clock >= _next_attack:
			if _may_start(attack):
				_begin(attack)
				return
			held = true
	var going := held or far > _near - (STAND_IN if gait >= 0.5 else 0.0)
	gait = move_toward(gait, 1.0 if going else 0.0, step * 2.5)
	_turn(_heading(to, step), _turn_rate(), step)


## The way it heads for a place `to` away along the ground, `step` seconds since it last asked: straight there, or
## round what stands between.
func _heading(to: Vector3, step: float) -> Vector3:
	var heads := _obstacles.follow(_course, global_position, global_position + to, girth, step)
	return (heads - global_position) * Vector3(1, 0, 1)


## Whether an attack ready, in reach and faced may start now: any, unless the kind asks more.
func _may_start(_attack: StringName) -> bool:
	return true


func _begin(attack: StringName) -> void:
	_playback.travel(attack)
	var takes := _clips.get_animation(attack).length
	_ready_at[attack] = _clock + takes + attacks[attack].rest * _rng.randf_range(0.8, 1.2)
	_next_attack = _clock + takes + _rng.randf_range(BREATHER.x, BREATHER.y)
	_warp = 1.0
	gait = 0.0


func _turn(to: Vector3, rate: float, step: float) -> void:
	rotation.y = rotate_toward(rotation.y, atan2(to.x, to.z), rate * step)


## Radians a second it turns at its gait.
func _turn_rate() -> float:
	return turning * lerpf(turning_standing, 1.0, gait)


## How far a move's root travels from its start to its end.
func _travelled(clip_name: StringName) -> float:
	var clip := _clips.get_animation(clip_name)
	for t in clip.get_track_count():
		if clip.track_get_type(t) == Animation.TYPE_POSITION_3D and clip.track_get_path(t).get_concatenated_subnames() == "root":
			return maxf(clip.position_track_interpolate(t, clip.length).distance_to(clip.position_track_interpolate(t, 0.0)), 0.1)
	return 1.0


## Travels by the root motion of what it plays, its leap stretched to land where it aimed, and by any shove; then
## steps out of other figures' bodies and stands on the ground.
func _travel(step: float) -> void:
	var travel := global_basis * _tree.get_root_motion_position()
	if attacks.get(move(), {}).get("lands", 0.0) > 0.0:
		travel *= _warp
	_shove_t = maxf(_shove_t - step, 0.0)
	global_position += travel + _shove * (_shove_t / SHOVE_TIME) * step
	if health.alive() and not _climbing:
		_keep_clear()
	_stand()


## Steps half way out of any other figure's body it has come into, so that crowds ease apart.
func _keep_clear() -> void:
	_clear.transform = Transform3D(Basis.IDENTITY, global_position + Vector3.UP * tall * 0.5)
	var pairs := get_world_3d().direct_space_state.collide_shape(_clear, 8)
	var out := Vector3.ZERO
	for i in range(0, pairs.size(), 2):
		out += (pairs[i + 1] - pairs[i]) * Vector3(1, 0, 1)
	global_position += out * 0.5


func _stand() -> void:
	_ground.from = global_position + Vector3.UP
	_ground.to = global_position + Vector3.DOWN * 2.0
	var found := get_world_3d().direct_space_state.intersect_ray(_ground)
	if found:
		global_position.y = found.position.y
		_floor = found.normal


## Lands the current attack's blows, as the kind does.
func _land_blows() -> void:
	pass


## Where its bone `bone` is now, in the world.
func _bone_at(bone: int) -> Vector3:
	return _skel.global_transform * _skel.get_bone_global_pose(bone).origin


func _on_hurt(hit: Hit) -> void:
	_take(hit, 1.0)
	if _flinches():
		flinch()
	else:
		var way := global_basis.inverse() * hit.way
		_jolt_rate += Vector2(way.x, way.z).normalized() * JOLT


func _on_died(hit: Hit) -> void:
	_take(hit, 1.6)
	_stop *= 1.5
	var toward_striker := -hit.way
	_fall_yaw = atan2(toward_striker.x, toward_striker.z)
	_body.collision_layer = 0
	gait = 0.0
	die()


func _take(hit: Hit, bleeds: float) -> void:
	_stop = hit.stop
	_shove = hit.way * hit.shove * 2.0 / SHOVE_TIME
	_shove_t = SHOVE_TIME
	Burst.ichor(get_parent(), hit.at, hit.way, bleeds)


## Springs the jolted bones back from a jolt, bending them by what is left of the jolt on top of the clip's pose.
func _jolt_body(step: float) -> void:
	if _jolt == Vector2.ZERO and _jolt_rate == Vector2.ZERO:
		return
	var left := step
	while left > 0.0:
		var dt := minf(left, 1.0 / 120.0)
		_jolt_rate += (-JOLT_SPRING * _jolt - JOLT_DAMPING * _jolt_rate) * dt
		_jolt += _jolt_rate * dt
		left -= dt
	if _jolt.length() < 0.002 and _jolt_rate.length() < 0.02:
		_jolt = Vector2.ZERO
		_jolt_rate = Vector2.ZERO
		return
	var axis := Vector3.UP.cross(Vector3(_jolt.x, 0.0, _jolt.y)).normalized()
	for bone_name: StringName in jolted:
		var bone := _skel.find_bone(bone_name)
		var turn := Quaternion(_skel.get_bone_global_pose(bone).basis.get_rotation_quaternion().inverse() * axis,
			_jolt.length() * jolted[bone_name])
		_skel.set_bone_pose_rotation(bone, _skel.get_bone_pose_rotation(bone) * turn)
