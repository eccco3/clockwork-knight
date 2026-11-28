@tool
extends EditorScenePostImport
## Import script of a tower's model. Shows exactly one detail level at a time, chosen by distance from the camera,
## and leaves the casting of its shadow at every distance to the stand-in, which draws nowhere else. The build
## says in the skeleton's extras which clips loop, `loops`, gives each clip's markers their seconds, `marks`, and
## names the bones that jump from one frame to the next, `snaps`, whose keys are then never blended:
## scripts/tower.gd shoots as a Loose passes `loose`. The mesh `missile` is kept out of sight for the game to
## draw copies of.

const Levels := preload("res://tools/sculpt/levels.gd")
const BEGIN: Array[float] = [0.0, 14.0, 28.0, 50.0]
const MARGIN := 1.0


func _post_import(scene: Node) -> Object:
	for level in Levels.chain(scene, "*_lod?", BEGIN, MARGIN):
		level.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var caster: MeshInstance3D = scene.find_child("*_shadow")
	caster.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	(scene.find_child("missile") as MeshInstance3D).visible = false

	var player: AnimationPlayer = scene.find_child("AnimationPlayer")
	var extras: Dictionary = scene.find_children("*").filter(func(n: Node) -> bool: return n.has_meta("extras"))[0].get_meta("extras")
	for clip: String in extras["loops"]:
		player.get_animation(clip).loop_mode = Animation.LOOP_LINEAR
	var marks: Dictionary = extras["marks"]
	for clip: String in marks:
		for mark: String in marks[clip]:
			player.get_animation(clip).add_marker(mark, marks[clip][mark])
	for clip in player.get_animation_list():
		var animation := player.get_animation(clip)
		for track in animation.get_track_count():
			if animation.track_get_path(track).get_concatenated_subnames() in extras.get("snaps", []):
				animation.track_set_interpolation_type(track, Animation.INTERPOLATION_NEAREST)
	return scene
