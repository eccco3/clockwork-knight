extends RefCounted
## The siege's hill for the style sketches, to dev/siege.gd's layout: the same relief, foot, hummocks, terraces,
## tower sites and scatter of waddlers, so that every sketch shows the scene the game plays. A take may step the
## hill into terraces (`steps`, metres a step) and cut its ground coarse or fine.

const Forms := preload("res://dev/styles/paint_kit/forms.gd")

const KNIGHT := 1.8
const HILL := KNIGHT * 3.0
const FOOT := 20.0
const FOOT_WOBBLE := 0.2
const HUMMOCKS := 0.35
const RELIEF := 0.5
const TOWERS := [[14.0, 0.52, &"arrow"], [77.0, 0.43, &"lobber"], [128.0, 0.57, &"arrow"], [189.0, 0.46, &"arrow"],
	[236.0, 0.55, &"lobber"], [297.0, 0.4, &"arrow"], [333.0, 0.6, &"lobber"]]
const TERRACE := 2.0
const TERRACE_BLEND := 2.5
const WADDLERS := 60
## The sketches show the siege well under way: the waddlers from her feet to past the foot.
const SCATTER := Vector2(3.2, 27.0)
const GOLDEN := PI * (3.0 - sqrt(5.0))
const NEAR := 46.0  ## the fine ground's half-width
const FAR := 420.0

var steps := 0.0

var _relief := FastNoiseLite.new()
var _swell := FastNoiseLite.new()
var _rim := FastNoiseLite.new()
var _hummocks := FastNoiseLite.new()
var _terraces: Array[Vector3] = []
var _sites := []


func _init() -> void:
	_relief.seed = 11
	_relief.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
	_relief.frequency = 1.0 / 90.0
	_relief.fractal_octaves = 3
	_swell.seed = 5
	_swell.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
	_swell.frequency = 1.0 / 11.0
	_swell.fractal_type = FastNoiseLite.FRACTAL_NONE
	_rim.seed = 23
	_rim.frequency = 0.4
	_rim.fractal_type = FastNoiseLite.FRACTAL_NONE
	_hummocks.seed = 29
	_hummocks.frequency = 1.0 / 6.0
	_hummocks.fractal_octaves = 2
	for spec in TOWERS:
		var way := Vector3(sin(deg_to_rad(spec[0])), 0.0, cos(deg_to_rad(spec[0])))
		var at := way * (acos(2.0 * spec[1] - 1.0) / PI * _foot(way.x, way.z))
		at.y = _smooth(at.x, at.z)
		_terraces.append(at)
		_sites.append([at, atan2(way.x, way.z), spec[2]])


## Each tower site: [where, the turn that faces it down the slope, its kind].
func sites() -> Array:
	return _sites


func height(x: float, z: float) -> float:
	var h := _smooth(x, z)
	if steps <= 0.0:
		return h
	var level := h / steps
	return (floorf(level) + smoothstep(0.84, 1.0, level - floorf(level))) * steps


func on(x: float, z: float) -> Vector3:
	return Vector3(x, height(x, z), z)


func normal(x: float, z: float) -> Vector3:
	var e := 0.4
	return Vector3(_smooth(x - e, z) - _smooth(x + e, z), 2.0 * e, _smooth(x, z - e) - _smooth(x, z + e)).normalized()


## Whether x, z is on a tower's terrace.
func terraced(x: float, z: float, margin := 0.0) -> bool:
	for t in _terraces:
		if Vector2(x - t.x, z - t.z).length() < TERRACE + margin:
			return true
	return false


## Where each waddler stands and the turn that faces it at her, clear of the towers.
func waddlers() -> Array:
	var rng := RandomNumberGenerator.new()
	rng.seed = 41
	var found := []
	for k in WADDLERS:
		var r := sqrt(lerpf(SCATTER.x * SCATTER.x, SCATTER.y * SCATTER.y, (k + 0.5) / WADDLERS))
		var a := k * GOLDEN + rng.randf_range(-0.3, 0.3)
		var at := Vector3(sin(a), 0.0, cos(a)) * r
		for t in _terraces:
			var off := Vector2(at.x - t.x, at.z - t.z)
			if off.length() < 1.7:
				off = off.normalized() * 1.7
				at = Vector3(t.x + off.x, 0.0, t.z + off.y)
		found.append([on(at.x, at.z), atan2(-at.x, -at.z)])
	return found


