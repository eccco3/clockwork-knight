class_name Siege
extends Outdoors
## Siege test, for what a crowd of grinners under tower fire costs: a grassy hill thrice the knight's height on the
## outdoors' scanned ground and grass, hazed lightly so it shows whole, and the plain about it. On the summit,
## levelled CORE_SINKS below its top, stands the clockwork core (scripts/clockwork_core.gd), its door to +X; she
## starts down the slope before the door, the camera tipped up to show the whole core, and may walk anywhere within
## the walls. She can die; with `mortal` off she heals after every blow, which still staggers
## her. R starts the siege over.
##
## The grinners wait in CAMPS (scripts/camp.gd) round the land's edge, CAMPERS walking round each camp's chest on its
## levelled ground, `scuttlers` of them in all, spread among the camps, scuttlers on all fours, the others waddlers;
## besides them `snakes` in all, spread likewise, snakes that spit needles (scripts/snake.gd). Three stronger camps
## stand out at STRONG_CAMPS, on a wider circle, between the nearer camps: each STRONG_WALKERS walking grinners,
## STRONG_SCUTTLERS scuttlers and STRONG_SNAKES snakes round its chest, the only snakes the siege has by default. A
## camp wakes when she comes within its `wake` of it or a blow lands on one of its members, and they all come for
## her. None come after them: each that falls lies a while, sinks away and is laid by. Once a camp's grinners have
## all fallen, F opens its chest (scripts/chest.gd) for the lumber in it. The camps are numbered from 1, the
## nearer first.
##
## Three grinner pits (scripts/grinner_pit.gd) lie far out on the plain at PITS, beyond the camps and inside the
## walls, their fronts to the summit. Every so often a walking grinner climbs out of each and makes for the core, falling on her or on her
## buildings on the way, while fewer than GrinnerPit.CAP of theirs stand. call:pit:<n> puts her by the n-th, as
## call:site does; call:emerge:<n> has it send one out now, and call:pits:<seconds> sets how often they all do.
##
## Frame time shows at the top right (dev/meter.gd).
##
## Seven tower sites (scripts/tower_site.gd) stand about the land, three on the hill's flanks near her start and
## four out on the plain, each on a small terrace and facing away from the summit along its +Z, its sand bare of
## grass, listed by sites(); they stand empty until she builds on them with F. call:towers builds on each the kind
## TOWERS gives it: four arrow towers and three lobbers. call:site:<n> puts her by the n-th, from 1.
##
## Two lumber nodes (scripts/lumber_node.gd) stand at GROVES, each on a terrace, where F builds a lumberyard within
## it: one out between the sites and the camps, one halfway down the hill below the core. A metal node
## (scripts/metal_node.gd), its pit dug into its own shelf, stands at VEIN, where F builds a mine. call:grove:<n> and
## call:vein put her by them, call:lumberyard:<n> and call:mine build on them, <n> counting groves from 1 and the
## first without it; call:stock prints what they have yielded, call:camp:<n> puts her by the n-th camp just beyond its wake, and call:wake wakes every camp. call:site,
## call:grove and call:camp stand her on the summit's side of the round, the camera behind her turned to it, so
## that a step forward turns her to it. call:rout:<n> fells the n-th camp's grinners where they stand, and
## call:chest:<n> stands her before its chest likewise. tell:Lumberyard:census, or tell:Lumberyard#1:census for the
## second built, prints what a lumberyard's trees and lumberjacks are doing.
##
## dev/drive.tscn: call:spawn:<count>[,<from>,<to>] takes the grinners from the camps and the pits and scatters
## <count> awake afresh from <from> to <to> metres round her (by default SCATTER), for the worst of it; call:census
## prints how many stand and how many of those scuttle and slither, how many near her, how many lie dead, how many
## are laid by, how many were ever built and how many camps are awake, and how many figures have animated a frame
## since the last, and then the same of the pits' grinners, and how many of them are on her, at her other
## buildings and near the core;
## call:blast:<count>[,<metres>] bursts that many harmless blasts at once, evenly round her and <metres> from her
## (by default BLAST), the first straight along +Z; call:cadence:<near>,<far> sets the distances of Cadence's rates
## for comparing them, and call:rings marks them; call:tally prints what the view holds of each kind of figure;
## call:meter prints the frame times on screen; call:plan marks the walls, camps and pits for a view from above. Timed with perf:start and perf:stop, the siege at rest and then
## the worst of it, sixty mobbing her under every tower's fire:
##
##   python -I dev/quiet.py --timing --path . res://dev/drive.tscn --fixed-fps 60 --disable-vsync --max-fps 0
##       --resolution 1920x1080 -- scene=res://dev/siege.tscn do="0.1:call:towers;3:perf:start;13:perf:stop;13.1:quit"
##   ... do="0.05:set:./:mortal:false;0.1:call:towers;0.1:call:spawn:60,1.5,9;0.1:dist:6;0.1:pitch:-0.4;
##       3.5:perf:start;4.5:call:blast:3,5;6:call:blast:3,5;7.5:call:blast:3,5;7.6:call:tally;9.5:perf:stop;9.6:quit"
##
## Clips comparing Cadence's distances, the mob astride the near ring and the far ring behind her:
##
##   python -I tools/clip.py dev/shots/rate.mp4 --resolution 1920x1080 -- scene=res://dev/siege.tscn
##       do="0.05:call:cadence:6,14;0.1:call:spawn:60,1.5,9;0.1:cam:player:+0,2,6.5:0;0.2:call:rings;9:quit"

