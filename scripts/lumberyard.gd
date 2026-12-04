class_name Lumberyard
extends Node3D
## A lumberyard, built on a lumber node (scripts/lumber_node.gd), its parent, from the build menu, all within the
## node's round. A small open woodshed in the towers' livery (tools/folio/woodshed.py) rises out of the ground at
## the node's shed_at(), among the trees on the rim, its front to the middle, and out of it come LUMBERJACKS
## clockwork lumberjacks (scripts/lumberjack.gd) to fell the grove for ever. Of the trees standing with a clear way
## down out of the grove (LumberNode.fall_way), clear too of the shed, the knight and any other site near (the
## scene's tower sites), they pick the one felled longest ago; the middle tree, hemmed in, never has one. They chop
## at it from behind that way, one at each of CHOP_AT, and after FELLS blows it falls as soon as its way is still
## clear, fading as it goes, and once it is gone adds LUMBER to the scene's Stock. They watch it go, then rest by
## the shed until REST has passed since it fell. The woodpile in the shed shows the stock, a tier for every
## PER_TIER.
##
## Its lumberjacks go round the woodshed by toward() and steer round its obstacles() over its ground().

const MODEL := preload("res://assets/models/folio_grove.glb")
const LUMBERJACKS := 3
const FELLS := 15
const LUMBER := 3
const PER_TIER := 4
const TIERS := 5
## Degrees round from straight behind the way a tree will fall that each of its choppers stands.
const CHOP_AT: Array[float] = [0.0, 70.0, -70.0]
## Seconds the choppers watch a tree fall, and seconds from one tree's fall until the next is picked.
const WATCH := 2.5
const REST := 24.0
## The woodshed: half its width and depth between its posts' middles, the half size of its body, the half
## thickness of its posts and how far the lumberjacks keep from them as they go round it.
const SHED := Vector2(0.52, 0.28)
const SHED_BODY := Vector3(0.6, 0.7, 0.36)
const POST := 0.04
const ROUND := 0.2
## Metres the shed keeps clear of falling trees about its middle.
const SHED_CLEAR := 0.75
## Seconds the shed takes to rise from SINKS metres below; seconds before the first lumberjack comes out of it,
## and between one and the next.
const RISES := 1.6
const SINKS := 1.7
const FIRST := 1.8
const COMES := 1.0
## Metres about which another site keeps clear of falling trees, and how far off a site may be and still count.
const SITE_CLEAR := 1.7
const SITES_NEAR := 14.0
## Metres clear of the shed's body that the knight steps out to, if she stands where it rises: her girth and a
## little.
const CLEAR := 0.35

var _node: LumberNode
var _shed: Node3D
var _stood := 0.0  ## the shed's height once risen
var _pile: Array[MeshInstance3D] = []
var _stock: Stock
var _jacks: Array[Lumberjack] = []
var _jobs := {}
var _t := 0.0
var _felling := -1
var _way := Vector3.ZERO
var _blows := 0
var _next := 0.0  ## when the next tree may be picked
var _felled := {}  ## when each tree last fell
var _obstacles: Array[Vector3] = []
var _obstacles_at := -1


func _ready() -> void:
	_node = get_parent() as LumberNode
	var model := MODEL.instantiate()
	var at := _node.shed_at()
	_shed = Node3D.new()
	_shed.name = "Shed"
	add_child(_shed)
	_shed.global_basis = at.basis
	var high := -INF
	for corner: Vector2 in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1)]:
		high = maxf(high, ground(at * Vector3(corner.x * SHED.x, 0.0, corner.y * SHED.y)))
	_shed.global_position = Vector3(at.origin.x, high, at.origin.z)
	_shed.add_child(_shown(model, "shed"))
	for k in TIERS:
		var tier := _shown(model, "pile%d" % k)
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
	model.free()
	_step_aside()
	_stock = Stock.of(self)
	_stock.changed.connect(func(_kind: StringName, _count: int) -> void: _stack())
	_stack()
	_node.fallen.connect(_on_fallen)
	Style.now().dress(self, &"lumberyard")
	_stood = _shed.position.y
	_shed.position.y -= SINKS
	_next = FIRST + COMES * LUMBERJACKS


func _shown(model: Node, named: String) -> MeshInstance3D:
	var shown := MeshInstance3D.new()
	shown.name = named.capitalize()
	shown.mesh = (model.find_child(named) as MeshInstance3D).mesh
	return shown


## The knight, if she stands where the shed rises, steps out of its way, as she does where a tower rises.
func _step_aside() -> void:
	var hero := get_tree().get_first_node_in_group(&"player") as Node3D
	if not hero:
		return
	var at := _shed.to_local(hero.global_position)
	var half := Vector2(SHED_BODY.x, SHED_BODY.z) + Vector2.ONE * CLEAR
	var out := Vector2(at.x, at.z) / half
	if maxf(absf(out.x), absf(out.y)) >= 1.0:
		return
	if out.length() < 0.01:
		out = Vector2.UP
	out /= maxf(absf(out.x), absf(out.y))
	hero.global_position = _shed.to_global(Vector3(out.x * half.x, at.y, out.y * half.y))


## The ground's height under `at`, as its node's.
func ground(at: Vector3) -> float:
	return _node.ground(at)


