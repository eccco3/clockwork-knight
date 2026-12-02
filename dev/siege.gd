class_name Siege
extends Outdoors
## Siege test, for what a crowd of grinners under tower fire costs: a grassy hill thrice the knight's height on the
## outdoors' scanned ground and grass, hazed lightly so it shows whole. She starts on the summit and may walk
## anywhere on it. Unless `mortal`, she heals after every blow, which still staggers her.
##
## `waddlers` grinners come up at her from all sides, scattered at first from below the towers to past the foot:
## `scuttlers` of them, spread evenly among the rest, are scuttlers on all fours, the others waddle. Each that falls
## lies a while, sinks away and is laid by, and one more of its kind comes in at the foot, no more than one a frame:
## one laid by stands up again there as new, or while none is, a new one is built. R starts the siege over.
##
## Frame time shows at the top right (dev/meter.gd).
##
## Tower sites stand about halfway up, each on a small terrace and facing down the slope along its +Z: Marker3Ds in
## the group SITES, also listed by sites(kind), their metadata `kind` arrow or lobber. Each holds a Tower, an
## instance of arrow_tower or lobber_tower, or while that is unset a stand-in.
##
## A lumber node (scripts/lumber_node.gd) stands low on the hill between two towers, at GROVE, its round bare of
## grass, and its yard beside it, where B builds a lumberyard. call:grove puts her by it. A metal node
## (scripts/metal_node.gd), its pit dug into a shelf of the hill, stands at VEIN; call:vein puts her by it.
##
## dev/drive.tscn: call:spawn:<count>[,<from>,<to>] clears the waddlers and scatters <count> afresh from <from> to
## <to> metres round her (by default SCATTER), keeping that many from then on; call:census prints how many
## stand and how many of those scuttle, how many near her, how many lie dead, how many are laid by and how many
## were ever built, and how many figures have animated a frame since the last; call:blast:<count>[,<metres>]
## bursts that many harmless blasts at once, evenly round her and <metres> from her (by default BLAST), the first
## straight along +Z; call:cadence:<near>,<far> sets the distances of Cadence's rates for comparing them, and
## call:rings marks them; call:tally prints what the view holds of each kind of figure; call:meter prints the
## frame times on screen. Timed with perf:start and perf:stop, the siege as it comes and then the worst of it, all
## sixty mobbing her under every tower's fire:
##
##   python -I dev/quiet.py --timing --path . res://dev/drive.tscn --fixed-fps 60 --disable-vsync --max-fps 0
##       --resolution 1920x1080 -- scene=res://dev/siege.tscn do="3:perf:start;13:perf:stop;13.1:quit"
##   ... do="0.1:call:spawn:60,1.5,9;0.1:dist:6;0.1:pitch:-0.4;3.5:perf:start;4.5:call:blast:3,5;
##       6:call:blast:3,5;7.5:call:blast:3,5;7.6:call:tally;9.5:perf:stop;9.6:quit"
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

const SITES := &"tower_sites"
const ARROW := &"arrow"
const LOBBER := &"lobber"
## Each site: degrees round the hill from +Z towards +X, the share of the hill's height it stands at, its kind.
const TOWERS := [[14.0, 0.52, ARROW], [77.0, 0.43, LOBBER], [128.0, 0.57, ARROW], [189.0, 0.46, ARROW],
	[236.0, 0.55, LOBBER], [297.0, 0.4, ARROW], [333.0, 0.6, LOBBER]]
## The lumber node's place: degrees round the hill, as the towers', and the share of the hill's height.
const GROVE := [158.0, 0.22]
## The metal node's place, as the lumber node's, and the degrees its boards' lane turns from straight uphill.
const VEIN := [266.0, 0.2, 90.0]
## A terrace's level radius, and how far beyond it the ground blends back into the slope.
const TERRACE := 2.0
const TERRACE_BLEND := 2.5