const KNIGHT := 1.8  ## her height
const HILL := KNIGHT * 3.0
## The foot's mean radius, how far it wanders in and out round the hill, and the hummocks on its flanks.
const FOOT := 20.0
const FOOT_WOBBLE := 0.2
const HUMMOCKS := 0.35
## The share of the outdoors' rolling relief kept under and around the hill.
const RELIEF := 0.5

## How far below the bare summit the core's ground is levelled, and how far beyond its court that blends back
## into the slope.
const CORE_SINKS := 0.45
const CORE_BLEND := 3.0
## Metres beyond the core's court that she starts: far enough that the camera need not crane up to show it whole.
const START_BACK := 4.5
const ARROW := &"arrow"
const LOBBER := &"lobber"
## Each site: degrees round the summit from +Z towards +X, metres from it, and the kind of tower
## (TowerSite.KINDS) call:towers builds on it. The first three stand on the hill's flanks.
const TOWERS := [[20.0, 10.0, ARROW], [140.0, 10.5, LOBBER], [260.0, 10.0, ARROW], [82.0, 22.4, LOBBER],
	[226.0, 23.0, ARROW], [298.0, 22.4, LOBBER], [345.0, 24.2, ARROW]]
## Each lumber node's place: degrees round the summit, as the towers', and metres from it; and the degrees round
## from the way to the summit that a lumberyard's woodshed stands (LumberNode.SHED). The second stands halfway down
## the hill, between the second and third sites, away from the core's door.
const GROVES := [[190.0, 26.0, 90.0], [200.0, 12.5, 90.0]]
## The metal node's place, as the lumber node's, and the degrees its lane, where a mine's crane stands, turns from
## the way to the summit.
const VEIN := [46.0, 26.6, 90.0]
## Each camp's place, as the lumber node's: out on the plain beyond the sites, between the nodes. Sites, nodes and
## camps off the hill stand 30% as far beyond its foot (FOOT) as they first did.
const CAMPS := [[10.0, 34.4], [82.0, 35.0], [154.0, 34.4], [226.0, 35.0], [298.0, 34.4]]
## The stronger camps' places, as the camps': on a wider circle, at angles of their own in the gaps between the
## camps, out of reach of the pits, the nodes and the sites (_check_apart() warns of any that crowd them), and
## inside the invisible walls (Outdoors.WALL).
const STRONG_CAMPS := [[46.0, 58.0], [190.0, 58.0], [334.0, 58.0]]
## What each stronger camp holds round its chest: walking grinners, scuttlers and snakes.
const STRONG_WALKERS := 4
const STRONG_SCUTTLERS := 2
const STRONG_SNAKES := 2
## The grinners that walk round each nearer camp's chest, its scuttlers among them; its snakes come besides.
const CAMPERS := 9
## Each grinner pit's place, as the lumber node's: far out on the plain, twice as far as the stronger camps, inside the
## invisible walls, at angles whose straight walk to the core passes between the camps, clear of their levelled
## ground (_check_apart() warns of any that does not).
const PITS := [[118.0, 116.0], [262.0, 116.0], [347.0, 116.0]]
## A terrace's level radius, and how far beyond it the ground blends back into the slope; a camp's ground's.
const TERRACE := 2.0
const TERRACE_BLEND := 2.5
const CAMP_LEVEL := 6.5
const CAMP_BLEND := 4.0

const WADDLERS := 60
## How many of the nearer camps' grinners are scuttlers and how many snakes besides: the snakes keep to the stronger
## camps.
const SCUTTLERS := 5
const SNAKES := 0
const SCUTTLER := preload("res://assets/models/scuttler.glb")
enum Kind { WADDLER, SCUTTLER, SNAKE }
## Awake, the waddlers see her this far off, from anywhere on the land.
const SIGHT := 80.0
## How far from her call:spawn scatters them by default.
const SCATTER := Vector2(14.0, 28.0)
const NEAR := 12.0  ## metres from her that census() counts as near
const BLAST := 6.0  ## metres from her that blast() bursts its blasts, each as wide as a lobber's
## The budget of each kind of figure in any Style, whatever its skeleton or shapes: for `each` figure at its
## finest and for `all` of the kind at the siege's worst, the triangles, skinned vertices and draw calls (a
## surface each) of the detail levels in view, and the triangles of all that casts shadows, in view or not. At
## 1920x1080 the realistic look spends these and takes the GPU 0.55 ms for all the waddlers and under 0.1 ms for
## the towers and for the knight, of 6.5 ms; a frame at the worst should take the GPU and the main thread no more
## than 8 ms each. tally() prints each kind's cost against it.
enum { TRIANGLES, VERTICES, DRAWS, SHADOWS }
const BUDGET := {
	&"waddlers": {"each": [38_000, 21_000, 2, 5_000], "all": [1_300_000, 750_000, 130, 550_000]},
	&"towers": {"each": [35_000, 39_000, 9, 2_000], "all": [250_000, 275_000, 63, 14_000]},
	&"knight": {"each": [334_000, 194_000, 9, 5_000], "all": [334_000, 194_000, 9, 5_000]},
	&"core": {"each": [30_000, 26_000, 4, 500], "all": [30_000, 26_000, 4, 500]},
}
const GOLDEN := PI * (3.0 - sqrt(5.0))
## plan(): how wide its lines are, how far above the ground they lie, how far apart their points are, how many sides
## a round has, and in what colours.
const PLAN_WIDTH := 0.8
const PLAN_LIFT := 0.4
const PLAN_STEP := 2.0
const PLAN_SIDES := 64
const PLAN_WALLS := Color(0.9, 0.1, 0.1)
const PLAN_GROUND := Color(0.1, 0.1, 0.1)
const PLAN_GRASS := Color(0.1, 0.5, 0.1)
const PLAN_CAMP := Color(1.0, 0.85, 0.1)
const PLAN_PIT := Color(0.1, 0.5, 1.0)
## rings(): how finely and how wide each is drawn, and in what colours.
const RING_STEPS := 256
const RING_WIDTH := 0.15
const RING_NEAR := Color(1.0, 0.85, 0.1)
const RING_FAR := Color(0.2, 0.7, 1.0)

