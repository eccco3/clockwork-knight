extends Siege
## The siege (dev/siege.gd) in the JJK sketch from its start: jjk.gd joins the styles on offer, so T still steps
## through them all. It also directs the show's camera for dev/drive.tscn, as the show's storyboards do: very wide
## lenses held low or straight overhead, tilted horizons, long lenses pressed close on a face, and a shake on
## each impact. call:shot:<name>[,<seconds>] cuts to a shot, or glides there over that many seconds, and follows
## its subject; call:orbit hands the view back to the knight's camera.
##
##   wide       the hill from below its foot, the moon over it      towers    an arrow tower and its neighbours
##   low        at her feet, looking up past her at the sky        overhead  straight down on her and the mob
##   knight     her face, close, from below                         grinner   a curse's face, close, from its side
##   blast      over the mob behind her, at call:blast:1,4's blast  burst     beside call:blast:1,4's blast
##   push       over her shoulder
##
## call:impact cuts to impact frames at her; call:clean hides the frame times and the knight's bars.

const Jjk := preload("res://dev/styles/anime/jjk/jjk.gd")

## Each shot: where its eye and the point it looks at stand, as metres from its subject in the subject's own
## frame (+Z ahead of it, or along the bearing `yaw` in degrees), its lens's vertical degrees, its horizon's tilt
## in degrees, and its subject.
const SHOTS := {
	&"wide": {"eye": Vector3(3.0, 2.2, -27.0), "at": Vector3(0.0, 6.5, 0.0), "fov": 64.0, "roll": -3.0, "of": &"hill", "yaw": Jjk.MOON.y},
	&"low": {"eye": Vector3(0.5, 0.25, 2.1), "at": Vector3(0.0, 1.55, 0.0), "fov": 88.0, "roll": 7.0, "of": &"knight"},
	&"knight": {"eye": Vector3(0.42, -0.04, 0.9), "at": Vector3(0.0, 0.02, 0.0), "fov": 28.0, "roll": -4.0, "of": &"knight", "bone": "Head"},
	&"grinner": {"eye": Vector3(0.6, 0.04, 1.05), "at": Vector3(0.0, 0.07, 0.06), "fov": 40.0, "roll": -9.0, "of": &"grinner", "bone": "head"},
	&"towers": {"eye": Vector3(-7.0, 1.2, 9.0), "at": Vector3(0.0, 3.2, 0.0), "fov": 62.0, "roll": 5.0, "of": &"tower"},
	&"overhead": {"eye": Vector3(0.0, 16.0, -0.01), "at": Vector3(0.0, 0.0, 0.0), "fov": 70.0, "roll": 18.0, "of": &"knight"},
	&"blast": {"eye": Vector3(2.2, 3.0, -3.0), "at": Vector3(0.0, 1.2, 4.0), "fov": 70.0, "roll": -6.0, "of": &"knight", "yaw": 0.0},
	&"burst": {"eye": Vector3(4.5, 1.6, 1.5), "at": Vector3(0.0, 1.3, 4.0), "fov": 60.0, "roll": 4.0, "of": &"knight", "yaw": 0.0},
	&"push": {"eye": Vector3(0.9, 1.7, -3.2), "at": Vector3(0.0, 1.3, 3.0), "fov": 46.0, "roll": 3.0, "of": &"knight"},
}

var _eye := Camera3D.new()
var _shot := {}
var _subject: Node3D
var _from := Transform3D()
var _from_fov := 50.0
var _glide := 0.0
var _gliding := 0.0
var _shake := 0.0
var _clock := 0.0
var _follow := Vector3.ZERO  ## where the camera's frame stands, easing after its subject
var _fresh := true


func _ready() -> void:
	if not Style.all().any(func(style: Style) -> bool: return style.title == Jjk.TITLE):
		Style.all().append(Jjk.new())
	Style.use(Jjk.TITLE)
	super()
	_raise_eye()


