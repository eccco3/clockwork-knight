class_name Lumberyard
extends Node3D
## A lumberyard, built on a lumber node (scripts/lumber_node.gd), its parent, from the build menu. A woodshed in the
## towers' livery (tools/folio/woodshed.py) rises out of the ground at the node's yard, facing down the slope, with
## a chopping block beside it, and out of it come LUMBERJACKS clockwork lumberjacks (scripts/lumberjack.gd) to
## work the grove for ever. CHOPPERS at a time chop at one tree, from behind the way it will fall, and after FELLS
## blows it comes down, as soon as its way is clear of the other trees, the yard, the knight, the other lumberjacks
## and any other site near (the scene's tower sites); they watch it fall. Each of its LOGS logs is BUCKS blows' work
## for one, who carries it to the shed and adds LUMBER to the scene's Stock; once all are taken the tree sinks away
## and its stump grows a new tree. The woodpile in the shed shows the stock, a tier for every PER_TIER.
##
## It stands at its node's own place; its lumberjacks go round the woodshed by toward() and steer round its
## obstacles() over its ground().

const MODEL := preload("res://assets/models/folio_grove.glb")
const LUMBERJACKS := 3
const CHOPPERS := 2
const FELLS := 12
const LOGS := 3
const BUCKS := 3
const LUMBER := 1
const PER_TIER := 4
const TIERS := 5
## The woodshed: half its width and depth between its posts' middles, and the half size of its body.
const SHED := Vector2(1.05, 0.55)
const SHED_BODY := Vector3(1.1, 1.0, 0.62)
## The half thickness of the woodshed's posts, and how far the lumberjacks keep from them as they go round it.
const POST := 0.05
const ROUND := 0.25
## How far along a lying tree from its cut its crown begins: tools/folio/grove.py's CROWN_FLOOR less its CUT.
const CROWN_FROM := 2.2
## Seconds the shed takes to rise from SINKS metres below; seconds before the first lumberjack comes out of it,
## and between one and the next.
const RISES := 1.6
const SINKS := 2.4
const FIRST := 1.8
const COMES := 1.0
## Degrees either side of straight behind a falling tree that its choppers stand; how far along a felled trunk each
## log is cut; seconds the choppers watch it fall.
const CHOP_SIDES := 50.0
const LOG_AT: Array[float] = [0.55, 1.15, 1.75]
const WATCH := 3.0
## Metres about which another site keeps clear of falling trees, and how far off a site may be and still count.
const SITE_CLEAR := 1.7
const SITES_NEAR := 14.0

var _node: LumberNode
var _shed: Node3D
var _stood := Vector2.ZERO  ## the shed's and the block's heights once risen
var _pile: Array[MeshInstance3D] = []
var _block: Node3D
var _down := Vector3.BACK
var _stock: Stock
var _jacks: Array[Lumberjack] = []
var _jobs := {}
var _t := 0.0
var _felling := -1
var _way := Vector3.ZERO
var _blows := 0
var _logs := {}  ## each lying tree's logs not yet taken up
var _obstacles: Array[Vector3] = []
var _obstacles_at := -1


func _ready() -> void:
	_node = get_parent() as LumberNode
	var model := MODEL.instantiate()
	var at := _node.yard_at()
	_down = _downhill(at)
	var side := Vector3.UP.cross(_down)
	_shed = Node3D.new()
	_shed.name = "Shed"
	add_child(_shed)
	_shed.global_basis = Basis(Vector3.UP, atan2(_down.x, _down.z))
	var high := -INF
	for x: float in [-1.0, 0.0, 1.0]:
		var back := at - _down * SHED.y + side * x * SHED.x
		high = maxf(high, ground(back))
	_shed.global_position = Vector3(at.x, high, at.z)
	_shed.add_child(_shown(model, "shed", true))
	for k in TIERS:
		var tier := _shown(model, "pile%d" % k, true)
		tier.visible = false
		_pile.append(tier)
		_shed.add_child(tier)
	var body := StaticBody3D.new()
	body.collision_layer = Layers.SCENERY | Layers.CHARACTERS
	body.collision_mask = 0
	var box := BoxShape3D.new()
	box.size = SHED_BODY * 2.0
	var shape := CollisionShape3D.new()
	shape.shape = box
	shape.position.y = SHED_BODY.y
	body.add_child(shape)
	_shed.add_child(body)
	_block = Node3D.new()
	_block.name = "Block"
	add_child(_block)
	var foot := at - side * (SHED.x + 0.95)
	_block.global_position = Vector3(foot.x, ground(foot), foot.z)
	_block.add_child(_shown(model, "block", true))
	model.free()
	_stock = Stock.of(self)
	_stock.changed.connect(func(_kind: StringName, _count: int) -> void: _stack())
	_stack()
	_node.fallen.connect(_on_fallen)
	Style.now().dress(self, &"lumberyard")
	_stood = Vector2(_shed.position.y, _block.position.y)
	_shed.position.y -= SINKS
	_block.position.y -= SINKS