@export var waddlers := WADDLERS
@export var scuttlers := SCUTTLERS
@export var snakes := SNAKES
@export var mortal := true
@export var lumber_node: PackedScene
@export var metal_node: PackedScene
@export var core: PackedScene

var _rim := FastNoiseLite.new()
var _hummocks := FastNoiseLite.new()
## Each levelled round: its middle at its level, and its level radius and blend.
var _terraces: Array[Array] = []
var _vein: MetalNode
var _pits: Array[GrinnerPit] = []
var _core: ClockworkCore
var _pack: Node3D
var _meter := Meter.new()
var _up := 0
var _down := 0
var _gone := 0  ## fallen and laid by
var _built := 0
var _counted := Vector2i.ZERO  ## the frame of the last census, and Cadence's steps by then
var _rng := RandomNumberGenerator.new()


func _ready() -> void:
	_rim.seed = 23
	_rim.frequency = 0.4
	_rim.fractal_type = FastNoiseLite.FRACTAL_NONE
	_hummocks.seed = 29
	_hummocks.frequency = 1.0 / 6.0
	_hummocks.fractal_octaves = 2
	_rng.seed = 41
	seed(41)  # every run of a drive script plays out alike
	add_child(_meter)
	_raise()
	_muster()


func height(x: float, z: float) -> float:
	var t := minf(Vector2(x, z).length() / _foot(x, z), 1.0)
	var h := super.height(x, z) * RELIEF + HILL * (0.5 + 0.5 * cos(PI * t)) \
		+ _hummocks.get_noise_2d(x, z) * HUMMOCKS * sin(PI * t)
	for flat in _terraces:
		var at: Vector3 = flat[0]
		var level: Vector2 = flat[1]
		h = lerpf(h, at.y, 1.0 - smoothstep(level.x, level.x + level.y, Vector2(x - at.x, z - at.z).length()))
	if _vein:
		h = _vein.shape(x, z, h)
	for pit in _pits:
		h = pit.shape(x, z, h)
	return h


func under(x: float, z: float) -> float:
	var by := _vein.under(x, z) if _vein else 0.0
	for pit in _pits:
		by += pit.under(x, z)
	return by


## The tower sites, in TOWERS' order.
func sites() -> Array[TowerSite]:
	var found: Array[TowerSite] = []
	found.assign(get_node("Sites").get_children())
	return found


## The camps, in CAMPS' order.
func camps() -> Array[Camp]:
	var found: Array[Camp] = []
	found.assign(get_node("Camps").get_children())
	return found


## Builds on every empty site the tower TOWERS gives it.
func towers() -> void:
	var all := sites()
	for k in all.size():
		all[k].build(TOWERS[k][2])


## Wakes every camp at once.
func wake() -> void:
	for c in camps():
		c.rouse()


## Takes every grinner away, the camps' too, and scatters `spec`'s count afresh round her, awake.
func spawn(spec: String) -> void:
	var p := spec.split(",")
	waddlers = int(p[0])
	var from := float(p[1]) if p.size() > 1 else SCATTER.x
	var to := float(p[2]) if p.size() > 2 else SCATTER.y
	_clear()
	var centre := _knight().position
	var mix := _mix()
	var few := mix.x
	var many := mix.y
	for k in waddlers:
		# even over the ring's area, in golden-angle turns, the scuttlers and the snakes evenly among the rest
		var r := sqrt(lerpf(from * from, to * to, (k + 0.5) / waddlers))
		var a := k * GOLDEN + _rng.randf_range(-0.3, 0.3)
		var kind := Kind.SCUTTLER if (k + 1) * few / waddlers > k * few / waddlers \
			else Kind.SNAKE if ((k + 1) * many + waddlers - 1) / waddlers > (k * many + waddlers - 1) / waddlers \
			else Kind.WADDLER
		var at := centre + Vector3(sin(a), 0.0, cos(a)) * r
		_add_waddler(_core.approach(at) if _core and _core.covers(at, ClockworkCore.CLEAR) else at, kind)
	print("siege: %d waddlers, %d of them scuttlers and %d snakes, from %.1f to %.1f m" % [waddlers, few, many, from, to])


