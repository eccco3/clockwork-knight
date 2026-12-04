class_name Style
extends RefCounted
## A look for the whole game. This one is the realistic build, which changes nothing; the game's look is the one
## script in res://styles that extends Style, sets its `title` and overrides a function below for each thing it
## replaces, whole: what it leaves alone stays as built. This one stands in only while res://styles is empty.
##
## A style may depart from the realistic build in everything it draws: its figures' scenes with their own models,
## rigs, clips and animation trees (figure), the ground, the grass, the sky, the fog and the lighting (ground, tuft,
## air, haze, glow), the sprays a blow throws (dress), how things fade from sight (fade), and what is drawn over the
## whole screen (compositor, lens, overlay). Across styles stay the layout of each scene, the figures' sizes in play
## (heights and hit volumes), their counts, the scripts that move and fight them, and the budget (dev/siege.gd's
## BUDGET, a total for each figure whatever its skeleton or shapes).
##
## Whatever is built asks Style.now() as it is built.

const FOLDER := "res://styles"

static var _now: Style

var title := "Realistic"


## The style in use: the first script in res://styles by file name, or this one.
static func now() -> Style:
	if not _now:
		_now = Style.new()
		if DirAccess.dir_exists_absolute(FOLDER):
			var files := Array(DirAccess.get_files_at(FOLDER)).filter(func(f: String) -> bool: return f.get_extension() == "gd")
			files.sort()
			if files:
				_now = (load(FOLDER.path_join(files[0])) as GDScript).new()
	return _now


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


## How thickly the outdoors' fog lies, as its density, given the `realistic` one the scene asks for: light, so
## that dev/siege.gd's hill shows whole. A style that paints its own haze with the fog off takes it as the
## measure of that haze.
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
## &"ichor", &"sparks" or &"splinters", or a whole scene, as &"outdoors" or &"hall". A Burst is thrown at every
## blow, so what dresses it is made once and shared; it may change its mesh, look, amount, sizes and flight.
func dress(_made: Node3D, _kind: StringName) -> void:
	pass


## Fades out what `made` draws, dressed as dress() left it, by `gone`: 0 as dressed, 1 out of sight, as a felled
## tree fades as it falls (scripts/lumber_node.gd). What only casts a shadow is left to whatever made it.
func fade(made: Node3D, gone: float) -> void:
	for shown: GeometryInstance3D in made.find_children("*", "GeometryInstance3D", true, false):
		if shown.cast_shadow != GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY:
			shown.transparency = gone


## Finishes `scene`, of `kind`, once it is built: draws the lens and the overlay over it and dress()es it. Under a
## lens the view takes one sample to a pixel, its edges left to the screen-space anti-aliasing: multisampled, the
## depth and normals the lens reads are resolved from samples either side of an edge, and its lines flicker as
## the view moves.
func stage(scene: Node3D, kind: StringName) -> void:
	var glass := lens()
	if glass:
		scene.get_viewport().msaa_3d = Viewport.MSAA_DISABLED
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
