class_name LumberNode
extends Node3D
## A lumber node: a grove of six round trees (tools/folio/build_grove.py) in a ragged round of darkened earth
## `radius` metres across its middle, which the Style draws on the ground (Folio: styles/folio/ground.gdshader).
## Lumber comes from it only through a lumberyard built on it; the knight can't fell its trees, and walks round
## their trunks. It stands where it is put, each tree on its parent's ground where the parent has height(x, z).
## Whatever lays the ground leaves the round bare of grass: dev/siege.gd passes bare() to Outdoors.clearings.
##
## It joins GROUP. Its trees are the Node3Ds trees() returns, each holding its two detail levels, a shadow caster
## and its trunk's body, its metadata `form` the grove model's tree it shows, so that a lumberyard can fell one,
## take it away and grow it again.

const MODEL := preload("res://assets/models/folio_grove.glb")
const GROUP := &"lumber_nodes"
## How far the earth's edge wanders in and out, as a share of its radius.
const RAGGED := 0.16
## Each tree: its place across the round from the middle, x and z, and its turn in degrees; the k-th is the
## model's tree k.
const STANDS := [[Vector2(0.2, 0.1), 0.0], [Vector2(4.0, -0.6), 70.0], [Vector2(0.9, -3.9), 140.0],
	[Vector2(-3.7, -1.5), 200.0], [Vector2(-1.9, 3.5), 260.0], [Vector2(2.4, 3.4), 320.0]]
## Metres from the camera where the trees go coarse.
const COARSE := 26.0
## The trunk's body: as tall as this, and this much wider than the trunk.
const BODY := Vector2(4.0, 0.06)

@export var radius := 6.0

var _trees: Array[Node3D] = []


## The round to leave bare of grass about `at`, as Outdoors.clearings takes it: wider than the earth by its
## trodden fringe.
static func bare(at: Vector3, r: float) -> Vector3:
	return Vector3(at.x, at.z, r * (1.0 + RAGGED) * 1.2)


func _ready() -> void:
	add_to_group(GROUP)
	var model := MODEL.instantiate()
	var ground := get_parent()
	for k in STANDS.size():
		var tree := Node3D.new()
		tree.name = "Tree%d" % (k + 1)
		tree.set_meta(&"form", k)
		var at: Vector2 = STANDS[k][0]
		tree.position = Vector3(at.x, 0.0, at.y)
		tree.rotation.y = deg_to_rad(STANDS[k][1])
		add_child(tree)
		if ground.has_method(&"height"):
			var foot := tree.global_position
			tree.global_position.y = ground.call(&"height", foot.x, foot.z)
		var fine: MeshInstance3D = model.find_child("tree%d_lod0" % k)
		var coarse: MeshInstance3D = model.find_child("tree%d_lod1" % k)
		for level: MeshInstance3D in [fine, coarse]:
			var shown := MeshInstance3D.new()
			shown.name = level.name
			shown.mesh = level.mesh
			shown.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			if level == fine:
				shown.visibility_range_end = COARSE
			else:
				shown.visibility_range_begin = COARSE
			tree.add_child(shown)
		var caster := MeshInstance3D.new()
		caster.name = "Shadow"
		caster.mesh = coarse.mesh
		caster.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
		tree.add_child(caster)
		var extras: Dictionary = fine.get_meta(&"extras", {})
		var body := StaticBody3D.new()
		body.name = "Trunk"
		body.collision_layer = Layers.SCENERY | Layers.CHARACTERS
		body.collision_mask = 0
		var column := CylinderShape3D.new()
		column.radius = float(extras.get("trunk", 0.25)) + BODY.y
		column.height = BODY.x
		var shape := CollisionShape3D.new()
		shape.shape = column
		shape.position.y = BODY.x * 0.5 - 0.5
		body.add_child(shape)
		tree.add_child(body)
		_trees.append(tree)
	model.free()
	Style.now().dress(self, &"lumber_node")


## Its trees, standing.
func trees() -> Array[Node3D]:
	return _trees