const WADDLERS := 60
## How many of them are scuttlers, each that falls replaced by another.
const SCUTTLERS := 4
const SCUTTLER := preload("res://assets/models/scuttler.glb")
## The waddlers see her this far off, from anywhere on the hill.
const SIGHT := 80.0
## How far from her they are scattered at first, from below the towers to past the foot, and how far beyond the
## foot newcomers enter.
const SCATTER := Vector2(14.0, 28.0)
const ENTER := Vector2(1.0, 4.0)
## Seconds a fallen waddler lies, then seconds it takes to sink SINK metres out of sight.
const LIES := 5.0
const SINKS := 3.0
const SINK := 1.4
## The share of waddlers built with the siege and laid by, for newcomers to take up until the first of the fallen
## have sunk: in the worst of it about this many fall within the time one lies and sinks.
const RESERVE := 0.6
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
}
const GOLDEN := PI * (3.0 - sqrt(5.0))
## rings(): how finely and how wide each is drawn, and in what colours.
const RING_STEPS := 256
const RING_WIDTH := 0.15
const RING_NEAR := Color(1.0, 0.85, 0.1)
const RING_FAR := Color(0.2, 0.7, 1.0)

@export var waddlers := WADDLERS
@export var scuttlers := SCUTTLERS
@export var mortal := false
@export var arrow_tower: PackedScene
@export var lobber_tower: PackedScene
@export var lumber_node: PackedScene
@export var metal_node: PackedScene

var _rim := FastNoiseLite.new()
var _hummocks := FastNoiseLite.new()
var _terraces: Array[Vector3] = []
var _vein: MetalNode
var _pack: Node3D
var _meter := Meter.new()
var _up := 0
var _scuttling := 0  ## of those standing, the scuttlers
var _down := 0
## The waddlers laid by in the pack for newcomers to take up, the walking grinners and the scuttlers, and how many
## waddlers were ever built.
var _spares: Array[Grinner] = []
var _spare_scuttlers: Array[Grinner] = []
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
	spawn(str(waddlers))


func _process(_dt: float) -> void:
	if _up < waddlers:
		_enter()


func height(x: float, z: float) -> float:
	var t := minf(Vector2(x, z).length() / _foot(x, z), 1.0)
	var h := super.height(x, z) * RELIEF + HILL * (0.5 + 0.5 * cos(PI * t)) \
		+ _hummocks.get_noise_2d(x, z) * HUMMOCKS * sin(PI * t)
	for at in _terraces:
		h = lerpf(h, at.y, 1.0 - smoothstep(TERRACE, TERRACE + TERRACE_BLEND, Vector2(x - at.x, z - at.z).length()))
	return _vein.shape(x, z, h) if _vein else h


func laid(x: float, z: float) -> float:
	return height(x, z) - (_vein.under(x, z) if _vein else 0.0)


## The tower sites, all or of one kind.
func sites(kind := &"") -> Array[Marker3D]:
	var found: Array[Marker3D] = []
	for site: Marker3D in get_tree().get_nodes_in_group(SITES):
		if is_ancestor_of(site) and (kind == &"" or site.get_meta(&"kind") == kind):
			found.append(site)
	return found


func spawn(spec: String) -> void:
	var p := spec.split(",")
	waddlers = int(p[0])
	var from := float(p[1]) if p.size() > 1 else SCATTER.x
	var to := float(p[2]) if p.size() > 2 else SCATTER.y
	for n in _pack.get_children():
		_pack.remove_child(n)
		n.queue_free()
	_spares.clear()
	_spare_scuttlers.clear()
	_up = 0
	_scuttling = 0
	_down = 0
	var centre := _knight().position
	var few := _few()
	for k in waddlers:
		# even over the ring's area, in golden-angle turns, the scuttlers evenly among the rest
		var r := sqrt(lerpf(from * from, to * to, (k + 0.5) / waddlers))
		var a := k * GOLDEN + _rng.randf_range(-0.3, 0.3)
		_add_waddler(centre + Vector3(sin(a), 0.0, cos(a)) * r, (k + 1) * few / waddlers > k * few / waddlers)
	_reserve()
	print("siege: %d waddlers, %d of them scuttlers, from %.1f to %.1f m" % [waddlers, few, from, to])


func census() -> void:
	var near := 0
	var scuttling := 0  # counted from the figures themselves, so that a slip in _scuttling shows
	var at := _knight().position
	for g in _pack.get_children():
		if g is Grinner and g.health.alive():
			near += int(g.position.distance_to(at) < NEAR)
			scuttling += int(g.model == SCUTTLER)
	var now := Vector2i(Engine.get_process_frames(), Cadence.steps)
	var animated := float(now.y - _counted.y) / maxi(now.x - _counted.x, 1)
	print("siege: %d standing, %d of them scuttlers, %d within %.0f m of her, %d fallen, %d laid by, %d ever built; %.1f figures animated a frame"
			% [_up, scuttling, near, NEAR, _down, _spares.size() + _spare_scuttlers.size(), _built, animated])
	_counted = now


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
	var figures := {&"waddlers": _pack.get_children(), &"towers": get_node("Sites").get_children(), &"knight": [_knight()]}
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


