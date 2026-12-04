class_name MetalNode
extends ResourceNode
## A metal node, the vein: a shallow pit on a level shelf of ground, its floor FLOOR metres round its middle and
## DEPTH deep, its walls rising to a rim `radius` from the middle, wandering in and out, under a low lip of spoil
## that falls back to the shelf by OUT. In it lie the ores of tools/folio/build_vein.py, tan and grey, and loose
## stones. The Style darkens its earth (Folio: styles/folio/ground.gdshader), and whatever lays the ground leaves
## the round bare() bare of grass: dev/siege.gd passes it to Outdoors.clearings.
##
## Its parent shapes its ground with shape() as it reckons its height(), and lays its own ground UNDER deeper there,
## by under(), for the pit draws its earth itself, finer, in the ground's look, and stands it in a body of its own,
## so the knight walks down into it and out again. It must be placed, and turned, before its parent reckons a height.
##
## Metal comes from it only through a mine (scripts/mine.gd): it is a build site (BuildMenu.SITES) whose builds()
## offer one until it is built, its crane on the rim beyond rim_at(0), letting its kibble down along lane() into the
## lane along the node's +Z that the ores and stones keep clear of.
##
## It joins GROUP. Each ore is a Node3D of ores(), its metadata `kind` tan or grey, with a body the knight walks
## round. take() mines a share of one away, shrinking it into the ground, reach() saying how far it still reaches;
## once all is taken it is `worked_out`, and after REFILLS seconds it rises again, `restored` once it is whole.

signal worked_out(ore: int)
signal restored(ore: int)

const MODEL := preload("res://assets/models/folio_vein.glb")
const GROUP := &"metal_nodes"
## The pit: its floor's radius, its depth below the shelf, the lip's height at the rim and where it meets the shelf,
## and how far its floor and rim wander in and out, as a share of their radii.
const FLOOR := 0.95
const DEPTH := 0.6
const LIP := 0.14
const OUT := 3.0
const WANDER := 0.08
const BUMPS := 0.035
## The level shelf the pit is dug in, its radius and how far beyond it the ground blends back to its own.
const LEVEL := 3.6
const LEVEL_BLEND := 2.5
## How much deeper its parent lays its own ground under the pit, so that the pit's finer earth covers it.
const UNDER := 0.35
## The pit's earth: metres between its rings, and how many spokes round.
const RING := 0.1
const SPOKES := 72
## Each ore: its place from the middle, x and z, and its turn in degrees; the k-th is the model's ore k.
const ORES := [[Vector2(0.95, 0.35), 20.0], [Vector2(0.05, -0.85), 140.0], [Vector2(-0.86, 0.22), 75.0],
	[Vector2(1.45, -0.62), 200.0], [Vector2(-0.62, -1.3), 310.0], [Vector2(-1.62, -0.45), 15.0],
	[Vector2(0.92, -1.48), 260.0], [Vector2(-1.25, 1.12), 100.0]]
## Loose stones strewn over the pit and its lip, kept off the lane.
const STONES := 16
const LANE := 0.45  ## half the lane's width
## Seconds a worked-out ore lies gone, and seconds it takes to rise again; the share of its size it starts at.
const REFILLS := 40.0
const RISES := 10.0
const LEAST := 0.3

## What the build menu calls it.
var title := "Metal node"

var _shape := FastNoiseLite.new()
var _mine: Node3D
var _ores: Array[Node3D] = []
var _left: Array[float] = []
var _reach: Array[float] = []
var _tall: Array[float] = []
var _gone: Array[float] = []
var _bodies: Array[CollisionShape3D] = []


func _init() -> void:
	radius = 2.3
	_shape.seed = 31
	_shape.frequency = 0.9


## The round to leave bare of grass about where it stands in its parent, as Outdoors.clearings takes them.
func bare() -> Array[Vector3]:
	return [Vector3(position.x, position.z, OUT * (1.0 + RAGGED) * 1.15)]


## The height of its parent's ground `h` at x, z, about where it stands in its parent, shaped by it: levelled into
## its shelf and dug into its pit.
func shape(x: float, z: float, h: float) -> float:
	var d := Vector2(x - position.x, z - position.z).length()
	if d >= LEVEL + LEVEL_BLEND:
		return h
	var level := lerpf(position.y, h, smoothstep(LEVEL, LEVEL + LEVEL_BLEND, d))
	return level + _dug(transform.affine_inverse() * Vector3(x, 0.0, z))


## How much deeper than its height() its parent lays its own ground at x, z.
func under(x: float, z: float) -> float:
	return UNDER * (1.0 - smoothstep(OUT - 0.8, OUT, Vector2(x - position.x, z - position.z).length()))


