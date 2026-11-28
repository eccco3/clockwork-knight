extends RefCounted
## Blockout geometry for the style sketches: lofted rings, boxes and ribbons in vertex colour, smooth or faceted.
## Colours are sRGB. A vertex's alpha is its finish: 1 matte, 0.5 polished, 0 glowing. UVs are in metres, u round
## a form and v along it, so that a shader's brush strokes keep one size; `along` swaps them, turning the strokes.

const MATTE := 1.0
const POLISHED := 0.5
const GLOWING := 0.0

var flat := false  ## faceted: one normal and one colour to a triangle
var detail := 1.0  ## scales how many segments a form is cut into
var jitter := 0.0  ## how far each facet's shade strays, as a share of its colour
var wobble := 0.0  ## metres each faceted corner strays
var finish := MATTE
var along := false
var xf := Transform3D()

var _v := PackedVector3Array()
var _n := PackedVector3Array()
var _c := PackedColorArray()
var _uv := PackedVector2Array()
var _stack: Array[Transform3D] = []
var _rng := RandomNumberGenerator.new()


func _init() -> void:
	_rng.seed = 7


func push(t: Transform3D) -> void:
	_stack.append(xf)
	xf = xf * t


func pop() -> void:
	xf = _stack.pop_back()


func at(origin: Vector3, basis := Basis.IDENTITY) -> void:
	push(Transform3D(basis, origin))


func triangles() -> int:
	return _v.size() / 3


func commit(mesh: ArrayMesh, material: Material) -> void:
	if _v.is_empty():
		return
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = _v
	arrays[Mesh.ARRAY_NORMAL] = _n
	arrays[Mesh.ARRAY_COLOR] = _c
	arrays[Mesh.ARRAY_TEX_UV] = _uv
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	mesh.surface_set_material(mesh.get_surface_count() - 1, material)


func mesh(material: Material) -> ArrayMesh:
	var m := ArrayMesh.new()
	commit(m, material)
	return m


func tri(a: Vector3, b: Vector3, c: Vector3, na: Vector3, nb: Vector3, nc: Vector3, ca: Color, cb: Color, cc: Color,
		ua := Vector2.ZERO, ub := Vector2.ZERO, uc := Vector2.ZERO) -> void:
	a = xf * a
	b = xf * b
	c = xf * c
	var out := xf.basis * (na + nb + nc)
	if flat:
		if wobble > 0.0:
			a += _stray(a)
			b += _stray(b)
			c += _stray(c)
		var n := (b - a).cross(c - a)
		if n.length_squared() < 1e-14:
			return
		n = n.normalized()
		if n.dot(out) < 0.0:
			n = -n
		var col := (ca + cb + cc) / 3.0
		var k := 1.0 + _rng.randf_range(-jitter, jitter)
		col = Color(col.r * k, col.g * k, col.b * k, col.a)
		na = n
		nb = n
		nc = n
		ca = col
		cb = col
		cc = col
	else:
		na = (xf.basis * na).normalized()
		nb = (xf.basis * nb).normalized()
		nc = (xf.basis * nc).normalized()
	_v.append_array([a, b, c])
	_n.append_array([na, nb, nc])
	_c.append_array([_finished(ca), _finished(cb), _finished(cc)])
	if along:
		_uv.append_array([Vector2(ua.y, ua.x), Vector2(ub.y, ub.x), Vector2(uc.y, uc.x)])
	else:
		_uv.append_array([ua, ub, uc])


## A flat four-cornered piece, its corners in order round it.
func quad(a: Vector3, b: Vector3, c: Vector3, d: Vector3, col: Color, col_far = null, normal = null) -> void:
	var far: Color = col if col_far == null else col_far
	var n: Vector3 = (b - a).cross(d - a).normalized() if normal == null else normal
	var ua := Vector2.ZERO
	var ub := Vector2(a.distance_to(b), 0.0)
	var ud := Vector2(0.0, a.distance_to(d))
	tri(a, b, c, n, n, n, col, col, far, ua, ub, ub + ud)
	tri(a, c, d, n, n, n, col, far, far, ua, ub + ud, ud)


## A ring for loft(): an ellipse about `centre` in the plane of the basis's x and z.
func ring(centre: Vector3, rx: float, rz: float, col: Color, basis := Basis.IDENTITY) -> Array:
	return [centre, basis.x * rx, basis.z * rz, col]


