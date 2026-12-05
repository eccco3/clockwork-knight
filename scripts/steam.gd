class_name Steam
extends MultiMeshInstance3D
## The black steam the snakes' needles trail (scripts/needles.gd), drawn in one call. lay() adds a stretch of it,
## written once into the next of `most` places, and shaders/steam.gdshaderinc, whose header says how, thins each bit
## of it away `lingers` seconds after it was laid: a frame costs only the telling of the time, which advance() does
## before the frame's steam is laid. The Style dresses it as &"steam".

const SHADER := preload("res://shaders/steam.gdshader")

## How many stretches are kept: a needle in flight lays one a frame, which lingers a while.
@export var most := 512
## Seconds each bit of it lingers.
@export var lingers := 0.03
## Metres wide it is where it is laid, and as it thins away.
@export var wide := Vector2(0.01, 0.04)

var _now := 0.0
var _next := 0
var _rng := RandomNumberGenerator.new()


func _ready() -> void:
	top_level = true
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var look := ShaderMaterial.new()
	look.shader = SHADER
	material_override = look
	multimesh = MultiMesh.new()
	multimesh.transform_format = MultiMesh.TRANSFORM_3D
	multimesh.use_custom_data = true
	multimesh.mesh = QuadMesh.new()
	multimesh.instance_count = most
	multimesh.custom_aabb = Shared.EVERYWHERE
	for slot in most:
		multimesh.set_instance_custom_data(slot, Color(-1000.0, 0.0, 1.0, 0.0))
	_rng.seed = 17
	Style.now().dress(self, &"steam")


## Moves its clock on by `dt` seconds.
func advance(dt: float) -> void:
	_now += dt
	var look := material_override as ShaderMaterial
	look.set_shader_parameter("now", _now)


## Lays a stretch from `tail` to `head`, the tail laid `across` seconds before the head, which is laid now.
func lay(tail: Vector3, head: Vector3, across: float) -> void:
	multimesh.set_instance_transform(_next, Transform3D(Basis(tail - head, Vector3(wide.x, wide.y, 0.0), Vector3.ZERO), head))
	multimesh.set_instance_custom_data(_next, Color(_now, across, lingers, _rng.randf()))
	_next = (_next + 1) % most
