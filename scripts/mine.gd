class_name Mine
extends Node3D
## A mine, built on a metal node (scripts/metal_node.gd), its parent, from the build menu. Its pithead
## (tools/folio/pithead.py) rises out of the ground: a clockwork crane on a stone plinth on the pit's rim, OUT beyond
## the node's rim_at(0), turned to the pit along its lane(), and an ore bin on the shelf beside it, SWING degrees round
## toward the node's -X. Out of the plinth's front come MINERS clockwork miners (scripts/miner.gd) to break the pit's
## ores for ever.
##
## A miner picks at an ore no other miner is at: the one it broke at last while any of it is left, else one the mine
## has begun, else a whole one, the nearest the kibble first. It stands on the ore's side toward the kibble, or as
## near it as keeps it APART from the kibble and the other miners. Every blow takes a share of the ore
## (MetalNode.take), and every BLOWS blows a lump of its kind breaks loose at the miner's feet, LUMPS to an ore, after
## which the ore is worked out and refills. The miner takes the lump up, turns to the kibble and lobs it in, first
## walking, if it stands farther off than THROW_REACH, to the nearest place within it clear of the ores and the other
## miners. The crane lets the kibble down onto the pit's floor under the jib's tip; once it holds HOLDS, the crane
## winds it up clear of the bin's walls, swings it round and tips it, each lump that falls into the bin adding a metal
## to the scene's Stock, then swings back and lets it down again. Miners who come meanwhile wait with their lumps.
## Those with no ore to break stand before the plinth. The bin's heap shows the stock, a tier for every PER_TIER.
##
## Its miners steer round its obstacles(), each other among them, over its ground(). Of two on the move close
## together, the later one waits for the earlier to go by.

enum { DOWN, WINDING_UP, SWINGING_OUT, TIPPING, SWINGING_BACK, LETTING_DOWN }

const MODEL := preload("res://assets/models/folio_vein.glb")
const MINERS := 3
const BLOWS := 3
const LUMPS := 4
const HOLDS := 4
const PER_TIER := 6
## Metres beyond the rim's crest the crane's post stands, and the degrees it swings the kibble round to the bin.
const OUT := 0.48
const SWING := 100.0
## The crane: degrees a second it swings, metres a second it winds, metres the kibble clears the bin's walls by;
## radians it tips the kibble, seconds it takes to tip it, and seconds it holds it tipped before righting it.
const SLEWS := 45.0
const WINDS := 0.5
const CLEARS := 0.1
const TIP := 2.2
const TIPS := 0.55
const TIPPED := 0.5
## Metres from the kibble's middle a miner lobs a lump from at most; how far round itself it is an obstacle to the
## other miners; how far apart miners stop, and from the kibble, so that another walks between them untouched; and
## how near ahead of it an earlier miner on the move makes it wait.
const THROW_REACH := 1.2
const ROUND := 0.3
const APART := 0.9
const GIVES_WAY := 0.8
## Seconds a lump takes to break loose, to fly into the kibble and to fall into the bin; metres it flies over the
## straight way there as it breaks loose, and as it is lobbed, and more for every metre it is lobbed.
const HOPS := 0.3
const FLIES := 0.5
const FALLS := 0.4
const ARCS := Vector3(0.12, 0.16, 0.18)
## Seconds the pithead takes to rise from SINKS metres below; seconds before the first miner comes out, and between
## one and the next; metres clear of the plinth and the bin that the knight steps out to, if she stands where they rise.
const RISES := 1.6
const SINKS := 2.4
const FIRST := 1.8
const COMES := 1.0
const CLEAR := 0.35

