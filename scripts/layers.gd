class_name Layers
## Bit masks of the render and physics layers that project.godot names, the group every character joins, and
## which bodies stop missiles.

const SCENERY := 1
const CHARACTERS := 2
## Physics only: where blows can land (Hurtbox), apart from the bodies that block movement.
const HURTBOXES := 4
const CHARACTER_GROUP := &"characters"


## Whether a missile that meets `body` stops there: the ground and scenery stop it, but whatever stands in
## figures' way as well, as a tower or a woodshed does, it flies on between the timbers of.
static func stops_missiles(body: Object) -> bool:
	return not (body as CollisionObject3D).collision_layer & CHARACTERS
