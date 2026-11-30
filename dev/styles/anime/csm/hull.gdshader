// The ink line round a figure: its back faces pushed out along their normals by a constant width on screen, a
// little wider close to the lens, in warm dark brown. UV2.x scales the width at each point; 0 draws none. The
// line rides on the figure's own points, so it holds still as the figure moves.
shader_type spatial;
render_mode unshaded, cull_front, shadows_disabled, fog_disabled;

#include "res://dev/styles/anime/csm/haze.gdshaderinc"

uniform vec3 ink : source_color = vec3(0.165, 0.10, 0.08);
// Pixels wide at 1080 lines, and the metres within which the line widens toward `close` times that.
uniform float width = 1.6;
uniform float near = 3.5;
uniform float close = 1.6;

void vertex() {
	vec4 seen = MODELVIEW_MATRIX * vec4(VERTEX, 1.0);
	vec4 clip = PROJECTION_MATRIX * seen;
	vec3 out_way = normalize(mat3(MODELVIEW_MATRIX) * NORMAL);
	vec2 way = (PROJECTION_MATRIX * vec4(out_way, 0.0)).xy * VIEWPORT_SIZE;
	way = length(way) > 1e-6 ? normalize(way) : vec2(0.0);
	float pixels = width * VIEWPORT_SIZE.y / 1080.0 * clamp(near / max(-seen.z, 0.01), 0.75, close) * UV2.x;
	clip.xy += way * pixels * 2.0 / VIEWPORT_SIZE * clip.w;
	POSITION = clip;
}

void fragment() {
	ALBEDO = mix(ink, haze, hazed(length(VERTEX)));
}
