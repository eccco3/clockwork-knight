class_name LumberNode
extends ResourceNode
## A lumber node: a grove of six trees (tools/folio/build_grove.py) packed close in a ragged round of darkened earth
## `radius` metres across its middle, twice a tower's base across its diagonal (Tower's span 0.82: 2 x 0.82 x
## sqrt 2), which the Style draws on the ground (Folio: styles/folio/ground.gdshader). It stands where it is put,
## each tree on its parent's ground where the parent has height(x, z). Whatever lays the ground leaves the round
## bare() bare of grass: dev/siege.gd passes it to Outdoors.clearings.
##
## Lumber comes from it only through a lumberyard (scripts/lumberyard.gd), which stands all within its round: it is
## a build site (BuildMenu.SITES) whose builds() offer one until it is built, its woodshed in the gap on the rim
## that shed_at() says. The knight can't fell its trees, and walks round their trunks.
##
## It joins GROUP. Each tree is a Node3D of trees(), holding its two detail levels and a shadow caster, its stump,
## its felled top and its trunk's body. A tree stands until fell() brings it down along a way fall_way() found
## clear; it falls about its cut, out of the grove, and fades as it falls (Style.fade), gone just before it would
## meet the ground, `fallen` as it goes; its stump stands a while, then a new tree springs from it and grows,
## `grown` once it stands. life() says where each tree is in that; shake() shivers one at a blow.

signal fallen(tree: int)
signal grown(tree: int)

enum { STANDING, FALLING, STUMP, GROWING }

const MODEL := preload("res://assets/models/folio_grove.glb")
const GROUP := &"lumber_nodes"
## Each tree: its place across the round from the middle, x and z, and its turn in degrees, which leans it outward;
## the k-th is the model's tree k.
const STANDS := [[Vector2(0.08, 0.04), 0.0], [Vector2(0.39, 1.45), -75.0], [Vector2(1.42, 0.07), -3.0],
	[Vector2(0.51, -1.41), 70.0], [Vector2(-1.11, -0.93), 140.0], [Vector2(-1.30, 0.75), 210.0]]
## Where a lumberyard's woodshed stands: in the gap on the rim between the last tree and the second, its middle so
## many degrees round from +Z toward +X and so many metres from the middle, its front to the middle.
const SHED := Vector2(337.5, 1.98)
## Metres from the camera where the trees go coarse.
const COARSE := 26.0
## The trunk's body: as tall as this, and this much wider than the trunk.
const BODY := Vector2(4.0, 0.06)
## How far along a tree from where it is cut its crown begins: tools/folio/grove.py's CROWN_FLOOR less its CUT.
const CROWN_FROM := 2.2
## A falling tree: gravity, and the shares of the way down at which it begins to fade and has faded away, just
## short of the ground. Past half faded it casts no shadow.
const GRAVITY := 9.8
const FADES := Vector2(0.12, 0.9)
## Seconds a stump stands before a new tree springs from it; seconds the tree takes to grow, from the share of its
## height it starts at; how deep the stump sinks, from three tenths of the way through its growing to eight.
const STUMP_STANDS := 12.0
const GROWS := 45.0
const SAPLING := 0.06
const STUMP_SINK := 0.9

## What the build menu calls it.
var title := "Lumber node"


class Stand:
	var tree: Node3D
	var whole: Node3D
	var top: Node3D
	var caster: Node3D  ## what casts the felled top's shadow
	var stump: MeshInstance3D
	var life := STANDING
	var t := 0.0
	var trunk := 0.2  ## the trunk's radius a metre up
	var cut := Vector3.ZERO  ## where it is cut through, from its foot, in its own frame
	var reach := 6.0  ## from the cut to the crown's farthest
	var crown := 1.0  ## from the trunk to the crown's farthest out
	var way := Vector3.ZERO
	var angle := 0.0
	var spin := 0.0
	var rest := PI * 0.5
	var butt := Vector3.ZERO  ## where its cut end would come to rest
	var shake := 0.0
	var shake_t := 0.0
	var shake_axis := Vector3.RIGHT