func census() -> void:
	var near := 0
	var scuttling := 0
	var snaking := 0
	var at := _knight().position
	for g in _pack.get_children():
		if g is Enemy and g.health.alive():
			near += int(g.position.distance_to(at) < NEAR)
			scuttling += int(g.model == SCUTTLER)
			snaking += int(g is Snake)
	var now := Vector2i(Engine.get_process_frames(), Cadence.steps)
	var animated := float(now.y - _counted.y) / maxi(now.x - _counted.x, 1)
	print("siege: %d standing, %d of them scuttlers and %d snakes, %d within %.0f m of her, %d fallen, %d laid by, %d ever built, %d of %d camps awake; %.1f figures animated a frame"
			% [_up, scuttling, snaking, near, NEAR, _down, _gone, _built,
			camps().filter(func(c: Camp) -> bool: return c.awake).size(), camps().size(), animated])
	_counted = now
	var brood := _brood()
	var up := brood.filter(func(g: Enemy) -> bool: return g.health.alive())
	var count := func(which: Array, test: Callable) -> int: return which.filter(test).size()
	var nearest := up.map(func(g: Enemy) -> float: return Vector2(g.position.x, g.position.z).length())
	print("siege: pits: %d of their grinners standing, of at most %d: %d on her, %d at her other buildings, %d within %.0f m of the core, the nearest %.0f m from its middle; %d fallen, %d laid by, %d ever made"
			% [up.size(), GrinnerPit.CAP, count.call(up, func(g: Enemy) -> bool: return g.target != null),
			count.call(up, func(g: Enemy) -> bool: return not g.target and is_instance_valid(g.raided) and g.raided != _core),
			count.call(up, func(g: Enemy) -> bool: return _core and _core.approach(g.position, 0.0).distance_to(g.position) < NEAR),
			NEAR, nearest.min() if not nearest.is_empty() else 0.0, count.call(brood, func(g: Enemy) -> bool: return g.visible and not g.health.alive()),
			count.call(brood, func(g: Enemy) -> bool: return not g.visible), brood.size()])


func cadence(spec: String) -> void:
	var p := spec.split(",")
	Cadence.near = float(p[0])
	Cadence.far = float(p[1])
	print("siege: figures animate every frame within %.1f m, every second to %.1f m" % [Cadence.near, Cadence.far])


## Marks on the ground where figures cross Cadence's near and far distances from the camera as it stands, and
## names them at the bottom in place of the frame times, which a recording makes meaningless.
func rings() -> void:
	var eye := get_viewport().get_camera_3d().global_position
	var mesh := ImmediateMesh.new()
	for d: float in [Cadence.near, Cadence.far]:
		var paint := StandardMaterial3D.new()
		paint.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		paint.cull_mode = BaseMaterial3D.CULL_DISABLED
		paint.albedo_color = RING_NEAR if d == Cadence.near else RING_FAR
		mesh.surface_begin(Mesh.PRIMITIVE_TRIANGLE_STRIP, paint)
		for i in RING_STEPS + 1:
			var way := Vector3.FORWARD.rotated(Vector3.UP, TAU * i / RING_STEPS)
			var r := d
			for k in 4:  # the radius at which a figure's centre, HEIGHT above the ground, lies d from the eye
				var at := eye + way * r
				r = sqrt(maxf(d * d - pow(eye.y - height(at.x, at.z) - Cadence.HEIGHT, 2.0), 0.0))
			for side in [-0.5, 0.5]:
				var p: Vector3 = eye + way * (r + side * RING_WIDTH)
				mesh.surface_add_vertex(Vector3(p.x, height(p.x, p.z) + 0.04, p.z))
		mesh.surface_end()
	var shown := MeshInstance3D.new()
	shown.mesh = mesh
	shown.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(shown)
	_meter.visible = false
	var label := Label.new()
	label.text = "every frame within %.0f m (yellow), every second to %.0f m (blue)" % [Cadence.near, Cadence.far]
	label.add_theme_font_size_override("font_size", 28)
	label.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.9))
	label.add_theme_constant_override("shadow_offset_x", 2)
	label.add_theme_constant_override("shadow_offset_y", 2)
	label.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM, Control.PRESET_MODE_MINSIZE, 24)
	label.grow_vertical = Control.GROW_DIRECTION_BEGIN
	label.grow_horizontal = Control.GROW_DIRECTION_BOTH
	var layer := CanvasLayer.new()
	layer.add_child(label)
	add_child(layer)


func meter() -> void:
	_meter.report()


