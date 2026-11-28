extends RefCounted
## A blockout figure as a list of simple parts (balls, limbs, tubes, boxes, plates), turned into one mesh three
## ways: SMOOTH with rounded normals, FACETED with flat ones and a hand-folded jitter, SLOTTED as flat cards
## slotted through each other. Colours ride in the vertices; UV runs round and along each part in metres, so
## lines drawn across UV.y ring the form; UV2.x is a random number per part and UV2.y marks unshaded parts.

enum Mode { SMOOTH, FACETED, SLOTTED }
enum { _BALL, _LIMB, _TUBE, _BOX, _PLATE }

## Where new parts go, and whether they are flat, unshaded colour.
var frame := Transform3D.IDENTITY
var flat := 0.0

var _parts: Array[Dictionary] = []
var _v := PackedVector3Array()
var _n := PackedVector3Array()
var _c := PackedColorArray()
var _uv := PackedVector2Array()
var _uv2 := PackedVector2Array()
var _jitter := 0.0


## An ellipsoid of radii r, or with `from` above -1 only its top: 0 leaves a dome.
func ball(c: Vector3, r: Vector3, col: Color, rot := Basis.IDENTITY, from := -1.0) -> void:
	_add({k = _BALL, xf = frame * Transform3D(rot * Basis.from_scale(r), c), from = from, col = col})


## A round-ended limb from a to b.
func limb(a: Vector3, b: Vector3, ra: float, rb: float, col: Color) -> void:
	_add({k = _LIMB, xf = frame * aim(a, b), ra = ra, rb = rb, l = a.distance_to(b), col = col})


## A flat-ended tube or cone from a to b, of `sides` sides, or as round as the mesh is made.
func tube(a: Vector3, b: Vector3, ra: float, rb: float, col: Color, sides := 0) -> void:
	_add({k = _TUBE, xf = frame * aim(a, b), ra = ra, rb = rb, l = a.distance_to(b), col = col, sides = sides})


func box(c: Vector3, size: Vector3, col: Color, rot := Basis.IDENTITY) -> void:
	_add({k = _BOX, xf = frame * Transform3D(rot, c), size = size, col = col})


## A square beam from a to b, w wide and d deep.
func beam(a: Vector3, b: Vector3, w: float, d: float, col: Color) -> void:
	var xf := aim(a, b)
	_add({k = _BOX, xf = frame * Transform3D(xf.basis, (a + b) * 0.5), size = Vector3(w, a.distance_to(b), d),
		col = col})


## A flat shape cut from card: `poly` in xf's XY plane, `thick` along its Z.
func plate(xf: Transform3D, poly: PackedVector2Array, thick: float, col: Color) -> void:
	_add({k = _PLATE, xf = frame * xf, poly = poly, thick = thick, col = col})


## A plate standing at c, facing along `facing`, its Y upright.
func card(c: Vector3, facing: Vector3, poly: PackedVector2Array, thick: float, col: Color, roll := 0.0) -> void:
	var z := facing.normalized()
	var x := Vector3.UP.cross(z)
	x = (Vector3.RIGHT if x.length() < 0.01 else x.normalized())
	plate(Transform3D(Basis(x, z.cross(x), z) * Basis(Vector3.BACK, roll), c), poly, thick, col)


func _add(p: Dictionary) -> void:
	p.seed = randf_from(_parts.size())
	p.flat = flat
	_parts.append(p)


static func randf_from(n: int) -> float:
	return fposmod(sin(n * 12.9898 + 4.1) * 43758.5453, 1.0)


static func aim(a: Vector3, b: Vector3) -> Transform3D:
	var y := (b - a).normalized()
	var x := y.cross(Vector3.BACK if absf(y.z) < 0.95 else Vector3.RIGHT).normalized()
	return Transform3D(Basis(x, y, x.cross(y)), a)


static func disc(r: float, n := 24, squash := 1.0) -> PackedVector2Array:
	var poly := PackedVector2Array()
	for i in n:
		poly.append(Vector2(cos(TAU * i / n), sin(TAU * i / n) * squash) * r)
	return poly


static func gear(r: float, teeth: int, depth := 0.18) -> PackedVector2Array:
	var poly := PackedVector2Array()
	for i in teeth * 4:
		var out := (i % 4) < 2
		poly.append(Vector2.from_angle(TAU * (i - 0.5) / (teeth * 4)) * r * (1.0 if out else 1.0 - depth))
	return poly


static func star(r: float, inner: float, points: int, turn := 0.0) -> PackedVector2Array:
	var poly := PackedVector2Array()
	for i in points * 2:
		poly.append(Vector2.from_angle(turn + PI * i / points) * (r if i % 2 == 0 else inner))
	return poly


## A swallow-tailed flag flying along +X from its hoist at the origin.
static func flag(w: float, h: float) -> PackedVector2Array:
	return PackedVector2Array([Vector2(0, 0), Vector2(w, h * 0.12), Vector2(w * 0.72, h * 0.5), Vector2(w, h * 0.88),
		Vector2(0, h)])


