@tool
extends EditorScenePostImport
## Import script of Folio's clockwork core (tools/folio/build_core.py). Of the tower that stands still and of its
## works on their skeleton alike, shows one detail level at a time, chosen by distance from the camera, and leaves
## the casting of its shadow to the stand-in, which draws nowhere else.

const Levels := preload("res://tools/sculpt/levels.gd")
const BEGIN: Array[float] = [0.0, 16.0, 30.0, 60.0]
const MARGIN := 1.5


func _post_import(scene: Node) -> Object:
	for pattern: String in ["folio_core_lod?", "folio_core_works_lod?"]:
		for level in Levels.chain(scene, pattern, BEGIN, MARGIN):
			level.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var caster: MeshInstance3D = scene.find_child("*_shadow")
	caster.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	return scene