## Prints each kind of figure's cost against its BUDGET: how many the view holds at each detail level and how many
## it leaves out, then the triangles, skinned vertices and draw calls of what it holds and the triangles of all
## that casts shadows, and the costliest single figure in view.
func tally() -> void:
	var camera := get_viewport().get_camera_3d()
	var planes := camera.get_frustum()
	var built := []
	for site in sites():
		if is_instance_valid(site.tower):
			built.append(site.tower)
	var waddlers := _pack.get_children()
	waddlers.append_array(_brood())
	var figures := {&"waddlers": waddlers, &"towers": built, &"knight": [_knight()], &"core": [_core] if _core else []}
	for kind: StringName in BUDGET:
		var levels := {}
		var unseen := 0
		var all := [0, 0, 0, 0]
		var most := [0, 0, 0, 0]
		for figure: Node3D in figures[kind]:
			if not figure.visible:
				continue
			var one := [0, 0, 0, 0]
			var level := -1
			for mesh: MeshInstance3D in figure.find_children("*", "MeshInstance3D", true, false):
				if not mesh.is_visible_in_tree():
					continue
				var centre := mesh.global_transform * mesh.get_aabb().get_center()
				var far := camera.global_position.distance_to(centre)
				var coarser := mesh.get_node_or_null(mesh.visibility_parent) as MeshInstance3D
				if far < mesh.visibility_range_begin or (coarser and far >= coarser.visibility_range_begin):
					continue
				var triangles := 0
				var vertices := 0
				for s in mesh.mesh.get_surface_count():
					triangles += mesh.mesh.surface_get_array_index_len(s) / 3
					vertices += mesh.mesh.surface_get_array_len(s) if mesh.skin else 0
				if mesh.cast_shadow != GeometryInstance3D.SHADOW_CASTING_SETTING_OFF:
					one[SHADOWS] += triangles
				if mesh.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY \
						or planes.any(func(p: Plane) -> bool: return p.distance_to(centre) > Cadence.RADIUS):
					continue
				level = maxi(level, String(mesh.name).get_slice("_lod", 1).to_int())
				one[TRIANGLES] += triangles
				one[VERTICES] += vertices
				one[DRAWS] += mesh.mesh.get_surface_count()
			if level < 0:
				unseen += 1
			else:
				levels[level] = levels.get(level, 0) + 1
			for cost in all.size():
				all[cost] += one[cost]
				most[cost] = maxi(most[cost], one[cost])
		var held := levels.keys()
		held.sort()
		var over := ""
		for cost in all.size():
			if all[cost] > BUDGET[kind].all[cost] or most[cost] > BUDGET[kind].each[cost]:
				over = "  OVER BUDGET"
		print("tally: %s: %s, %d out of view" % [kind, ", ".join(held.map(func(level: int) -> String:
			return "%d at level %d" % [levels[level], level])), unseen])
		print("tally:   in view %d triangles, %d skinned vertices, %d draw calls; shadows %d triangles; budget %s" % [
			all[TRIANGLES], all[VERTICES], all[DRAWS], all[SHADOWS], BUDGET[kind].all])
		print("tally:   the costliest %d triangles, %d skinned vertices, %d draw calls; shadow %d triangles; budget %s%s" % [
			most[TRIANGLES], most[VERTICES], most[DRAWS], most[SHADOWS], BUDGET[kind].each, over])


func blast(spec: String) -> void:
	var p := spec.split(",")
	var far := float(p[1]) if p.size() > 1 else BLAST
	var centre := _knight().position
	for k in int(p[0]):
		var a := TAU * k / int(p[0])
		var at := centre + Vector3(sin(a), 0.0, cos(a)) * far
		Blasts.over(self).burst(Vector3(at.x, height(at.x, at.z), at.z), Grinner.SIDE, 0.0, 3.0, 0.0)


func _knight() -> Player:
	return get_node("Player")


## Builds the land, its tower sites, its resource nodes, its camps and the knight, where `start` puts her, in the
## game's Style.
func _raise() -> void:
	_terraces.clear()
	_place_core()
	var sites := _place_sites()
	var groves := _place_groves()
	var camps := _place_camps()
	var vein := _place_vein()
	_place_pits()
	_check_apart()
	super._ready()
	add_child(sites)
	add_child(camps)
	for grove in groves:
		add_child(grove)
	if vein:
		add_child(vein)
	for pit in _pits:
		add_child(pit)
	if _core:
		add_child(_core)
	_pack = Node3D.new()
	_pack.name = "Waddlers"
	add_child(_pack)
	var knight := _knight()
	if _core:
		knight.camera.tilt_to_show(_core.top())
	knight.health.hurt.connect(func(_hit: Hit) -> void:
		if not mortal:
			knight.health.left = knight.health.most)


## The clockwork core on the summit, on ground levelled out to its court, its door to +X, and her start START_BACK
## before the door, facing it; not yet in the scene, its court kept clear of grass; none while `core` is unset.
func _place_core() -> void:
	_core = null
	if not core:
		return
	_core = core.instantiate()
	_core.position = Vector3(0.0, height(0.0, 0.0) - CORE_SINKS, 0.0)
	_core.rotation.y = PI / 2.0
	_terraces.append([_core.position, Vector2(_core.radius, CORE_BLEND)])
	clearings.append_array(_core.bare())
	start = Vector2(_core.radius + START_BACK, 0.0)
	start_facing = -PI / 2.0


