extends MeshInstance3D
## A blast's green light on the copperplate print: a child of one of Blasts' lamps, as wide as it shines and as
## strong as it burns, drawn by glow.gdshader. It hides with its lamp.

const FULL := Blasts.GLARE


func _init() -> void:
	var ball := SphereMesh.new()
	ball.radius = 1.0
	ball.height = 2.0
	ball.radial_segments = 16
	ball.rings = 8
	mesh = ball
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


func _process(_dt: float) -> void:
	var lamp := get_parent() as OmniLight3D
	scale = Vector3.ONE * lamp.omni_range
	set_instance_shader_parameter(&"energy", lamp.light_energy / FULL)