## How far the ground is dug below the shelf, or raised by the lip, at `at` in its own frame.
func _dug(at: Vector3) -> float:
	var r := Vector2(at.x, at.z).length()
	if r >= OUT:
		return 0.0
	var a := atan2(at.x, at.z)
	var wander := 1.0 + WANDER * _shape.get_noise_2d(cos(a) * 1.6, sin(a) * 1.6)
	var lip := radius * wander
	var bottom := FLOOR * (1.0 + WANDER * _shape.get_noise_2d(cos(a) * 1.6 + 9.0, sin(a) * 1.6))
	if r < bottom:
		return -DEPTH + BUMPS * _shape.get_noise_2d(at.x * 2.0 + 20.0, at.z * 2.0)
	if r < lip:
		var t := (r - bottom) / (lip - bottom)
		var floor_bump := BUMPS * _shape.get_noise_2d(at.x * 2.0 + 20.0, at.z * 2.0) * (1.0 - t)
		return -DEPTH + (DEPTH + LIP) * (0.5 - 0.5 * cos(PI * t)) + floor_bump
	return LIP * (0.5 + 0.5 * cos(PI * (r - lip) / (OUT - lip)))


## The pit's floor at its middle, in the world.
func middle() -> Vector3:
	var at := global_position
	at.y = ground(at)
	return at


## The rim's crest `degrees` round from the node's +Z toward its +X, in the world.
func rim_at(degrees: float) -> Vector3:
	var a := deg_to_rad(degrees)
	var r := radius * (1.0 + WANDER * _shape.get_noise_2d(cos(a) * 1.6, sin(a) * 1.6))
	var at := global_transform * Vector3(sin(a) * r, 0.0, cos(a) * r)
	at.y = ground(at)
	return at


## The way from the rim at rim_at(0) to middle(), level: the way a mine's crane faces.
func lane() -> Vector3:
	var way := -global_basis.z
	return Vector3(way.x, 0.0, way.z).normalized()


func _ready() -> void:
	add_to_group(GROUP)
	var model := MODEL.instantiate()
	for k in ORES.size():
		var ore := Node3D.new()
		ore.name = "Ore%d" % (k + 1)
		var piece: MeshInstance3D = model.find_child("ore%d" % k)
		var extras: Dictionary = piece.get_meta(&"extras", {})
		ore.set_meta(&"kind", StringName(extras.get("kind", "grey")))
		var at: Vector2 = ORES[k][0]
		add_child(ore)
		_stand(ore, Vector3(at.x, 0.0, at.y), ORES[k][1])
		var shown := MeshInstance3D.new()
		shown.name = "Ore"
		shown.mesh = piece.mesh
		ore.add_child(shown)
		var body := StaticBody3D.new()
		body.name = "Body"
		body.collision_layer = Layers.SCENERY | Layers.CHARACTERS
		body.collision_mask = 0
		var column := CylinderShape3D.new()
		column.radius = float(extras.get("reach", 0.4)) * 0.85
		column.height = 1.2
		var held := CollisionShape3D.new()
		held.name = "Column"
		held.shape = column
		held.position.y = 0.3
		body.add_child(held)
		ore.add_child(body)
		_ores.append(ore)
		_left.append(1.0)
		_reach.append(float(extras.get("reach", 0.4)))
		_tall.append(float(extras.get("tall", 0.4)))
		_gone.append(0.0)
		_bodies.append(held)
	_strew(model)
	model.free()
	Style.now().dress(self, &"metal_node")
	_dig()
	set_process(false)


## Stands `node` at `at` in its own frame on the ground, leant with it, turned `degrees`.
func _stand(node: Node3D, at: Vector3, degrees: float) -> void:
	node.position = at
	var p := node.global_position
	p.y = ground(p)
	node.global_position = p
	var up := Vector3.UP.lerp(_normal(p), 0.6).normalized()
	node.global_basis = Basis(Quaternion(Vector3.UP, up)) * Basis(Vector3.UP, deg_to_rad(degrees))


func _normal(p: Vector3) -> Vector3:
	const E := 0.08
	return Vector3(ground(p - Vector3(E, 0, 0)) - ground(p + Vector3(E, 0, 0)), 2.0 * E,
			ground(p - Vector3(0, 0, E)) - ground(p + Vector3(0, 0, E))).normalized()


## Strews the model's stones over the pit and its lip, clear of the ores and the lane.
func _strew(model: Node3D) -> void:
	var stones := Node3D.new()
	stones.name = "Stones"
	add_child(stones)
	var rng := RandomNumberGenerator.new()
	rng.seed = 7
	var placed := 0
	while placed < STONES:
		var r := sqrt(rng.randf()) * (OUT - 0.2)
		var a := rng.randf() * TAU
		var at := Vector3(sin(a) * r, 0.0, cos(a) * r)
		if at.z > 0.0 and absf(at.x) < LANE:
			continue
		if ORES.any(func(o: Array) -> bool: return Vector2(at.x, at.z).distance_to(o[0]) < 0.6):
			continue
		var stone := MeshInstance3D.new()
		stone.name = "Stone%d" % (placed + 1)
		stone.mesh = (model.find_child("stone%d" % (placed % 4)) as MeshInstance3D).mesh
		stone.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		stones.add_child(stone)
		_stand(stone, at, rng.randf() * 360.0)
		stone.scale = Vector3.ONE * rng.randf_range(0.7, 1.3)
		placed += 1


