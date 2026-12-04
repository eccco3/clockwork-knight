class_name Works
extends Node3D
## What the buildings that clockwork Workers work share: a lumberyard (scripts/lumberyard.gd) and a mine
## (scripts/mine.gd), each built from the build menu on a resource node, its parent, out of the parts of one model.
## It rises out of the ground, the knight stepping out of its way (Player.make_way), and sends out its workers one by
## one, the first FIRST seconds after it is built and each next COMES later, springing up to full size as they come.
## It keeps each one's job, and shows the scene's Stock of what it yields as a pile, a tier for every so many.
##
## Its workers stand on its ground(), head where toward() says, and steer round its obstacles(), worked out once a
## frame from what _rounds() gives. It is one of her buildings (Layers.BUILDING_GROUP), whose walls approach() finds.

const FIRST := 1.8
const COMES := 1.0
## The share of its size a worker comes out at, and the seconds it takes to spring up to full size.
const SPROUTS := 0.2
const SPRINGS := 0.45

## Each worker's job, by worker: a Dictionary whose `kind` says what it is doing.
var _jobs := {}
## Seconds since it was built.
var _t := 0.0
var _stock: Stock
var _obstacles: Array[Vector3] = []
var _obstacles_at := -1


## A mesh of `model`'s part `named`, shown.
static func shown(model: Node, named: String) -> MeshInstance3D:
	var mesh := MeshInstance3D.new()
	mesh.name = named.capitalize()
	mesh.mesh = (model.find_child(named) as MeshInstance3D).mesh
	return mesh


## What the model's part `named` says of itself in its extras.
static func extras(model: Node, named: String) -> Dictionary:
	return (model.find_child(named) as Node).get_meta(&"extras", {})


## The extra `named` among `given` as a Vector3, or zero.
static func vector(given: Dictionary, named: String) -> Vector3:
	var three: Array = given.get(named, [0.0, 0.0, 0.0])
	return Vector3(three[0], three[1], three[2])


## A solid box `half` its size either way, its middle `middle` up, in `parent`, that the knight and the grinners walk
## round and missiles strike.
static func solid(parent: Node3D, half: Vector3, middle: float) -> void:
	var body := StaticBody3D.new()
	body.collision_layer = Layers.SCENERY | Layers.CHARACTERS
	body.collision_mask = 0
	var box := BoxShape3D.new()
	box.size = half * 2.0
	var shape := CollisionShape3D.new()
	shape.shape = box
	shape.position.y = middle
	body.add_child(shape)
	parent.add_child(body)


## The nearest place to `from`, in the world, on the ground `clear` metres out from the walls of a block `half` its
## width and depth either way of `holder`'s middle, or within them if `clear` is negative.
static func beside(holder: Node3D, half: Vector2, from: Vector3, clear: float) -> Vector3:
	var here := holder.to_local(from)
	var edge := half + Vector2.ONE * clear
	var at := Vector2(clampf(here.x, -edge.x, edge.x), clampf(here.z, -edge.y, edge.y))
	var short := edge - at.abs()
	if minf(short.x, short.y) > 0.0:
		if short.x < short.y:
			at.x = edge.x if here.x >= 0.0 else -edge.x
		else:
			at.y = edge.y if here.z >= 0.0 else -edge.y
	return holder.to_global(Vector3(at.x, 0.0, at.y))


func _enter_tree() -> void:
	add_to_group(Layers.BUILDING_GROUP)


## The nearest place to `from` `clear` metres out from its walls, as Layers.BUILDING_GROUP has it.
func approach(_from: Vector3, _clear: float) -> Vector3:
	return global_position


## The ground's height under `at`, as its node's.
func ground(at: Vector3) -> float:
	return (get_parent() as ResourceNode).ground(at)


## Where a worker at `here` bound for `to` heads: straight there, unless the building says otherwise.
func toward(_here: Vector3, to: Vector3) -> Vector3:
	return to


## Round obstacles for its workers to steer by, each (x, z, radius) in the world, as _rounds() gives them.
func obstacles() -> Array[Vector3]:
	if _obstacles_at != Engine.get_process_frames():
		_obstacles_at = Engine.get_process_frames()
		_obstacles = _rounds()
	return _obstacles


## What its workers steer round, worked out afresh.
func _rounds() -> Array[Vector3]:
	return []


## How many of its `count` workers should be out by now.
func _due(count: int) -> int:
	return 0 if _t < FIRST else mini(count, 1 + int((_t - FIRST) / COMES))


## Stands `worker`, just made, at `at` facing along `front`, springing up to full size.
func _spring(worker: Worker, at: Vector3, front: Vector3) -> void:
	worker.global_position = at
	worker.rotation.y = atan2(front.x, front.z)
	worker.scale = Vector3.ONE * SPROUTS
	create_tween().tween_property(worker, ^"scale", Vector3.ONE, SPRINGS).set_trans(Tween.TRANS_BACK).set_ease(
			Tween.EASE_OUT)


## Whether `worker` should be found work this frame of `dt`: it has no job, or it rests, even on its way to where it
## rests, and a half second has just struck.
func _seeks_work(worker: Worker, dt: float) -> bool:
	var job: Dictionary = _jobs.get(worker, {})
	return job.is_empty() or job[&"kind"] == &"rest" and int(_t * 2.0) != int((_t - dt) * 2.0)


## Takes the scene's Stock and shows how much of `kind` it holds in `pile`, as many of its tiers from the bottom as
## that fills at `per_tier` a tier, as it changes.
func _show_stock(pile: Array, kind: StringName, per_tier: int) -> void:
	_stock = Stock.of(self)
	var stack := func() -> void:
		var tiers := ceili(float(_stock.count(kind)) / per_tier)
		for k in pile.size():
			pile[k].visible = k < tiers
	_stock.changed.connect(func(_kind: StringName, _count: int) -> void: stack.call())
	stack.call()


## The knight's round in her workers' way, if she is in the scene.
func _hero_round() -> Array[Vector3]:
	var hero := Player.of(self)
	if not hero:
		return []
	return [Vector3(hero.global_position.x, hero.global_position.z, Player.ROOM)]
