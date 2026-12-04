class_name Lumberjack
extends Worker
## A clockwork lumberjack (tools/folio/lumberjack.py), the Worker a Lumberyard (scripts/lumberyard.gd) sends about.
## chop() swings its axe until it is sent elsewhere, `struck` at every blow, as its clip Chop passes the marker
## `hit`. stance() says where to stand to strike a trunk.
##
## Its model's skeleton extras give `strike`, where the axe's bit strikes, and `edge`, the way it cuts.

signal struck(at: Vector3)

const MODEL := preload("res://assets/models/folio_lumberjack.glb")

var _strike := Vector3(0.25, 0.32, 0.47)
var _edge := Vector3(-0.45, 0.0, 0.89)


func _init() -> void:
	super(MODEL, &"lumberjack")


func _ready() -> void:
	super()
	_strike = _extra(&"strike", _strike)
	_edge = _extra(&"edge", _edge)


## Where to stand, and facing how, for its axe to strike a trunk `radius` thick standing at `trunk` from `side`,
## the level way from the trunk toward where it stands.
func stance(trunk: Vector3, radius: float, side: Vector3) -> Transform3D:
	var d := Vector2(_strike.x, _strike.z) + Vector2(_edge.x, _edge.z).normalized() * radius
	var turn := Basis(Vector3.UP, atan2(side.x, side.z) + PI - atan2(d.x, d.y))
	return Transform3D(turn, trunk - turn * Vector3(d.x, 0.0, d.y))


## Swings its axe where it stands until sent elsewhere.
func chop() -> void:
	work(&"Chop")


func _mark(clip: StringName, mark: StringName) -> void:
	if clip == &"Chop" and mark == &"hit":
		struck.emit(global_transform * _strike)
