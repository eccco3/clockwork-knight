class_name Mine
extends Works
## A mine, the Works a metal node (scripts/metal_node.gd) builds. Its pithead (tools/folio/pithead.py) rises out of
## the ground: a Crane (scripts/crane.gd) on a stone plinth on the pit's rim, OUT beyond the node's rim_at(0), turned
## to the pit along its lane(), and an ore bin on the shelf beside it, Crane.SWING degrees round toward the node's -X.
## Out of the plinth's front come MINERS clockwork miners (scripts/miner.gd) to break the pit's ores for ever.
##
## A miner picks at an ore no other miner is at: the one it broke at last while any of it is left, else one the mine
## has begun, else a whole one, the nearest the kibble first. It stands on the ore's side toward the kibble, or as
## near it as keeps it APART from the kibble and the other miners. Every blow takes a share of the ore
## (MetalNode.take), and every BLOWS blows a lump of its kind breaks loose at the miner's feet, LUMPS to an ore, after
## which the ore is worked out and refills. The miner takes the lump up, turns to the crane's kibble and lobs it in,
## first walking, if it stands farther off than THROW_REACH, to the nearest place within it clear of the ores and the
## other miners; while the kibble is up, it waits with its lump. Each lump the crane tips into the bin adds a metal to
## the scene's Stock. Those with no ore to break stand before the plinth. The bin's heap shows the stock, a tier for
## every PER_TIER.
##
## Its miners steer round each other too. Of two on the move close together, the later one waits for the earlier to
## go by.

const MODEL := preload("res://assets/models/folio_vein.glb")
const MINERS := 3
const BLOWS := 3
const LUMPS := 4
const PER_TIER := 6
## Metres beyond the rim's crest the crane's post stands.
const OUT := 0.48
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
## Seconds the pithead takes to rise from SINKS metres below.
const RISES := 1.6
const SINKS := 2.4

var _node: MetalNode
var _pithead: Node3D
var _crane: Crane
var _bin: Node3D
var _heap: Array[Node3D] = []
var _lumps := {}  ## each kind's lump
var _miners: Array[Miner] = []
var _begun := {}  ## the ores it has broken into and not yet worked out
var _plinth := Vector2(0.46, 0.5)  ## half its width, its top
var _lump := 0.055  ## a lump's radius
var _bin_size := Vector4(0.435, 0.34, 0.05, 0.07)  ## the bin's outer half width, walls' top, floor, and each tier
var _flights: Array[Lob] = []


## A lump on its way, tumbling, from `from` to `to` in `span` seconds: rising `arc` metres over the straight way, or,
## if it `falls`, dropping ever faster. `then` is called once it is there.
class Lob:
	var lump: Node3D
	var from: Vector3
	var to: Vector3
	var span: float
	var arc: float
	var falls: bool
	var then: Callable
	var t := 0.0


func _ready() -> void:
	_node = get_parent() as MetalNode
	var model := MODEL.instantiate()
	_put_up_pithead(model)
	_put_up_bin(model)
	for kind: StringName in [&"tan", &"grey"]:
		_lumps[kind] = (model.find_child("lump_" + kind) as MeshInstance3D).mesh
	_lump = float(extras(model, "lump_tan").get("radius", _lump))
	model.free()
	_crane.lump_radius = _lump
	_crane.reckon_rope(_bin.global_position.y + _bin_size.y)
	_show_stock(_heap, Stock.METAL, PER_TIER)
	_node.worked_out.connect(func(k: int) -> void: _begun.erase(k))
	Style.now().dress(self, &"mine")
	for risen: Node3D in [_pithead, _bin]:
		var stands := risen.position.y
		risen.position.y -= SINKS
		create_tween().tween_property(risen, ^"position:y", stands, RISES).set_trans(Tween.TRANS_BACK).set_ease(
				Tween.EASE_OUT)


## Stands `made` at `at` facing `facing` on the highest ground under the square `half` either way of it.
func _stand(made: Node3D, at: Vector3, facing: Basis, half: float) -> void:
	made.global_basis = facing
	var high := -INF
	for x: float in [-1.0, 0.0, 1.0]:
		for z: float in [-1.0, 0.0, 1.0]:
			high = maxf(high, ground(at + facing * Vector3(x * half, 0.0, z * half)))
	made.global_position = Vector3(at.x, high, at.z)
	Player.make_way(made, Vector2.ONE * half)


