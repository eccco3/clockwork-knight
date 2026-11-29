@tool
extends "res://tools/grinner/import_grinner.gd"
## Import script of the Crystal dawn grinner: as the realistic grinner's, and says on the scene's root what
## scripts/grinner.gd asks of a rig that is not the realistic one: the bones its attacks strike with, those a
## blow jolts and its flesh.

const EDGES := {&"Swipe": [[&"forearm_l", &"claw_l"], [&"forearm_r", &"claw_r"]],
	&"Pounce": [[&"forearm_r", &"claw_r"], [&"forearm_l", &"claw_l"]]}
const JOLTED := {&"spine": 0.3, &"chest": 0.45, &"neck": 0.15, &"head": 0.3}
const FLESH := {&"hips": Vector2(0.11, 0.10), &"spine": Vector2(0.12, 0.11), &"chest": Vector2(0.17, 0.14),
	&"head": Vector2(0.17, 0.11), &"thigh_l": Vector2(0.23, 0.05), &"thigh_r": Vector2(0.23, 0.05),
	&"shin_l": Vector2(0.22, 0.035), &"shin_r": Vector2(0.22, 0.035), &"upperarm_l": Vector2(0.25, 0.04),
	&"upperarm_r": Vector2(0.25, 0.04), &"forearm_l": Vector2(0.27, 0.035), &"forearm_r": Vector2(0.27, 0.035)}


func _post_import(scene: Node) -> Object:
	super(scene)
	scene.set_meta(&"edges", EDGES)
	scene.set_meta(&"jolted", JOLTED)
	scene.set_meta(&"flesh", FLESH)
	return scene
