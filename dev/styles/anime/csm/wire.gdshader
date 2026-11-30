// Overhead wires as the show draws them against the sky: one thin dark line each, as wide on screen however far
// off. Each point of a wire comes twice, NORMAL holding the way the wire runs there and UV.x the side, -1 or 1,
// it is pushed to across the screen.
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled;

#include "res://dev/styles/anime/csm/haze.gdshaderinc"

uniform vec3 ink : source_color = vec3(0.2, 0.19, 0.19);
// Pixels wide at 1080 lines.
uniform float width = 1.3;

void vertex() {
	vec4 a = PROJECTION_MATRIX * (MODELVIEW_MATRIX * vec4(VERTEX, 1.0));
	vec4 b = PROJECTION_MATRIX * (MODELVIEW_MATRIX * vec4(VERTEX + NORMAL * 0.2, 1.0));
	vec2 runs = (b.xy / b.w - a.xy / a.w) * VIEWPORT_SIZE;
	vec2 across = length(runs) > 1e-6 ? normalize(vec2(-runs.y, runs.x)) : vec2(0.0, 1.0);
	a.xy += across * UV.x * width * 0.5 * VIEWPORT_SIZE.y / 1080.0 * 2.0 / VIEWPORT_SIZE * a.w;
	POSITION = a;
}

void fragment() {
	ALBEDO = mix(ink, haze, hazed(length(VERTEX)));
}
