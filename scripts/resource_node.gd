class_name ResourceNode
extends Node3D
## What resource nodes share, places a building gathers from (scripts/lumber_node.gd's grove, scripts/metal_node.gd's
## pit): each spans `radius` metres from its middle, is a build site (BuildMenu.SITES) and stands on its parent's
## ground.

## How far its ragged earth's edge wanders in and out, as a share of its radius.
const RAGGED := 0.16

@export var radius := 2.3


func _enter_tree() -> void:
	add_to_group(BuildMenu.SITES)


## The height of the ground under `at`: its parent's, or its own level.
func ground(at: Vector3) -> float:
	var parent := get_parent()
	if parent and parent.has_method(&"height"):
		return parent.call(&"height", at.x, at.z)
	return global_position.y


## What can be built here, each {id, title, about}.
func builds() -> Array[Dictionary]:
	return []


## Builds what `id` names, if it may be built here, and gives it back.
func build(_id: StringName) -> Node3D:
	return null