## Skins a run of rings, each [centre, x radius vector, z radius vector, colour]. `bump` scales corner j's radius.
func loft(rings: Array, around: int, caps := true, bump := Callable()) -> void:
	var n := maxi(3, roundi(around * detail)) if not bump.is_valid() else around
	var m := rings.size()
	var p: Array[PackedVector3Array] = []
	var widest := 0.0
	for r in rings:
		var row := PackedVector3Array()
		for j in n:
			var a := TAU * j / n
			var k: float = bump.call(j) if bump.is_valid() else 1.0
			row.append(r[0] + (r[1] * cos(a) + r[2] * sin(a)) * k)
		p.append(row)
		widest = maxf(widest, maxf(r[1].length(), r[2].length()))
	var normals: Array[PackedVector3Array] = []
	var v := PackedFloat32Array()
	for i in m:
		var row := PackedVector3Array()
		var lo := maxi(i - 1, 0)
		var hi := mini(i + 1, m - 1)
		var axis: Vector3 = rings[hi][0] - rings[lo][0]
		for j in n:
			var round_it := p[i][(j + 1) % n] - p[i][(j + n - 1) % n]
			var up := p[hi][j] - p[lo][j]
			var nrm := round_it.cross(up)
			var radial: Vector3 = p[i][j] - rings[i][0]
			if nrm.length_squared() < 1e-12:
				nrm = radial if radial.length_squared() > 1e-12 else axis * (1.0 if i > 0 else -1.0)
			nrm = nrm.normalized()
			if radial.length_squared() > 1e-12 and nrm.dot(radial) < 0.0:
				nrm = -nrm
			row.append(nrm)
		normals.append(row)
		v.append(0.0 if i == 0 else v[i - 1] + maxf(p[i][0].distance_to(p[i - 1][0]), 1e-4))
	var girth := TAU * widest
	for i in m - 1:
		for j in n:
			var j1 := (j + 1) % n
			var u0 := girth * j / n
			var u1 := girth * (j + 1) / n
			var ca: Color = rings[i][3]
			var cb: Color = rings[i + 1][3]
			if (i + j) % 2 == 0:
				tri(p[i][j], p[i][j1], p[i + 1][j1], normals[i][j], normals[i][j1], normals[i + 1][j1], ca, ca, cb,
					Vector2(u0, v[i]), Vector2(u1, v[i]), Vector2(u1, v[i + 1]))
				tri(p[i][j], p[i + 1][j1], p[i + 1][j], normals[i][j], normals[i + 1][j1], normals[i + 1][j], ca, cb, cb,
					Vector2(u0, v[i]), Vector2(u1, v[i + 1]), Vector2(u0, v[i + 1]))
			else:
				tri(p[i][j], p[i][j1], p[i + 1][j], normals[i][j], normals[i][j1], normals[i + 1][j], ca, ca, cb,
					Vector2(u0, v[i]), Vector2(u1, v[i]), Vector2(u0, v[i + 1]))
				tri(p[i][j1], p[i + 1][j1], p[i + 1][j], normals[i][j1], normals[i + 1][j1], normals[i + 1][j], ca, cb, cb,
					Vector2(u1, v[i]), Vector2(u1, v[i + 1]), Vector2(u0, v[i + 1]))
	if not caps:
		return
	for e in [0, m - 1]:
		if rings[e][1].length() < 1e-5:
			continue
		var other: int = 1 if e == 0 else m - 2
		var nrm: Vector3 = rings[e][1].cross(rings[e][2]).normalized()
		if nrm.dot(rings[e][0] - rings[other][0]) < 0.0:
			nrm = -nrm
		for j in n:
			var j1 := (j + 1) % n
			var c: Vector3 = rings[e][0]
			tri(c, p[e][j], p[e][j1], nrm, nrm, nrm, rings[e][3], rings[e][3], rings[e][3],
				Vector2.ZERO, Vector2(c.distance_to(p[e][j]), 0.0), Vector2(c.distance_to(p[e][j1]), 0.1))


## An ellipsoid, shaded from `low` underneath to `col` on top; `from` and `to` cut it short, as shares of its
## height from the bottom pole.
func ball(centre: Vector3, radii: Vector3, col: Color, low = null, around := 12, rings := 8, from := 0.0, to := 1.0,
		basis := Basis.IDENTITY) -> void:
	var under: Color = col if low == null else low
	var m := maxi(2, roundi(rings * maxf(detail, 0.5)))
	var run := []
	for i in m + 1:
		var s := lerpf(from, to, float(i) / m)
		var lat := (s - 0.5) * PI
		var r := cos(lat)
		run.append([centre + basis.y * (sin(lat) * radii.y), basis.x * (radii.x * r), basis.z * (radii.z * r),
			under.lerp(col, s)])
	loft(run, around)


## A solid of revolution about Y: `profile` is a run of [radius, height, colour], `deep` its depth against its width.
func lathe(profile: Array, around := 12, deep := 1.0, caps := true, bump := Callable()) -> void:
	var run := []
	for q in profile:
		run.append([Vector3(0.0, q[1], 0.0), Vector3(q[0], 0.0, 0.0), Vector3(0.0, 0.0, q[0] * deep), q[2]])
	loft(run, around, caps, bump)


