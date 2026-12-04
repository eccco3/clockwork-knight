class_name ResourceNode
extends Node3D
## What resource nodes share, places a building gathers from (scripts/lumber_node.gd's grove, scripts/metal_node.gd's
## pit): each spans `radius` metres from its middle, stands on its parent's ground and keeps the round bare() clear of
## grass. It is a build site (BuildMenu.SITES) whose builds() offer the one building it takes, _offer(), until that
## stands on it; build() raises it, the Works that _raise() makes, as its child.

## How far its ragged earth's edge wanders in and out, as a share of its radius.
const RAGGED := 0.16

@export var radius := 2.3

var _built: Node3D


func _enter_tree() -> void:
	add_to_group(BuildMenu.SITES)


## The round to leave bare of grass about where it stands in its parent: its earth, as Outdoors.clearing() has it.
func bare() -> Array[Vector3]:
	return [Outdoors.clearing(position, radius, RAGGED)]


## The height of the ground under `at`: its parent's, or its own level.
func ground(at: Vector3) -> float:
	var parent := get_parent()
	if parent and parent.has_method(&"height"):
		return parent.call(&"height", at.x, at.z)
	return global_position.y


## What can be built here: its one building, until it stands. Each is {id, title, about}.
func builds() -> Array[Dictionary]:
	var offers: Array[Dictionary] = []
	if not is_instance_valid(_built):
		offers.append(_offer())
	return offers


## Builds what `id` names, if it may be built here, and gives it back.
func build(id: StringName) -> Node3D:
	if is_instance_valid(_built) or id != _offer()[&"id"]:
		return null
	_built = _raise()
	add_child(_built)
	return _built


## The one building it takes: {id, title, about}.
func _offer() -> Dictionary:
	return {&"id": &"", &"title": "", &"about": ""}


## A new one of its building, named.
func _raise() -> Works:
	return null
