@tool
extends "res://tools/grinner/import_grinner.gd"
## Import script of the Folio grinner: as the realistic grinner's, and says on the scene's root what
## scripts/grinner.gd asks of a rig that is not the realistic one: the bones its attacks strike with, from the
## elbow to the knuckles, those a blow jolts and its flesh.

const EDGES := {&"Swipe": [[&"forearm_l", &"claw_l"], [&"forearm_r", &"claw_r"]],
	&"Pounce": [[&"forearm_r", &"claw_r"], [&"forearm_l", &"claw_l"]]}
const JOLTED := {&"spine": 0.3, &"chest": 0.4, &"neck": 0.2, &"head": 0.35}
const FLESH := {&"hips": Vector2(0.09, 0.14), &"spine": Vector2(0.09, 0.16), &"chest": Vector2(0.09, 0.14),
	&"head": Vector2(0.25, 0.18), &"thigh_l": Vector2(0.18, 0.06), &"thigh_r": Vector2(0.18, 0.06),
	&"shin_l": Vector2(0.17, 0.03), &"shin_r": Vector2(0.17, 0.03), &"upperarm_l": Vector2(0.2, 0.03),
	&"upperarm_r": Vector2(0.2, 0.03), &"forearm_l": Vector2(0.23, 0.026), &"forearm_r": Vector2(0.23, 0.026)}


func _post_import(scene: Node) -> Object:
	super(scene)
	scene.set_meta(&"edges", EDGES)
	scene.set_meta(&"jolted", JOLTED)
	scene.set_meta(&"flesh", FLESH)
	return scene