static func rect(w: float, h: float) -> PackedVector2Array:
	return PackedVector2Array([Vector2(-w, -h) * 0.5, Vector2(w, -h) * 0.5, Vector2(w, h) * 0.5, Vector2(-w, h) * 0.5])


## The parts as one mesh. `seg` is how many sides round parts have; `jitter` moves FACETED corners that far.
func mesh(mode := Mode.SMOOTH, seg := 16, jitter := 0.0) -> ArrayMesh:
	_v.clear(); _n.clear(); _c.clear(); _uv.clear(); _uv2.clear()
	_jitter = jitter if mode == Mode.FACETED else 0.0
	for p in _parts:
		match p.k:
			_BOX:
				_box(p, mode == Mode.SLOTTED)
			_PLATE:
				_plate(p)
			_:
				var sides: int = p.get("sides", 0)
				var prof := _profile(p, maxi(seg / 4, 2))
				if mode == Mode.SLOTTED:
					_cards(p, prof)
				else:
					_lathe(p, prof, p.k != _TUBE, sides if sides > 0 else seg)
	if mode == Mode.FACETED:
		for i in range(0, _v.size(), 3):
			var n := (_v[i + 2] - _v[i]).cross(_v[i + 1] - _v[i]).normalized()
			_n[i] = n; _n[i + 1] = n; _n[i + 2] = n
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = _v
	arrays[Mesh.ARRAY_NORMAL] = _n
	arrays[Mesh.ARRAY_COLOR] = _c
	arrays[Mesh.ARRAY_TEX_UV] = _uv
	arrays[Mesh.ARRAY_TEX_UV2] = _uv2
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	return m


## Triangles in the mesh last made.
func triangles() -> int:
	return _v.size() / 3


func _profile(p: Dictionary, rings: int) -> PackedVector2Array:
	var prof := PackedVector2Array()
	match p.k:
		_BALL:
			var a0 := asin(clampf(p.from, -1.0, 1.0))
			for i in rings * 2 + 1:
				prof.append(Vector2.from_angle(lerpf(a0, PI * 0.5, i / (rings * 2.0))))
			if p.from > -1.0:
				prof.insert(0, Vector2(0.0, prof[0].y))
		_LIMB:
			for i in rings + 1:
				var th := PI * 0.5 * (1.0 - i / float(rings))
				prof.append(Vector2(p.ra * cos(th), -p.ra * sin(th)))
			for i in rings + 1:
				var th := PI * 0.5 * i / float(rings)
				prof.append(Vector2(p.rb * cos(th), p.l + p.rb * sin(th)))
		_TUBE:
			prof = PackedVector2Array([Vector2(0, 0), Vector2(p.ra, 0), Vector2(p.rb, p.l), Vector2(0, p.l)])
	return prof


func _lathe(p: Dictionary, prof: PackedVector2Array, smooth: bool, seg: int) -> void:
	var xf: Transform3D = p.xf
	var nb := xf.basis.inverse().transposed()
	var wide := maxf(xf.basis.x.length(), xf.basis.z.length())
	var tall := xf.basis.y.length()
	var girth := 0.0
	for q in prof:
		girth = maxf(girth, q.x * wide)
	var along := 0.0
	for i in prof.size() - 1:
		var p0 := prof[i]
		var p1 := prof[i + 1]
		if p0.distance_to(p1) < 1e-6:
			continue
		var n0 := _profile_normal(prof, i, i + 1) if not smooth else _profile_normal(prof, i - 1, i + 1)
		var n1 := n0 if not smooth else _profile_normal(prof, i, i + 2)
		var next := along + Vector2((p1.x - p0.x) * wide, (p1.y - p0.y) * tall).length()
		for s in seg:
			var a0 := TAU * s / seg
			var a1 := TAU * (s + 1) / seg
			var corners := [[p0, n0, a0, along], [p1, n1, a0, next], [p1, n1, a1, next], [p0, n0, a1, along]]
			var q := []
			for c in corners:
				var dir := Vector3(cos(c[2]), 0.0, sin(c[2]))
				q.append([xf * Vector3(c[0].x * dir.x, c[0].y, c[0].x * dir.z),
					(nb * Vector3(c[1].x * dir.x, c[1].y, c[1].x * dir.z)).normalized(),
					Vector2(c[2] * girth, c[3])])
			if p1.x > 1e-6:
				_tri(q[0], q[1], q[2], p)
			if p0.x > 1e-6:
				_tri(q[0], q[2], q[3], p)
		along = next


func _profile_normal(prof: PackedVector2Array, i: int, j: int) -> Vector2:
	var t := prof[mini(j, prof.size() - 1)] - prof[maxi(i, 0)]
	return Vector2(t.y, -t.x).normalized()


