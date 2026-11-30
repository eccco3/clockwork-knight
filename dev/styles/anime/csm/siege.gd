extends Siege
## dev/siege.gd in the Chainsaw Man take, which it puts on offer with the styles in res://styles and takes up
## first; T still steps through them all.
##
## dev/drive.tscn: call:frame:<subject>,<metres off>,<metres up>,<degrees round>,<fov>[,<look up>,<focus>]
## cuts to a camera that keeps `subject` framed as the show would: from in front of it, turned that many degrees
## round to its left, at that lens, looking that many metres above its feet, and from <focus> times the distance
## out blurring what lies beyond. A subject is knight, grinner (the living one nearest her, or grinner#<n> the
## n-th nearest), tower#<n> or a point x;y;z. call:frame:orbit goes back to her own camera.

const TAKE := preload("res://dev/styles/anime/csm/cinema_cel.gd")

var _shot: Camera3D
var _framed: Node3D
var _framing := PackedFloat32Array()


func _ready() -> void:
	if not Style.all().any(func(style: Style) -> bool: return style.get_script() == TAKE):
		Style.all().append(TAKE.new())
	Style.use(TAKE.new().title)
	super._ready()


func _process(dt: float) -> void:
	super._process(dt)
	if _shot and is_instance_valid(_framed):
		var at := _framed.global_position
		var way := Basis(Vector3.UP, deg_to_rad(_framing[2])) * _facing(_framed)
		var eye := at + way * _framing[0] + Vector3.UP * _framing[1]
		_shot.look_at_from_position(eye, at + Vector3.UP * _framing[3])
		_shot.make_current()


func frame(spec: String) -> void:
	if spec == "orbit":
		if _shot:
			_shot.queue_free()
			_shot = null
		_knight().camera.camera.make_current()
		return
	var p := spec.split(",")
	_framed = _subject(p[0])
	if _framed == null:
		print("frame: no ", p[0])
		return
	if _shot == null:
		_shot = Camera3D.new()
		_shot.name = "Shot"
		_shot.near = 0.03
		_shot.far = 300.0
		add_child(_shot)
	_shot.fov = float(p[4])
	var look_up := float(p[5]) if p.size() > 5 else 1.0
	_framing = PackedFloat32Array([float(p[1]), float(p[2]), float(p[3]), look_up])
	var lens := CameraAttributesPractical.new()
	if p.size() > 6:
		var off := Vector2(float(p[1]), float(p[2]) - look_up).length()
		lens.dof_blur_far_enabled = true
		lens.dof_blur_far_distance = off * float(p[6])
		lens.dof_blur_far_transition = off * float(p[6])
		lens.dof_blur_amount = 0.14
	_shot.attributes = lens
	_shot.make_current()


func _subject(spec: String) -> Node3D:
	var p := spec.split("#")
	var n := int(p[1]) if p.size() > 1 else 0
	match p[0]:
		"knight":
			return _knight().knight
		"grinner":
			var at := _knight().global_position
			var living := _pack.get_children().filter(func(g: Node) -> bool: return g is Grinner and g.health.alive())
			living.sort_custom(func(a: Node3D, b: Node3D) -> bool:
				return a.global_position.distance_to(at) < b.global_position.distance_to(at))
			return living[n] if n < living.size() else null
		"tower":
			return sites()[n].get_node_or_null("Tower")
	var point := Marker3D.new()
	add_child(point)
	var xyz := spec.split(";")
	point.global_position = Vector3(float(xyz[0]), float(xyz[1]), float(xyz[2]))
	return point


func _facing(subject: Node3D) -> Vector3:
	var z := subject.global_basis.z
	return Vector3(z.x, 0.0, z.z).normalized() if Vector2(z.x, z.z).length() > 0.01 else Vector3.BACK