func _shown(model: Node, named: String, shadows: bool) -> MeshInstance3D:
	var shown := MeshInstance3D.new()
	shown.name = named.capitalize()
	shown.mesh = (model.find_child(named) as MeshInstance3D).mesh
	if not shadows:
		shown.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return shown


## The way the ground falls at `at`, level: the woodshed faces it.
func _downhill(at: Vector3) -> Vector3:
	var fall := Vector3(ground(at + Vector3.LEFT * 0.5) - ground(at + Vector3.RIGHT * 0.5), 0.0,
		ground(at + Vector3.FORWARD * 0.5) - ground(at + Vector3.BACK * 0.5))
	if fall.length() < 1e-3:
		fall = at - _node.global_position
		fall.y = 0.0
	return fall.normalized()


## The ground's height under `at`, as its node's.
func ground(at: Vector3) -> float:
	return _node.ground(at)


## Round obstacles for its lumberjacks to steer by, each (x, z, radius) in the world: the trunks and stumps, each
## lying tree's trunk and crown, the block and the knight. Worked out once a frame. They go round the shed by
## toward().
func obstacles() -> Array[Vector3]:
	if _obstacles_at == Engine.get_process_frames():
		return _obstacles
	_obstacles_at = Engine.get_process_frames()
	_obstacles.clear()
	for k in _node.trees().size():
		var at := _node.foot(k)
		var trunk := _node.trunk(k) + 0.08
		_obstacles.append(Vector3(at.x, at.z, trunk))
		if _node.life(k) != LumberNode.LYING:
			continue
		var lying := _node.lying(k)
		for along: float in [0.7, 1.5]:
			var on: Vector3 = lying[0] + lying[1] * along
			_obstacles.append(Vector3(on.x, on.z, trunk))
		var crown := _node.crown(k) * 0.85
		var far := CROWN_FROM + crown
		while far < _node.reach(k) - crown:
			var on: Vector3 = lying[0] + lying[1] * far
			_obstacles.append(Vector3(on.x, on.z, crown))
			far += crown * 1.4
	_obstacles.append(Vector3(_block.global_position.x, _block.global_position.z, 0.3))
	var hero := get_tree().get_first_node_in_group(&"player") as Node3D
	if hero:
		_obstacles.append(Vector3(hero.global_position.x, hero.global_position.z, 0.35))
	return _obstacles


## Where a lumberjack at `here` bound for `to` heads: straight there, or, while the woodshed stands in the way, for
## the next corner of the shorter way round it, ROUND clear of its posts.
func toward(here: Vector3, to: Vector3) -> Vector3:
	var into := _shed.global_transform.affine_inverse()
	var p := _level(into * here)
	var q := _level(into * to)
	var half := SHED + Vector2.ONE * (POST + ROUND)
	if not _crosses(p, q, half):
		return to
	var corners: Array[Vector2] = []
	for c: Vector2 in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1)]:
		corners.append(c * (half + Vector2.ONE * 0.02))
	var inside := absf(p.x) < half.x and absf(p.y) < half.y
	var best := INF
	var next := q
	for i in 4:
		if not inside and _crosses(p, corners[i], half):
			continue
		for turn: int in [1, 3]:
			var path: Array[Vector2] = [corners[i]]
			while _crosses(path[-1], q, half) and path.size() < 4:
				path.append(corners[(i + turn * path.size()) % 4])
			if _crosses(path[-1], q, half):
				continue
			path.append(q)
			var long := p.distance_to(path[0])
			for j in path.size() - 1:
				long += path[j].distance_to(path[j + 1])
			if long < best:
				best = long
				next = q
				for point in path:
					if point.distance_to(p) > 0.15:
						next = point
						break
	return _shed.global_transform * Vector3(next.x, 0.0, next.y)


static func _level(at: Vector3) -> Vector2:
	return Vector2(at.x, at.z)


