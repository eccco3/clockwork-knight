class_name Camp
extends Node3D
## A camp of enemies: no more than a group of them standing round a `chest` (scripts/chest.gd) at its middle, its
## front to the camp's +Z. Its members, taken in by enlist(), rest about it, milling within ROAM of its middle
## (Enemy.rest()), until it wakes: when the hero comes within `wake` metres of its middle, or a blow lands on any of
## them, felling it or not. Then all of them come for her (Enemy.wake()), and it stays awake. Its chest stays locked
## while any of them stands.
##
## It stands where it is put and joins GROUP. Whatever lays the ground leaves bare() bare of grass: dev/siege.gd
## passes it to Outdoors.clearings.

signal woke

const GROUP := &"camps"
## Metres about its middle left bare of grass, under its chest.
const BARE := 1.2
## How far from its middle its members mill, and from where its members stand at first to where they mill.
const ROAM := 3.6
const SPREAD := Vector2(1.7, 3.6)
## Seconds between looks for the hero.
const LOOK_EVERY := 0.25

@export var wake := 14.4
var awake := false
var chest := Chest.new()

var _members: Array[Enemy] = []
var _look := 0.0
var _rng := RandomNumberGenerator.new()


func _init() -> void:
	chest.name = "Chest"
	add_child(chest)


func _ready() -> void:
	add_to_group(GROUP)
	_rng.seed = hash(position)


## The round to leave bare of grass about where it stands in its parent, as Outdoors.clearing() has it: under its
## chest.
func bare() -> Array[Vector3]:
	return [Outdoors.clearing(position, BARE, 0.0, 1.0)]


## Where its k-th of `count` members first stands, about its middle in its parent: evenly over a ring round the
## chest, in golden-angle turns.
func spot(k: int, count: int) -> Vector3:
	var r := sqrt(lerpf(SPREAD.x * SPREAD.x, SPREAD.y * SPREAD.y, (k + 0.5) / count))
	var a := k * PI * (3.0 - sqrt(5.0)) + _rng.randf_range(-0.3, 0.3)
	return position + Vector3(sin(a), 0.0, cos(a)) * r


## Takes `g`, standing in the world, in as a member: it rests about the camp, or comes for her if the camp is awake.
func enlist(g: Enemy) -> void:
	_members.append(g)
	g.health.hurt.connect(_on_member_hurt)
	g.health.died.connect(_on_member_died)
	chest.locked = true
	if awake:
		g.wake()
	else:
		g.rest(global_position, ROAM)


## Lets its members go, as freed or taken over by something else; it stays as it is, empty, its chest unlocked.
func disband() -> void:
	for g in _members:
		if is_instance_valid(g):
			g.health.hurt.disconnect(_on_member_hurt)
			g.health.died.disconnect(_on_member_died)
	_members.clear()
	chest.locked = false


func members() -> Array[Enemy]:
	return _members


## Wakes it, sending every member for her.
func rouse() -> void:
	if awake:
		return
	awake = true
	set_process(false)
	for g in _members:
		if is_instance_valid(g) and g.health.alive():
			g.wake()
	woke.emit()


func _process(dt: float) -> void:
	_look -= dt
	if _look > 0.0:
		return
	_look = LOOK_EVERY
	var hero := Player.of(self)
	if hero and (hero.global_position - global_position).length() < wake:
		rouse()


func _on_member_hurt(_hit: Hit) -> void:
	rouse()


func _on_member_died(_hit: Hit) -> void:
	rouse()
	chest.locked = _members.any(func(g: Enemy) -> bool: return is_instance_valid(g) and g.health.alive())
