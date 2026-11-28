class_name Style
extends RefCounted
## A look for the whole game: the air, ground and grass outdoors, the models and materials of its figures and of
## what they shoot. This one is the realistic look, which changes nothing. Another style is a script in
## res://styles that extends Style, sets its `title` and overrides what it restyles; every script there is on
## offer after this one, in the order of their file names.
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


## What `realistic`, a figure's model, is called: its file's name, as grinner, knight or arrow_tower.
static func kind(realistic: PackedScene) -> StringName:
	return StringName(realistic.resource_path.get_file().get_basename())


## The style's own model of a figure, given the `realistic` one. It keeps that one's skeleton, the names of its
## nodes, materials and clips, and its detail levels, which the figure's script and import script go by.
func model(realistic: PackedScene) -> PackedScene:
	return realistic


## Changes the outdoors' sky, fog and tone in `air` and its daylight `sun`, which come as the realistic look has
## them.
func air(_air: Environment, _sun: DirectionalLight3D) -> void:
	pass


## The ground's material, given the realistic one of `scanned` earth and moss.
func ground(scanned: ShaderMaterial) -> Material:
	return scanned


## The tuft of grass scattered outdoors, wearing its material, given the realistic one of thirty `blades`. An
## instance's custom data holds three random numbers, the third lower on moss.
func tuft(blades: ArrayMesh) -> Mesh:
	return blades


## Restyles `made`, which has just been built and dressed as the realistic look has it. `kind` says what it is: a
## figure by kind() of its model, the scene's &"arrows", &"bombs" or &"blasts", or a whole scene, as &"outdoors",
## to which a style may add what it draws over everything.
func dress(_made: Node3D, _kind: StringName) -> void:
	pass
