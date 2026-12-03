class_name TowerSite
extends Node3D
## A tower site: a ragged round of cleared sand `radius` metres across its middle, which the Style draws on the
## ground (Folio: styles/folio/ground.gdshader), where the knight builds a tower. It is a build site
## (BuildMenu.SITES) whose builds() offer every kind of KINDS until a tower stands on it. build(id) raises that
## kind's tower out of the sand at its middle, facing the site's +Z, in RISES seconds, as a lumberyard's woodshed
## rises; it shoots and blocks once it stands. Building is free, as a lumberyard is: nothing is spent yet.
##
## It stands where it is put and joins GROUP; `tower` is the tower on it, if any. Whatever lays the ground leaves
## bare() bare of grass: dev/siege.gd passes it to Outdoors.clearings.

const GROUP := &"tower_sites"
## What a site offers, by id: each kind's scene, its name, and a line about it.
const KINDS := {
	&"arrow": [preload("res://scenes/arrow_tower.tscn"), "Arrow tower", "Quick crossbow bolts at one foe at a time."],
	&"lobber": [preload("res://scenes/lobber_tower.tscn"), "Lobber tower", "Bombs of elixir that burst among a crowd."],
}
## How far the sand's edge wanders in and out, as a share of its radius.
const RAGGED := 0.12
const RISES := 1.6
## Metres clear of a tower's body that the knight steps out to: her girth and a little.
const CLEAR := 0.35

@export var radius := 1.8
## What the build menu calls it.
var title := "Tower site"
var tower: Tower


func _ready() -> void:
	add_to_group(GROUP)
	add_to_group(BuildMenu.SITES)
	Style.now().dress(self, &"tower_site")


## The round to leave bare of grass about where it stands in its parent, as Outdoors.clearings takes it: the sand,
## wider by its trodden fringe.
func bare() -> Array[Vector3]:
	return [Vector3(position.x, position.z, radius * (1.0 + RAGGED) * 1.2)]


## What can be built here: any kind of tower, until one is. Each is {id, title, about}.
func builds() -> Array[Dictionary]:
	var offers: Array[Dictionary] = []
	if not is_instance_valid(tower):
		for id: StringName in KINDS:
			offers.append({&"id": id, &"title": KINDS[id][1], &"about": KINDS[id][2]})
	return offers


## Builds the tower `id` names, if one may be built here, and gives it back. It rises from as deep as it is tall,
## still and passed through until it stands; the knight, if she stands where it rises, steps out of its way.
func build(id: StringName) -> Node3D:
	if is_instance_valid(tower) or not KINDS.has(id):
		return null
	tower = KINDS[id][0].instantiate()
	tower.name = "Tower"
	tower.process_mode = Node.PROCESS_MODE_DISABLED
	add_child(tower)
	var hero := get_tree().get_first_node_in_group(&"player") as Node3D
	if hero:
		var at := to_local(hero.global_position)
		var out := Vector2(at.x, at.z) if Vector2(at.x, at.z).length() > 0.01 else Vector2.UP
		var edge := (tower.span + CLEAR) / maxf(absf(out.x), absf(out.y))
		if edge > 1.0:
			hero.global_position = to_global(Vector3(out.x * edge, at.y, out.y * edge))
	var tall := 0.0
	for mesh: MeshInstance3D in tower.find_children("*", "MeshInstance3D", true, false):
		tall = maxf(tall, (tower.global_transform.affine_inverse() * mesh.global_transform * mesh.get_aabb()).end.y)
	tower.position.y = -tall - 0.2
	var rise := create_tween()
	rise.tween_property(tower, ^"position:y", 0.0, RISES).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	rise.tween_callback(func() -> void: tower.process_mode = Node.PROCESS_MODE_INHERIT)
	return tower
