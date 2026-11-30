class_name Style
extends RefCounted
## A look for the whole game. This one is the realistic look, which changes nothing. Another style is one script
## in res://styles that extends Style, sets its `title` and overrides a function below for each thing it replaces,
## whole; what it leaves alone stays realistic. Every script there is on offer after this one, in the order of
## their file names, so a style should load what it brings when asked for it, not preload it.
##
## A style may depart from the realistic build in everything it draws: its figures' scenes with their own models,
## rigs, clips and animation trees (figure), the ground, the grass, the sky, the fog and the lighting (ground, tuft,
## air, haze, glow), the sprays a blow throws (dress), and what is drawn over the whole screen (compositor, lens,
## overlay). Across styles stay the layout of each scene, the figures' sizes in play (heights and hit volumes),
## their counts, the scripts that move and fight them, and the budget (dev/siege.gd's BUDGET, a total for each
## figure whatever its skeleton or shapes).
##
## Whatever is built asks Style.now() as it is built, so taking up another style with use() restyles only what is
## built afterwards: dev/siege.gd's T rebuilds its scene in the next.

const FOLDER := "res://styles"

static var _all: Array[Style] = []
static var _now := 0

var title := "Realistic"


## Every style on offer, the realistic one first.
static func all() -> Array[Style]:
	if _all.is_empty():
		_all.append(Style.new())
		if DirAccess.dir_exists_absolute(FOLDER):
			var files := Array(DirAccess.get_files_at(FOLDER))
			files.sort()
			for file: String in files:
				if file.get_extension() == "gd":
					_all.append((load(FOLDER.path_join(file)) as GDScript).new())
	return _all


## The style in use.
static func now() -> Style:
	return all()[_now]


## Takes up the style titled `title`, or without one the style after the one in use, and returns it.
static func use(title := "") -> Style:
	var titles := all().map(func(style: Style) -> String: return style.title)
	_now = titles.find(title) if title in titles else (_now + 1) % titles.size()
	return now()


## What `realistic`, a figure's scene, is called: its file's name, as grinner, scuttler, knight, arrow_tower or
## lobber_tower.
static func kind(realistic: PackedScene) -> StringName:
	return StringName(realistic.resource_path.get_file().get_basename())


## The style's own scene of a figure, given the `realistic` one: a model on any rig, with its own clips. The
## script that moves the figure says in its header what it asks of the scene: a few names of nodes, clips, markers
## and bones, and metadata on the scene's root where the rig differs.
func figure(realistic: PackedScene) -> PackedScene:
	return realistic


## Changes the outdoors' sky, fog and tone in `air` and its daylight `sun`, which come as the realistic look has
## them; any of it may be replaced. How thick the fog lies is haze()'s, and the bloom glow()'s. More lights are
## for dress() to add.
func air(_air: Environment, _sun: DirectionalLight3D) -> void:
	pass


## How thickly the outdoors' fog lies, as its density, given the `realistic` one the scene asks for: heavy where
## the grinners live, light on dev/siege.gd's hill so that it shows whole. A style that paints its own haze with
## the fog off takes it as the measure of that haze.
func haze(realistic: float) -> float:
	return realistic


## Changes the bloom round whatever shines brighter than the tone's white in `air`, after air() has made it: the
## realistic look's is faint and round only the brightest. A style lights what it would have glow beyond that
## white, and may turn it off.
func glow(_air: Environment) -> void:
	pass


## The ground's material, given the realistic one of `scanned` earth and moss. The ground's shape is the scene's.
func ground(scanned: ShaderMaterial) -> Material:
	return scanned


## The tuft of grass scattered outdoors, wearing its material, given the realistic one of thirty `blades`; none
## leaves the ground bare. An instance's custom data holds three random numbers, the third lower on moss.
func tuft(blades: ArrayMesh) -> Mesh:
	return blades


## Effects run in the renderer over the whole view, or none.
func compositor() -> Compositor:
	return null


## A spatial shader's material drawn over the whole view before it is toned, which may read the screen, its depth
## and its normals, or none. It is given a quad from -1 to 1, for its vertex() to put at POSITION as it stands.
func lens() -> ShaderMaterial:
	return null


## A canvas shader's material drawn over the finished picture, under the game's own bars and text, or none.
func overlay() -> ShaderMaterial:
	return null


## Restyles `made`, which has just been built and dressed as the realistic look has it. `kind` says what it is: a
## figure by kind() of its scene, the scene's &"arrows", &"bombs" or &"blasts", a Burst about to be thrown, as
## &"ichor", &"sparks" or &"splinters", or a whole scene, as &"outdoors". A Burst is thrown at every blow, so
## what dresses it is made once and shared; it may change its mesh, look, amount, sizes and flight.
func dress(_made: Node3D, _kind: StringName) -> void:
	pass


## Finishes `scene`, of `kind`, once it is built: draws the lens and the overlay over it and dress()es it.
func stage(scene: Node3D, kind: StringName) -> void:
	var glass := lens()
	if glass:
		var quad := QuadMesh.new()
		quad.size = Vector2(2.0, 2.0)
		quad.flip_faces = true
		var pane := MeshInstance3D.new()
		pane.name = "Lens"
		pane.mesh = quad
		pane.material_override = glass
		pane.extra_cull_margin = 16384.0
		pane.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		scene.add_child(pane)
	var film := overlay()
	if film:
		var layer := CanvasLayer.new()
		layer.name = "Overlay"
		var sheet := ColorRect.new()
		sheet.material = film
		sheet.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		sheet.mouse_filter = Control.MOUSE_FILTER_IGNORE
		layer.add_child(sheet)
		scene.add_child(layer)
	dress(scene, kind)