## The plinth OUT beyond the rim, and on it the crane.
func _put_up_pithead(model: Node) -> void:
	var plinth := extras(model, "plinth")
	_plinth = Vector2(float(plinth.get("half", _plinth.x)), float(plinth.get("top", _plinth.y)))
	_pithead = Node3D.new()
	_pithead.name = "Pithead"
	add_child(_pithead)
	var lane := _node.lane()
	_stand(_pithead, _node.rim_at(0.0) - lane * OUT, Basis(Vector3.UP, atan2(lane.x, lane.z)), _plinth.x)
	_pithead.add_child(shown(model, "plinth"))
	solid(_pithead, Vector3(_plinth.x, (_plinth.y + 0.6) * 0.5, _plinth.x), (_plinth.y - 0.6) * 0.5)
	_crane = Crane.new()
	_crane.name = "Crane"
	_pithead.add_child(_crane)
	_crane.put_up(model, ground)
	_crane.landed.connect(_on_landed)
	_crane.poured.connect(_on_poured)


## The bin where the crane swings the kibble to, under the rope, and its heap.
func _put_up_bin(model: Node) -> void:
	var bin := extras(model, "bin")
	_bin_size = Vector4(float(bin.get("half", _bin_size.x)), float(bin.get("top", _bin_size.y)),
			float(bin.get("floor", _bin_size.z)), float(bin.get("tier", _bin_size.w)))
	_bin = Node3D.new()
	_bin.name = "Bin"
	add_child(_bin)
	var turned := _pithead.global_basis * Basis(Vector3.UP, deg_to_rad(Crane.SWING))
	var over := _pithead.global_position + turned * Vector3(_crane.hang.x, 0.0, _crane.hang.z)
	_stand(_bin, over, turned, _bin_size.x)
	_bin.add_child(shown(model, "bin"))
	solid(_bin, Vector3(_bin_size.x, (_bin_size.y + 0.6) * 0.5, _bin_size.x), (_bin_size.y - 0.6) * 0.5)
	var k := 0
	while model.find_child("heap%d" % k):
		var tier := shown(model, "heap%d" % k)
		tier.visible = false
		_bin.add_child(tier)
		_heap.append(tier)
		k += 1


## The nearer of the plinth's and the bin's.
func approach(from: Vector3, clear: float) -> Vector3:
	var plinth := beside(_pithead, Vector2.ONE * _plinth.x, from, clear)
	var bin := beside(_bin, Vector2.ONE * _bin_size.x, from, clear)
	return plinth if from.distance_to(plinth) < from.distance_to(bin) else bin


## Its scenery, and each miner.
func _rounds() -> Array[Vector3]:
	var rounds := _scenery()
	for miner in _miners:
		rounds.append(Vector3(miner.global_position.x, miner.global_position.z, ROUND))
	return rounds


## The obstacles but the miners: the ores, the plinth, the bin, the kibble while it is down, and the knight.
func _scenery() -> Array[Vector3]:
	var rounds: Array[Vector3] = []
	for k in _node.ores().size():
		var reach := _node.reach(k)
		if reach > 0.0:
			var at := _node.foot(k)
			rounds.append(Vector3(at.x, at.z, reach))
	for block: Array in [[_pithead, _plinth.x], [_bin, _bin_size.x]]:
		var at: Vector3 = (block[0] as Node3D).global_position
		rounds.append(Vector3(at.x, at.z, block[1] * 1.3))
	rounds.append_array(_crane.in_the_way())
	rounds.append_array(_hero_round())
	return rounds


func _process(dt: float) -> void:
	_t += dt
	while _miners.size() < _due(MINERS):
		_wake()
	if _t >= RISES:
		_crane.work(dt, _jobs.values().any(func(j: Dictionary) -> bool: return j.get(&"kind") == &"throw"))
	_fly(dt)
	for miner in _miners:
		miner.waits = _gives_way(miner)
		if _seeks_work(miner, dt):
			_assign(miner)


# ---------------------------------------------------------------- lumps

## A lump of ore of `kind` at `at`, dressed as the mine is.
func _new_lump(kind: StringName, at: Vector3) -> Node3D:
	var lump := Node3D.new()
	lump.name = "Lump"
	var piece := MeshInstance3D.new()
	piece.mesh = _lumps.get(kind, _lumps[&"grey"])
	lump.add_child(piece)
	add_child(lump)
	lump.global_position = at
	lump.rotation = Vector3(randf() * TAU, randf() * TAU, 0.0)
	Style.now().dress(lump, &"mine")
	return lump