## T rebuilds the hill and everything on it, the director's camera too.
func style(title := "") -> void:
	super(title)
	if not _eye.is_inside_tree():
		_eye = Camera3D.new()
		_raise_eye()


func _raise_eye() -> void:
	_eye.name = "Director"
	_eye.near = 0.05
	_eye.far = 400.0
	add_child(_eye)


func _process(dt: float) -> void:
	super(dt)
	_clock += dt
	if _shot.is_empty():
		return
	if not is_instance_valid(_subject):
		_subject = _find(_shot.of)
	var frame := _subject.global_transform if _subject else Transform3D()
	frame.basis = Basis(Vector3.UP, deg_to_rad(_shot.yaw) if _shot.has("yaw") else frame.basis.get_euler().y)
	if _shot.has("bone") and _subject:
		var skeleton := _subject.find_children("*", "Skeleton3D", true, false)[0] as Skeleton3D
		frame.origin = skeleton.global_transform * skeleton.get_bone_global_pose(skeleton.find_bone(_shot.bone)).origin
	_follow = frame.origin if _fresh else _follow.lerp(frame.origin, 1.0 - exp(-dt * 10.0))
	_fresh = false
	frame.origin = _follow
	var eye: Vector3 = frame * _shot.eye
	var at: Vector3 = frame * _shot.at
	var view := Transform3D(Basis.IDENTITY, eye).looking_at(at, Vector3.UP)
	view.basis = view.basis * Basis(Vector3.BACK, deg_to_rad(_shot.roll))
	var fov: float = _shot.fov
	_gliding = minf(_gliding + dt, _glide)
	if _glide > 0.0 and _gliding < _glide:
		var k := smoothstep(0.0, 1.0, _gliding / _glide)
		view = _from.interpolate_with(view, k)
		fov = lerpf(_from_fov, fov, k)
	_shake = maxf(_shake - dt * 2.2, 0.0)
	if _shake > 0.0:
		var t := _clock * 47.0
		view.basis = view.basis * Basis.from_euler(Vector3(sin(t * 1.3), sin(t * 0.9 + 2.0), sin(t * 1.7)) * 0.03 * _shake * _shake)
	_eye.global_transform = view
	_eye.fov = fov
	_eye.make_current()


## Cuts to the shot named, or glides there over the seconds given after a comma.
func shot(spec: String) -> void:
	var p := spec.split(",")
	var was := get_viewport().get_camera_3d()
	_from = was.global_transform if was else Transform3D()
	_from_fov = was.fov if was else 50.0
	_glide = float(p[1]) if p.size() > 1 else 0.0
	_gliding = 0.0
	_shot = SHOTS[StringName(p[0])]
	_subject = _find(_shot.of)
	_fresh = true


func orbit() -> void:
	_shot = {}
	_knight().camera.camera.make_current()


## Impact frames at her, and a hard shake.
func impact() -> void:
	_shake = 1.0
	(Style.now() as Object).call(&"impact", _knight().global_position + Vector3.UP, get_viewport())


## Hides the frame times and the knight's bars, for pictures.
func clean() -> void:
	_meter.visible = false
	for hud: Node in find_children("*", "CanvasLayer", true, false):
		if hud is Hud:
			hud.visible = false


## The subject of a shot: her; the hill's middle; the nearest curse standing a few steps off her, with room for the
## camera; or the first tower.
func _find(of: StringName) -> Node3D:
	var knight := _knight()
	match of:
		&"knight":
			return knight.get_node("Knight")
		&"hill":
			return self
		&"tower":
			return get_node("Sites").get_child(0)
		&"grinner":
			var best: Node3D = null
			var near := INF
			for g: Node in get_node("Waddlers").get_children():
				var grinner := g as Grinner
				if grinner and grinner.visible and grinner.health.alive():
					var far := grinner.global_position.distance_to(knight.global_position)
					if far < near and far > 2.5:
						near = far
						best = grinner
			return best
	return null
