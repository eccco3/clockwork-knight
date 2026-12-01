@tool
extends "res://tools/grinner/import_grinner.gd"
## Import script of the Folio grinner: as the realistic grinner's, and says on the scene's root the bones its
## attacks strike with, from the elbow to the middle finger's middle joint. Its other bones lie and are named as the
## realistic rig's, so scripts/grinner.gd's own JOLTED and FLESH hold for it.

const EDGES := {&"Swipe": [[&"forearm_l", &"tip_l"], [&"forearm_r", &"tip_r"]],
	&"Pounce": [[&"forearm_r", &"tip_r"], [&"forearm_l", &"tip_l"]]}


func _post_import(scene: Node) -> Object:
	super(scene)
	scene.set_meta(&"edges", EDGES)
	return scene
