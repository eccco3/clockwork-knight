class_name ArrowTower
extends Tower
## An arrow tower of the knight's side: a clockwork repeating arbalest on an oak trestle, in the hall's crimson
## and brass (tools/tower). It looses an arrow each time its Loose plays, into the scene's Arrows, and passes over
## foes that the arrows already on their way will fell.

const MODEL := preload("res://assets/models/arrow_tower.glb")

## What an arrow's blow takes. Three fell a grinner.
@export var damage := 10.0

var _arrows: Arrows


func _init() -> void:
	model = MODEL


func _ready() -> void:
	super()
	_arrows = Arrows.over(self, missile())


func _own_looks() -> Dictionary[String, Material]:
	return {
		"cord": Looks.wool(Color(0.66, 0.58, 0.44), Color(0.45, 0.39, 0.30)),
		"fletch": Looks.wool(Color(0.52, 0.06, 0.05), Color(0.36, 0.05, 0.045)),
	}


func _wants(foe: Health) -> bool:
	return foe.left > _arrows.bound_for(foe) * damage


func _loose(from: Vector3, velocity: Vector3, foe: Health) -> void:
	_arrows.loose(from, velocity, damage, side, foe)
