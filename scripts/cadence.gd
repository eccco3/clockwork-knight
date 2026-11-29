class_name Cadence
extends RefCounted
## How often a figure's animation advances: every frame while it is near the camera and in view, every second
## frame farther out, and every fourth far away or out of view. Each figure takes the next of four phases, so
## a crowd's updates spread evenly over the frames. `steps` counts every advance made, for measuring a crowd.

const NEAR := 6.0
const FAR := 14.0
## The distances in force, NEAR and FAR unless dev/siege.gd's call:cadence changes them to compare.
static var near := NEAR
static var far := FAR
## The sphere about a figure's origin, raised by HEIGHT, that must leave the view before it counts as unseen.
const HEIGHT := 0.8
const RADIUS := 1.2

static var steps := 0
static var _figures := 0
static var _frame := -1
static var _eye := Vector3.ZERO
static var _view: Array[Plane] = []

var _phase := 0
var _owed := 0.0


func _init() -> void:
	_phase = _figures % 4
	_figures += 1


## Forgets the time owed, for a figure taken up again after lying still; it keeps its phase.
func rest() -> void:
	_owed = 0.0


## The time `figure` should advance this frame: all the frames' time owed since it last did, or 0 between.
func step(figure: Node3D, dt: float) -> float:
	_owed += dt
	if (Engine.get_process_frames() + _phase) % every(figure) != 0:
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
