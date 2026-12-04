class_name Hurtbox
extends Area3D
## Where blows can land on a figure: an upright capsule from its feet, on the Hurtboxes physics layer, the child
## of the figure whose Health takes them. A figure may say with flesh() what a missile lodges in, and with aim()
## where missiles aim.

var health: Health
var radius := 0.0
var height := 0.0
var skeleton: Skeleton3D
var _flesh := {}
var _aimed := -1


func _init(of: Health, girth: float, tall: float) -> void:
	name = "Hurtbox"
	health = of
	radius = girth
	height = tall
	collision_layer = Layers.HURTBOXES
	collision_mask = 0
	monitoring = false
	var capsule := CapsuleShape3D.new()
	capsule.radius = radius
	capsule.height = height
	var shape := CollisionShape3D.new()
	shape.shape = capsule
	shape.position.y = height * 0.5
	add_child(shape)


## The figure's flesh, for missiles: on `bones` each named bone -> Vector2(how far the flesh runs along the bone's
## y, its radius), in metres.
func flesh(bones: Skeleton3D, girths: Dictionary) -> void:
	skeleton = bones
	for bone: StringName in girths:
		if bones.find_bone(bone) >= 0:
			_flesh[bones.find_bone(bone)] = girths[bone]


## Has missiles aim at `bone` of the skeleton flesh() was given, a bone the capsule holds as the figure moves.
func aim(bone: StringName) -> void:
	_aimed = skeleton.find_bone(bone) if skeleton else -1


## Where a missile should strike the figure: the bone aim() named, or the middle of the capsule.
func mark() -> Vector3:
	if _aimed >= 0:
		return skeleton.global_transform * skeleton.get_bone_global_pose(_aimed).origin
	return global_position + Vector3.UP * height * 0.55


## Where a missile should strike `foe`: its Hurtbox's mark(), or a metre above its feet.
static func mark_on(foe: Health) -> Vector3:
	var box := foe.figure().get_node_or_null(^"Hurtbox") as Hurtbox
	return box.mark() if box else foe.figure().global_position + Vector3.UP


## Where a missile that comes into the capsule at `entry`, flying along `way`, lodges `bite` metres deep in the
## figure's flesh: {at, bone}, or nothing if no flesh lies in its way. With no flesh() given, it lodges in the
## capsule, on no bone (-1).
func lodge(entry: Vector3, way: Vector3, bite: float) -> Dictionary:
	if _flesh.is_empty():
		return {"at": entry + way * (bite + radius * 0.5), "bone": -1}
	var through := entry + way * (2.0 * radius + 0.2)
	var found := {}
	var first := INF
	for bone: int in _flesh:
		var pose := skeleton.global_transform * skeleton.get_bone_global_pose(bone)
		var girth: Vector2 = _flesh[bone]
		var near := Geometry3D.get_closest_points_between_segments(entry, through, pose.origin, pose.origin + pose.basis.y * girth.x)
		var off := near[0].distance_to(near[1])
		if off < girth.y:
			var along := (near[0] - entry).dot(way) - sqrt(girth.y * girth.y - off * off)
			if along < first:
				first = along
				found = {"at": entry + way * (along + bite), "bone": bone}
	return found


## The point of the capsule's axis nearest the segment from `a` to `b`, moved out to its skin toward that segment.
func surface_toward(a: Vector3, b: Vector3) -> Vector3:
	var up := global_basis.y
	var points := Geometry3D.get_closest_points_between_segments(a, b,
		global_position + up * radius, global_position + up * (height - radius))
	return points[1] + (points[0] - points[1]).limit_length(radius)
