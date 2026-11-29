extends Node3D
## Stands the sketch's models against a flat night for judging their drawing, under dev/shot.tscn:
## call=stand:<model>[,<model>...][@<clip>:<seconds>] stands them a metre and a half apart, each held at that
## moment of a clip if it has one, in the cel paint and outline of jjk.gd.

const Jjk := preload("res://dev/styles/anime/jjk/jjk.gd")
const APART := 1.5
const NIGHT := Color(0.10, 0.13, 0.22)
const MOON := Vector3(-0.55, 0.6, 0.6)  ## the way to the light: the models face +Z


func _ready() -> void:
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = NIGHT
	env.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	env.glow_enabled = true
	env.glow_hdr_threshold = 1.0
	env.glow_intensity = 0.5
	var air := WorldEnvironment.new()
	air.environment = env
	add_child(air)


func stand(spec: String) -> void:
	var models := spec.get_slice("@", 0).split(",")
	var pose := spec.get_slice("@", 1) if spec.contains("@") else ""
	var style := Jjk.new()
	style.cel().set_shader_parameter("moon", MOON.normalized())
	for k in models.size():
		var figure: Node3D = (load(models[k]) as PackedScene).instantiate()
		figure.position.x = (k - (models.size() - 1) * 0.5) * APART
		add_child(figure)
		style.paint(figure)
		var clips := figure.find_child("AnimationPlayer") as AnimationPlayer
		var tree := figure.find_child("AnimationTree") as AnimationTree
		if tree:
			tree.active = false
		if clips and pose != "":
			clips.play(pose.get_slice(":", 0))
			clips.seek(float(pose.get_slice(":", 1)), true)
			clips.pause()