## The foot's radius in the direction of x, z.
func _foot(x: float, z: float) -> float:
	var way := Vector2(x, z).normalized() * 3.0
	return FOOT * (1.0 + FOOT_WOBBLE * _rim.get_noise_2d(way.x, way.y))


## Where `place` puts a thing, degrees round the summit and metres from it, on the ground as it stands so far.
func _at(place: Array) -> Vector3:
	var at: Vector3 = Vector3(sin(deg_to_rad(place[0])), 0.0, cos(deg_to_rad(place[0]))) * place[1]
	at.y = height(at.x, at.z)
	return at


## Finds each site's spot on the bare land, then levels a terrace there; the sites are not yet in the scene, their
## sand kept clear of grass.
func _place_sites() -> Node3D:
	var holder := Node3D.new()
	holder.name = "Sites"
	for k in TOWERS.size():
		var at := _at(TOWERS[k])
		_terraces.append([at, Vector2(TERRACE, TERRACE_BLEND)])
		var site := TowerSite.new()
		site.name = "Site%d" % (k + 1)
		site.position = at
		site.rotation.y = atan2(at.x, at.z)
		clearings.append_array(site.bare())
		holder.add_child(site)
	return holder


## The camps at CAMPS, then the stronger at STRONG_CAMPS, each on its levelled ground, its chest's front to the
## summit, not yet in the scene, the ground under their chests kept clear of grass.
func _place_camps() -> Node3D:
	var holder := Node3D.new()
	holder.name = "Camps"
	var places := CAMPS + STRONG_CAMPS
	for k in places.size():
		var at := _at(places[k])
		_terraces.append([at, Vector2(CAMP_LEVEL, CAMP_BLEND)])
		var camp := Camp.new()
		camp.name = "Camp%d" % (k + 1)
		camp.position = at
		camp.rotation.y = atan2(-at.x, -at.z)
		clearings.append_array(camp.bare())
		holder.add_child(camp)
	return holder


## Fills each nearer camp with CAMPERS grinners resting about its chest, `scuttlers` of them in all spread among the
## camps, and its share of the `snakes` besides; each stronger camp with its walkers, scuttlers and snakes.
func _muster() -> void:
	var all := camps()
	var nearer := CAMPS.size()
	var few := _few()
	var many := _snaking()
	for k in all.size():
		var scuttling := STRONG_SCUTTLERS
		var snaking := STRONG_SNAKES
		var count := STRONG_WALKERS + scuttling + snaking
		if k < nearer:
			scuttling = _share(few, k, nearer)
			snaking = _share(many, k, nearer)
			count = CAMPERS + snaking
		for j in count:
			var kind := Kind.SCUTTLER if j < scuttling else Kind.SNAKE if j < scuttling + snaking else Kind.WADDLER
			all[k].enlist(_add_waddler(all[k].spot(j, count), kind, _rng.randf() * TAU))
	waddlers = _up
	print("siege: %d nearer camps of %d walking grinners round a chest, %d of them scuttlers, and %d snakes besides; %d stronger camps of %d walking grinners, %d scuttlers and %d snakes round a chest"
			% [nearer, CAMPERS, few, many, STRONG_CAMPS.size(), STRONG_WALKERS, STRONG_SCUTTLERS, STRONG_SNAKES])


## The k-th of `among`'s share of `total`, spread evenly among them.
func _share(total: int, k: int, among: int) -> int:
	return (k + 1) * total / among - k * total / among


## The lumber nodes at GROVES, Grove1 on, each on its terrace, which reaches TERRACE beyond its round, turned as its
## place says; not yet in the scene, their rounds kept clear of grass; none while lumber_node is unset.
func _place_groves() -> Array[LumberNode]:
	var groves: Array[LumberNode] = []
	if not lumber_node:
		return groves
	for k in GROVES.size():
		var grove: LumberNode = lumber_node.instantiate()
		grove.name = "Grove%d" % (k + 1)
		grove.position = _at(GROVES[k])
		grove.rotation.y = atan2(-grove.position.x, -grove.position.z) + deg_to_rad(GROVES[k][2] - LumberNode.SHED.x)
		_terraces.append([grove.position, Vector2(grove.radius + TERRACE, TERRACE_BLEND)])
		clearings.append_array(grove.bare())
		groves.append(grove)
	return groves


func grove(n := "1") -> void:
	var node := _grove(n)
	_stand_by(node.position, node.radius)


func lumberyard(n := "1") -> void:
	_grove(n).build(&"lumberyard")


## The n-th lumber node, from 1.
func _grove(n: String) -> LumberNode:
	return get_node("Grove" + n) as LumberNode


## call:lumber:<count> adds that much lumber to the stock; call:towers, call:lumberyard and call:mine build free.
func lumber(count: String) -> void:
	Stock.of(self).add(Stock.LUMBER, int(count))


## call:stock prints how much of each kind the stock holds.
func stock() -> void:
	var held := Stock.of(self)
	print("siege: stock %d lumber, %d metal" % [held.count(Stock.LUMBER), held.count(Stock.METAL)])