var _node: MetalNode
var _pithead: Node3D
var _crane: Node3D
var _drum: Node3D
var _sheave: Node3D
var _rope: Node3D
var _kibble: Node3D
var _tub: Node3D
var _bin: Node3D
var _heap: Array[Node3D] = []
var _lumps := {}  ## each kind's lump
var _stock: Stock
var _miners: Array[Miner] = []
var _jobs := {}
var _begun := {}  ## the ores it has broken into and not yet worked out
var _t := 0.0
# what the model's extras say of the pithead
var _plinth := Vector2(0.46, 0.5)  ## half its width, its top
var _hang := Vector3.ZERO  ## where the rope leaves the sheave, in the crane's frame
var _turns := Vector2(0.064, 0.065)  ## the drum's and the sheave's radii at the rope
var _hook := 0.29
var _tub_size := Vector3(0.16, 0.09, 0.15)  ## the kibble's bottom under its pivots, its mouth over them, its radius
var _lump := 0.055
var _bin_size := Vector4(0.435, 0.34, 0.05, 0.07)  ## the bin's outer half width, walls' top, floor, and each tier
# the crane
var _state := SWINGING_BACK
var _since := 0.0  ## seconds in its state
var _from := 0.0  ## where its state's motion began: degrees swung, or metres of rope
var _slew := SWING
var _long := 0.0  ## metres of rope out
var _down := 0.0  ## with the kibble on the pit's floor
var _up := 0.0  ## and wound up over the bin
var _rests := Vector3.ZERO  ## where the kibble rests
var _load: Array[Node3D] = []  ## the lumps in the kibble
var _bound := 0  ## lumps flying into it
var _flights: Array[Dictionary] = []
var _obstacles: Array[Vector3] = []
var _obstacles_at := -1


func _ready() -> void:
	_node = get_parent() as MetalNode
	var model := MODEL.instantiate()
	_put_up_pithead(model)
	_put_up_bin(model)
	for kind: StringName in [&"tan", &"grey"]:
		_lumps[kind] = (model.find_child("lump_" + kind) as MeshInstance3D).mesh
	_lump = float(_extras(model, "lump_tan").get("radius", _lump))
	model.free()
	_reckon_rope()
	_long = _up
	_hang_kibble()
	_stock = Stock.of(self)
	_stock.changed.connect(func(_kind: StringName, _count: int) -> void: _stack())
	_stack()
	_node.worked_out.connect(func(k: int) -> void: _begun.erase(k))
	Style.now().dress(self, &"mine")
	_begin(SWINGING_BACK)
	for risen: Node3D in [_pithead, _bin]:
		var stands := risen.position.y
		risen.position.y -= SINKS
		create_tween().tween_property(risen, ^"position:y", stands, RISES).set_trans(Tween.TRANS_BACK).set_ease(
				Tween.EASE_OUT)


static func _extras(model: Node, named: String) -> Dictionary:
	return (model.find_child(named) as Node).get_meta(&"extras", {})


static func _vector(extras: Dictionary, named: String) -> Vector3:
	var given: Array = extras.get(named, [0.0, 0.0, 0.0])
	return Vector3(given[0], given[1], given[2])


func _shown(model: Node, named: String) -> MeshInstance3D:
	var shown := MeshInstance3D.new()
	shown.name = named.capitalize()
	shown.mesh = (model.find_child(named) as MeshInstance3D).mesh
	return shown


## A node at `at` in `parent` holding `named`, to turn about it.
func _pivot(model: Node, named: String, parent: Node3D, at: Vector3) -> Node3D:
	var pivot := _shown(model, named)
	pivot.position = at
	parent.add_child(pivot)
	return pivot


## A solid box `half` its size either way, its middle `middle` up, in `parent`, that the knight and the grinners
## walk round.
static func _solid(parent: Node3D, half: Vector3, middle: float) -> void:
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


## Stands `made` at `at` facing `facing` on the highest ground under the square `half` either way of it.
func _stand(made: Node3D, at: Vector3, facing: Basis, half: float) -> void:
	made.global_basis = facing
	var high := -INF
	for x: float in [-1.0, 0.0, 1.0]:
		for z: float in [-1.0, 0.0, 1.0]:
			high = maxf(high, ground(at + facing * Vector3(x * half, 0.0, z * half)))
	made.global_position = Vector3(at.x, high, at.z)
	_step_aside(made, half)