## Two cards crossed through the part's axis, and for a ball a third across its middle.
func _cards(p: Dictionary, prof: PackedVector2Array) -> void:
	var xf: Transform3D = p.xf
	var nb := xf.basis.inverse().transposed()
	for k in 2:
		var dir := Vector3(cos(PI * (k * 0.5 + 0.25)), 0.0, sin(PI * (k * 0.5 + 0.25)))
		var n := (nb * Vector3(-dir.z, 0.0, dir.x)).normalized()
		for i in prof.size() - 1:
			var a := prof[i]
			var b := prof[i + 1]
			var q := []
			for c: Vector2 in [Vector2(-a.x, a.y), Vector2(a.x, a.y), Vector2(b.x, b.y), Vector2(-b.x, b.y)]:
				q.append([xf * (dir * c.x + Vector3(0, c.y, 0)), n, c])
			_two_sided(q, p)
	if p.k == _BALL:
		var y: float = maxf(p.from, 0.0)
		var r := sqrt(1.0 - y * y)
		for s in 12:
			var a0 := TAU * s / 12.0
			var a1 := TAU * (s + 1) / 12.0
			var up := (nb * Vector3.UP).normalized()
			var q := []
			for c: Vector3 in [Vector3(0, y, 0), Vector3(cos(a0) * r, y, sin(a0) * r), Vector3(cos(a1) * r, y, sin(a1) * r)]:
				q.append([xf * c, up, Vector2(c.x, c.z)])
			q.append(q[0])
			_two_sided(q, p)


func _two_sided(q: Array, p: Dictionary) -> void:
	for side in [1.0, -1.0]:
		var f := []
		for c in q:
			f.append([c[0], c[1] * side, c[2]])
		_tri(f[0], f[1], f[2], p)
		_tri(f[0], f[2], f[3], p)


func _box(p: Dictionary, slotted: bool) -> void:
	var xf: Transform3D = p.xf
	var h: Vector3 = p.size * 0.5
	for axis in 3:
		var u := (axis + 1) % 3
		var w := (axis + 2) % 3
		for side: float in ([0.0] if slotted else [1.0, -1.0]):
			var q := []
			for c in [[-1, -1], [1, -1], [1, 1], [-1, 1]]:
				var at := Vector3.ZERO
				at[axis] = h[axis] * side
				at[u] = h[u] * c[0]
				at[w] = h[w] * c[1]
				var n := Vector3.ZERO
				n[axis] = 1.0 if slotted else side
				q.append([xf * at, (xf.basis * n).normalized(), Vector2(at[u], at[w])])
			if slotted:
				_two_sided(q, p)
			else:
				_tri(q[0], q[1], q[2], p)
				_tri(q[0], q[2], q[3], p)


func _plate(p: Dictionary) -> void:
	var xf: Transform3D = p.xf
	var poly: PackedVector2Array = p.poly
	var half: float = p.thick * 0.5
	var tris := Geometry2D.triangulate_polygon(poly)
	var front := (xf.basis * Vector3.BACK).normalized()
	for side: float in [1.0, -1.0]:
		for i in range(0, tris.size(), 3):
			var t := []
			for k in 3:
				var c := poly[tris[i + k]]
				t.append([xf * Vector3(c.x, c.y, half * side), front * side, c])
			_tri(t[0], t[1], t[2], p)
	if half <= 0.0:
		return
	var area := 0.0
	for i in poly.size():
		area += poly[i].cross(poly[(i + 1) % poly.size()])
	var along := 0.0
	for i in poly.size():
		var a := poly[i]
		var b := poly[(i + 1) % poly.size()]
		var d := (b - a).normalized() * signf(area)
		var n := (xf.basis * Vector3(d.y, -d.x, 0.0)).normalized()
		var next := along + a.distance_to(b)
		var q := [[xf * Vector3(a.x, a.y, -half), n, Vector2(along, -half)],
			[xf * Vector3(b.x, b.y, -half), n, Vector2(next, -half)],
			[xf * Vector3(b.x, b.y, half), n, Vector2(next, half)],
			[xf * Vector3(a.x, a.y, half), n, Vector2(along, half)]]
		_tri(q[0], q[1], q[2], p)
		_tri(q[0], q[2], q[3], p)
		along = next


## One triangle, each corner [position, normal, uv], wound to face along its normals.
func _tri(a: Array, b: Array, c: Array, p: Dictionary) -> void:
	var pa: Vector3 = _moved(a[0])
	var pb: Vector3 = _moved(b[0])
	var pc: Vector3 = _moved(c[0])
	var flip := (pb - pa).cross(pc - pa).dot(a[1] + b[1] + c[1]) > 0.0
	_v.append(pa); _v.append(pc if flip else pb); _v.append(pb if flip else pc)
	_n.append(a[1]); _n.append(c[1] if flip else b[1]); _n.append(b[1] if flip else c[1])
	_uv.append(a[2]); _uv.append(c[2] if flip else b[2]); _uv.append(b[2] if flip else c[2])
	for i in 3:
		_c.append(p.col)
		_uv2.append(Vector2(p.seed, p.flat))


func _moved(v: Vector3) -> Vector3:
	if _jitter <= 0.0:
		return v
	var h := hash(Vector3i((v * 500.0).round()))
	return v + (Vector3(h & 1023, (h >> 10) & 1023, (h >> 20) & 1023) / 1023.0 - Vector3.ONE * 0.5) * _jitter * 2.0
