extends Node
## Dev check (not used at runtime):  godot --headless --fixed-fps 60 --path . res://dev/core_check.tscn
## Stands the clockwork core (scenes/clockwork_core.tscn) on flat ground, turned as dev/siege.gd turns it, and prints
## what meets it. Run through dev/drive.tscn (scene=res://dev/core_check.tscn), without --headless, to photograph it.
##
## Missiles: across each of its storeys, along LINES through its middle, past its heart and along its posts, flies a
## volley of arrows, then one of bombs, and a tower looks along each line as Tower's sight does. Each line says where
## along it, in metres from the core's middle, the arrow, the bomb and the sight stopped, to within a step of their
## flight, or that they flew through. The stone and clock storeys stop them all; the open works storey lets them by,
## but for its posts. Each volley says when it was loosed, for drive's shots.
## Steering: WALKERS grinners stand in an arc on one side of it, their target on the other, and walk to it; for each
## it prints whether and when it got there, the nearest it came to the core's middle along either axis, and how many
## seconds its middle was over the plinth and how many against the stone storey, which should both be none.

## Heights across each storey, and the lines' offsets aside from its middle: through it, past the heart, along a post.
const STOREYS := {"stone": 1.6, "works": 3.85, "clock": 5.6}
const LINES: Array[float] = [0.0, 0.95, 1.42]
## How far either side of the core the missiles fly from and to, and how fast.
const SPAN := 9.0
const SPEED := 34.0
## Frames a volley may fly before it is given up on.
const FLIES := 120
const WALKERS := 8
const ARC := Vector2(8.0, 11.0)
const TARGET := 6.5
const ARRIVES := 1.6
const WALK_FOR := 90.0
## The plinth's half width and the stone storey's (tools/folio/core.py's STEPS and PIER).
const PLINTH := 2.45
const STONE := 1.86

var _core: ClockworkCore
var _world := Node3D.new()
var _clock := 0.0


func _ready() -> void:
	add_child(_world)
	_lay_ground()
	_core = (load("res://scenes/clockwork_core.tscn") as PackedScene).instantiate()
	_core.rotation.y = PI / 2.0
	_world.add_child(_core)
	_run()


func _process(delta: float) -> void:
	_clock += delta


func _run() -> void:
	await get_tree().physics_frame
	await get_tree().physics_frame
	await _missiles()
	await _steering()
	get_tree().quit()


## Flat ground, solid and seen, under a sun.
func _lay_ground() -> void:
	var ground := StaticBody3D.new()
	ground.collision_layer = Layers.SCENERY
	var slab := BoxShape3D.new()
	slab.size = Vector3(200.0, 1.0, 200.0)
	var shape := CollisionShape3D.new()
	shape.shape = slab
	shape.position.y = -0.5
	ground.add_child(shape)
	var shown := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = Vector2(60.0, 60.0)
	shown.mesh = plane
	ground.add_child(shown)
	_world.add_child(ground)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-50.0, -30.0, 0.0)
	sun.shadow_enabled = true
	_world.add_child(sun)


func _missiles() -> void:
	var arrows := Arrows.over(_world, BoxMesh.new())
	var bombs := Bombs.over(_world, SphereMesh.new())
	var sight := PhysicsRayQueryParameters3D.new()
	sight.collision_mask = Layers.SCENERY
	for storey: String in STOREYS:
		var froms: Array[Vector3] = []
		var tos: Array[Vector3] = []
		for aside in LINES:
			froms.append(_core.to_global(Vector3(aside, STOREYS[storey], -SPAN)))
			tos.append(_core.to_global(Vector3(aside, STOREYS[storey], SPAN)))
		print("missiles: arrows across the %s storey loosed at %.2f s" % [storey, _clock])
		var shot: Array[Arrows.Flight] = []
		for k in LINES.size():
			arrows.loose(froms[k], Ballistics.launch(froms[k], tos[k], SPEED), 0.0, &"knight", null)
			shot.append(arrows._flights.back())
		await _flown(func() -> bool: return shot.any(func(f: Arrows.Flight) -> bool: return arrows._flights.has(f)))
		print("missiles: bombs across the %s storey loosed at %.2f s" % [storey, _clock])
		var thrown: Array[Bombs.Flight] = []
		for k in LINES.size():
			bombs.loose(froms[k], Ballistics.launch(froms[k], tos[k], SPEED), tos[k], &"knight", 0.0, 1.0, 0.0)
			thrown.append(bombs._flights.back())
		await _flown(func() -> bool: return thrown.any(func(f: Bombs.Flight) -> bool: return bombs._flights.has(f)))
		for k in LINES.size():
			sight.from = froms[k]
			sight.to = tos[k]
			sight.exclude = []
			var met := Layers.stopping(_world.get_world_3d().direct_space_state, sight)
			print("missiles: %-5s storey, %.2f m aside: arrow %s, bomb %s, sight %s" % [storey, LINES[k], _stopped(shot[k].at),
					_stopped(thrown[k].at), _stopped(met.position) if met else "flew through"])


## Waits while `flying` says a volley flies, FLIES frames at the most.
func _flown(flying: Callable) -> void:
	for frame in FLIES:
		if not flying.call():
			return
		await get_tree().process_frame


## Says where along a missile's line, from the core's middle, it came to rest at `at`.
func _stopped(at: Vector3) -> String:
	var along := _core.to_local(at).z
	return "flew through" if along > SPAN * 0.5 else "stopped at %+.2f m" % along


func _steering() -> void:
	var target := Node3D.new()
	target.name = "Target"
	target.position = _core.to_global(Vector3(0.0, 0.0, TARGET))
	var health := Health.new()
	health.side = &"knight"
	health.most = 1e9
	target.add_child(health)
	_world.add_child(target)
	var walkers: Array[Grinner] = []
	for k in WALKERS:
		var a := lerpf(-0.6, 0.6, float(k) / (WALKERS - 1))
		var r := lerpf(ARC.x, ARC.y, float(k % 3) / 2.0)
		var g := Grinner.new()
		g.sight = 80.0
		g.position = _core.to_global(Vector3(sin(a) * r, 0.0, -cos(a) * r))
		g.rotation.y = atan2(target.position.x - g.position.x, target.position.z - g.position.z)
		_world.add_child(g)
		walkers.append(g)
	print("steering: %d grinners set off at %.2f s" % [WALKERS, _clock])
	var arrived: Array[float] = []
	var nearest: Array[float] = []
	var on_plinth: Array[float] = []
	var on_stone: Array[float] = []
	for g in walkers:
		arrived.append(-1.0)
		nearest.append(INF)
		on_plinth.append(0.0)
		on_stone.append(0.0)
	var t := 0.0
	while t < WALK_FOR and arrived.has(-1.0):
		var dt := get_process_delta_time()
		await get_tree().process_frame
		t += dt
		for k in walkers.size():
			var g := walkers[k]
			if arrived[k] >= 0.0:
				continue
			var here := _core.to_local(g.global_position)
			var middle := maxf(absf(here.x), absf(here.z))
			nearest[k] = minf(nearest[k], middle)
			on_plinth[k] += dt if middle < PLINTH else 0.0
			on_stone[k] += dt if middle < STONE + g.girth + 0.02 else 0.0
			if g.global_position.distance_to(target.global_position) < ARRIVES:
				arrived[k] = t
	for k in walkers.size():
		print("steering: grinner %d %s, nearest %.2f m from the middle, %.2f s over the plinth, %.2f s against the stone" % [
				k + 1, "arrived at %.1f s" % arrived[k] if arrived[k] >= 0.0 else "never arrived", nearest[k], on_plinth[k],
				on_stone[k]])
