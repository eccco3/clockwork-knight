@tool
extends "res://tools/grinner/import_grinner.gd"
## Import script of the Pulp grinner: as the realistic grinner's, and says on the scene's root what
## scripts/grinner.gd asks of a rig that is not the realistic one: the bones its attacks strike with, from the
## elbow to the knuckles, those a blow jolts and its flesh, a brute's.

const EDGES := {&"Swipe": [[&"forearm_l", &"claw_l"], [&"forearm_r", &"claw_r"]],
	&"Pounce": [[&"forearm_r", &"claw_r"], [&"forearm_l", &"claw_l"]]}
const JOLTED := {&"spine": 0.3, &"chest": 0.4, &"neck": 0.2, &"head": 0.3}
const FLESH := {&"hips": Vector2(0.14, 0.15), &"spine": Vector2(0.16, 0.16), &"chest": Vector2(0.16, 0.15),
	&"head": Vector2(0.16, 0.12), &"thigh_l": Vector2(0.24, 0.085), &"thigh_r": Vector2(0.24, 0.085),
	&"shin_l": Vector2(0.22, 0.06), &"shin_r": Vector2(0.22, 0.06), &"upperarm_l": Vector2(0.34, 0.085),
	&"upperarm_r": Vector2(0.34, 0.085), &"forearm_l": Vector2(0.42, 0.09), &"forearm_r": Vector2(0.42, 0.09),
	&"hand_l": Vector2(0.12, 0.075), &"hand_r": Vector2(0.12, 0.075)}


func _post_import(scene: Node) -> Object:
	super(scene)
	scene.set_meta(&"edges", EDGES)
	scene.set_meta(&"jolted", JOLTED)
	scene.set_meta(&"flesh", FLESH)
	return scene
