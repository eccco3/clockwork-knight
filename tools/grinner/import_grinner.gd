@tool
extends EditorScenePostImport
## Import script of every kind of grinner's model. Shows exactly one detail level at a time, chosen by distance
## from the camera, leaves the casting of its shadow to a copy of the coarsest level, and adds an AnimationTree:
## a state machine whose state Gait blends the kind's looping clips, its idle into its walk or run, along `parameters/Gait/blend_position` (0 to 1) and whose other states are its
## moves, each played once. `parameters/playback` travels to a move; the attacks and the flinch come back to
## Gait when they end, a flinch cuts into an attack, and Death cuts into anything and stays. All travel is root
## motion: whoever owns the grinner moves it by the tree's `get_root_motion_position()`.
##
## The build says which clips are which in the skeleton's extras: `gait` places each looping clip along the
## blend, and `marks` gives each move the seconds of its markers on the animations: `hit` and `recover` on every
## attack, and `shrug`, with `heed` on a pounce. An attack is winding up until its first marker, its hit window
## is open from `hit` to `recover`, and it shrugs blows off from `shrug` to `heed`, or to its end.
##
## A track that holds its bone at rest throughout its clip is dropped. The library Cadence.COARSE holds the looping
## clips without the fingers, for Cadence to play from afar; the fingers rest as the standing clip begins.

const Levels := preload("res://tools/sculpt/levels.gd")
const BEGIN: Array[float] = [0.0, 6.0, 12.0, 22.0]
const MARGIN := 0.5
const INTERRUPTION := "Flinch"
const END := "Death"
const FADE_IN := 0.1
const FADE_OUT := 0.25
const CUT := 0.08
## The bones whose children, the fingers, are too fine to see from afar.
const HANDS: PackedStringArray = ["hand_l", "hand_r"]
## Radians within which a track holds its bone at rest; a hundredth of it in metres.
const STILL := 1e-4

func _post_import(scene: Node) -> Object:
	Levels.shadow_from_coarsest(Levels.chain(scene, "*_lod?", BEGIN, MARGIN))

	var player: AnimationPlayer = scene.find_child("AnimationPlayer")
	var extras: Dictionary = scene.find_children("*").filter(func(n: Node) -> bool: return n.has_meta("extras"))[0].get_meta("extras")
	var marks: Dictionary = extras["marks"]
	for clip: String in marks:
		for mark: String in marks[clip]:
			player.get_animation(clip).add_marker(mark, marks[clip][mark])

	var gait := AnimationNodeBlendSpace1D.new()
	gait.min_space = 0.0
	for clip: String in extras["gait"]:
		player.get_animation(clip).loop_mode = Animation.LOOP_LINEAR
		gait.add_blend_point(_clip(clip), extras["gait"][clip], -1, clip)
	var machine := AnimationNodeStateMachine.new()
	machine.add_node("Gait", gait)
	machine.add_transition("Start", "Gait", _transition(0.0, AnimationNodeStateMachineTransition.ADVANCE_MODE_AUTO))
	for move: String in marks:
		machine.add_node(move, _clip(move))
		machine.add_transition("Gait", move, _transition(FADE_IN))
	for move: String in marks.keys().filter(func(m: String) -> bool: return m != END):
		var back := _transition(FADE_OUT, AnimationNodeStateMachineTransition.ADVANCE_MODE_AUTO)
		back.switch_mode = AnimationNodeStateMachineTransition.SWITCH_MODE_AT_END
		machine.add_transition(move, "Gait", back)
		machine.add_transition(move, END, _transition(FADE_IN))
		if move != INTERRUPTION:
			machine.add_transition(move, INTERRUPTION, _transition(CUT))

	var skeleton: Skeleton3D = scene.find_child("Skeleton3D")
	var paces: Dictionary = extras["gait"]
	var standing: String = paces.keys().reduce(func(a: String, b: String) -> String: return a if paces[a] <= paces[b] else b)
	var fine := _fine_bones(skeleton)
	_rest_as(skeleton, fine, player.get_animation(standing))
	var coarse := AnimationLibrary.new()
	for clip: String in player.get_animation_list():
		var animation := player.get_animation(clip)
		_strip(animation, func(t: int) -> bool: return _holds_rest(animation, t, skeleton))
		if paces.has(clip):
			var less: Animation = animation.duplicate(true)
			_strip(less, func(t: int) -> bool: return _bone(less, t, skeleton) in fine)
			coarse.add_animation(clip, less)
	player.add_animation_library(Cadence.COARSE, coarse)

	var tree := AnimationTree.new()
	tree.name = "AnimationTree"
	tree.tree_root = machine
	scene.add_child(tree)
	tree.owner = scene
	tree.anim_player = tree.get_path_to(player)
	tree.root_motion_track = NodePath("%s:root" % scene.get_path_to(skeleton))
	return scene


