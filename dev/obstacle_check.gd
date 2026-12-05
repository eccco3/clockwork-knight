extends Node
## Dev check (not used at runtime):  godot --headless --fixed-fps 60 --path . res://dev/obstacle_check.tscn
## Stands her obstacles on flat ground, a STATIONS apart along +X, and prints how grinners get by them. Run through
## dev/drive.tscn (scene=res://dev/obstacle_check.tscn), without --headless, to photograph a station from above:
## station=<name> builds that one only, at the origin, and drive's quit ends the run.
##
## Walkers: at the tower, the chest, the tree, the woodshed and the pit, whose mouth and posts stand too close
## together for a grinner to pass between, WALKERS grinners stand in an arc on the -Z side and walk to a target on
## the +Z side, past the obstacle in the middle. For each it prints when it got there, and how many seconds its body
## was against an obstacle's (sliding along it rather than going round it).
## Raiders: RAIDERS raiding grinners come at the clockwork core from the pits' three ways (dev/siege.gd's PITS), a
## few seconds apart, and fall on it. For each it prints where along the plinth it stands at the end, and then how
## many stand at its corners, how many along its sides, and how many never came within reach of it.
## Sight: an arrow tower looks across a grove at a target, once through two trunks and once along the woodshed, and
## says whether it would shoot; an arrow flies each way, and says where it stopped. Missiles fly through both.

const STATIONS := 60.0
const WALKERS := 6
const ARC := Vector2(9.0, 11.0)
const SPREAD := 0.4
const TARGET := 7.0
const ARRIVES := 1.6
const WALK_FOR := 60.0
const RAIDERS := 12
## The pits' ways from the summit, in degrees round from +Z toward +X, and how far out the raiders start.
const WAYS: Array[float] = [118.0, 262.0, 334.0]
const RAID_FROM := 26.0
const RAID_FOR := 100.0
## Seconds between one raider and the next from the same way.
const RAIDS_EVERY := 5.0
## The plinth's half width (tools/folio/core.py's STEPS).
const PLINTH := 2.45
## Metres from the plinth within which a raider counts as at it.
const AT_IT := 1.4
const SIGHT_BACK := 14.0
const SIGHT_ON := 1.5
const SIGHT_LOW := 0.5

var _world := Node3D.new()
var _clock := 0.0
var _only := ""
var _probe := PhysicsShapeQueryParameters3D.new()


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("station="):
			_only = a.substr(8)
	# every figure steps every frame, photographed from afar or not
	Cadence.near = INF
	Cadence.far = INF
	add_child(_world)
	_lay_ground()
	_probe.collision_mask = Layers.CHARACTERS
	_run()


func _process(delta: float) -> void:
	_clock += delta


func _run() -> void:
	var walkers: Array = []
	var k := 0
	for station: String in ["tower", "chest", "tree", "woodshed", "pit"]:
		if _only == "" or _only == station:
			walkers.append([station, _set_station(station, _middle(k))])
		k += 1
	var raiding := _only == "" or _only == "raiders"
	var core: ClockworkCore = null
	if raiding:
		core = _set_core(_middle(k))
	var sight := _only == "" or _only == "sight"
	var grove: LumberNode = null
	if sight:
		grove = _set_sight(_middle(k + 1))
	await get_tree().physics_frame
	await get_tree().physics_frame
	if sight:
		await _sight(grove)
	print("walkers set off at %.2f s" % _clock)
	var raiders: Array[Grinner] = []
	if raiding:
		_raid(core, raiders)
	await _walk(walkers)
	if raiding:
		await _until(func() -> bool: return _clock < RAID_FOR)
		_raided(core, raiders)
	if get_parent() == get_tree().root:
		get_tree().quit()


## Where station k stands: at the origin when one is built alone.
func _middle(k: int) -> Vector3:
	return Vector3.ZERO if _only != "" else Vector3(STATIONS * k, 0.0, 0.0)


## Flat ground, solid and seen, under a sun.
func _lay_ground() -> void:
	var ground := StaticBody3D.new()
	ground.collision_layer = Layers.SCENERY
	var slab := BoxShape3D.new()
	slab.size = Vector3(STATIONS * 8.0, 1.0, STATIONS * 2.0)
	var shape := CollisionShape3D.new()
	shape.shape = slab
	shape.position = Vector3(STATIONS * 3.0, -0.5, 0.0)
	ground.add_child(shape)
	for k in 7:
		var shown := MeshInstance3D.new()
		var plane := PlaneMesh.new()
		plane.size = Vector2(STATIONS, STATIONS)
		shown.mesh = plane
		shown.position.x = STATIONS * k
		ground.add_child(shown)
	_world.add_child(ground)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-60.0, -30.0, 0.0)
	sun.shadow_enabled = true
	_world.add_child(sun)