## Builds the hill, its towers and the knight, where `start` puts her, in the game's Style.
func _raise() -> void:
	_terraces.clear()
	var sites := _place_sites()
	var grove := _place_grove()
	var vein := _place_vein()
	super._ready()
	add_child(sites)
	if grove:
		add_child(grove)
	if vein:
		add_child(vein)
	_raise_towers()
	_spares.clear()
	_spare_scuttlers.clear()
	_pack = Node3D.new()
	_pack.name = "Waddlers"
	add_child(_pack)
	var knight := _knight()
	knight.health.hurt.connect(func(_hit: Hit) -> void:
		if not mortal:
			knight.health.left = knight.health.most)


## The foot's radius in the direction of x, z.
func _foot(x: float, z: float) -> float:
	var way := Vector2(x, z).normalized() * 3.0
	return FOOT * (1.0 + FOOT_WOBBLE * _rim.get_noise_2d(way.x, way.y))


## Finds each site's spot on the bare hill, then levels a terrace there.
func _place_sites() -> Node3D:
	var holder := Node3D.new()
	holder.name = "Sites"
	var counts := {}
	for spec in TOWERS:
		var way := Vector3(sin(deg_to_rad(spec[0])), 0.0, cos(deg_to_rad(spec[0])))
		# where the hill's cosine profile stands at that share of its height
		var r := acos(2.0 * spec[1] - 1.0) / PI * _foot(way.x, way.z)
		var at := way * r
		at.y = height(at.x, at.z)
		_terraces.append(at)
		counts[spec[2]] = counts.get(spec[2], 0) + 1
		var site := Marker3D.new()
		site.name = "%sSite%d" % [String(spec[2]).capitalize(), counts[spec[2]]]
		site.set_meta(&"kind", spec[2])
		site.position = at
		site.rotation.y = atan2(way.x, way.z)
		site.add_to_group(SITES)
		holder.add_child(site)
	return holder


## The lumber node at GROVE on the hill, not yet in the scene, its rounds kept clear of grass, its yard a quarter
## turn round the hill from it, along the slope; none while lumber_node is unset.
func _place_grove() -> LumberNode:
	if not lumber_node:
		return null
	var grove: LumberNode = lumber_node.instantiate()
	var way := Vector3(sin(deg_to_rad(GROVE[0])), 0.0, cos(deg_to_rad(GROVE[0])))
	grove.position = way * acos(2.0 * GROVE[1] - 1.0) / PI * _foot(way.x, way.z)
	grove.position.y = height(grove.position.x, grove.position.z)
	grove.yard = GROVE[0] - 90.0
	clearings.append_array(grove.bare())
	return grove


## call:grove puts her just uphill of the lumber node's edge.
func grove() -> void:
	var node := get_tree().get_first_node_in_group(LumberNode.GROUP) as LumberNode
	var at := node.position - Vector3(node.position.x, 0.0, node.position.z).normalized() * (node.radius + 1.2)
	_knight().global_position = Vector3(at.x, height(at.x, at.z) + 0.05, at.z)


## The metal node at VEIN on the hill, not yet in the scene, its round kept clear of grass; none while metal_node
## is unset. Once placed it shapes height().
func _place_vein() -> MetalNode:
	_vein = null
	if not metal_node:
		return null
	var vein: MetalNode = metal_node.instantiate()
	var way := Vector3(sin(deg_to_rad(VEIN[0])), 0.0, cos(deg_to_rad(VEIN[0])))
	vein.position = way * acos(2.0 * VEIN[1] - 1.0) / PI * _foot(way.x, way.z)
	vein.position.y = height(vein.position.x, vein.position.z)
	vein.rotation.y = atan2(-way.x, -way.z) + deg_to_rad(VEIN[2])
	clearings.append_array(vein.bare())
	_vein = vein
	return vein


## call:vein puts her on the metal node's lip, on the side the hill falls away.
func vein() -> void:
	var at := _vein.position + Vector3(_vein.position.x, 0.0, _vein.position.z).normalized() * (_vein.radius + 0.5)
	_knight().global_position = Vector3(at.x, height(at.x, at.z) + 0.05, at.z)


