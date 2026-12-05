class_name Needles
extends Arrows
## Every needle the snakes spit in a scene, flown and drawn as Arrows are: black and fine, a needle flies straight
## for STRAIGHT seconds before it falls, trailing black steam from its end until it strikes, and glances off a
## figure with no flesh to lodge it in, such as the knight in her harness. spat() finds the scene's or makes it.

const NEEDLES := &"needles"
const KEPT := 150
## Seconds a needle flies straight before gravity takes it.
const STRAIGHT := 0.8
## Its length, and its thickness where it is widest, a little way back from the tip: drawn larger than life, to
## be seen coming.
const LONG := 0.3
const THICK := 0.016
const BLACK := Color(0.012, 0.012, 0.02)
## Metres wide its steam is where it is laid, and as it thins away.
const PLUME := Vector2(THICK * 0.5, THICK * 6.0)
## Seconds its steam lingers, which may overlap the next needle's.
const LINGERS := 0.5

## The steam every needle trails.
var steam := Steam.new()


## The scene's needles, made beside the topmost Node3D above `near` if there are none yet.
static func spat(near: Node3D) -> Needles:
	return Shared.of(near, NEEDLES, func() -> Node:
		var needles := Needles.new()
		needles.name = "Needles"
		needles.most = KEPT
		needles._build(shaped(BLACK), NEEDLES)
		needles.steam.wide = PLUME
		needles.steam.lingers = LINGERS
		needles.steam.most = KEPT * ceili(LINGERS * ProjectSettings.get_setting("application/run/max_fps"))
		needles.add_child(needles.steam)
		return needles)


## A needle of `colour`, its tip at the origin and flying along +Z: square across, widest a little way back from
## the tip, and tapering from there to its end.
static func shaped(colour: Color) -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	st.set_color(colour)
	var tip := Vector3.ZERO
	var end := Vector3(0.0, 0.0, -LONG)
	var ring: Array[Vector3] = []
	for k in 4:
		ring.append(Vector3(cos(PI * 0.5 * k), sin(PI * 0.5 * k), 0.0) * THICK * 0.5 + Vector3(0.0, 0.0, -LONG * 0.15))
	for k in 4:
		var a := ring[k]
		var b := ring[(k + 1) % 4]
		for corner: Vector3 in [tip, b, a, a, b, end]:
			st.add_vertex(corner)
	st.generate_normals()
	return st.commit()


## Spits a needle from `lips` as loose() looses one, flown on at once as far as it would have flown in the `late`
## seconds since its time came.
func spit(lips: Vector3, velocity: Vector3, late: float, damage: float, side: StringName, foe: Health) -> void:
	loose(lips, velocity, damage, side, foe)
	if late > 0.0 and not _fly(_flights.back(), late, get_world_3d().direct_space_state):
		_flights.pop_back()


func _process(dt: float) -> void:
	steam.advance(dt)
	super(dt)


## Flies a needle a step as an arrow flies, its steam laid behind it over the step from where its end was to where
## it is, but never behind where it was spat, unless it was tumbling already.
func _fly(f: Flight, dt: float, space: PhysicsDirectSpaceState3D) -> bool:
	var was := f.at
	var way := f.velocity.normalized()
	var flown := f.age * f.velocity.length()
	var steaming := not f.tumbling
	var flies := super(f, dt, space)
	if steaming and f.at != was:
		steam.lay(was - way * minf(LONG, flown), f.at - way * minf(LONG, flown + was.distance_to(f.at)), dt)
	return flies


func _pull(f: Flight) -> float:
	return 0.0 if f.age < STRAIGHT and not f.tumbling else Ballistics.GRAVITY


func _lodges(found: Dictionary) -> bool:
	return found.bone >= 0