## A round limb through `points` with a radius and a colour at each; `deep` flattens it, `ends` rounds its ends.
func limb(points: Array, radii: Array, cols, around := 8, deep := 1.0, ends := true) -> void:
	var k := points.size()
	var run := []
	var side := Vector3.ZERO
	for i in k:
		var t: Vector3 = (points[mini(i + 1, k - 1)] - points[maxi(i - 1, 0)]).normalized()
		if side == Vector3.ZERO:
			side = t.cross(Vector3.FORWARD if absf(t.z) < 0.9 else Vector3.RIGHT).normalized()
		else:
			side = (side - t * side.dot(t)).normalized()
		var fore := side.cross(t).normalized()
		var col: Color = cols[mini(i, cols.size() - 1)] if cols is Array else cols
		var r: float = radii[mini(i, radii.size() - 1)]
		if i == 0 and ends and r > 1e-4:
			run.append([points[i] - t * r * 0.9, Vector3.ZERO, Vector3.ZERO, col])
			if not flat:
				run.append([points[i] - t * r * 0.55, side * r * 0.75, fore * r * 0.75 * deep, col])
		run.append([points[i], side * r, fore * r * deep, col])
		if i == k - 1 and ends and r > 1e-4:
			if not flat:
				run.append([points[i] + t * r * 0.55, side * r * 0.75, fore * r * 0.75 * deep, col])
			run.append([points[i] + t * r * 0.9, Vector3.ZERO, Vector3.ZERO, col])
	loft(run, around, not ends)


## A box standing on the origin, `top` scaling its upper face; shaded from `col` at the foot to `col_top`.
func box(size: Vector3, col: Color, top := Vector2.ONE, col_top = null) -> void:
	var hi: Color = col if col_top == null else col_top
	var h := size * 0.5
	var b := [Vector3(-h.x, 0, -h.z), Vector3(h.x, 0, -h.z), Vector3(h.x, 0, h.z), Vector3(-h.x, 0, h.z)]
	var t := []
	for q: Vector3 in b:
		t.append(Vector3(q.x * top.x, size.y, q.z * top.y))
	for i in 4:
		var j := (i + 1) % 4
		quad(b[i], b[j], t[j], t[i], col, hi, (b[i] + b[j]).normalized())
	quad(t[0], t[1], t[2], t[3], hi, hi, Vector3.UP)
	quad(b[0], b[1], b[2], b[3], col, col, Vector3.DOWN)


## A band between two runs of points, as a flag or a blade of grass; `normal`, if given, lights it all one way.
func ribbon(left: Array, right: Array, cols, normal = null) -> void:
	var v := 0.0
	for i in left.size() - 1:
		var ca: Color = cols[mini(i, cols.size() - 1)] if cols is Array else cols
		var cb: Color = cols[mini(i + 1, cols.size() - 1)] if cols is Array else cols
		var n: Vector3
		if normal == null:
			n = (right[i] - left[i]).cross(left[i + 1] - left[i]).normalized()
		else:
			n = normal
		var w0: float = left[i].distance_to(right[i])
		var w1: float = left[i + 1].distance_to(right[i + 1])
		var step: float = left[i].distance_to(left[i + 1])
		tri(left[i], right[i], right[i + 1], n, n, n, ca, ca, cb, Vector2(0, v), Vector2(w0, v), Vector2(w1, v + step))
		tri(left[i], right[i + 1], left[i + 1], n, n, n, ca, cb, cb, Vector2(0, v), Vector2(w1, v + step),
			Vector2(0, v + step))
		v += step


## A toothed wheel lying in the XY plane.
func gear(radius: float, thick: float, teeth: int, col: Color, hub = null) -> void:
	var cogs := maxi(5, roundi(teeth * (detail if flat else 1.0)))
	var tooth := func(j: int) -> float: return 1.0 if j % 2 == 0 else 0.82
	var x := Vector3(radius, 0, 0)
	var y := Vector3(0, radius, 0)
	var inner: Color = col.darkened(0.25) if hub == null else hub
	loft([[Vector3(0, 0, -thick * 0.5), x * 0.3, y * 0.3, inner], [Vector3(0, 0, -thick * 0.5), x, y, col],
		[Vector3(0, 0, thick * 0.5), x, y, col], [Vector3(0, 0, thick * 0.5), x * 0.3, y * 0.3, inner]],
		cogs * 2, true, tooth)


func _finished(c: Color) -> Color:
	return Color(c.r, c.g, c.b, finish)


func _stray(p: Vector3) -> Vector3:
	var q := (p * 400.0).round()
	var h := Vector3(sin(q.dot(Vector3(12.9898, 78.233, 37.719))), sin(q.dot(Vector3(39.346, 11.135, 83.155))),
		sin(q.dot(Vector3(73.156, 52.235, 9.151)))) * 43758.5453
	return (Vector3(h.x - floorf(h.x), h.y - floorf(h.y), h.z - floorf(h.z)) - Vector3(0.5, 0.5, 0.5)) * 2.0 * wobble