## Sends `lump` on its way, as a Lob.
func _lob(lump: Node3D, from: Vector3, to: Vector3, span: float, arc: float, falls := false, then := Callable()) -> void:
	var lob := Lob.new()
	lob.lump = lump
	lob.from = from
	lob.to = to
	lob.span = span
	lob.arc = arc
	lob.falls = falls
	lob.then = then
	_flights.append(lob)


## Moves each lump on its way, tumbling, and lands those that have arrived.
func _fly(dt: float) -> void:
	for lob: Lob in _flights.duplicate():
		if not is_instance_valid(lob.lump):
			_flights.erase(lob)
			continue
		lob.t += dt
		var s := clampf(lob.t / lob.span, 0.0, 1.0)
		var at := lob.from.lerp(lob.to, s * s if lob.falls else s)
		at.y += lob.arc * 4.0 * s * (1.0 - s)
		lob.lump.global_position = at
		lob.lump.rotate_object_local(Vector3(1.0, 0.4, 0.2).normalized(), dt * 7.0)
		if s >= 1.0:
			_flights.erase(lob)
			if lob.then.is_valid():
				lob.then.call()


## Ends `lump`'s way where it was going.
func _land(lump: Node3D) -> void:
	for lob: Lob in _flights.duplicate():
		if lob.lump == lump:
			lob.t = lob.span
	_fly(0.0)


## Tips `lumps` out of the kibble into the bin, each landing on the heap a metal in the stock.
func _on_poured(lumps: Array[Node3D]) -> void:
	var inside := _bin_size.x - 0.12
	var top := _bin_size.z + _bin_size.w * (_heap.filter(func(t: Node3D) -> bool: return t.visible).size() + 0.5)
	for lump in lumps:
		var lands := _bin.global_transform * Vector3(randf_range(-inside, inside), top, randf_range(-inside, inside))
		var from := lump.global_position
		lump.reparent(self)
		_lob(lump, from, lands, FALLS, 0.0, true, func() -> void:
			lump.queue_free()
			_stock.add(Stock.METAL, 1))


# ---------------------------------------------------------------- the miners

## A miner steps out of the plinth's front, springing up as it comes.
func _wake() -> void:
	var miner := Miner.new()
	miner.name = "Miner%d" % (_miners.size() + 1)
	add_child(miner)
	_spring(miner, _before_plinth(_miners.size()), _pithead.global_basis.z)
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
	var toward_kibble := _crane.rests - foot
	toward_kibble.y = 0.0
	toward_kibble = toward_kibble.normalized() if toward_kibble.length() > 0.01 else _node.lane()
	for turn: float in [0.0, 30.0, -30.0, 60.0, -60.0, 90.0, -90.0]:
		var side := toward_kibble.rotated(Vector3.UP, deg_to_rad(turn))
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
		var score := _node.foot(k).distance_to(_crane.rests) - (10.0 if _begun.has(k) else 0.0)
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
	var rests := _crane.rests
	var off := Vector2(here.x - rests.x, here.z - rests.z)
	if off.length() <= THROW_REACH:
		return here
	var scenery := _scenery()
	var best := here
	for share: float in [0.95, 0.8]:
		for turn in range(-4, 5):
			var a := off.angle() + deg_to_rad(20.0 * turn)
			var at := rests + Vector3(cos(a), 0.0, sin(a)) * THROW_REACH * share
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
	var spots: Array[Vector3] = [_crane.rests]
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


## The kibble is down: the miners waiting with lumps throw them.
func _on_landed() -> void:
	for miner in _miners:
		if _jobs.get(miner, {}).get(&"kind") == &"wait":
			_throw(miner)


func _on_arrived(miner: Miner) -> void:
	var job: Dictionary = _jobs.get(miner, {})
	match job.get(&"kind"):
		&"mine":
			miner.pick()
		&"carry":
			if _crane.waiting():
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
	_lob(lump, at, lies, HOPS, ARCS.x)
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
	var lies := _crane.make_room()
	var to := _crane.in_kibble(lies)
	_lob(lump, from, to, FLIES, ARCS.y + ARCS.z * from.distance_to(to), false, _crane.catch.bind(lump, lies))
	job.erase(&"lump")


func _on_done(clip: StringName, miner: Miner) -> void:
	var job: Dictionary = _jobs.get(miner, {})
	if clip == &"Gather" and job.get(&"kind") == &"gather":
		job[&"kind"] = &"carry"
		var at := _throw_from(miner)
		_send(miner, at, _crane.rests - at)
	elif clip == &"Throw" and job.get(&"kind") == &"throw":
		_assign(miner, job.get(&"ore", -1))