## The plinth OUT beyond the rim, and on it the crane, its drum, sheave and rope, and the kibble on the rope.
func _put_up_pithead(model: Node) -> void:
	var plinth := _extras(model, "plinth")
	_plinth = Vector2(float(plinth.get("half", _plinth.x)), float(plinth.get("top", _plinth.y)))
	_pithead = Node3D.new()
	_pithead.name = "Pithead"
	add_child(_pithead)
	var lane := _node.lane()
	_stand(_pithead, _node.rim_at(0.0) - lane * OUT, Basis(Vector3.UP, atan2(lane.x, lane.z)), _plinth.x)
	_pithead.add_child(_shown(model, "plinth"))
	_solid(_pithead, Vector3(_plinth.x, (_plinth.y + 0.6) * 0.5, _plinth.x), (_plinth.y - 0.6) * 0.5)
	_crane = Node3D.new()
	_crane.name = "Crane"
	_pithead.add_child(_crane)
	_crane.add_child(_shown(model, "crane"))
	var crane := _extras(model, "crane")
	_drum = _pivot(model, "drum", _crane, _vector(crane, "drum"))
	_sheave = _pivot(model, "sheave", _crane, _vector(crane, "sheave"))
	_turns = Vector2(float(crane.get("drum_radius", _turns.x)), float(crane.get("sheave_radius", _turns.y)))
	_hang = _vector(crane, "hang")
	_rope = _pivot(model, "rope", _crane, _hang)
	_kibble = Node3D.new()
	_kibble.name = "Kibble"
	_crane.add_child(_kibble)
	_kibble.add_child(_shown(model, "bail"))
	_tub = _shown(model, "kibble")
	_tub.name = "Tub"
	_kibble.add_child(_tub)
	var tub := _extras(model, "kibble")
	_hook = float(tub.get("hook", _hook))
	_tub_size = Vector3(float(tub.get("bottom", _tub_size.x)), float(tub.get("mouth", _tub_size.y)),
			float(tub.get("radius", _tub_size.z)))
	_crane.rotation.y = deg_to_rad(_slew)
	var rests := _pithead.global_transform * Vector3(_hang.x, 0.0, _hang.z)
	_rests = Vector3(rests.x, ground(rests), rests.z)


## The bin where the crane swings the kibble to, under the rope, and its heap.
func _put_up_bin(model: Node) -> void:
	var bin := _extras(model, "bin")
	_bin_size = Vector4(float(bin.get("half", _bin_size.x)), float(bin.get("top", _bin_size.y)),
			float(bin.get("floor", _bin_size.z)), float(bin.get("tier", _bin_size.w)))
	_bin = Node3D.new()
	_bin.name = "Bin"
	add_child(_bin)
	var turned := _pithead.global_basis * Basis(Vector3.UP, deg_to_rad(SWING))
	var over := _pithead.global_position + turned * Vector3(_hang.x, 0.0, _hang.z)
	_stand(_bin, over, turned, _bin_size.x)
	_bin.add_child(_shown(model, "bin"))
	_solid(_bin, Vector3(_bin_size.x, (_bin_size.y + 0.6) * 0.5, _bin_size.x), (_bin_size.y - 0.6) * 0.5)
	var k := 0
	while model.find_child("heap%d" % k):
		var tier := _shown(model, "heap%d" % k)
		tier.visible = false
		_bin.add_child(tier)
		_heap.append(tier)
		k += 1


## The knight, if she stands where `made` rises, steps out of its way, as she does where a tower rises.
func _step_aside(made: Node3D, half: float) -> void:
	var hero := get_tree().get_first_node_in_group(&"player") as Node3D
	if not hero:
		return
	var at := made.to_local(hero.global_position)
	var out := Vector2(at.x, at.z) / (half + CLEAR)
	if maxf(absf(out.x), absf(out.y)) >= 1.0:
		return
	if out.length() < 0.01:
		out = Vector2.UP
	out /= maxf(absf(out.x), absf(out.y))
	hero.global_position = made.to_global(Vector3(out.x, 0.0, out.y) * (half + CLEAR) + Vector3.UP * at.y)


## How much rope is out with the kibble on the pit's floor, and wound up clear of the bin's walls.
func _reckon_rope() -> void:
	var hang := _pithead.global_transform * _hang
	_down = hang.y - (_rests.y + _tub_size.x + _hook)
	var over := _bin.global_position.y + _bin_size.y + CLEARS + _tub_size.x + _hook
	_up = minf(hang.y - over, _down)


