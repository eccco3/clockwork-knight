class_name Layers
## Bit masks of the render and physics layers that project.godot names, the groups every character and every
## building joins, and which bodies stop missiles.

const SCENERY := 1
const CHARACTERS := 2
## Physics only: where blows can land (Hurtbox), apart from the bodies that block movement.
const HURTBOXES := 4
const CHARACTER_GROUP := &"characters"
## Bodies that stand in figures' way and are solid through, as masonry is, join this group.
const SOLID_GROUP := &"solid"
## Her buildings, the clockwork core among them, join this group, each with approach(from, clear): the place on the
## ground `clear` metres out from its walls, or within them if `clear` is negative, on the way from its middle toward
## `from`, so that those that come at it from all round spread all round it.
const BUILDING_GROUP := &"buildings"
## The most bodies a line passes through in stopping() before it counts as clear.
const PASSES := 4


## Whether a missile that meets `body` stops there: the ground and scenery stop it, and so does what stands in
## figures' way if it is solid (SOLID_GROUP); the rest of that, as a tower or a woodshed, it flies on between the
## timbers of.
static func stops_missiles(body: Object) -> bool:
	return not (body as CollisionObject3D).collision_layer & CHARACTERS or (body as Node).is_in_group(SOLID_GROUP)


## What `ray` meets first that stops missiles, as intersect_ray() gives it, or nothing: what a sight that agrees with
## the missiles sees along it. What it passes through it adds to the ray's exclude.
static func stopping(space: PhysicsDirectSpaceState3D, ray: PhysicsRayQueryParameters3D) -> Dictionary:
	for passes in PASSES:
		var met := space.intersect_ray(ray)
		if met.is_empty() or stops_missiles(met.collider):
			return met
		var passed := ray.exclude
		passed.append(met.rid)
		ray.exclude = passed
	return {}
