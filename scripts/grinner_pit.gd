class_name GrinnerPit
extends Node3D
## A grinner pit, the other source of enemies beside the camps: a shaft in the ground (Folio's is tools/folio/pit.py)
## out of which a walking grinner climbs every `every` seconds, give or take a share VARIES, the first FIRST seconds
## in, while fewer than CAP of all the pits' grinners stand; else it tries again RETRY seconds later. Each climbs up
## its front wall (Enemy.climb_out) onto the rim at the pit's +Z, SPREAD degrees either way, and raids (Enemy.raiding):
## it makes for the clockwork core, falling on her or on any of her buildings it meets within SIGHT on the way. A
## fallen one lies, sinks away (Enemy.bury) and is laid by until the pit sends it out again; brood() lists them all.
##
## About the mouth the ground lies level out to the model's apron and blends back to its own over BLEND. Its parent
## shapes its ground with shape() as it reckons its height(), and lays its own by under() below the shaft's floor at
## every point of the land's one-metre grid whose cells lie wholly within the pit's own earth, which it draws, finer,
## open over the mouth, out a CELL beyond the blend (Outdoors.lay_fine). It must be placed, and turned, before its
## parent reckons a height. A column on CHARACTERS keeps figures out of the mouth without stopping missiles,
## and the windlass's posts block them as solids do; both stand in figures' way (Obstacles). It joins GROUP;
## whatever lays the ground leaves bare() bare of grass: dev/siege.gd passes it to Outdoors.clearings.

const GROUP := &"grinner_pits"
const MODEL := preload("res://assets/models/folio_pit.glb")
const FIRST := 12.0
const EVERY := 24.0
const VARIES := 0.3
const CAP := 12
const RETRY := 2.0
const SIGHT := 6.0
const SPREAD := 20.0
const BLEND := 2.0
const CELL := sqrt(2.0)
const DEEPER := 0.3
## Its earth: metres between its rings, and how many spokes round.
const RING := 0.15
const SPOKES := 64
## The trodden earth the Style darkens about the mouth, its radius and how far its edge wanders, as a share of that.
const TRODDEN := 2.0
const RAGGED := 0.16

@export var every := EVERY

var _mouth := 0.55
var _depth := 1.6
var _climbs := 0.85
var _apron := 1.25
var _posts: Array = []
var _brood := Node3D.new()
var _next := 0.0
var _sent := 0
var _rng := RandomNumberGenerator.new()


func _init() -> void:
	var model := MODEL.instantiate()
	model.name = "Model"
	add_child(model)
	var extras: Dictionary = Works.extras(model, "pit")
	_mouth = extras.get("mouth", _mouth)
	_depth = extras.get("depth", _depth)
	_climbs = extras.get("climbs", _climbs)
	_apron = extras.get("apron", _apron)
	_posts = extras.get("posts", _posts)


func _ready() -> void:
	add_to_group(GROUP)
	_rng.seed = hash(position)
	_next = FIRST * _rng.randf_range(1.0 - VARIES, 1.0 + VARIES)
	Style.now().dress(self, &"grinner_pit")
	Outdoors.lay_fine(self, ground, reach(), _mouth, RING, SPOKES)
	_build_body()
	_brood.name = "Brood"
	_brood.top_level = true
	add_child(_brood)


func _process(dt: float) -> void:
	_next -= dt
	if _next > 0.0:
		return
	if standing(get_tree()) >= CAP:
		_next = RETRY
		return
	_next = every * _rng.randf_range(1.0 - VARIES, 1.0 + VARIES)
	send()


## How many of all the pits' grinners stand, climbing out or raiding.
static func standing(tree: SceneTree) -> int:
	var count := 0
	for pit: GrinnerPit in tree.get_nodes_in_group(GROUP):
		count += pit.brood().filter(func(g: Enemy) -> bool: return g.health.alive()).size()
	return count


## Every grinner it has sent out, standing, fallen or laid by.
func brood() -> Array[Enemy]:
	var all: Array[Enemy] = []
	all.assign(_brood.get_children().filter(func(n: Node) -> bool: return n is Enemy))
	return all


## Sends a grinner climbing out of it now, one laid by if it has one.
func send() -> void:
	var a := deg_to_rad(_rng.randf_range(-SPREAD, SPREAD))
	var way := global_basis * Vector3(sin(a), 0.0, cos(a))
	var at := global_position + way * _climbs
	var laid := brood().filter(func(g: Enemy) -> bool: return not g.visible)
	var g: Enemy = laid[0] if not laid.is_empty() else Grinner.new()
	g.position = Vector3(at.x, ground(at), at.z)
	g.rotation.y = atan2(way.x, way.z)
	if laid.is_empty():
		_hatch(g)
	else:
		g.revive()
	g.climb_out()


## The round to leave bare of grass about where it stands in its parent, as Outdoors.clearing() has it: its apron.
func bare() -> Array[Vector3]:
	return [Outdoors.clearing(position, _apron, RAGGED)]


## The height of its parent's ground `h` at x, z, about where it stands in its parent, levelled about the mouth.
func shape(x: float, z: float, h: float) -> float:
	var d := Vector2(x - position.x, z - position.z).length()
	return lerpf(position.y, h, smoothstep(_apron, _apron + BLEND, d))


## How much deeper than its height() its parent lays its own ground at x, z.
func under(x: float, z: float) -> float:
	return _depth + DEEPER if Vector2(x - position.x, z - position.z).length() < reach() - CELL else 0.0


## How far out its own earth reaches.
func reach() -> float:
	return _apron + BLEND + CELL


## The height of the ground under `at`: its parent's, or its own level.
func ground(at: Vector3) -> float:
	var parent := get_parent()
	if parent and parent.has_method(&"height"):
		return parent.call(&"height", at.x, at.z)
	return global_position.y


## Takes `g`, new, into its brood, raiding, to lie and sink away once it falls.
func _hatch(g: Enemy) -> void:
	_sent += 1
	g.name = "%sGrinner%d" % [name, _sent]
	g.sight = SIGHT
	g.raiding = true
	g.health.died.connect(g.bury.unbind(1))
	_brood.add_child(g)


## The column in the mouth, standing in figures' way only, and the posts' bodies, and their footprints.
func _build_body() -> void:
	var mouth := StaticBody3D.new()
	mouth.name = "Mouth"
	mouth.collision_layer = Layers.CHARACTERS
	mouth.collision_mask = 0
	var column := CylinderShape3D.new()
	column.radius = _mouth
	column.height = 2.0
	var held := CollisionShape3D.new()
	held.shape = column
	mouth.add_child(held)
	add_child(mouth)
	var footprints: Array[Footprint] = [Footprint.round_at(global_position, _mouth)]
	for post: Array in _posts:
		var stands := Node3D.new()
		stands.name = "Post"
		stands.position = Vector3(post[0], 0.0, post[1])
		add_child(stands)
		Works.solid(stands, Vector3(post[2], post[3] * 0.5, post[2]), post[3] * 0.5)
		footprints.append(Footprint.box_of(stands, Vector2.ONE * post[2]))
	Obstacles.stand(self, footprints)