## The ground's height under `at`, as its node's.
func ground(at: Vector3) -> float:
	return _node.ground(at)


## Round obstacles for its miners to steer by, each (x, z, radius) in the world: those of _scenery(), and the
## miners. Worked out once a frame. A miner's own round, about where it stands, turns it no way.
func obstacles() -> Array[Vector3]:
	if _obstacles_at == Engine.get_process_frames():
		return _obstacles
	_obstacles_at = Engine.get_process_frames()
	_obstacles = _scenery()
	for miner in _miners:
		_obstacles.append(Vector3(miner.global_position.x, miner.global_position.z, ROUND))
	return _obstacles


## The obstacles but the miners: the ores, the plinth, the bin, the kibble while it is down, and the knight.
func _scenery() -> Array[Vector3]:
	var rounds: Array[Vector3] = []
	for k in _node.ores().size():
		var reach := _node.reach(k)
		if reach > 0.0:
			var at := _node.foot(k)
			rounds.append(Vector3(at.x, at.z, reach))
	for solid: Array in [[_pithead, _plinth.x], [_bin, _bin_size.x]]:
		var at: Vector3 = (solid[0] as Node3D).global_position
		rounds.append(Vector3(at.x, at.z, solid[1] * 1.3))
	if _state in [DOWN, LETTING_DOWN]:
		rounds.append(Vector3(_rests.x, _rests.z, _tub_size.z + 0.04))
	var hero := get_tree().get_first_node_in_group(&"player") as Node3D
	if hero:
		rounds.append(Vector3(hero.global_position.x, hero.global_position.z, 0.35))
	return rounds


func _process(dt: float) -> void:
	_t += dt
	var due := 0 if _t < FIRST else mini(MINERS, 1 + int((_t - FIRST) / COMES))
	while _miners.size() < due:
		_wake()
	if _t >= RISES:
		_work_crane(dt)
	_fly(dt)
	for miner in _miners:
		miner.waits = _gives_way(miner)
		var job: Dictionary = _jobs.get(miner, {})
		if job.is_empty() or job[&"kind"] == &"rest" and not miner.walking() and int(_t * 2.0) != int((_t - dt) * 2.0):
			_assign(miner)


# ---------------------------------------------------------------- the crane

func _work_crane(dt: float) -> void:
	_since += dt
	match _state:
		DOWN:
			if _load.size() >= HOLDS and _bound == 0 and not _jobs.values().any(
					func(j: Dictionary) -> bool: return j.get(&"kind") == &"throw"):
				_begin(WINDING_UP)
		WINDING_UP, LETTING_DOWN:
			var to := _up if _state == WINDING_UP else _down
			var span := absf(to - _from) / WINDS
			var was := _long
			_long = lerpf(_from, to, smoothstep(0.0, 1.0, _since / maxf(span, 0.01)))
			_drum.rotate_x((was - _long) / _turns.x)
			_sheave.rotate_x((_long - was) / _turns.y)
			if _since >= span:
				_begin(SWINGING_OUT if _state == WINDING_UP else DOWN)
		SWINGING_OUT, SWINGING_BACK:
			var to := SWING if _state == SWINGING_OUT else 0.0
			var span := absf(to - _from) / SLEWS
			_slew = lerpf(_from, to, smoothstep(0.0, 1.0, _since / maxf(span, 0.01)))
			_crane.rotation.y = deg_to_rad(_slew)
			if _since >= span:
				_begin(TIPPING if _state == SWINGING_OUT else LETTING_DOWN)
		TIPPING:
			var tipped := smoothstep(0.0, TIPS, _since) - smoothstep(TIPS + TIPPED, 2.0 * TIPS + TIPPED, _since)
			_tub.rotation.x = TIP * tipped
			if _since >= TIPS * 0.7 and not _load.is_empty():
				_pour()
			if _since >= 2.0 * TIPS + TIPPED:
				_tub.rotation.x = 0.0
				_begin(SWINGING_BACK)
	_hang_kibble()


func _begin(state: int) -> void:
	_state = state
	_since = 0.0
	_from = _long if state in [WINDING_UP, LETTING_DOWN] else _slew
	if state == DOWN:
		for miner in _miners:
			if _jobs.get(miner, {}).get(&"kind") == &"wait":
				_throw(miner)