## Round obstacles for its lumberjacks to steer by, each (x, z, radius) in the world: the trunks and stumps and
## the knight. Worked out once a frame. They go round the shed by toward().
func obstacles() -> Array[Vector3]:
	if _obstacles_at == Engine.get_process_frames():
		return _obstacles
	_obstacles_at = Engine.get_process_frames()
	_obstacles.clear()
	for k in _node.trees().size():
		var at := _node.foot(k)
		_obstacles.append(Vector3(at.x, at.z, _node.trunk(k) + 0.08))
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
		_shed.position.y = _stood - SINKS * (1.0 - _overshoot(clampf(_t / RISES, 0.0, 1.0)))
	var due := 0 if _t < FIRST else mini(LUMBERJACKS, 1 + int((_t - FIRST) / COMES))
	while _jacks.size() < due:
		_wake()
	if _felling < 0 and _t >= _next and not _any(LumberNode.FALLING):
		_choose()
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


## A lumberjack steps out of the shed's front, springing up as it comes.
func _wake() -> void:
	var jack := Lumberjack.new()
	jack.name = "Lumberjack%d" % (_jacks.size() + 1)
	add_child(jack)
	var front := _shed.global_basis.z
	var door := _shed.global_position + front * (SHED.y + 0.3) + _shed.global_basis.x * (0.3 * (_jacks.size() - 1))
	jack.global_position = Vector3(door.x, ground(door), door.z)
	jack.rotation.y = atan2(front.x, front.z)
	jack.scale = Vector3.ONE * 0.2
	create_tween().tween_property(jack, "scale", Vector3.ONE, 0.45).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	jack.arrived.connect(_on_arrived.bind(jack))
	jack.struck.connect(_on_struck.bind(jack))
	_jacks.append(jack)
	_jobs[jack] = {&"kind": &"watch", &"until": _t + 0.6}


## Finds a lumberjack work: a place at the tree being felled, or else a rest before the shed.
func _assign(jack: Lumberjack) -> void:
	if _felling >= 0 and _working(&"fell") < CHOP_AT.size():
		var taken := _jobs.values().filter(func(j: Dictionary) -> bool: return j.get(&"kind") == &"fell").map(
			func(j: Dictionary) -> int: return j[&"place"])
		var place := 0
		while place in taken:
			place += 1
		var side := (-_way).rotated(Vector3.UP, deg_to_rad(CHOP_AT[place]))
		var stand := jack.stance(_node.foot(_felling), _node.trunk(_felling), side)
		_jobs[jack] = {&"kind": &"fell", &"tree": _felling, &"place": place}
		jack.go(stand.origin, stand.basis.z)
		return
	if _jobs.get(jack, {}).get(&"kind") == &"rest":
		return
	_jobs[jack] = {&"kind": &"rest"}
	jack.go(_rest_spot(_jacks.find(jack)), -_shed.global_basis.z)


## Where the i-th lumberjack rests: before the shed, facing it.
func _rest_spot(i: int) -> Vector3:
	var spot := _shed.global_position + _shed.global_basis.z * (SHED.y + 0.75) + _shed.global_basis.x * (0.45 * (i - 1))
	return Vector3(spot.x, ground(spot), spot.z)


## Picks the next tree to fell: of those standing with a clear way down, but for the lumberjacks, who will leave
## their places for it, the one felled longest ago, or the nearest the shed of those never felled.
func _choose() -> void:
	var clear := _keep_clear(_jacks)
	var best := INF
	for k in _node.trees().size():
		if _node.life(k) != LumberNode.STANDING:
			continue
		var way := _node.fall_way(k, clear)
		if way == Vector3.ZERO:
			continue
		var score: float = _felled.get(k, -1e6) + _node.foot(k).distance_to(_shed.global_position)
		if score < best:
			best = score
			_felling = k
			_way = way
	_blows = 0


## What a falling tree must keep clear of, each (x, z, radius): the shed, the knight, the lumberjacks but those of
## `skip`, and other sites near.
func _keep_clear(skip: Array[Lumberjack] = []) -> Array[Vector3]:
	var clear: Array[Vector3] = [Vector3(_shed.global_position.x, _shed.global_position.z, SHED_CLEAR)]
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
	if job.get(&"kind") == &"fell":
		if job[&"tree"] == _felling:
			jack.chop()
		else:
			_jobs[jack] = {}


func _on_struck(at: Vector3, jack: Lumberjack) -> void:
	if _jobs.get(jack, {}).get(&"kind") != &"fell":
		return
	var way := (at - jack.global_position)
	way.y = 0.0
	Burst.chips(self, at, -way.normalized() * 0.6)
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
	_felled[_felling] = _t
	_felling = -1
	_next = _t + REST
	for other in choppers:
		other.rest()
		_jobs[other] = {&"kind": &"watch", &"until": _t + WATCH}


func _on_fallen(_k: int) -> void:
	_stock.add(Stock.LUMBER, LUMBER)


## Shows the woodpile as high as the stock is.
func _stack() -> void:
	var tiers := ceili(float(_stock.count(Stock.LUMBER)) / PER_TIER)
	for k in _pile.size():
		_pile[k].visible = k < tiers
