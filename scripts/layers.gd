class_name Layers
## Bit masks of the render and physics layers that project.godot names, the group every character joins, and
## which bodies stop missiles.

const SCENERY := 1
const CHARACTERS := 2
## Physics only: where blows can land (Hurtbox), apart from the bodies that block movement.
const HURTBOXES := 4
const CHARACTER_GROUP := &"characters"
## Bodies that stand in figures' way and are solid through, as masonry is, join this group.
const SOLID_GROUP := &"solid"


## Whether a missile that meets `body` stops there: the ground and scenery stop it, and so does what stands in
## figures' way if it is solid (SOLID_GROUP); the rest of that, as a tower or a woodshed, it flies on between the
## timbers of.
static func stops_missiles(body: Object) -> bool:
	return not (body as CollisionObject3D).collision_layer & CHARACTERS or (body as Node).is_in_group(SOLID_GROUP)