func site(n: String) -> void:
	var at := sites()[int(n) - 1]
	_stand_by(at.position, at.radius)


func camp(n: String) -> void:
	var at := camps()[int(n) - 1]
	_stand_by(at.position, at.wake + 3.0)


func rout(n: String) -> void:
	var at := camps()[int(n) - 1]
	for g in at.members():
		if is_instance_valid(g) and g.health.alive():
			var blow := Hit.new()
			blow.damage = g.health.left
			blow.at = g.global_position + Vector3.UP * g.tall * 0.6
			blow.way = ((g.global_position - at.global_position) * Vector3(1, 0, 1)).normalized()
			g.health.take(blow)


func chest(n: String) -> void:
	var at := camps()[int(n) - 1]
	_stand_by(at.position, at.chest.radius)


## The metal node at VEIN, not yet in the scene, its round kept clear of grass; none while metal_node is unset.
## Once placed it shapes height().
func _place_vein() -> MetalNode:
	_vein = null
	if not metal_node:
		return null
	var vein: MetalNode = metal_node.instantiate()
	vein.position = _at(VEIN)
	vein.rotation.y = atan2(-vein.position.x, -vein.position.z) + deg_to_rad(VEIN[2])
	clearings.append_array(vein.bare())
	_vein = vein
	return vein


## call:vein puts her on the metal node's lip, on the side away from the summit.
func vein() -> void:
	var at := _vein.position + Vector3(_vein.position.x, 0.0, _vein.position.z).normalized() * (_vein.radius + 0.5)
	_knight().global_position = Vector3(at.x, height(at.x, at.z) + 0.05, at.z)


func mine() -> void:
	_vein.build(&"mine")


## The grinner pits at PITS, Pit1 on, their fronts to the summit, not yet in the scene, their aprons kept clear of
## grass. Once placed they shape height().
func _place_pits() -> void:
	_pits.clear()
	for k in PITS.size():
		var pit := GrinnerPit.new()
		pit.name = "Pit%d" % (k + 1)
		pit.position = _at(PITS[k])
		pit.rotation.y = atan2(-pit.position.x, -pit.position.z)
		clearings.append_array(pit.bare())
		_pits.append(pit)


func pit(n: String) -> void:
	var at := _pits[int(n) - 1]
	_stand_by(at.position, GrinnerPit.TRODDEN)


func emerge(n: String) -> void:
	_pits[int(n) - 1].send()


func pits(seconds: String) -> void:
	for at in _pits:
		at.every = float(seconds)


## Draws on the ground, for a view from high above (dev/drive.tscn's cam:0,0,0:0,620,1:0, on a square frame), the
## invisible walls, the edges of the ground and of the grass, each camp's wake, each pit's earth and its straight walk
## to the summit, and clears the haze and the ground's fade that would veil a view so far.
func plan() -> void:
	Style.now().haze(0.0)
	for land: MeshInstance3D in get_node("Ground").find_children("*", "MeshInstance3D", true, false):
		land.visibility_range_end = 0.0
		var paint := land.mesh.surface_get_material(0) as ShaderMaterial
		paint.set_shader_parameter("edge_of_page", Vector2(1e5, 2e5))
		paint.set_shader_parameter("thickens", 0.0)
	var mesh := ImmediateMesh.new()
	_trace(mesh, _square(Outdoors.WALL), PLAN_WALLS)
	_trace(mesh, _square(Outdoors.HALF), PLAN_GROUND)
	_trace(mesh, _square(Outdoors.GRASS_HALF), PLAN_GRASS)
	for c in camps():
		_trace(mesh, _round(c.wake, Vector2(c.position.x, c.position.z)), PLAN_CAMP)
	for pit in _pits:
		var from := Vector2(pit.position.x, pit.position.z)
		_trace(mesh, _round(pit.reach(), from), PLAN_PIT)
		_trace(mesh, [from, Vector2.ZERO], PLAN_PIT)
	var shown := MeshInstance3D.new()
	shown.mesh = mesh
	shown.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(shown)


## The corners of a closed square about the summit, 2 * `half` a side.
func _square(half: float) -> Array[Vector2]:
	return [Vector2(-half, -half), Vector2(half, -half), Vector2(half, half), Vector2(-half, half), Vector2(-half, -half)]


## The corners of a closed round `radius` from `middle`.
func _round(radius: float, middle: Vector2) -> Array[Vector2]:
	var corners: Array[Vector2] = []
	for k in PLAN_SIDES + 1:
		corners.append(middle + Vector2.from_angle(TAU * k / PLAN_SIDES) * radius)
	return corners


## Draws a ribbon PLAN_WIDTH wide along the ground below the corners, a step of PLAN_STEP or less between points.
func _trace(mesh: ImmediateMesh, corners: Array[Vector2], colour: Color) -> void:
	var paint := StandardMaterial3D.new()
	paint.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	paint.cull_mode = BaseMaterial3D.CULL_DISABLED
	paint.albedo_color = colour
	mesh.surface_begin(Mesh.PRIMITIVE_TRIANGLES, paint)
	for k in corners.size() - 1:
		var span := corners[k + 1] - corners[k]
		var side := span.normalized().orthogonal() * PLAN_WIDTH * 0.5
		var steps := ceili(span.length() / PLAN_STEP)
		for i in steps:
			var ends := [corners[k] + span * i / steps, corners[k] + span * (i + 1) / steps]
			var quad: Array[Vector3] = []
			for end: Vector2 in ends:
				for way in [-1.0, 1.0]:
					var p: Vector2 = end + side * way
					quad.append(Vector3(p.x, height(p.x, p.y) + PLAN_LIFT, p.y))
			for q in [0, 1, 2, 1, 3, 2]:
				mesh.surface_add_vertex(quad[q])
	mesh.surface_end()


