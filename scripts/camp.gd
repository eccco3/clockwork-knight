class_name Camp
extends Node3D
## A camp of grinners: a trodden round of earth `radius` metres across its middle, which the Style draws on the
## ground (Folio: styles/folio/ground.gdshader), round a cold fire ring of stones and charred sticks with logs
## laid about it for seats. Its members, taken in by enlist(), rest about it, milling within ROAM of its middle
## (Grinner.rest()), until it wakes: when the hero comes within `wake` metres of its middle, or a blow lands on
## any of them, felling it or not. Then all of them come for her (Grinner.wake()), and it stays awake.
##
## It stands where it is put and joins GROUP. Whatever lays the ground leaves bare() bare of grass: dev/siege.gd
## passes it to Outdoors.clearings.

signal woke

const GROUP := &"camps"
const RAGGED := 0.14
## How far from its middle its members mill, and from where its members stand at first to where they mill.
const ROAM := 3.6
const SPREAD := Vector2(1.7, 3.6)
## Seconds between looks for the hero.
const LOOK_EVERY := 0.25
## The fire ring: its stones, the ring's radius, and the charred sticks heaped in it; the logs about it, each at
## RING_SEATS metres from the middle.
const STONES := 8
const RING := 0.62
const STICKS := 4
const SEATS := 3
const RING_SEATS := 2.4
const STONE := Color(0.6, 0.6, 0.58)
const CHAR := Color(0.18, 0.16, 0.15)
const LOG := Color(0.45, 0.34, 0.25)

@export var radius := 5.0
@export var wake := 18.0
var awake := false

var _members: Array[Grinner] = []
var _look := 0.0
var _rng := RandomNumberGenerator.new()


func _ready() -> void:
	add_to_group(GROUP)
	_rng.seed = hash(position)
	_build_props()
	Style.now().dress(self, &"camp")


## The round to leave bare of grass about where it stands in its parent, as Outdoors.clearings takes it: the earth,
## wider by its trodden fringe.
func bare() -> Array[Vector3]:
	return [Vector3(position.x, position.z, radius * (1.0 + RAGGED) * 1.2)]


## Where its k-th of `count` members first stands, about its middle in its parent: evenly over a ring round the
## fire, in golden-angle turns.
func spot(k: int, count: int) -> Vector3:
	var r := sqrt(lerpf(SPREAD.x * SPREAD.x, SPREAD.y * SPREAD.y, (k + 0.5) / count))
	var a := k * PI * (3.0 - sqrt(5.0)) + _rng.randf_range(-0.3, 0.3)
	return position + Vector3(sin(a), 0.0, cos(a)) * r


## Takes `g`, standing in the world, in as a member: it rests about the camp, or comes for her if the camp is awake.
func enlist(g: Grinner) -> void:
	_members.append(g)
	g.health.hurt.connect(_on_member_hurt)
	g.health.died.connect(_on_member_hurt)
	if awake:
		g.wake()
	else:
		g.rest(global_position, ROAM)


## Lets its members go, as freed or taken over by something else; it stays as it is, empty.
func disband() -> void:
	for g in _members:
		if is_instance_valid(g):
			g.health.hurt.disconnect(_on_member_hurt)
			g.health.died.disconnect(_on_member_hurt)
	_members.clear()


func members() -> Array[Grinner]:
	return _members


## Wakes it, sending every member for her.
func rouse() -> void:
	if awake:
		return
	awake = true
	set_process(false)
	for g in _members:
		if is_instance_valid(g) and g.health.alive():
			g.wake()
	woke.emit()


func _process(dt: float) -> void:
	_look -= dt
	if _look > 0.0:
		return
	_look = LOOK_EVERY
	var hero := get_tree().get_first_node_in_group(&"player") as Node3D
	if hero and (hero.global_position - global_position).length() < wake:
		rouse()


func _on_member_hurt(_hit: Hit) -> void:
	rouse()


## The fire ring's stones and sticks and the logs about it, each kind one mesh, on the ground beneath.
func _build_props() -> void:
	var stones := SurfaceTool.new()
	stones.begin(Mesh.PRIMITIVE_TRIANGLES)
	var stone := SphereMesh.new()
	stone.radial_segments = 7
	stone.rings = 4
	for k in STONES:
		var a := TAU * k / STONES + _rng.randf_range(-0.15, 0.15)
		var size := Vector3(_rng.randf_range(0.16, 0.24), _rng.randf_range(0.1, 0.15), _rng.randf_range(0.14, 0.2))
		stones.append_from(stone, 0, Transform3D(Basis(Vector3.UP, a).scaled(size), _ground(Vector3(sin(a), 0.0, cos(a)) * RING)))
	var sticks := SurfaceTool.new()
	sticks.begin(Mesh.PRIMITIVE_TRIANGLES)
	var stick := CylinderMesh.new()
	stick.top_radius = 0.03
	stick.bottom_radius = 0.045
	stick.height = 0.75
	stick.radial_segments = 6
	stick.rings = 1
	for k in STICKS:
		var a := TAU * k / STICKS + _rng.randf_range(-0.3, 0.3)
		var lean := Basis(Vector3(cos(a), 0.0, -sin(a)), -0.65)  # their tops meet over the middle
		sticks.append_from(stick, 0, Transform3D(lean, _ground(Vector3(sin(a), 0.0, cos(a)) * 0.22) + lean.y * 0.33))
	var logs := SurfaceTool.new()
	logs.begin(Mesh.PRIMITIVE_TRIANGLES)
	var trunk := CylinderMesh.new()
	trunk.top_radius = 0.17
	trunk.bottom_radius = 0.19
	trunk.height = 1.5
	trunk.radial_segments = 9
	trunk.rings = 1
	for k in SEATS:
		var a := TAU * (k + _rng.randf_range(-0.12, 0.12)) / SEATS
		var along := Basis(Vector3.UP, a + PI * 0.5) * Basis(Vector3.RIGHT, PI * 0.5)
		logs.append_from(trunk, 0, Transform3D(along, _ground(Vector3(sin(a), 0.0, cos(a)) * RING_SEATS) + Vector3.UP * 0.13))
	for made: Array in [[stones, "Stones", STONE], [sticks, "Sticks", CHAR], [logs, "Logs", LOG]]:
		var shown := MeshInstance3D.new()
		shown.name = made[1]
		var paint := StandardMaterial3D.new()
		paint.albedo_color = made[2]
		paint.roughness = 0.9
		shown.mesh = (made[0] as SurfaceTool).commit()
		shown.material_override = paint
		add_child(shown)


## `at`, about its middle, on the ground beneath, as its parent reckons the ground's height().
func _ground(at: Vector3) -> Vector3:
	var parent := get_parent()
	if parent and parent.has_method(&"height"):
		var world := position + at
		at.y = parent.call(&"height", world.x, world.z) - position.y
	return at
