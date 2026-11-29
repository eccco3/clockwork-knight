class_name Cadence
extends RefCounted
## How often a figure's animation advances: every frame while it is near the camera and in view, every second
## frame farther out, and every fourth far away or out of view. Each figure takes the next of four phases, so
## a crowd's updates spread evenly over the frames. `steps` counts every advance made, for measuring a crowd.
##
## Given the figure's AnimationTree by coarsen(), it also plays the clips its COARSE library holds, which leave out
## bones too fine to see, in place of those of the same name once the figure has stepped beyond NEAR or out of view
## for LINGER seconds, and the full clips again as soon as it steps near and in view.

const NEAR := 6.0
const FAR := 14.0
## The distances in force, NEAR and FAR unless dev/siege.gd's call:cadence changes them to compare.
static var near := NEAR
static var far := FAR
## The sphere about a figure's origin, raised by HEIGHT, that must leave the view before it counts as unseen.
const HEIGHT := 0.8
const RADIUS := 1.2
const COARSE := &"coarse"
const LINGER := 0.5

static var steps := 0
static var _figures := 0
static var _frame := -1
static var _eye := Vector3.ZERO
static var _view: Array[Plane] = []

var _phase := 0
var _owed := 0.0
var _clips: Array[AnimationNodeAnimation] = []
var _full: Array[StringName] = []
var _away := 0.0
var _coarse := false


func _init() -> void:
	_phase = _figures % 4
	_figures += 1


## Forgets the time owed, for a figure taken up again after lying still; it keeps its phase.
func rest() -> void:
	_owed = 0.0


## Lets `tree` play its COARSE clips from afar, if it has them, giving it a tree root of its own to retarget.
func coarsen(tree: AnimationTree) -> void:
	var clips: AnimationMixer = tree.get_node_or_null(tree.anim_player) if tree.anim_player else tree
	if not clips or not clips.has_animation_library(COARSE):
		return
	tree.tree_root = tree.tree_root.duplicate(true)
	_gather(tree.tree_root, clips)


func _gather(node: AnimationNode, clips: AnimationMixer) -> void:
	if node is AnimationNodeAnimation and clips.has_animation(COARSE + "/" + node.animation):
		_clips.append(node)
		_full.append(node.animation)
	elif node is AnimationNodeStateMachine:
		for name in node.get_node_list():
			_gather(node.get_node(name), clips)
	elif node is AnimationNodeBlendSpace1D or node is AnimationNodeBlendSpace2D:
		for i in node.get_blend_point_count():
			_gather(node.get_blend_point_node(i), clips)


## The time `figure` should advance this frame: all the frames' time owed since it last did, or 0 between.
func step(figure: Node3D, dt: float) -> float:
	_owed += dt
	var rate := every(figure)
	if not _clips.is_empty():
		_away = _away + dt if rate > 1 else 0.0
		if (_away > LINGER) != _coarse:
			_coarse = not _coarse
			for i in _clips.size():
				_clips[i].animation = COARSE + "/" + _full[i] if _coarse else _full[i]
	if (Engine.get_process_frames() + _phase) % rate != 0:
		return 0.0
	var owed := _owed
	_owed = 0.0
	steps += 1
	return owed


## Every how many frames `figure` advances, seen from its viewport's camera, which is looked up once a frame for
## all figures.
static func every(figure: Node3D) -> int:
	if _frame != Engine.get_process_frames():
		_frame = Engine.get_process_frames()
		var camera := figure.get_viewport().get_camera_3d()
		_view.clear()
		if camera:
			_view = camera.get_frustum()
			_eye = camera.global_position
	if _view.is_empty():
		return 1
	var centre := figure.global_position + Vector3.UP * HEIGHT
	var distance := _eye.distance_to(centre)
	if distance > far:
		return 4
	for side in _view:
		if side.distance_to(centre) > RADIUS:
			return 4
	return 1 if distance < near else 2
