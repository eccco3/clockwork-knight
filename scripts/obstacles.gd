class_name Obstacles
extends RefCounted
## What stands in figures' way on the ground of a world, and the way round it for whatever walks there: the grinners
## (scripts/enemy.gd) and the clockwork workers (scripts/worker.gd). Whatever stands in the way stands its Footprints
## here with stand() as it comes, at their farthest reach, and they are forgotten as it leaves the tree; it may shrink
## one in place, as a metal node's ores shrink as they are mined. A walker may bring footprints of its own besides,
## as a Works brings its workers, the knight and the kibble.
##
## way() heads a walker `girth` round for its goal, KEEP clear of every footprint: straight there, unless a footprint
## stands across the way, when for the first corner of the shortest way round it and whatever else that way meets,
## ROUNDS beyond the corner where there is room. Footprints too close together to pass between it so goes round as
## one, and into a gap among them that its goal lies in. It heeds what lies within AHEAD of it. It comes no closer
## than it stands to what it stands closer to than KEEP already, nor than it must to what its goal lies close to, and
## walks straight out of what it stands within. A walker that asks every step asks follow() instead, along its
## Course, and keeps to a corner a while, for the way round costs far more to work out than the straight way.

const KEEP := 0.05
const ROUNDS := 0.35
const AHEAD := 8.0
## The side of a square of the grid that files the footprints, and the girth of the stoutest walker, which the grid
## allows for.
const CELL := 4.0
const STOUTEST := 0.5
## The most footprints, besides the first across the way, that the way goes round.
const JOINS := 5
## Metres within which a place counts as on an edge.
const EDGE := 0.01
## Seconds a walker keeps to a corner along its Course.
const KEEPS := 0.25
const META := &"obstacles"

var _placed := {}  ## each placer's footprints
var _cells := {}  ## by each square of the grid, the footprints within AHEAD of it


## A walker's way round what stands in it, kept from one step to the next by follow(): the corner way() last gave
## it, which it keeps to for KEEPS seconds, while the straight way there stays open() and until it comes within
## ROUNDS of it, before working its way out afresh.
class Course:
	var corner := Vector3.INF
	var left := 0.0


## The obstacles of the world `near` stands in.
static func of(near: Node3D) -> Obstacles:
	var world := near.get_world_3d()
	if not world.has_meta(META):
		world.set_meta(META, Obstacles.new())
	return world.get_meta(META)


## Places `placer`'s footprints in the obstacles of its world, in place of any it stood before, until it leaves the
## tree.
static func stand(placer: Node3D, footprints: Array[Footprint]) -> void:
	var obstacles := of(placer)
	if not obstacles._placed.has(placer):
		placer.tree_exiting.connect(obstacles.forget.bind(placer), CONNECT_ONE_SHOT)
	obstacles.place(placer, footprints)


## Places `placer`'s footprints, in place of any it placed before.
func place(placer: Object, footprints: Array[Footprint]) -> void:
	forget(placer)
	_placed[placer] = footprints
	for footprint in footprints:
		for cell in _cells_about(footprint):
			if not _cells.has(cell):
				_cells[cell] = []
			_cells[cell].append(footprint)


func forget(placer: Object) -> void:
	for footprint: Footprint in _placed.get(placer, []):
		for cell in _cells_about(footprint):
			_cells[cell].erase(footprint)
			if _cells[cell].is_empty():
				_cells.erase(cell)
	_placed.erase(placer)


## Whether a walker `girth` round may stand at `at`, KEEP clear of every footprint but those of `except`, and of its
## `own`.
func clear(at: Vector3, girth: float, own: Array[Footprint] = [], except: Array[Footprint] = []) -> bool:
	var spot := Vector2(at.x, at.z)
	for footprints: Array in [_near(spot), own]:
		for footprint: Footprint in footprints:
			if footprint.stands() and not footprint in except and footprint.gap(spot) < girth + KEEP:
				return false
	return true


