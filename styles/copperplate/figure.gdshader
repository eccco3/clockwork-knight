shader_type spatial;
render_mode specular_disabled, ambient_light_disabled, fog_disabled;
// A figure built for the copperplate style (tools/copperplate): UV holds each point's lines round its part and
// along it, so the engraving rings every form and holds to it as it moves; UV2 holds how pale its flesh is (0 is
// solid ink) and how bare of lines it stays.
#include "ink.gdshaderinc"

uniform float pixels = 4.5;

void fragment() {
	float bare = UV2.y;
	vec2 lines = vec2(ruled(UV.y, pixels) + bare * 1.2, ruled(UV.x, pixels * 1.3) + bare * 2.0);
	ALBEDO = vec3(UV2.x, 0.0, 0.0);
	EMISSION = vec3(UV2.x * sky_light(NORMAL, INV_VIEW_MATRIX), lines * step(0.05, UV2.x));
	ROUGHNESS = 1.0;
}

void light() {
	DIFFUSE_LIGHT += vec3(shed(NORMAL, LIGHT, ATTENUATION, LIGHT_COLOR), 0.0, 0.0);
}