var _trees: Array[Node3D] = []
var _stands: Array[Stand] = []
var _yard: Node3D


## The round to leave bare of grass about where it stands in its parent, as Outdoors.clearings takes it: the earth,
## wider by its trodden fringe.
func bare() -> Array[Vector3]:
	return [Vector3(position.x, position.z, radius * (1.0 + RAGGED) * 1.2)]


## Where a lumberyard's woodshed stands, on the ground, and the way it faces, its +Z to the middle: SHED.
func shed_at() -> Transform3D:
	var a := deg_to_rad(SHED.x)
	var at := global_transform * (Vector3(sin(a), 0.0, cos(a)) * SHED.y)
	at.y = ground(at)
	var inward := global_position - at
	return Transform3D(Basis(Vector3.UP, atan2(inward.x, inward.z)), at)


func _init() -> void:
	radius = 2.32


func _ready() -> void:
	add_to_group(GROUP)
	var model := MODEL.instantiate()
	for k in STANDS.size():
		var tree := Node3D.new()
		tree.name = "Tree%d" % (k + 1)
		tree.set_meta(&"form", k)
		var at: Vector2 = STANDS[k][0]
		tree.position = Vector3(at.x, 0.0, at.y)
		tree.rotation.y = deg_to_rad(STANDS[k][1])
		add_child(tree)
		tree.global_position.y = ground(tree.global_position)
		var s := Stand.new()
		s.tree = tree
		var fine: MeshInstance3D = model.find_child("tree%d_lod0" % k)
		var extras: Dictionary = fine.get_meta(&"extras", {})
		s.trunk = float(extras.get("trunk", 0.25))
		s.whole = _levels(tree, "Whole", fine.mesh, (model.find_child("tree%d_lod1" % k) as MeshInstance3D).mesh)
		var felled: MeshInstance3D = model.find_child("tree%d_felled_lod0" % k)
		var top: Dictionary = felled.get_meta(&"extras", {})
		var cut: Array = top.get("cut", [0.0, 0.32, 0.0])
		s.cut = Vector3(cut[0], cut[1], cut[2])
		s.reach = float(top.get("reach", 6.0))
		s.crown = float(top.get("crown", 1.0))
		s.top = Node3D.new()
		s.top.name = "Felled"
		s.top.visible = false
		tree.add_child(s.top)
		var coarse: MeshInstance3D = model.find_child("tree%d_felled_lod1" % k)
		var levels := _levels(s.top, "Levels", felled.mesh, coarse.mesh)
		levels.position = -s.cut
		s.caster = levels.get_node(^"Shadow")
		s.stump = MeshInstance3D.new()
		s.stump.name = "Stump"
		s.stump.mesh = (model.find_child("tree%d_stump" % k) as MeshInstance3D).mesh
		s.stump.visible = false
		tree.add_child(s.stump)
		var body := StaticBody3D.new()
		body.name = "Trunk"
		body.collision_layer = Layers.SCENERY | Layers.CHARACTERS
		body.collision_mask = 0
		var column := CylinderShape3D.new()
		column.radius = s.trunk + BODY.y
		column.height = BODY.x
		var shape := CollisionShape3D.new()
		shape.shape = column
		shape.position.y = BODY.x * 0.5 - 0.5
		body.add_child(shape)
		tree.add_child(body)
		_trees.append(tree)
		_stands.append(s)
	model.free()
	Style.now().dress(self, &"lumber_node")
	set_process(false)


## A holder under `parent` of a tree's two detail levels, each shown at its distance, and its shadow caster.
func _levels(parent: Node3D, named: String, fine: Mesh, coarse: Mesh) -> Node3D:
	var holder := Node3D.new()
	holder.name = named
	parent.add_child(holder)
	for level: Mesh in [fine, coarse]:
		var shown := MeshInstance3D.new()
		shown.name = "Fine" if level == fine else "Coarse"
		shown.mesh = level
		shown.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if level == fine:
			shown.visibility_range_end = COARSE
		else:
			shown.visibility_range_begin = COARSE
		holder.add_child(shown)
	var caster := MeshInstance3D.new()
	caster.name = "Shadow"
	caster.mesh = coarse
	caster.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	holder.add_child(caster)
	return holder