func _hang_kibble() -> void:
	_rope.scale.y = maxf(_long, 0.001)
	_kibble.position = _hang - Vector3(0.0, _long + _hook, 0.0)


## Tips the kibble's lumps into the bin, each landing on the heap a metal in the stock.
func _pour() -> void:
	var inside := _bin_size.x - 0.12
	var top := _bin_size.z + _bin_size.w * (_heap.filter(func(t: Node3D) -> bool: return t.visible).size() + 0.5)
	for lump in _load:
		var lands := _bin.global_transform * Vector3(randf_range(-inside, inside), top, randf_range(-inside, inside))
		var from := lump.global_position
		lump.reparent(self)
		_flights.append({&"lump": lump, &"from": from, &"to": lands, &"t": 0.0, &"span": FALLS, &"arc": 0.0,
			&"falls": true, &"then": func() -> void:
				lump.queue_free()
				_stock.add(Stock.METAL, 1)})
	_load.clear()


## Shows the heap as high as the stock is.
func _stack() -> void:
	var tiers := ceili(float(_stock.count(Stock.METAL)) / PER_TIER)
	for k in _heap.size():
		_heap[k].visible = k < tiers


# ---------------------------------------------------------------- lumps

## A lump of ore of `kind` at `at`, dressed as the mine is.
func _new_lump(kind: StringName, at: Vector3) -> Node3D:
	var lump := Node3D.new()
	lump.name = "Lump"
	var shown := MeshInstance3D.new()
	shown.mesh = _lumps.get(kind, _lumps[&"grey"])
	lump.add_child(shown)
	add_child(lump)
	lump.global_position = at
	lump.rotation = Vector3(randf() * TAU, randf() * TAU, 0.0)
	Style.now().dress(lump, &"mine")
	return lump


## Where the k-th lump lies in the kibble, in the tub's frame.
func _place(k: int) -> Vector3:
	var layer := floorf(k / 4.0)
	var a := TAU * (k % 4) / 4.0 + 0.8 * layer
	var r := _tub_size.z * 0.42
	return Vector3(cos(a) * r, -_tub_size.x + 0.03 + _lump * (0.8 + 1.1 * layer), sin(a) * r)


## Moves each lump in flight along its way, tumbling, and lands those that have arrived.
func _fly(dt: float) -> void:
	for flight: Dictionary in _flights.duplicate():
		var lump: Node3D = flight[&"lump"]
		if not is_instance_valid(lump):
			_flights.erase(flight)
			continue
		flight[&"t"] += dt
		var s := clampf(flight[&"t"] / flight[&"span"], 0.0, 1.0)
		var along := s * s if flight[&"falls"] else s
		var at: Vector3 = (flight[&"from"] as Vector3).lerp(flight[&"to"], along)
		at.y += flight[&"arc"] * 4.0 * s * (1.0 - s)
		lump.global_position = at
		lump.rotate_object_local(Vector3(1.0, 0.4, 0.2).normalized(), dt * 7.0)
		if s >= 1.0:
			_flights.erase(flight)
			var then: Callable = flight[&"then"]
			if then.is_valid():
				then.call()


## Ends `lump`'s flight where it was going.
func _land(lump: Node3D) -> void:
	for flight: Dictionary in _flights.duplicate():
		if flight[&"lump"] == lump:
			flight[&"t"] = flight[&"span"]
	_fly(0.0)


# ---------------------------------------------------------------- the miners

## A miner steps out of the plinth's front, springing up as it comes.
func _wake() -> void:
	var miner := Miner.new()
	miner.name = "Miner%d" % (_miners.size() + 1)
	add_child(miner)
	var front := _pithead.global_basis.z
	miner.global_position = _before_plinth(_miners.size())
	miner.rotation.y = atan2(front.x, front.z)
	miner.scale = Vector3.ONE * 0.2
	create_tween().tween_property(miner, ^"scale", Vector3.ONE, 0.45).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	miner.arrived.connect(_on_arrived.bind(miner))
	miner.struck.connect(_on_struck.bind(miner))
	miner.grabbed.connect(_on_grabbed.bind(miner))
	miner.thrown.connect(_on_thrown.bind(miner))
	miner.done.connect(_on_done.bind(miner))
	_miners.append(miner)
	_jobs[miner] = {&"kind": &"rest"}