func _raise_towers() -> void:
	for site in sites():
		var kind: StringName = site.get_meta(&"kind")
		var scene := arrow_tower if kind == ARROW else lobber_tower
		var tower: Node3D = scene.instantiate() if scene else _stand_in(kind)
		tower.name = "Tower"
		site.add_child(tower)


## A plain stand-in: a round stone tower with a conical roof for arrows, a squat block under a slanting beam for
## bombs. It blocks the knight, and the waddlers ease round it.
func _stand_in(kind: StringName) -> Node3D:
	var stone := StandardMaterial3D.new()
	stone.albedo_color = Color(0.52, 0.5, 0.46)
	stone.roughness = 0.9
	var wood := StandardMaterial3D.new()
	wood.albedo_color = Color(0.3, 0.2, 0.13)
	wood.roughness = 0.8
	var tower := StaticBody3D.new()
	tower.collision_layer = Layers.SCENERY | Layers.CHARACTERS
	var parts := []
	var shape: Shape3D
	if kind == ARROW:
		var body := CylinderMesh.new()
		body.top_radius = 0.8
		body.bottom_radius = 0.95
		body.height = 5.0
		var roof := CylinderMesh.new()
		roof.top_radius = 0.0
		roof.bottom_radius = 1.2
		roof.height = 1.4
		parts = [[body, stone, Vector3(0, 2.0, 0), 0.0], [roof, wood, Vector3(0, 5.2, 0), 0.0]]
		var column := CylinderShape3D.new()
		column.radius = 0.95
		column.height = 5.0
		shape = column
	else:
		var block := BoxMesh.new()
		block.size = Vector3(2.2, 1.8, 2.2)
		var beam := BoxMesh.new()
		beam.size = Vector3(0.22, 0.22, 3.4)
		parts = [[block, stone, Vector3(0, 0.4, 0), 0.0], [beam, wood, Vector3(0, 2.0, -0.3), -0.6]]
		var box := BoxShape3D.new()
		box.size = block.size
		shape = box
	for part in parts:
		var mi := MeshInstance3D.new()
		mi.mesh = part[0]
		mi.material_override = part[1]
		mi.position = part[2]
		mi.rotation.x = part[3]
		tower.add_child(mi)
	var cs := CollisionShape3D.new()
	cs.shape = shape
	cs.position = parts[0][2]
	tower.add_child(cs)
	return tower


## How many of the waddlers scuttle.
func _few() -> int:
	return mini(scuttlers, waddlers)


## Stands a waddler, a scuttler if `scuttling`, at `at`, turned to `facing` or, without one, to face her.
func _add_waddler(at: Vector3, scuttling: bool, facing := NAN) -> Grinner:
	var spares := _spare_scuttlers if scuttling else _spares
	var g: Grinner = spares.pop_back() if not spares.is_empty() else _build(scuttling)
	g.position = Vector3(at.x, height(at.x, at.z), at.z)
	var to := _knight().position - g.position
	g.rotation.y = atan2(to.x, to.z) if is_nan(facing) else facing
	g.revive()
	_up += 1
	_scuttling += int(scuttling)
	return g


## A new waddler in the pack, a scuttler if `scuttling`, laid by.
func _build(scuttling: bool) -> Grinner:
	var g := Grinner.new()
	if scuttling:
		g.model = SCUTTLER
	g.sight = SIGHT
	g.health.died.connect(_on_waddler_died.bind(g).unbind(1))
	_pack.add_child(g)
	g.lay_by()
	_built += 1
	return g


func _on_waddler_died(g: Grinner) -> void:
	var scuttling := g.model == SCUTTLER
	_up -= 1
	_scuttling -= int(scuttling)
	_down += 1
	var rest := g.create_tween()
	rest.tween_interval(LIES)
	rest.tween_callback(g.set_process.bind(false))
	rest.tween_property(g, "position:y", -SINK, SINKS).as_relative()
	rest.tween_callback(func() -> void:
		_down -= 1
		g.lay_by()
		(_spare_scuttlers if scuttling else _spares).append(g))


func _reserve() -> void:
	var scuttling := roundi(_few() * RESERVE)
	for k in roundi(waddlers * RESERVE):
		(_spare_scuttlers if k < scuttling else _spares).append(_build(k < scuttling))


func _enter() -> void:
	var a := _rng.randf() * TAU
	var way := Vector3(sin(a), 0.0, cos(a))
	_add_waddler(way * (_foot(way.x, way.z) + _rng.randf_range(ENTER.x, ENTER.y)), _scuttling < _few())
