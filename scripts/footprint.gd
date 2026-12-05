class_name Footprint
extends RefCounted
## Where something stands in figures' way on the ground (scripts/obstacles.gd): a round `radius` about `middle`, or,
## while `half` is not zero, a box `half` either way of it, along `across` and along its upright cross, along(). All
## on the world's x and z. A round of no radius stands nowhere. Grown by some metres, a box keeps its square corners
## and a round is gone round by the corners of a polygon of SIDES sides about it.

const SIDES := 8

var middle := Vector2.ZERO
var radius := 0.0
var half := Vector2.ZERO
var across := Vector2.RIGHT


## A round `radius` about `at`, in the world.
static func round_at(at: Vector3, radius: float) -> Footprint:
	var made := Footprint.new()
	made.middle = Vector2(at.x, at.z)
	made.radius = radius
	return made


## A box `half` either way of `holder`'s middle along its own x and z, as it stands now.
static func box_of(holder: Node3D, half: Vector2) -> Footprint:
	var made := Footprint.new()
	made.middle = Vector2(holder.global_position.x, holder.global_position.z)
	made.half = half
	var x := holder.global_basis.x
	made.across = Vector2(x.x, x.z).normalized()
	return made


## Of the places toward() from `from` on each of `footprints`, the nearest it.
static func nearest_toward(footprints: Array[Footprint], from: Vector3, out: float, height: float) -> Vector3:
	var best := Vector3.INF
	for footprint in footprints:
		var there := footprint.toward(from, out, height)
		if Vector2(from.x - there.x, from.z - there.z).length() < Vector2(from.x - best.x, from.z - best.z).length():
			best = there
	return best


func is_box() -> bool:
	return half != Vector2.ZERO


func stands() -> bool:
	return is_box() or radius > 0.0


func along() -> Vector2:
	return Vector2(-across.y, across.x)


## How far it reaches from its middle at most.
func reach() -> float:
	return half.length() if is_box() else radius


## How far `at` lies beyond its edge, along a box's own axes, or within it if negative: so that `at` lies within it
## grown by `out` while gap() is less than `out`.
func gap(at: Vector2) -> float:
	var off := at - middle
	if not is_box():
		return off.length() - radius
	var own := _own(off)
	return maxf(absf(own.x) - half.x, absf(own.y) - half.y)


## The place `out` beyond its edge, or within it if negative, on the way from its middle toward `from`, in the
## world at `height`: where what comes from `from` meets it, so that what comes from all round spreads all round it.
func toward(from: Vector3, out: float, height: float) -> Vector3:
	var off := Vector2(from.x, from.z) - middle
	if off.length() < 1e-4:
		off = across
	var at := middle + off.normalized() * (radius + out)
	if is_box():
		var own := _own(off)
		var reach_out := half + Vector2.ONE * out
		own *= minf(reach_out.x / maxf(absf(own.x), 1e-6), reach_out.y / maxf(absf(own.y), 1e-6))
		at = _world(own)
	return Vector3(at.x, height, at.y)


## `at`, moved out to its edge grown by `out` the shortest way if it lies within.
func out_of(at: Vector2, out: float) -> Vector2:
	if gap(at) >= out:
		return at
	var off := at - middle
	if not is_box():
		return middle + (off.normalized() if off.length() > 1e-4 else across) * (radius + out)
	var own := _own(off)
	var reach_out := half + Vector2.ONE * out
	if reach_out.x - absf(own.x) < reach_out.y - absf(own.y):
		own.x = reach_out.x if own.x >= 0.0 else -reach_out.x
	else:
		own.y = reach_out.y if own.y >= 0.0 else -reach_out.y
	return _world(own)


## The corners of its outline grown by `out`, about it, in order round it.
func outline(out: float) -> PackedVector2Array:
	var points := PackedVector2Array()
	if is_box():
		var reach_out := half + Vector2.ONE * out
		for corner: Vector2 in [Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1), Vector2(-1, -1)]:
			points.append(_world(corner * reach_out))
	else:
		for k in SIDES:
			var a := TAU * (k + 0.5) / SIDES
			points.append(middle + Vector2(cos(a), sin(a)) * (radius + out) / cos(PI / SIDES))
	return points


## The share of the straight way from `a` to `b` at which it enters it grown by `out`, if the way passes through
## it; else INF.
func entry(a: Vector2, b: Vector2, out: float) -> float:
	var way := b - a
	var off := a - middle
	if not is_box():
		var r := radius + out
		var aa := way.length_squared()
		var bb := off.dot(way)
		var cc := off.length_squared() - r * r
		var under := bb * bb - aa * cc
		if aa < 1e-12 or under <= 0.0:
			return INF
		var root := sqrt(under)
		var enters := (-bb - root) / aa
		var leaves := (-bb + root) / aa
		return maxf(enters, 0.0) if enters < 1.0 and leaves > 0.0 else INF
	var own_a := _own(off)
	var own_way := _own(way)
	var reach_out := half + Vector2.ONE * out
	var enters := 0.0
	var leaves := 1.0
	for axis in 2:
		if absf(own_way[axis]) < 1e-9:
			if absf(own_a[axis]) >= reach_out[axis]:
				return INF
			continue
		var near := (-reach_out[axis] - own_a[axis]) / own_way[axis]
		var far := (reach_out[axis] - own_a[axis]) / own_way[axis]
		enters = maxf(enters, minf(near, far))
		leaves = minf(leaves, maxf(near, far))
	return enters if enters < leaves else INF


## `off`, a way on the world's x and z, along its own `across` and along().
func _own(off: Vector2) -> Vector2:
	return Vector2(off.dot(across), off.dot(along()))


## The place in the world `own` from its middle along its own `across` and along().
func _world(own: Vector2) -> Vector2:
	return middle + across * own.x + along() * own.y