## Sends a miner to an ore, the one it broke at last if `last` is any of it left, or else to stand before the plinth.
func _assign(miner: Miner, last := -1) -> void:
	var k := _choose(miner, last)
	if k >= 0:
		var stance: Transform3D = _stance(miner, k)
		_jobs[miner] = {&"kind": &"mine", &"ore": k, &"blows": 0}
		_send(miner, stance.origin, stance.basis.z)
		return
	if _jobs.get(miner, {}).get(&"kind") == &"rest":
		return
	_jobs[miner] = {&"kind": &"rest"}
	_send(miner, _before_plinth(_miners.find(miner)), _pithead.global_basis.z)


## Sends `miner` walking to `to`, to face `face` there, its job noting where it is bound.
func _send(miner: Miner, to: Vector3, face: Vector3) -> void:
	_jobs[miner][&"to"] = to
	miner.go(to, face)


## Where `miner` stands to break ore `k`, and facing how: on the ore's side toward the kibble, or turned from it as
## little as lets it stand where it is not _crowded(); null if no side will do.
func _stance(miner: Miner, k: int) -> Variant:
	var foot := _node.foot(k)
	var toward := _rests - foot
	toward.y = 0.0
	toward = toward.normalized() if toward.length() > 0.01 else _node.lane()
	for turn: float in [0.0, 30.0, -30.0, 60.0, -60.0, 90.0, -90.0]:
		var side := toward.rotated(Vector3.UP, deg_to_rad(turn))
		var stance := miner.stance(foot + side * _node.reach(k) * 0.45, side)
		if not _crowded(stance.origin, miner):
			return stance
	return null


## The ore for a miner: `last` while any of it is left, else one the mine has begun, else a whole one, the nearest
## the kibble first; never one another miner is at, or that it has no _stance() at. -1 if there is none.
func _choose(miner: Miner, last: int) -> int:
	var taken := {}
	for other: Miner in _jobs:
		if other != miner and _jobs[other].has(&"ore"):
			taken[_jobs[other][&"ore"]] = true
	var free := func(k: int) -> bool: return not taken.has(k) and _stance(miner, k) != null
	if last >= 0 and _node.left(last) > 0.0 and free.call(last):
		return last
	var best := INF
	var choice := -1
	for k in _node.ores().size():
		if not (_begun.has(k) and _node.left(k) > 0.0 or _node.left(k) >= 1.0) or not free.call(k):
			continue
		var score := _node.foot(k).distance_to(_rests) - (10.0 if _begun.has(k) else 0.0)
		if score < best:
			best = score
			choice = k
	return choice


## Where the i-th miner comes out of the plinth, and stands while it has no ore to break.
func _before_plinth(i: int) -> Vector3:
	var at := _pithead.global_position + _pithead.global_basis.z * (_plinth.x + 0.3) + _pithead.global_basis.x * (
			0.45 * (i - 1))
	return Vector3(at.x, ground(at), at.z)


## Where a miner lobs a lump from: where it stands, if that is within THROW_REACH of the kibble; else the nearest place
## within it where it is _clear(); else, if there is none, where it stands.
func _throw_from(miner: Miner) -> Vector3:
	var here := miner.global_position
	var off := Vector2(here.x - _rests.x, here.z - _rests.z)
	if off.length() <= THROW_REACH:
		return here
	var scenery := _scenery()
	var best := here
	for share: float in [0.95, 0.8]:
		for turn in range(-4, 5):
			var a := off.angle() + deg_to_rad(20.0 * turn)
			var at := _rests + Vector3(cos(a), 0.0, sin(a)) * THROW_REACH * share
			at.y = ground(at)
			if (best == here or at.distance_to(here) < best.distance_to(here)) and _clear(at, miner, scenery):
				best = at
	return best