## Stands the obstacle of `station` about `middle`, the walkers on its -Z side and their target on its +Z, and gives
## the walkers.
func _set_station(station: String, middle: Vector3) -> Array[Grinner]:
	match station:
		"tower":
			var tower: Tower = (load("res://scenes/arrow_tower.tscn") as PackedScene).instantiate()
			tower.position = middle
			_world.add_child(tower)
			tower.set_process(false)
		"chest":
			var chest := Chest.new()
			chest.position = middle
			chest.rotation.y = 0.3
			_world.add_child(chest)
		"tree":
			# the grove stands to the -X, the tree on its rim at +X in the walkers' way
			_grove(middle - Vector3(LumberNode.STANDS[2][0].x, 0.0, LumberNode.STANDS[2][0].y), 0.0)
		"woodshed":
			# the grove stands to the -X, turned to put its woodshed's back in the walkers' way
			var grove := _grove(middle - Vector3(LumberNode.SHED.y, 0.0, 0.0), PI / 2.0 - deg_to_rad(LumberNode.SHED.x))
			grove.build(&"lumberyard")
		"pit":
			var pit := GrinnerPit.new()
			pit.position = middle
			_world.add_child(pit)
			pit.set_process(false)
	var target := Node3D.new()
	target.name = "Target"
	target.position = middle + Vector3(0.0, 0.0, TARGET)
	var health := Health.new()
	health.side = &"knight"
	health.most = 1e9
	target.add_child(health)
	_world.add_child(target)
	var walkers: Array[Grinner] = []
	for k in WALKERS:
		var a := lerpf(-SPREAD, SPREAD, float(k) / (WALKERS - 1))
		var r := lerpf(ARC.x, ARC.y, float(k % 3) / 2.0)
		var g := Grinner.new()
		g.sight = 30.0
		g.position = middle + Vector3(sin(a) * r, 0.0, -cos(a) * r)
		g.rotation.y = atan2(target.position.x - g.position.x, target.position.z - g.position.z)
		_world.add_child(g)
		g.target = health
		walkers.append(g)
	return walkers


func _grove(at: Vector3, turn: float) -> LumberNode:
	var grove: LumberNode = (load("res://scenes/lumber_node.tscn") as PackedScene).instantiate()
	grove.position = at
	grove.rotation.y = turn
	_world.add_child(grove)
	return grove


func _set_core(middle: Vector3) -> ClockworkCore:
	var core: ClockworkCore = (load("res://scenes/clockwork_core.tscn") as PackedScene).instantiate()
	core.position = middle
	core.rotation.y = PI / 2.0
	_world.add_child(core)
	return core


## A grove, an arrow tower to its -X and a target to its +X, and the woodshed raised.
func _set_sight(middle: Vector3) -> LumberNode:
	var grove := _grove(middle, 0.0)
	grove.build(&"lumberyard")
	return grove


## Sends a raider from each way every RAIDS_EVERY seconds, RAIDERS in all.
func _raid(core: ClockworkCore, raiders: Array[Grinner]) -> void:
	for k in RAIDERS:
		var a := deg_to_rad(WAYS[k % WAYS.size()])
		var g := Grinner.new()
		g.name = "Raider%d" % (k + 1)
		g.sight = GrinnerPit.SIGHT
		g.raiding = true
		g.position = core.position + Vector3(sin(a), 0.0, cos(a)) * RAID_FROM
		g.rotation.y = a + PI
		g.visible = false
		g.process_mode = Node.PROCESS_MODE_DISABLED
		_world.add_child(g)
		raiders.append(g)
		var after := RAIDS_EVERY * (k / WAYS.size()) + 1.3 * (k % WAYS.size())
		get_tree().create_timer(after).timeout.connect(func() -> void:
			g.visible = true
			g.process_mode = Node.PROCESS_MODE_INHERIT)


## Follows each station's walkers until all have arrived or WALK_FOR is up, then prints how each fared.
func _walk(walkers: Array) -> void:
	var all: Array[Grinner] = []
	for station: Array in walkers:
		all.append_array(station[1])
	var arrived: Array[float] = []
	var against: Array[float] = []
	arrived.resize(all.size())
	arrived.fill(-1.0)
	against.resize(all.size())
	against.fill(0.0)
	var t := 0.0
	while t < WALK_FOR and arrived.has(-1.0):
		var dt := get_process_delta_time()
		await get_tree().process_frame
		t += dt
		for k in all.size():
			var g := all[k]
			if arrived[k] >= 0.0:
				continue
			against[k] += dt if _against(g) else 0.0
			if g.global_position.distance_to(g.target.figure().global_position) < ARRIVES:
				arrived[k] = t
	var k := 0
	for station: Array in walkers:
		var came := 0
		var last := 0.0
		var most := 0.0
		for g: Grinner in station[1]:
			print("%s: walker %d %s, %.2f s against an obstacle" % [station[0], k % WALKERS + 1,
					"arrived at %.1f s" % arrived[k] if arrived[k] >= 0.0 else "never arrived", against[k]])
			came += int(arrived[k] >= 0.0)
			last = maxf(last, arrived[k])
			most = maxf(most, against[k])
			k += 1
		print("%s: %d of %d arrived, the last at %.1f s; %.2f s against an obstacle at most" % [station[0], came,
				WALKERS, last, most])


