@tool
extends EditorScenePostImport
## Import script of Folio's clockwork workers, the lumberjack and the miner (tools/folio/build_worker.py). Shows one
## detail level at a time, chosen by distance from the camera, and leaves the casting of its shadow to the stand-in,
## which draws nowhere else. The build says in the skeleton's extras which clips loop, `loops`, and gives each clip's
## markers their seconds, `marks`, which scripts/worker.gd hears as the clips pass them.

const Levels := preload("res://tools/sculpt/levels.gd")
const BEGIN: Array[float] = [0.0, 9.0, 20.0]
const MARGIN := 1.0


func _post_import(scene: Node) -> Object:
	for level in Levels.chain(scene, "*_lod?", BEGIN, MARGIN):
		level.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var caster: MeshInstance3D = scene.find_child("*_shadow")
	caster.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY

	var player: AnimationPlayer = scene.find_child("AnimationPlayer")
	var extras: Dictionary = scene.find_children("*").filter(func(n: Node) -> bool: return n.has_meta("extras"))[0].get_meta("extras")
	for clip: String in extras["loops"]:
		player.get_animation(clip).loop_mode = Animation.LOOP_LINEAR
	var marks: Dictionary = extras["marks"]
	for clip: String in marks:
		for mark: String in marks[clip]:
			player.get_animation(clip).add_marker(mark, marks[clip][mark])
	return scene
