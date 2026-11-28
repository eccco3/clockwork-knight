class_name Shared
## One node of a kind for a whole scene, made when it is first wanted: the scene's arrows, its bombs, its blasts.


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
