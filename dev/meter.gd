class_name Meter
extends CanvasLayer
## Frame time on screen, at the top right: what a frame takes the main thread (physics, scripts and animation, and
## telling the renderer what to draw) and what it takes the GPU, each as its average over the last WINDOW seconds
## with the worst frame of them, then frames a second and `note`. At the 60 fps cap a frame has 16.7 ms for each.
## report() prints the same line.

const WINDOW := 2.0

## Shown after the times, such as the style in use.
var note := ""

var _label := Label.new()
var _frames: Array[Vector3] = []  ## each frame's clock, main-thread and GPU milliseconds
var _physics_from := 0
var _process_from := 0
var _work := 0.0
var _clock := 0.0
var _shown := 0.0


func _ready() -> void:
	layer = 20
	_label.add_theme_font_size_override("font_size", 17)
	_label.add_theme_color_override("font_color", Color(1.0, 0.93, 0.82))
	_label.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.8))
	_label.add_theme_constant_override("shadow_offset_x", 1)
	_label.add_theme_constant_override("shadow_offset_y", 1)
	_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_label.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	_label.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	_label.position += Vector2(-24, 20)
	_label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_label)
	RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(), true)
	get_tree().physics_frame.connect(_physics_begins)
	get_tree().process_frame.connect(_process_begins)
	RenderingServer.frame_pre_draw.connect(_drawing)


func _exit_tree() -> void:
	get_tree().physics_frame.disconnect(_physics_begins)
	get_tree().process_frame.disconnect(_process_begins)
	RenderingServer.frame_pre_draw.disconnect(_drawing)


func report() -> void:
	print("meter: ", line())


func line() -> String:
	if _frames.is_empty():
		return note
	var mean := Vector3.ZERO
	var worst := Vector3.ZERO
	for frame in _frames:
		mean += frame / _frames.size()
		worst = worst.max(frame)
	return "main %.1f ms (worst %.1f)      GPU %.1f ms (worst %.1f)      %d fps      %s" % [
		mean.y, worst.y, mean.z, worst.z, Engine.get_frames_per_second(), note]


func _physics_begins() -> void:
	if _physics_from == 0:
		_physics_from = Time.get_ticks_usec()


func _process_begins() -> void:
	_process_from = Time.get_ticks_usec()
	if _physics_from > 0:
		_work += (_process_from - _physics_from) / 1000.0
		_physics_from = 0


## Closes the frame's main-thread time as drawing starts; the renderer's own share and the GPU's are measured
## by the time the next frame comes round.
func _drawing() -> void:
	var view := get_viewport().get_viewport_rid()
	_work += (Time.get_ticks_usec() - _process_from) / 1000.0 + RenderingServer.get_frame_setup_time_cpu() \
		+ RenderingServer.viewport_get_measured_render_time_cpu(view)
	_frames.append(Vector3(_clock, _work, RenderingServer.viewport_get_measured_render_time_gpu(view)))
	_work = 0.0


func _process(dt: float) -> void:
	_clock += dt
	while not _frames.is_empty() and _frames[0].x < _clock - WINDOW:
		_frames.pop_front()
	if _clock - _shown >= 0.25:
		_shown = _clock
		_label.text = line()