# ---------------------------------------------------------------- the build site

## What can be built here: a lumberyard, until one is. Each is {id, title, about}.
func builds() -> Array[Dictionary]:
	if is_instance_valid(_yard):
		return []
	return [{&"id": &"lumberyard", &"title": "Lumberyard",
		&"about": "Clockwork lumberjacks fell the grove for lumber, and it grows again."}]


## Builds what `id` names, if it may be built here, and gives it back.
func build(id: StringName) -> Node3D:
	if id != &"lumberyard" or is_instance_valid(_yard):
		return null
	_yard = Lumberyard.new()
	_yard.name = "Lumberyard"
	add_child(_yard)
	return _yard


# ---------------------------------------------------------------- its trees

## Its trees' nodes, standing or not.
func trees() -> Array[Node3D]:
	return _trees


func life(k: int) -> int:
	return _stands[k].life


## Where tree k stands, at its foot.
func foot(k: int) -> Vector3:
	return _trees[k].global_position


## Its trunk's radius a metre up.
func trunk(k: int) -> float:
	return _stands[k].trunk


## Shivers tree k as a blow lands on it from `way`.
func shake(k: int, way: Vector3) -> void:
	var s := _stands[k]
	if s.life != STANDING:
		return
	s.shake = 0.012
	s.shake_t = 0.0
	var level := Vector3(way.x, 0.0, way.z)
	s.shake_axis = Vector3.UP.cross(level.normalized()) if level.length() > 1e-3 else Vector3.RIGHT
	set_process(true)


## A way tree k may fall along without its crown sweeping through another tree's, as that stands once grown, nor
## its trunk or its crown through any round of `clear`, each (x, z, radius) in the world: `first` if it is given
## and clear, else outward from the middle, then turned further and further off; Vector3.ZERO if there is none.
## A way found clear stays clear while the tree is felled, but for what moves in `clear`.
func fall_way(k: int, clear: Array[Vector3] = [], first := Vector3.ZERO) -> Vector3:
	var s := _stands[k]
	if s.life != STANDING:
		return Vector3.ZERO
	var out := foot(k) - global_position
	out.y = 0.0
	var ways: Array[Vector3] = []
	if first != Vector3.ZERO:
		ways.append(first)
	if out.length() > 0.4:
		for d: float in [0.0, 20.0, -20.0, 40.0, -40.0, 60.0, -60.0]:
			ways.append(out.normalized().rotated(Vector3.UP, deg_to_rad(d)))
	else:
		for d in range(0, 360, 15):
			ways.append(Vector3.FORWARD.rotated(Vector3.UP, deg_to_rad(d)))
	for way in ways:
		if _clear(k, way, clear):
			return way
	return Vector3.ZERO


## Whether tree k falling along `way` keeps clear: its crown of the other trees' crowns, grown or to be, and its
## trunk, up to where its crown begins, and its crown beyond of every round of `clear`.
func _clear(k: int, way: Vector3, clear: Array[Vector3]) -> bool:
	var s := _stands[k]
	var a := Vector2(foot(k).x, foot(k).z)
	var along := Vector2(way.x, way.z).normalized()
	var b := a + along * (s.reach + 0.3)
	var knee := a + along * minf(CROWN_FROM, s.reach)
	for j in _stands.size():
		var o := _stands[j]
		if j == k:
			continue
		var p := Vector2(foot(j).x, foot(j).z)
		if o.life == FALLING:
			var q := p + Vector2(o.way.x, o.way.z) * (o.reach + 0.3)
			if _apart(a, b, p, q) < (o.crown + s.crown) * 0.5:
				return false
		elif _off(p, a, b) < (o.crown + s.crown) * 0.55:
			return false
	for c in clear:
		var at := Vector2(c.x, c.y)
		if _off(at, a, knee) < c.z + s.trunk * 1.5 or _off(at, knee, b) < c.z + s.crown * 0.5:
			return false
	return true


static func _off(p: Vector2, a: Vector2, b: Vector2) -> float:
	return p.distance_to(Geometry2D.get_closest_point_to_segment(p, a, b))