## Where a walker `girth` round going from `from` to `to`, in the world, heads next: `to`, or the first corner of the
## way round what stands between, at the height of `to`; or `to` if there is no way. It heeds its `own` footprints
## too.
func way(from: Vector3, to: Vector3, girth: float, own: Array[Footprint] = []) -> Vector3:
	var here := Vector2(from.x, from.z)
	var goal := Vector2(to.x, to.z)
	var near := _near(here)
	if (near.is_empty() and own.is_empty()) or not _any_across(near, here, goal, girth) and \
			not _any_across(own, here, goal, girth):
		return to
	var heeded: Array[Footprint] = []
	for footprints: Array in [near, own]:
		for footprint: Footprint in footprints:
			var reach := footprint.reach() + girth + KEEP + AHEAD
			if footprint.stands() and here.distance_squared_to(footprint.middle) < reach * reach \
					and footprint.gap(here) > 0.0:
				heeded.append(footprint)
	for footprint in heeded:
		goal = footprint.out_of(goal, 0.0)
	var grown := PackedFloat32Array()
	for footprint in heeded:
		grown.append(maxf(minf(girth + KEEP, minf(footprint.gap(here), footprint.gap(goal)) - EDGE), 0.0))
	var group: Array[int] = []
	var first := _across(heeded, grown, group, here, PackedVector2Array([goal]))
	if first < 0:
		return to
	group.append(first)
	var corners := PackedVector2Array()
	for joins in JOINS + 1:
		var found := _shortest(heeded, grown, group, here, goal)
		if found.is_empty():
			break
		corners = found
		var more := _across(heeded, grown, group, here, corners)
		if more < 0:
			break
		group.append(more)
	if corners.size() < 2:
		return to
	var heading := _beyond(heeded, grown, here, corners[0], corners[1])
	return Vector3(heading.x, to.y, heading.y)


## As way(), for a walker on `course`, `dt` seconds since it last asked: the corner it keeps to, while the straight
## way there is still open(), else the way worked out afresh, which it keeps if it is a corner.
func follow(course: Course, from: Vector3, to: Vector3, girth: float, dt: float,
		own: Array[Footprint] = []) -> Vector3:
	course.left -= dt
	if course.left > 0.0 and Vector2(from.x - course.corner.x, from.z - course.corner.z).length() > ROUNDS \
			and open(from, course.corner, girth, own):
		return Vector3(course.corner.x, to.y, course.corner.z)
	var heads := way(from, to, girth, own)
	course.corner = heads
	course.left = KEEPS if heads != to else 0.0
	return heads


## Whether a walker `girth` round may go straight from `from` to `to` as way() would let it, KEEP clear of every
## footprint, and of its `own`, or no closer than it already stands.
func open(from: Vector3, to: Vector3, girth: float, own: Array[Footprint] = []) -> bool:
	var here := Vector2(from.x, from.z)
	var there := Vector2(to.x, to.z)
	for footprints: Array in [_near(here), own]:
		for footprint: Footprint in footprints:
			var gap := footprint.gap(here)
			if footprint.stands() and gap > 0.0 \
					and footprint.entry(here, there, minf(girth + KEEP, gap - EDGE) - EDGE) < 1.0:
				return false
	return true


## Whether the round about any of `footprints`, as far as it reaches and `girth` and KEEP beyond, lies across the
## straight way from `here` to `goal`: whether any might stand in it.
static func _any_across(footprints: Array, here: Vector2, goal: Vector2, girth: float) -> bool:
	var way := goal - here
	var long := maxf(way.length_squared(), 1e-9)
	for footprint: Footprint in footprints:
		var bound := footprint.reach() + girth + KEEP
		var nearest := here + way * clampf((footprint.middle - here).dot(way) / long, 0.0, 1.0)
		if nearest.distance_squared_to(footprint.middle) < bound * bound:
			return true
	return false


## Of `heeded` but the `group`, each grown as `grown` has it, the first that the way from `here` through `corners`
## passes into; -1 if none.
static func _across(heeded: Array[Footprint], grown: PackedFloat32Array, group: Array[int], here: Vector2,
		corners: PackedVector2Array) -> int:
	var a := here
	for b in corners:
		var first := -1
		var enters := INF
		for k in heeded.size():
			if not k in group:
				var share := heeded[k].entry(a, b, grown[k] - EDGE)
				if share < enters:
					enters = share
					first = k
		if first >= 0:
			return first
		a = b
	return -1


