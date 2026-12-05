extends Node
## Dev check (not used at runtime):  godot --headless --fixed-fps 60 --path . res://dev/works_check.tscn -- minutes=10
## Builds both lumberyards and the mine in the siege (dev/siege.tscn), without its grinners, and lets the workers work
## `minutes` minutes (5 by default), the knight standing at her start. Every minute, and at the end, it prints the
## lumber and metal yielded, and how often the workers brushed something: each time a worker's body comes into
## another's, counted by what it met, on its way, arriving where it was bound or standing at its work, and per minute
## of its works' workers' walking.

const MINUTES := 5.0
const APART := 0.5
const ARRIVING := 0.6

var _siege: Siege
var _minutes := MINUTES
var _probe := PhysicsShapeQueryParameters3D.new()
var _workers: Array[Worker] = []
var _touching := {}  ## for each worker, the bodies it is in
var _brushes := {}  ## by "<works> walking|standing <what>": how many times
var _walked := {}  ## seconds walking, by works
var _start := {}  ## the stock at the start, by kind


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("minutes="):
			_minutes = float(a.substr(8))
	_siege = (load("res://dev/siege.tscn") as PackedScene).instantiate()
	add_child(_siege)
	for pit in get_tree().get_nodes_in_group(GrinnerPit.GROUP):
		pit.process_mode = Node.PROCESS_MODE_DISABLED
	_siege.spawn("0")
	_siege.lumberyard("1")
	_siege.lumberyard("2")
	_siege.mine()
	var stock := Stock.of(_siege)
	for kind: StringName in [Stock.LUMBER, Stock.METAL]:
		_start[kind] = stock.count(kind)
	var capsule := CapsuleShape3D.new()
	capsule.radius = Worker.BODY.x
	capsule.height = Worker.BODY.y
	_probe.shape = capsule
	_probe.collision_mask = Layers.CHARACTERS
	_run()


func _run() -> void:
	var t := 0.0
	var minute := 0
	while t < _minutes * 60.0:
		await get_tree().physics_frame
		var dt := get_physics_process_delta_time()
		t += dt
		if Engine.get_physics_frames() % 60 == 0:
			_workers.assign(_siege.find_children("*", "Node3D", true, false).filter(func(n: Node) -> bool:
				return n is Worker))
		for worker in _workers:
			_brush(worker, dt)
		if int(t / 60.0) > minute:
			minute = int(t / 60.0)
			_report("after %d min" % minute, t)
	if minute < _minutes:
		_report("at the end", t)
	get_tree().quit()


## Counts the bodies `worker` has come into, each once until it has been out of it APART seconds: on its way, as it
## comes within ARRIVING of where it is bound, or standing.
func _brush(worker: Worker, dt: float) -> void:
	var works := String(worker.get_parent().get_script().get_global_name())
	var walking := worker.walking() and not worker.waits
	if walking:
		_walked[works] = _walked.get(works, 0.0) + dt
	var doing := "standing"
	if walking:
		var off: Vector3 = (worker._to - worker.global_position) * Vector3(1, 0, 1)
		doing = "arriving" if off.length() < ARRIVING else "walking"
	var own: AnimatableBody3D = worker.find_children("*", "AnimatableBody3D", false, false)[0]
	_probe.exclude = [own.get_rid()]
	_probe.transform = Transform3D(Basis.IDENTITY, worker.global_position + Vector3.UP * Worker.BODY.y * 0.5)
	var last: Dictionary = _touching.get_or_add(worker, {})
	var now := Engine.get_physics_frames() * dt
	for met in worker.get_world_3d().direct_space_state.intersect_shape(_probe, 8):
		if now - last.get(met.rid, -INF) > APART:
			var key := "%s %s %s" % [works, doing, _what(met.collider)]
			_brushes[key] = _brushes.get(key, 0) + 1
		last[met.rid] = now


## What kind of thing `body` is the body of.
func _what(body: Node) -> String:
	var owner := body.get_parent()
	if owner is Worker:
		return "worker"
	if body is Player:
		return "knight"
	if body.name == "Trunk":
		return "trunk"
	if owner.name.begins_with("Ore"):
		return "ore"
	return String(owner.name).to_lower()


func _report(when: String, t: float) -> void:
	var stock := Stock.of(_siege)
	var lumber: int = stock.count(Stock.LUMBER) - _start[Stock.LUMBER]
	var metal: int = stock.count(Stock.METAL) - _start[Stock.METAL]
	print("works %s: %d lumber (%.1f a minute), %d metal (%.1f a minute)" % [when, lumber, lumber * 60.0 / t, metal,
			metal * 60.0 / t])
	var keys := _brushes.keys()
	keys.sort()
	for key: String in keys:
		var works := key.get_slice(" ", 0)
		print("works %s:   %s %d, %.2f a minute walking" % [when, key, _brushes[key],
				_brushes[key] * 60.0 / maxf(_walked.get(works, 0.0), 1.0)])
	for works: String in _walked:
		print("works %s:   %s workers walked %.1f min in all" % [when, works, _walked[works] / 60.0])
