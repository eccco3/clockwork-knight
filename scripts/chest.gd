class_name Chest
extends Node3D
## A chest of loot, in the towers' livery (Folio's is tools/folio/chest.py): a box of boards bound in brass under a
## barrel lid, its clockwork lock on its front, which faces its +Z, and a bundle of lumber inside. It stands where it
## is put, `radius` metres across its middle, and is solid to the knight, the grinners and what flies. It stands in
## figures' way (Obstacles).
##
## While `locked`, as a camp keeps its chest while any of its group stands (scripts/camp.gd), nothing opens it. Then
## it is something she uses (BuildMenu.USES): F opens it, its lid swinging up as the lumber springs out of it and
## what it HOLDS goes into the scene's Stock. It stays open, empty.

const MODEL := preload("res://assets/models/folio_chest.glb")
## What it holds, by Stock's kinds.
const HOLDS := {Stock.LUMBER: 10}
## Degrees its lid swings up and seconds it takes; seconds after it starts that the lumber springs out, metres it
## springs up and seconds it takes to spring up and shrink away.
const OPENS := 105.0
const SWINGS := 0.8
const SPRINGS_AFTER := 0.25
const SPRINGS := 0.55
const RISES := 0.7

## What the build menu calls it, and what she does to it.
var title := "Chest"
var verb := "open"
var radius := 0.5
var locked := true
var shut := true

var _lid := Node3D.new()
var _lumber := Node3D.new()
var _half := Vector2.ZERO  ## its body's half width and depth


func _init() -> void:
	var model := MODEL.instantiate()
	add_child(Works.shown(model, "chest"))
	_lid.name = "Hinge"
	_lid.position = Works.vector(Works.extras(model, "lid"), "hinge")
	_lid.add_child(Works.shown(model, "lid"))
	add_child(_lid)
	_lumber.name = "Lumber"
	_lumber.position = Works.vector(Works.extras(model, "lumber"), "middle")
	_lumber.add_child(Works.shown(model, "lumber"))
	_lumber.visible = false  # unseen in the shut box
	add_child(_lumber)
	var half := Works.vector(Works.extras(model, "chest"), "half")
	_half = Vector2(half.x, half.z)
	radius = _half.length()
	Works.solid(self, half, half.y)
	model.free()


func _ready() -> void:
	add_to_group(BuildMenu.USES)
	Obstacles.stand(self, [Footprint.box_of(self, _half)])
	Style.now().dress(self, &"chest")


## Whether she may open it now.
func usable() -> bool:
	return shut and not locked


## Opens it, if she may: the lid swings up, the lumber springs out and what it holds goes into the stock.
func use() -> void:
	if not usable():
		return
	shut = false
	_lumber.visible = true
	create_tween().tween_property(_lid, ^"rotation:x", -deg_to_rad(OPENS), SWINGS).set_trans(Tween.TRANS_BACK) \
			.set_ease(Tween.EASE_OUT)
	var spring := create_tween()
	spring.tween_interval(SPRINGS_AFTER)
	spring.tween_property(_lumber, ^"position:y", RISES, SPRINGS).as_relative().set_trans(Tween.TRANS_QUAD) \
			.set_ease(Tween.EASE_OUT)
	spring.parallel().tween_property(_lumber, ^"scale", Vector3.ONE * 0.01, SPRINGS).set_trans(Tween.TRANS_BACK) \
			.set_ease(Tween.EASE_IN)
	spring.tween_callback(func() -> void:
		_lumber.visible = false
		var stock := Stock.of(self)
		for kind: StringName in HOLDS:
			stock.add(kind, HOLDS[kind]))