## Lays the pit's earth, rings round its middle out to OUT, in the look of its parent's ground, and its body.
func _dig() -> void:
	var look: Material = null
	var land := get_parent().get_node_or_null(^"Ground") if get_parent() else null
	if land:
		var first := land.find_children("*", "MeshInstance3D", false, false)
		if not first.is_empty():
			look = (first[0] as MeshInstance3D).mesh.surface_get_material(0)
	var rings := int(ceil(OUT / RING))
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for j in rings + 1:
		for i in (1 if j == 0 else SPOKES):
			var a := TAU * i / SPOKES
			var r := OUT * j / rings
			var at := global_transform * Vector3(sin(a) * r, 0.0, cos(a) * r)
			at.y = ground(at)
			st.set_normal(_normal(at))
			st.set_uv(Vector2(at.x, at.z))
			st.add_vertex(to_local(at))
	for i in SPOKES:
		st.add_index(0)
		st.add_index(1 + (i + 1) % SPOKES)
		st.add_index(1 + i)
	for j in range(1, rings):
		for i in SPOKES:
			var a := 1 + (j - 1) * SPOKES + i
			var b := 1 + (j - 1) * SPOKES + (i + 1) % SPOKES
			var c := a + SPOKES
			var d := b + SPOKES
			for q in [a, b, d, a, d, c]:
				st.add_index(q)
	st.generate_tangents()
	if look:
		st.set_material(look)
	var earth := st.commit()
	var shown := MeshInstance3D.new()
	shown.name = "Earth"
	shown.mesh = earth
	shown.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(shown)
	var body := StaticBody3D.new()
	body.name = "Pit"
	body.collision_layer = Layers.SCENERY
	body.collision_mask = 0
	var held := CollisionShape3D.new()
	held.shape = earth.create_trimesh_shape()
	body.add_child(held)
	add_child(body)


# ---------------------------------------------------------------- the build site

## What can be built here: a mine, until one is. Each is {id, title, about}.
func builds() -> Array[Dictionary]:
	if is_instance_valid(_mine):
		return []
	return [{&"id": &"mine", &"title": "Mine",
		&"about": "Clockwork miners break the pit's ore for metal, and it grows back."}]


## Builds what `id` names, if it may be built here, and gives it back.
func build(id: StringName) -> Node3D:
	if id != &"mine" or is_instance_valid(_mine):
		return null
	_mine = Mine.new()
	_mine.name = "Mine"
	add_child(_mine)
	return _mine


# ---------------------------------------------------------------- its ores

## Its ores' nodes, whole or not.
func ores() -> Array[Node3D]:
	return _ores


func kind(k: int) -> StringName:
	return _ores[k].get_meta(&"kind")


## The share of ore k still to be mined.
func left(k: int) -> float:
	return _left[k]


## Where ore k lies, at its foot, in the world.
func foot(k: int) -> Vector3:
	return _ores[k].global_position


## How far ore k reaches from its foot, as much of it as is left; 0 while it is gone.
func reach(k: int) -> float:
	return _reach[k] * lerpf(LEAST, 1.0, _left[k]) if _ores[k].visible else 0.0


## Mines `share` of ore k away, shrinking it into the ground; once all of it is taken it is worked out.
func take(k: int, share: float) -> void:
	if _left[k] <= 0.0:
		return
	_gone[k] = 0.0
	_left[k] = maxf(_left[k] - share, 0.0)
	_size(k, _left[k])
	if _left[k] <= 0.0:
		_ores[k].visible = false
		_bodies[k].disabled = true
		worked_out.emit(k)
		set_process(true)


## Shows ore k at `share` of its size, sunk as much into the ground.
func _size(k: int, share: float) -> void:
	var shown := _ores[k].get_node(^"Ore") as Node3D
	var s := lerpf(LEAST, 1.0, share)
	shown.scale = Vector3.ONE * s
	shown.position.y = -_tall[k] * (1.0 - s) * 0.5


func _process(dt: float) -> void:
	var busy := false
	for k in _ores.size():
		if _left[k] >= 1.0:
			continue
		if _left[k] > 0.0 and _ores[k].visible and _gone[k] == 0.0:
			continue  # partly mined, and no longer refilling
		busy = true
		_gone[k] += dt
		if _gone[k] < REFILLS:
			continue
		if not _ores[k].visible:
			_ores[k].visible = true
			_bodies[k].disabled = false
		_left[k] = minf((_gone[k] - REFILLS) / RISES, 1.0)
		_size(k, _left[k])
		if _left[k] >= 1.0:
			_gone[k] = 0.0
			restored.emit(k)
	if not busy:
		set_process(false)