## Whether the way from `a` to `b` passes through the box reaching `half` either way from the middle.
static func _crosses(a: Vector2, b: Vector2, half: Vector2) -> bool:
	var t := Vector2(0.0, 1.0)
	var d := b - a
	for axis in 2:
		if absf(d[axis]) < 1e-6:
			if absf(a[axis]) >= half[axis]:
				return false
			continue
		var enter := (-half[axis] - a[axis]) / d[axis]
		var leave := (half[axis] - a[axis]) / d[axis]
		t = Vector2(maxf(t.x, minf(enter, leave)), minf(t.y, maxf(enter, leave)))
	return t.y - t.x > 1e-4


func _process(dt: float) -> void:
	_t += dt
	if _t < RISES + dt:
		var lift := -SINKS * (1.0 - _overshoot(clampf(_t / RISES, 0.0, 1.0)))
		_shed.position.y = _stood.x + lift
		_block.position.y = _stood.y + lift
	var due := 0 if _t < FIRST else mini(LUMBERJACKS, 1 + int((_t - FIRST) / COMES))
	while _jacks.size() < due:
		_wake()
	for jack in _jacks:
		var job: Dictionary = _jobs.get(jack, {})
		if job.is_empty() or job[&"kind"] == &"rest" and not jack.walking() and int(_t * 2.0) != int((_t - dt) * 2.0):
			_assign(jack)
		elif job[&"kind"] == &"watch" and _t >= job[&"until"]:
			_jobs[jack] = {}


## Rises past its height a little and settles back.
static func _overshoot(x: float) -> float:
	var c := 1.4
	return 1.0 + (c + 1.0) * pow(x - 1.0, 3.0) + c * pow(x - 1.0, 2.0)


## A lumberjack steps out of the shed, springing up as it comes.
func _wake() -> void:
	var jack := Lumberjack.new()
	jack.name = "Lumberjack%d" % (_jacks.size() + 1)
	add_child(jack)
	var door := _shed.global_position + _down * (SHED.y + 0.35) + Vector3.UP.cross(_down) * (0.4 * (_jacks.size() - 1))
	jack.global_position = Vector3(door.x, ground(door), door.z)
	jack.rotation.y = atan2(_down.x, _down.z)
	jack.scale = Vector3.ONE * 0.2
	create_tween().tween_property(jack, "scale", Vector3.ONE, 0.45).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	jack.arrived.connect(_on_arrived.bind(jack))
	jack.struck.connect(_on_struck.bind(jack))
	_jacks.append(jack)
	_jobs[jack] = {&"kind": &"watch", &"until": _t + 0.6}


## Finds a lumberjack work: a log to buck, a tree to fell, or else a rest by the shed.
func _assign(jack: Lumberjack) -> void:
	for k: int in _logs:
		if _logs[k] > 0 and _node.life(k) == LumberNode.LYING:
			var log_k: int = LOGS - _logs[k]
			_logs[k] -= 1
			var trunk := _node.lying(k)
			var along: Vector3 = trunk[1]
			var at: Vector3 = trunk[0] + along * LOG_AT[log_k]
			var side := Vector3.UP.cross(along) * (1.0 if log_k % 2 == 0 else -1.0)
			var stand := jack.stance(at, _node.trunk(k), side)
			_jobs[jack] = {&"kind": &"buck", &"tree": k, &"blows": 0}
			jack.carrying = false
			jack.go(stand.origin, stand.basis.z)
			return
	if _felling < 0 and not _any(LumberNode.FALLING):
		_choose()
	if _felling >= 0 and _working(&"fell") < CHOPPERS:
		var taken := _jobs.values().filter(func(j: Dictionary) -> bool: return j.get(&"kind") == &"fell").map(
			func(j: Dictionary) -> int: return j[&"place"])
		var place := 0 if not 0 in taken else 1
		var side := (-_way).rotated(Vector3.UP, deg_to_rad(CHOP_SIDES * (1.0 if place == 0 else -1.0)))
		var stand := jack.stance(_node.foot(_felling), _node.trunk(_felling), side)
		_jobs[jack] = {&"kind": &"fell", &"tree": _felling, &"place": place}
		jack.go(stand.origin, stand.basis.z)
		return
	var job: Dictionary = _jobs.get(jack, {})
	if job.get(&"kind") == &"rest":
		return
	var side := Vector3.UP.cross(_down)
	var spot := _shed.global_position + _down * (SHED.y + 1.1) + side * (0.55 * (_jacks.find(jack) - 1))
	_jobs[jack] = {&"kind": &"rest"}
	jack.go(Vector3(spot.x, ground(spot), spot.z), -_down)