static func _apart(a: Vector2, b: Vector2, c: Vector2, d: Vector2) -> float:
	if Geometry2D.segment_intersects_segment(a, b, c, d) != null:
		return 0.0
	return minf(minf(_off(a, c, d), _off(b, c, d)), minf(_off(c, a, b), _off(d, a, b)))


## Brings tree k down along `way`, level: it falls about its cut, its cut end sliding off the stump, and fades as
## it goes, out of sight just before it would rest on the ground, propped on its crown.
func fell(k: int, way: Vector3) -> void:
	var s := _stands[k]
	if s.life != STANDING:
		return
	s.way = Vector3(way.x, 0.0, way.z).normalized()
	s.life = FALLING
	s.angle = 0.05
	s.spin = 0.25
	s.butt = foot(k) + s.way * (s.trunk * 2.4 + 0.12)
	s.butt.y = ground(s.butt) + s.trunk * 1.15
	s.rest = _rest(s)
	s.whole.visible = false
	s.shake = 0.0
	s.whole.basis = Basis.IDENTITY
	s.stump.visible = true
	s.stump.position = Vector3.ZERO
	s.top.visible = true
	s.caster.visible = true
	Style.now().fade(s.top, 0.0)
	_place(s)
	set_process(true)


## The angle from upright at which a tree falling along its way would come to rest: where its trunk or its crown,
## seen as a few round sections along it, first meets the ground.
func _rest(s: Stand) -> float:
	for degrees in range(40, 126, 2):
		var a := deg_to_rad(degrees)
		var along := Vector3.UP * cos(a) + s.way * sin(a)
		for share: float in [0.12, 0.4, 0.55, 0.7, 0.85]:
			var p := s.butt + along * (share * s.reach)
			if p.y - (s.trunk if share < 0.3 else s.crown * 0.75) <= ground(p) + 0.02:
				return a
	return deg_to_rad(125.0)


func _place(s: Stand) -> void:
	var cut := s.tree.global_transform * s.cut
	var pivot := cut.lerp(s.butt, smoothstep(0.5, 1.0, s.angle / s.rest))
	var turn := Basis(Vector3.UP.cross(s.way).normalized(), s.angle)
	s.top.global_transform = Transform3D(turn * s.tree.global_basis, pivot)


func _process(dt: float) -> void:
	var busy := false
	for k in _stands.size():
		var s := _stands[k]
		if s.shake > 0.0:
			s.shake_t += dt
			var fade := exp(-s.shake_t / 0.22)
			s.whole.basis = Basis(s.shake_axis, s.shake * fade * sin(s.shake_t * TAU * 3.0))
			if fade < 0.02:
				s.shake = 0.0
				s.whole.basis = Basis.IDENTITY
			busy = true
		if s.life == STANDING:
			continue
		busy = true
		s.t += dt
		match s.life:
			FALLING:
				s.spin += 1.5 * GRAVITY / s.reach * sin(s.angle) * dt
				s.angle = minf(s.angle + s.spin * dt, s.rest)
				var down := s.angle / s.rest
				Style.now().fade(s.top, smoothstep(FADES.x, FADES.y, down))
				s.caster.visible = down < lerpf(FADES.x, FADES.y, 0.5)
				_place(s)
				if down >= FADES.y:
					s.top.visible = false
					Style.now().fade(s.top, 0.0)
					s.life = STUMP
					s.t = 0.0
					fallen.emit(k)
			STUMP:
				if s.t >= STUMP_STANDS:
					s.life = GROWING
					s.t = 0.0
					s.whole.scale = Vector3.ONE * SAPLING
					s.whole.visible = true
			GROWING:
				var g := minf(s.t / GROWS, 1.0)
				s.whole.scale = Vector3.ONE * lerpf(SAPLING, 1.0, 1.0 - (1.0 - g) * (1.0 - g))
				s.stump.position.y = -STUMP_SINK * smoothstep(0.3, 0.8, g)
				if g >= 1.0:
					s.stump.visible = false
					s.life = STANDING
					grown.emit(k)
	if not busy:
		set_process(false)
