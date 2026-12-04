class_name Shared
## One node of a kind for a whole scene, made when it is first wanted: the scene's arrows, its bombs, its blasts.
## Each draws all of its kind as one MultiMesh, whose bounds are EVERYWHERE, and puts a piece it has no use for
## NOWHERE.

## Bounds holding the whole scene, so that a mesh whose pieces fly anywhere is never culled.
const EVERYWHERE := AABB(Vector3.ONE * -2000.0, Vector3.ONE * 4000.0)
## Shrunk to nothing far below the ground.
const NOWHERE := Transform3D(Basis(Vector3.ZERO, Vector3.ZERO, Vector3.ZERO), Vector3.DOWN * 1000.0)


## The scene's node in `group`. If it has none yet, the one `make` returns joins the group beside the topmost
## Node3D above `near`.
static func of(near: Node3D, group: StringName, make: Callable) -> Node:
	var found := near.get_tree().get_first_node_in_group(group)
	if found:
		return found
	found = make.call()
	found.add_to_group(group)
	var top := near
	while top.get_parent() is Node3D:
		top = top.get_parent()
	top.add_child(found)
	return found
