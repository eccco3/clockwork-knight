@tool
extends "res://tools/grinner/import_grinner.gd"
## Import script of the copperplate style's grinner: as every grinner's, but its shadow is cast by the stand-in
## its build exports as <figure>_cast, coarser than any detail level and without its teeth and eyes, since the
## style keeps no automatic simplifications that would thin a level with distance. The scene's metadata tells
## scripts/grinner.gd where the flesh of this gaunter body lies along its bones, for the missiles that lodge in
## it; its attacks strike with the same bones as the realistic rig's, and the same bones take a jolt.

const FLESH := {&"hips": Vector2(0.10, 0.08), &"spine": Vector2(0.12, 0.065), &"chest": Vector2(0.17, 0.11),
	&"neck": Vector2(0.15, 0.04), &"head": Vector2(0.12, 0.09), &"thigh_l": Vector2(0.29, 0.04), &"thigh_r": Vector2(0.29, 0.04),
	&"shin_l": Vector2(0.29, 0.025), &"shin_r": Vector2(0.29, 0.025), &"upperarm_l": Vector2(0.34, 0.03),
	&"upperarm_r": Vector2(0.34, 0.03), &"forearm_l": Vector2(0.35, 0.022), &"forearm_r": Vector2(0.35, 0.022)}


func _post_import(scene: Node) -> Object:
	scene = super(scene)
	var cast: MeshInstance3D = scene.find_child("*_cast")
	var shadow: MeshInstance3D = scene.find_child("*_shadow")
	shadow.mesh = cast.mesh
	shadow.skin = cast.skin
	cast.get_parent().remove_child(cast)
	cast.free()
	scene.set_meta(&"flesh", FLESH)
	return scene