## Picks the next tree to fell: of those standing with a clear way down, the nearest the shed.
func _choose() -> void:
	var clear := _keep_clear()
	var best := INF
	for k in _node.trees().size():
		if _node.life(k) != LumberNode.STANDING:
			continue
		var way := _node.fall_way(k, clear)
		if way == Vector3.ZERO:
			continue
		var far := _node.foot(k).distance_to(_shed.global_position)
		if far < best:
			best = far
			_felling = k
			_way = way
	_blows = 0


## What a falling tree must keep clear of, each (x, z, radius): the shed, the ground before it where the logs are
## brought, and the block, the knight, the lumberjacks but those of `skip`, and other sites near.
func _keep_clear(skip: Array[Lumberjack] = []) -> Array[Vector3]:
	var apron := _shed.global_position + _down * (SHED.y + 0.9)
	var clear: Array[Vector3] = [Vector3(_shed.global_position.x, _shed.global_position.z, 1.4),
		Vector3(apron.x, apron.z, 1.0), Vector3(_block.global_position.x, _block.global_position.z, 0.5)]
	var hero := get_tree().get_first_node_in_group(&"player") as Node3D
	if hero:
		clear.append(Vector3(hero.global_position.x, hero.global_position.z, 0.7))
	for jack in _jacks:
		if not jack in skip:
			clear.append(Vector3(jack.global_position.x, jack.global_position.z, 0.4))
	for site in get_tree().get_nodes_in_group(TowerSite.GROUP):
		var at: Vector3 = (site as Node3D).global_position
		if at.distance_to(global_position) < SITES_NEAR:
			clear.append(Vector3(at.x, at.z, SITE_CLEAR))
	return clear


func _working(kind: StringName) -> int:
	return _jobs.values().filter(func(j: Dictionary) -> bool: return j.get(&"kind") == kind).size()


func _any(life: int) -> bool:
	for k in _node.trees().size():
		if _node.life(k) == life:
			return true
	return false


func _on_arrived(jack: Lumberjack) -> void:
	var job: Dictionary = _jobs.get(jack, {})
	match job.get(&"kind"):
		&"fell":
			if job[&"tree"] == _felling:
				jack.chop()
			else:
				_jobs[jack] = {}
		&"buck":
			jack.chop()
		&"fetch":
			jack.carrying = false
			jack.rest()
			_stock.add(Stock.LUMBER, LUMBER)
			_jobs[jack] = {&"kind": &"watch", &"until": _t + 0.4}


func _on_struck(at: Vector3, jack: Lumberjack) -> void:
	var job: Dictionary = _jobs.get(jack, {})
	var way := (at - jack.global_position)
	way.y = 0.0
	Burst.chips(self, at, -way.normalized() * 0.6)
	match job.get(&"kind"):
		&"fell":
			_node.shake(_felling, way)
			_blows += 1
			if _blows < FELLS:
				return
			var choppers: Array[Lumberjack] = []
			choppers.assign(_jacks.filter(func(j: Lumberjack) -> bool: return _jobs.get(j, {}).get(&"kind") == &"fell"))
			var clear := _node.fall_way(_felling, _keep_clear(choppers), _way)
			if clear == Vector3.ZERO:
				return
			_node.fell(_felling, clear)
			_felling = -1
			for other in choppers:
				other.rest()
				_jobs[other] = {&"kind": &"watch", &"until": _t + WATCH}
		&"buck":
			job[&"blows"] += 1
			if job[&"blows"] >= BUCKS:
				_node.take(job[&"tree"], 1.0 / LOGS)
				jack.carrying = true
				var side := Vector3.UP.cross(_down)
				var drop := _shed.global_position + _down * (SHED.y + 0.42) + side * randf_range(-0.5, 0.5)
				_jobs[jack] = {&"kind": &"fetch"}
				jack.go(Vector3(drop.x, ground(drop), drop.z), -_down)


func _on_fallen(k: int) -> void:
	_logs[k] = LOGS


## Shows the woodpile as high as the stock is.
func _stack() -> void:
	var tiers := ceili(float(_stock.count(Stock.LUMBER)) / PER_TIER)
	for k in _pile.size():
		_pile[k].visible = k < tiers
