shader_type spatial;
render_mode unshaded, blend_mul, cull_front, depth_test_disabled, depth_draw_never, shadows_disabled, fog_disabled;
// A blast's light on the finished print: a ball as wide as the lamp shines, which lays the elixir's green over
// whatever stands inside it, in three flat tints as a colour printer would, strongest at its heart. Paper
// takes the tint and the black lines stay black.
#include "sheet.gdshaderinc"

uniform sampler2D depth : hint_depth_texture, filter_nearest, repeat_disable;
instance uniform float energy = 0.0;

void fragment() {
	float raw = texture(depth, SCREEN_UV).r;
	vec4 seen = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, raw, 1.0);
	vec3 world = (INV_VIEW_MATRIX * vec4(seen.xyz / seen.w, 1.0)).xyz;
	float fall = clamp(1.0 - distance(world, NODE_POSITION_WORLD) / length(MODEL_MATRIX[0].xyz), 0.0, 1.0);
	float lit = energy * fall * fall * step(0.000001, raw) * 1.6;
	float tint = (smoothstep(0.10, 0.13, lit) + smoothstep(0.45, 0.48, lit) + smoothstep(1.0, 1.03, lit)) / 3.0;
	ALBEDO = mix(vec3(1.0), WASH, tint * 0.75);
}
