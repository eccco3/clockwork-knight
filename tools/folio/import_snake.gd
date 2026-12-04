@tool
extends "res://tools/grinner/import_grinner.gd"
## Import script of the Folio snake: as the grinners', and says on the scene's root what scripts/snake.gd asks of
## it, from the skeleton's extras that tools/folio/build_snake.py writes: each bone's `flesh`, the bones a blow
## `jolted` and the bone that missiles are `aimed` at.


func _post_import(scene: Node) -> Object:
	super(scene)
	var extras: Dictionary = scene.find_children("*").filter(func(n: Node) -> bool: return n.has_meta("extras"))[0].get_meta("extras")
	var flesh := {}
	for bone: String in extras["flesh"]:
		flesh[StringName(bone)] = Vector2(extras["flesh"][bone][0], extras["flesh"][bone][1])
	var jolted := {}
	for bone: String in extras["jolted"]:
		jolted[StringName(bone)] = float(extras["jolted"][bone])
	scene.set_meta(&"flesh", flesh)
	scene.set_meta(&"jolted", jolted)
	scene.set_meta(&"aimed", StringName(extras["aimed"]))
	return scene
