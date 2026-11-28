shader_type spatial;
render_mode unshaded, depth_test_disabled, cull_disabled, fog_disabled, shadows_disabled;
// Lines over the picture, on a quad covering the screen: along silhouettes, where depth breaks, and along
// creases and facet edges, where the normal turns.

uniform sampler2D depth_tex : hint_depth_texture, filter_nearest;
uniform sampler2D normal_tex : hint_normal_roughness_texture, filter_nearest;
uniform vec3 line_col : source_color = vec3(0.05, 0.04, 0.08);
uniform float line_gain = 1.0;
uniform float width = 1.5;
uniform float outline = 1.0;
uniform float crease = 0.0;
uniform float reach = 120.0;

void vertex() {
	POSITION = vec4(VERTEX.xy, 1.0, 1.0);
}

float far(vec2 uv, mat4 inv) {
	vec4 v = inv * vec4(uv * 2.0 - 1.0, texture(depth_tex, uv).r, 1.0);
	return -v.z / v.w;
}

void fragment() {
	vec2 px = width / VIEWPORT_SIZE;
	float here = far(SCREEN_UV, INV_PROJECTION_MATRIX);
	vec3 n = texture(normal_tex, SCREEN_UV).rgb * 2.0 - 1.0;
	float break_d = 0.0;
	float break_n = 0.0;
	vec2 taps[4] = { vec2(1.0, 0.0), vec2(-1.0, 0.0), vec2(0.0, 1.0), vec2(0.0, -1.0) };
	for (int i = 0; i < 4; i++) {
		vec2 uv = SCREEN_UV + taps[i] * px;
		break_d = max(break_d, (far(uv, INV_PROJECTION_MATRIX) - here) / here);
		break_n = max(break_n, 1.0 - dot(n, texture(normal_tex, uv).rgb * 2.0 - 1.0));
	}
	float line = max(smoothstep(0.04, 0.12, break_d) * outline, smoothstep(0.08, 0.3, break_n) * crease);
	ALBEDO = line_col * line_gain;
	ALPHA = clamp(line, 0.0, 1.0) * smoothstep(reach, reach * 0.4, here);
}
