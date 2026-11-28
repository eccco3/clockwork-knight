class_name ArrowTower
extends Tower
## An arrow tower of the knight's side: a clockwork repeating arbalest on an oak trestle, in the hall's crimson
## and brass (tools/tower). It looses an arrow each time its Loose plays, into the scene's Arrows, a little off
## its aim by `scatter`, and passes over foes that the arrows already on their way will fell.

const MODEL := preload("res://assets/models/arrow_tower.glb")

## What an arrow's blow takes. Three fell a grinner.
@export var damage := 10.0
## Degrees an arrow may stray from its aim.
@export var scatter := 0.7

static var _looks: Dictionary[String, Material] = {}

var _arrows: Arrows


func _init() -> void:
	model = MODEL


func _ready() -> void:
	super()
	if _looks.is_empty():
		_looks = {
			"wood": Looks.oiled_wood(Color(0.50, 0.335, 0.185), Color(0.29, 0.175, 0.09)),
			"wood_dark": Looks.oiled_wood(Color(0.20, 0.125, 0.07), Color(0.09, 0.055, 0.035)),
			"lacquer": Looks.lacquered_wood(Color(0.46, 0.065, 0.050), Color(0.33, 0.042, 0.038)),
			"brass": Looks.brass(Color(0.90, 0.70, 0.34)),
			"steel": Looks.steel(Color(0.70, 0.71, 0.74), Color(0.36, 0.36, 0.38)),
			"cord": Looks.wool(Color(0.66, 0.58, 0.44), Color(0.45, 0.39, 0.30)),
			"fletch": Looks.wool(Color(0.52, 0.06, 0.05), Color(0.36, 0.05, 0.045)),
			"pennant": Looks.wool(Color(0.50, 0.06, 0.05), Color(0.38, 0.06, 0.05)),
		}
	for mesh: MeshInstance3D in _figure.find_children("*", "MeshInstance3D", true, false):
		Looks.dress(mesh, _looks)
	_arrows = Arrows.over(self, missile())


func _wants(foe: Health) -> bool:
	return foe.left > _arrows.bound_for(foe) * damage


func _loose(from: Vector3, velocity: Vector3, foe: Health) -> void:
	var stray := deg_to_rad(scatter)
	var aside := velocity.cross(Vector3.UP).normalized()
	var way := velocity.rotated(Vector3.UP, randfn(0.0, stray * 0.5)).rotated(aside, randfn(0.0, stray * 0.5))
	_arrows.loose(from, way, damage, side, foe)