## The corners of the shortest way from `here` to `goal` round the `group` of `heeded`, each grown as `grown` has it,
## ending at `goal`: from corner to corner of their outlines, never into one, and never cutting across a corner it
## turns at. Empty if there is none.
static func _shortest(heeded: Array[Footprint], grown: PackedFloat32Array, group: Array[int], here: Vector2,
		goal: Vector2) -> PackedVector2Array:
	var at := PackedVector2Array([here, goal])
	var before := PackedVector2Array([here, goal])
	var after := PackedVector2Array([here, goal])
	for k in group:
		var outline := heeded[k].outline(grown[k])
		var sides := outline.size()
		for i in sides:
			if not _within_any(heeded, grown, group, outline[i]):
				at.append(outline[i])
				before.append(outline[(i + sides - 1) % sides])
				after.append(outline[(i + 1) % sides])
	var count := at.size()
	var cost := PackedFloat32Array()
	cost.resize(count)
	cost.fill(INF)
	cost[0] = 0.0
	var came := PackedInt32Array()
	came.resize(count)
	came.fill(-1)
	var done := PackedByteArray()
	done.resize(count)
	while true:
		var u := -1
		var best := INF
		for i in count:
			if not done[i] and cost[i] < INF and cost[i] + at[i].distance_to(goal) < best:
				best = cost[i] + at[i].distance_to(goal)
				u = i
		if u < 0:
			return PackedVector2Array()
		if u == 1:
			break
		done[u] = 1
		for v in count:
			var through := cost[u] + at[u].distance_to(at[v])
			if done[v] or through >= cost[v] or not _passes(at, before, after, u, v) \
					or not _passes(at, before, after, v, u) or _blocked(heeded, grown, group, at[u], at[v]):
				continue
			cost[v] = through
			came[v] = u
	var corners := PackedVector2Array()
	var i := 1
	while i != 0:
		corners.insert(0, at[i])
		i = came[i]
	return corners


## Whether `at` lies within any of the `group` of `heeded`, grown as `grown` has it, rather than on its edge.
static func _within_any(heeded: Array[Footprint], grown: PackedFloat32Array, group: Array[int], at: Vector2) -> bool:
	for k in group:
		if heeded[k].gap(at) < grown[k] - EDGE:
			return true
	return false


## Whether the straight way from `a` to `b` passes into any of the `group` of `heeded`, grown as `grown` has it.
static func _blocked(heeded: Array[Footprint], grown: PackedFloat32Array, group: Array[int], a: Vector2,
		b: Vector2) -> bool:
	for k in group:
		if heeded[k].entry(a, b, grown[k] - EDGE) < 1.0:
			return true
	return false


## Whether the way from corner `u` of `at` toward corner `v` passes by u's outline, the corners `before` and `after`
## it there both to one side, rather than cutting in across it. Any way to or from the start or the goal passes, for
## they may lie within the corners of an outline about a round they stand close to.
static func _passes(at: PackedVector2Array, before: PackedVector2Array, after: PackedVector2Array, u: int,
		v: int) -> bool:
	if u < 2 or v < 2:
		return true
	var way := at[v] - at[u]
	return way.cross(before[u] - at[u]) * way.cross(after[u] - at[u]) >= 0.0


## Where to head from `here` for `corner`, on the way on to `next`: ROUNDS beyond it, out of the turn there, or less
## if the straight way there passes into any of `heeded`, grown as `grown` has it.
static func _beyond(heeded: Array[Footprint], grown: PackedFloat32Array, here: Vector2, corner: Vector2,
		next: Vector2) -> Vector2:
	var out := ((corner - here).normalized() - (next - corner).normalized()).normalized()
	for share: float in [1.0, 0.5]:
		var beyond := corner + out * ROUNDS * share
		var room := true
		for k in heeded.size():
			room = room and heeded[k].entry(here, beyond, grown[k] - EDGE) == INF
		if room:
			return beyond
	return corner


## The footprints filed in the square of the grid `at` lies in.
func _near(at: Vector2) -> Array:
	return _cells.get(Vector2i(floori(at.x / CELL), floori(at.y / CELL)), [])


## The squares of the grid that `footprint` lies within AHEAD of, the stoutest walker's girth and KEEP.
func _cells_about(footprint: Footprint) -> Array[Vector2i]:
	var reach := footprint.reach() + AHEAD + STOUTEST + KEEP
	var low := Vector2i(floori((footprint.middle.x - reach) / CELL), floori((footprint.middle.y - reach) / CELL))
	var high := Vector2i(floori((footprint.middle.x + reach) / CELL), floori((footprint.middle.y + reach) / CELL))
	var cells: Array[Vector2i] = []
	for x in range(low.x, high.x + 1):
		for y in range(low.y, high.y + 1):
			var corner := Vector2(x, y) * CELL
			var nearest := footprint.middle.clamp(corner, corner + Vector2.ONE * CELL)
			if nearest.distance_to(footprint.middle) <= reach:
				cells.append(Vector2i(x, y))
	return cells