## Whether `g`'s body touches any obstacle's.
func _against(g: Grinner) -> bool:
	var ball := SphereShape3D.new()
	ball.radius = g.girth + 0.03
	_probe.shape = ball
	_probe.transform = Transform3D(Basis.IDENTITY, g.global_position + Vector3.UP * g.tall * 0.5)
	for met in _world.get_world_3d().direct_space_state.intersect_shape(_probe, 8):
		if met.collider is StaticBody3D and not met.collider is AnimatableBody3D:
			return true
	return false


## Prints where each raider stands about the plinth, and how many stand at its corners and along its sides.
func _raided(core: ClockworkCore, raiders: Array[Grinner]) -> void:
	var corners := 0
	var sides := 0
	var short := 0
	var nearest := INF
	for g in raiders:
		var here := core.to_local(g.global_position)
		var off := Vector2(absf(here.x), absf(here.z)) - Vector2.ONE * PLINTH
		var gap := maxf(off.x, off.y)
		var at := "short of it"
		if gap > AT_IT:
			short += 1
		elif off.x > -0.6 and off.y > -0.6:
			at = "at a corner"
			corners += 1
		else:
			at = "along a side"
			sides += 1
		for other in raiders:
			if other != g:
				nearest = minf(nearest, g.global_position.distance_to(other.global_position))
		print("raiders: %s at (%.2f, %.2f) from the middle, %.2f m off the plinth, %s, %s" % [g.name, here.x, here.z,
				gap, at, g.move()])
	print("raiders: %d at its corners, %d along its sides, %d short of it; the nearest two %.2f m apart" % [corners,
			sides, short, nearest])


## Looks from a tower across `grove`, through its middle tree and the one on its rim at +X, and along its woodshed's
## front, and flies an arrow each way. The tower stands SIGHT_BACK before what it looks through, the target SIGHT_ON
## beyond, so that the arc passes low enough to meet the shed.
func _sight(grove: LumberNode) -> void:
	await _until(func() -> bool: return _clock < Lumberyard.RISES + 0.2)
	var shed: Node3D = grove.get_node("Lumberyard/Shed")
	var lines := {"trunks": [grove.foot(2), Vector3.RIGHT], "woodshed": [shed.global_position, shed.global_basis.x]}
	var arrows := Arrows.over(_world, BoxMesh.new())
	for line: String in lines:
		var through: Vector3 = lines[line][0]
		var across: Vector3 = lines[line][1]
		var tower: Tower = (load("res://scenes/arrow_tower.tscn") as PackedScene).instantiate()
		tower.position = through - across * SIGHT_BACK
		tower.rotation.y = atan2(across.x, across.z)
		_world.add_child(tower)
		tower.set_process(false)
		var target := Node3D.new()
		target.position = through + across * SIGHT_ON + Vector3.DOWN * SIGHT_LOW
		var health := Health.new()
		health.side = &"grinners"
		target.add_child(health)
		_world.add_child(target)
		await get_tree().physics_frame
		var from := tower._pivot()
		var to := Hurtbox.mark_on(health)
		var velocity := Ballistics.launch(from, to, tower.speed, tower.lofted)
		arrows.loose(from, velocity, 0.0, &"knight", null)
		var shot: Arrows.Flight = arrows._flights.back()
		await _until(func() -> bool: return arrows._flights.has(shot))
		var stopped := (shot.at - through).dot(across)
		var over := Ballistics.flight(from, from + across * SIGHT_BACK, velocity)
		print("sight: through the %s %.2f m up, the tower %s; its arrow %s" % [line,
				(from + velocity * over + Vector3.DOWN * 0.5 * Ballistics.GRAVITY * over * over).y,
				"would shoot" if tower._reaches(health) else "would not shoot",
				"flew through" if stopped > 1.0 else "stopped %.2f m short of the middle" % -stopped])
		tower.queue_free()
		target.queue_free()


## Waits while `going` holds.
func _until(going: Callable) -> void:
	while going.call():
		await get_tree().process_frame
