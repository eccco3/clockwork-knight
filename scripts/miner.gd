class_name Miner
extends Worker
## A clockwork miner (tools/folio/miner.py), the Worker a Mine (scripts/mine.gd) sends about. pick() swings its pick
## where it stands until it is sent elsewhere, `struck` at every blow, as its clip Pick passes the marker `hit`, and
## stance() says where to stand for its point to strike a place. gather() crouches to take up a lump lying where
## lump_at() says, `grabbed` as Gather passes `grab`, when hold() puts the lump in its left mitten; throw() lobs it
## underarm, `thrown` as Throw passes `throw`, when let_go() gives it up. Gather and Throw play once.
##
## Its model's skeleton extras give `strike`, where the pick's point strikes, and `grab`, where its left mitten takes
## a lump up.

signal struck(at: Vector3)
signal grabbed
signal thrown

const MODEL := preload("res://assets/models/folio_miner.glb")
const HAND := &"hand_l"
const GRIP := Vector3(0.0, 0.035, 0.0)  ## the mitten's middle, along the hand's bone from the wrist
const TAKES := 0.1  ## seconds a lump takes to settle in the mitten

var _strike := Vector3(-0.03, 0.11, 0.5)
var _grab := Vector3(0.04, 0.08, 0.26)
var _hand := BoneAttachment3D.new()
var _held: Node3D


func _init() -> void:
	super(MODEL, &"miner")


func _ready() -> void:
	super()
	_strike = _extra(&"strike", _strike)
	_grab = _extra(&"grab", _grab)
	_hand.name = "Hand"
	_hand.bone_name = HAND
	_skeleton.add_child(_hand)


## Where to stand, and facing how, for its pick's point to strike `at` from `side`, the level way from `at` toward
## where it stands.
func stance(at: Vector3, side: Vector3) -> Transform3D:
	var d := Vector2(_strike.x, _strike.z)
	var turn := Basis(Vector3.UP, atan2(side.x, side.z) + PI - atan2(d.x, d.y))
	return Transform3D(turn, at - turn * Vector3(d.x, 0.0, d.y))


## Where a lump lies for it to gather it up.
func lump_at() -> Vector3:
	return global_transform * _grab


## Swings its pick where it stands until sent elsewhere.
func pick() -> void:
	work(&"Pick")


## Crouches to take up the lump at lump_at() and stands again.
func gather() -> void:
	work(&"Gather")


## Lobs the lump it holds.
func throw() -> void:
	work(&"Throw")


## Takes `lump` in its left mitten.
func hold(lump: Node3D) -> void:
	_held = lump
	lump.reparent(_hand)
	create_tween().tween_property(lump, ^"position", GRIP, TAKES)


## Gives up the lump it holds, if any, keeping it where it is.
func let_go() -> Node3D:
	var lump := _held
	_held = null
	return lump


func _mark(clip: StringName, mark: StringName) -> void:
	if clip == &"Pick" and mark == &"hit":
		struck.emit(global_transform * _strike)
	elif clip == &"Gather" and mark == &"grab":
		grabbed.emit()
	elif clip == &"Throw" and mark == &"throw":
		thrown.emit()
