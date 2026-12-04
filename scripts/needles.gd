class_name Needles
extends Arrows
## Every needle the snakes spit in a scene, flown and drawn as Arrows are: black and fine, a needle flies straight
## for STRAIGHT seconds before it falls, and glances off a figure with no flesh to lodge it in, such as the knight
## in her harness. spat() finds the scene's or makes it.

const NEEDLES := &"needles"
const KEPT := 150
## Seconds a needle flies straight before gravity takes it.
const STRAIGHT := 0.8
## Its length, and its thickness where it is widest, a little way back from the tip: drawn larger than life, to
## be seen coming.
const LONG := 0.24
const THICK := 0.012
const BLACK := Color(0.03, 0.03, 0.05)


## The scene's needles, made beside the topmost Node3D above `near` if there are none yet.
static func spat(near: Node3D) -> Needles:
	return Shared.of(near, NEEDLES, func() -> Node:
		var needles := Needles.new()
		needles.name = "Needles"
		needles.most = KEPT
		needles._build(shaped(BLACK), NEEDLES)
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


func _pull(f: Flight) -> float:
	return 0.0 if f.age < STRAIGHT and not f.tumbling else Ballistics.GRAVITY


func _lodges(found: Dictionary) -> bool:
	return found.bone >= 0