## Warns of any two rounds bare of grass that overlap: sites, nodes and camps each keep their own ground. Also of any
## stronger camp whose levelled ground and blend reach another round bare of grass (a pit's, the vein's, a site's, a
## grove's or another camp's chest) or the invisible walls. Also of any pit whose earth reaches the walls, or whose
## straight walk to the summit passes within a camp's levelled ground.
func _check_apart() -> void:
	for i in clearings.size():
		for j in range(i + 1, clearings.size()):
			var a := clearings[i]
			var b := clearings[j]
			if Vector2(a.x - b.x, a.y - b.y).length() < a.z + b.z:
				push_warning("siege: the rounds at %s and %s overlap" % [Vector2(a.x, a.y), Vector2(b.x, b.y)])
	for flat in _terraces.slice(-STRONG_CAMPS.size()):
		var at: Vector3 = flat[0]
		var reach: float = flat[1].x + flat[1].y
		if maxf(absf(at.x), absf(at.z)) + reach > Outdoors.WALL:
			push_warning("siege: the stronger camp at %s reaches the walls" % Vector2(at.x, at.z))
		for round in clearings:
			var apart := Vector2(at.x - round.x, at.z - round.y).length()
			if apart > 0.01 and apart < reach + round.z:
				push_warning("siege: the stronger camp at %s reaches the round at %s" % [Vector2(at.x, at.z), Vector2(round.x, round.y)])
	for pit in _pits:
		var from := Vector2(pit.position.x, pit.position.z)
		if maxf(absf(from.x), absf(from.y)) + pit.reach() > Outdoors.WALL:
			push_warning("siege: the pit at %s reaches the walls" % from)
		for flat in _terraces.slice(-(CAMPS.size() + STRONG_CAMPS.size())):
			var camp := Vector2(flat[0].x, flat[0].z)
			if Geometry2D.get_closest_point_to_segment(camp, from, Vector2.ZERO).distance_to(camp) < flat[1].x + flat[1].y:
				push_warning("siege: the walk from the pit at %s passes the camp at %s" % [from, camp])


## Stands her on the summit's side of the edge of the round `radius` about `middle`, the camera behind her turned
## to it.
func _stand_by(middle: Vector3, radius: float) -> void:
	var at := middle - Vector3(middle.x, 0.0, middle.z).normalized() * (radius + 1.2)
	var knight := _knight()
	knight.global_position = Vector3(at.x, height(at.x, at.z) + 0.05, at.z)
	knight.camera.yaw = atan2(at.x - middle.x, at.z - middle.z)


## Every grinner the pits have sent out.
func _brood() -> Array[Enemy]:
	var all: Array[Enemy] = []
	for at in _pits:
		all.append_array(at.brood())
	return all


## How many of the nearer camps' waddlers scuttle, and how many slither.
func _few() -> int:
	return mini(scuttlers, waddlers)


func _snaking() -> int:
	return mini(snakes, waddlers - _few())


## How many of `waddlers` scuttle and how many slither across the whole siege, the stronger camps' included, as
## spawn() scatters them.
func _mix() -> Vector2i:
	var few := mini(_few() + STRONG_CAMPS.size() * STRONG_SCUTTLERS, waddlers)
	return Vector2i(few, mini(_snaking() + STRONG_CAMPS.size() * STRONG_SNAKES, waddlers - few))


## Takes every grinner away, the pits' too, and leaves the camps empty.
func _clear() -> void:
	for c in camps():
		c.disband()
	var all := _pack.get_children()
	all.append_array(_brood())
	for n in all:
		n.get_parent().remove_child(n)
		n.queue_free()
	_up = 0
	_down = 0
	_gone = 0


## Stands a new waddler of `kind` at `at`, turned to `facing` or, without one, to face her.
func _add_waddler(at: Vector3, kind: Kind, facing := NAN) -> Enemy:
	var g: Enemy = Snake.new() if kind == Kind.SNAKE else Grinner.new()
	if kind == Kind.SCUTTLER:
		g.model = SCUTTLER
	g.sight = SIGHT
	g.position = Vector3(at.x, height(at.x, at.z), at.z)
	var to := _knight().position - g.position
	g.rotation.y = atan2(to.x, to.z) if is_nan(facing) else facing
	g.health.died.connect(_on_waddler_died.bind(g).unbind(1))
	_pack.add_child(g)
	_built += 1
	_up += 1
	return g


func _on_waddler_died(g: Enemy) -> void:
	_up -= 1
	_down += 1
	g.bury(func() -> void:
		_down -= 1
		_gone += 1)