func _fine_bones(skeleton: Skeleton3D) -> Array[int]:
	var fine: Array[int] = []
	for bone in skeleton.get_bone_count():
		var up := skeleton.get_bone_parent(bone)
		while up >= 0 and not HANDS.has(skeleton.get_bone_name(up)):
			up = skeleton.get_bone_parent(up)
		if up >= 0:
			fine.append(bone)
	return fine


## Rests `bones` as they turn at the start of `clip`, so that where no clip turns them they hold that pose.
func _rest_as(skeleton: Skeleton3D, bones: Array[int], clip: Animation) -> void:
	for t in clip.get_track_count():
		var bone := _bone(clip, t, skeleton)
		if bone in bones and clip.track_get_type(t) == Animation.TYPE_ROTATION_3D:
			var rest := skeleton.get_bone_rest(bone)
			var turn := clip.rotation_track_interpolate(t, 0.0)
			skeleton.set_bone_rest(bone, Transform3D(Basis(turn).scaled_local(rest.basis.get_scale()), rest.origin))
			skeleton.set_bone_pose_rotation(bone, turn)


func _bone(clip: Animation, track: int, skeleton: Skeleton3D) -> int:
	return skeleton.find_bone(clip.track_get_path(track).get_concatenated_subnames())


## Whether a track of the clip holds its bone at rest throughout, as the AnimationTree would without it. The root
## keeps its tracks, for root motion.
func _holds_rest(clip: Animation, track: int, skeleton: Skeleton3D) -> bool:
	var bone := _bone(clip, track, skeleton)
	if bone <= 0 or skeleton.get_bone_parent(bone) < 0:
		return false
	var rest := skeleton.get_bone_rest(bone)
	for k in clip.track_get_key_count(track):
		var value: Variant = clip.track_get_key_value(track, k)
		match clip.track_get_type(track):
			Animation.TYPE_ROTATION_3D:
				if (value as Quaternion).angle_to(rest.basis.get_rotation_quaternion()) > STILL:
					return false
			Animation.TYPE_POSITION_3D:
				if (value as Vector3).distance_to(rest.origin) > STILL * 0.01:
					return false
			Animation.TYPE_SCALE_3D:
				if (value as Vector3).distance_to(rest.basis.get_scale()) > STILL:
					return false
			_:
				return false
	return true


func _strip(clip: Animation, drop: Callable) -> void:
	for t in range(clip.get_track_count() - 1, -1, -1):
		if drop.call(t):
			clip.remove_track(t)


func _clip(name: String) -> AnimationNodeAnimation:
	var node := AnimationNodeAnimation.new()
	node.animation = name
	return node


func _transition(fade: float, advance := AnimationNodeStateMachineTransition.ADVANCE_MODE_ENABLED) -> AnimationNodeStateMachineTransition:
	var t := AnimationNodeStateMachineTransition.new()
	t.xfade_time = fade
	t.advance_mode = advance
	return t