## Whether `miner` may stand at `at`: Worker.KEEP_OFF clear of every round in `scenery`, and not _crowded().
func _clear(at: Vector3, miner: Miner, scenery: Array[Vector3]) -> bool:
	for o in scenery:
		if Vector2(at.x - o.x, at.z - o.y).length() < o.z + Worker.KEEP_OFF:
			return false
	return not _crowded(at, miner)


## Whether `at` lies within APART of where the kibble rests, of a miner other than `miner`, or of where one is bound.
func _crowded(at: Vector3, miner: Miner) -> bool:
	var spots: Array[Vector3] = [_rests]
	for other in _miners:
		if other != miner:
			spots.append(other.global_position)
			spots.append(_jobs.get(other, {}).get(&"to", other.global_position))
	for there in spots:
		if Vector2(at.x - there.x, at.z - there.z).length() < APART:
			return true
	return false


## Whether `miner`, on the move, should wait for an earlier miner on the move GIVES_WAY or nearer ahead of it.
func _gives_way(miner: Miner) -> bool:
	if not miner.walking():
		return false
	for other in _miners:
		if other == miner:
			return false
		var off := other.global_position - miner.global_position
		off.y = 0.0
		if other.walking() and not other.waits and off.length() < GIVES_WAY and off.normalized().dot(
				miner.global_basis.z) > 0.3:
			return true
	return false


func _throw(miner: Miner) -> void:
	_jobs[miner][&"kind"] = &"throw"
	miner.throw()


func _on_arrived(miner: Miner) -> void:
	var job: Dictionary = _jobs.get(miner, {})
	match job.get(&"kind"):
		&"mine":
			miner.pick()
		&"carry":
			if _state == DOWN:
				_throw(miner)
			else:
				job[&"kind"] = &"wait"


func _on_struck(at: Vector3, miner: Miner) -> void:
	var job: Dictionary = _jobs.get(miner, {})
	if job.get(&"kind") != &"mine":
		return
	var k: int = job[&"ore"]
	var back := miner.global_position - at
	back.y = 0.0
	Burst.sparks(self, at, back.normalized() * 0.5)
	_begun[k] = true
	var share := 1.0 / (BLOWS * LUMPS)
	_node.take(k, share if _node.left(k) - share > 0.01 else _node.left(k))
	job[&"blows"] += 1
	if job[&"blows"] < BLOWS and _node.left(k) > 0.0:
		return
	var lump := _new_lump(_node.kind(k), at)
	var lies := miner.lump_at()
	lies.y = maxf(lies.y, ground(lies) + _lump * 0.7)
	_flights.append({&"lump": lump, &"from": at, &"to": lies, &"t": 0.0, &"span": HOPS, &"arc": ARCS.x,
		&"falls": false, &"then": Callable()})
	_jobs[miner] = {&"kind": &"gather", &"ore": k, &"lump": lump}
	miner.gather()


func _on_grabbed(miner: Miner) -> void:
	var job: Dictionary = _jobs.get(miner, {})
	if job.get(&"kind") != &"gather":
		return
	_land(job[&"lump"])
	miner.hold(job[&"lump"])


func _on_thrown(miner: Miner) -> void:
	var job: Dictionary = _jobs.get(miner, {})
	if job.get(&"kind") != &"throw":
		return
	var lump := miner.let_go()
	if lump == null:
		return
	var from := lump.global_position
	lump.reparent(self)
	var lies := _place(_load.size() + _bound)
	var to := _tub.global_transform * lies
	_bound += 1
	_flights.append({&"lump": lump, &"from": from, &"to": to, &"t": 0.0, &"span": FLIES,
		&"arc": ARCS.y + ARCS.z * from.distance_to(to), &"falls": false, &"then": func() -> void:
			_bound -= 1
			lump.reparent(_tub)
			lump.position = lies
			_load.append(lump)})
	job.erase(&"lump")


func _on_done(clip: StringName, miner: Miner) -> void:
	var job: Dictionary = _jobs.get(miner, {})
	if clip == &"Gather" and job.get(&"kind") == &"gather":
		job[&"kind"] = &"carry"
		var at := _throw_from(miner)
		_send(miner, at, _rests - at)
	elif clip == &"Throw" and job.get(&"kind") == &"throw":
		_assign(miner, job.get(&"ore", -1))