## The ground into `f`: fine near the hill, coarse out to the horizon. `paint` gives each point's colour from
## (where, normal); `cell` is the fine ground's spacing, and `ragged` strays each corner within its cell.
func ground(f: Forms, paint: Callable, cell: float, ragged := 0.0) -> void:
	_sheet(f, paint, NEAR, cell, ragged, 0.0, 0.0)
	_sheet(f, paint, FAR, 10.0, ragged, -0.12, NEAR - 10.0)


func _sheet(f: Forms, paint: Callable, half: float, cell: float, ragged: float, sink: float, hole: float) -> void:
	var n := roundi(2.0 * half / cell)
	var w := n + 1
	var p := PackedVector3Array()
	p.resize(w * w)
	for i in w:
		for j in w:
			var q := Vector2(-half + i * cell, -half + j * cell)
			if ragged > 0.0 and i > 0 and i < n and j > 0 and j < n:
				q += (Vector2(_hash(q, 1.0), _hash(q, 2.0)) - Vector2(0.5, 0.5)) * cell * ragged
			p[i * w + j] = on(q.x, q.y) + Vector3.UP * sink
	var nrm := PackedVector3Array()
	nrm.resize(w * w)
	var col := PackedColorArray()
	col.resize(w * w)
	for i in w:
		for j in w:
			var across := p[mini(i + 1, n) * w + j] - p[maxi(i - 1, 0) * w + j]
			var up := p[i * w + mini(j + 1, n)] - p[i * w + maxi(j - 1, 0)]
			nrm[i * w + j] = up.cross(across).normalized()
			col[i * w + j] = paint.call(p[i * w + j], nrm[i * w + j])
	for i in n:
		for j in n:
			var mid := Vector2(-half + (i + 0.5) * cell, -half + (j + 0.5) * cell)
			if absf(mid.x) < hole and absf(mid.y) < hole:
				continue
			var k := [i * w + j, (i + 1) * w + j, (i + 1) * w + j + 1, i * w + j + 1]
			if ragged > 0.0 and _hash(mid, 3.0) < 0.5:
				k = [k[1], k[2], k[3], k[0]]
			for t in [[0, 1, 2], [0, 2, 3]]:
				var a: int = k[t[0]]
				var b: int = k[t[1]]
				var c: int = k[t[2]]
				f.tri(p[a], p[b], p[c], nrm[a], nrm[b], nrm[c], col[a], col[b], col[c], Vector2(p[a].x, p[a].z),
					Vector2(p[b].x, p[b].z), Vector2(p[c].x, p[c].z))


func _hash(q: Vector2, salt: float) -> float:
	var h := sin(q.x * 127.1 + q.y * 311.7 + salt * 74.7) * 43758.5453
	return h - floorf(h)


func _smooth(x: float, z: float) -> float:
	var t := minf(Vector2(x, z).length() / _foot(x, z), 1.0)
	var h := (_relief.get_noise_2d(x, z) * 2.8 + _swell.get_noise_2d(x, z) * 0.15) * RELIEF \
		+ HILL * (0.5 + 0.5 * cos(PI * t)) + _hummocks.get_noise_2d(x, z) * HUMMOCKS * sin(PI * t)
	for at in _terraces:
		h = lerpf(h, at.y, 1.0 - smoothstep(TERRACE, TERRACE + TERRACE_BLEND, Vector2(x - at.x, z - at.z).length()))
	return h


func _foot(x: float, z: float) -> float:
	var way := Vector2(x, z).normalized() * 3.0
	return FOOT * (1.0 + FOOT_WOBBLE * _rim.get_noise_2d(way.x, way.y))
