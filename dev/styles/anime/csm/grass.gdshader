// The grass as the show paints it: the realistic tufts in flat dull greens, darker at the root, lit in one tone
// and shaded in another with cast shadow cut hard, no sheen. They sway and thin out with distance as the
// realistic grass does: one stays while its INSTANCE_CUSTOM.r is below the share left at that distance; .g
// turns it toward olive and .b toward straw. UV.x is a blade's random number, UV.y the height along it.
shader_type spatial;
render_mode cull_disabled, world_vertex_coords, diffuse_lambert, specular_disabled, fog_disabled;

#include "res://dev/styles/anime/csm/haze.gdshaderinc"

uniform vec3 root : source_color = vec3(0.24, 0.27, 0.17);
uniform vec3 green : source_color = vec3(0.48, 0.55, 0.32);
uniform vec3 olive : source_color = vec3(0.56, 0.56, 0.36);
uniform vec3 straw : source_color = vec3(0.7, 0.65, 0.48);
uniform float full_range = 9.0;
uniform float range = 46.0;
uniform vec2 wind = vec2(0.8, 0.45);
uniform float sway = 0.07;

varying float along;
varying vec3 tint;

void vertex() {
	vec3 o = MODEL_MATRIX[3].xyz;
	float left = 1.0 - smoothstep(full_range, range, distance(o, CAMERA_POSITION_WORLD));
	float s = smoothstep(INSTANCE_CUSTOM.r, INSTANCE_CUSTOM.r + 0.12, left * 1.12);
	along = UV.y;
	float phase = TIME * 1.6 + dot(o.xz, wind) * 0.35 + UV.x * 5.0;
	float gust = 0.55 + 0.45 * sin(TIME * 0.45 + dot(o.xz, wind) * 0.06);
	vec2 bend = wind * gust * (0.6 + 0.4 * sin(phase)) + vec2(-wind.y, wind.x) * 0.25 * sin(phase * 1.7);
	VERTEX = o + (VERTEX - o) * s + vec3(bend.x, -0.25 * gust, bend.y) * sway * along * along * s;
	tint = mix(mix(green, olive, INSTANCE_CUSTOM.g), straw, INSTANCE_CUSTOM.b);
}

void fragment() {
	float veil = hazed(length(VERTEX));
	ALBEDO = mix(root, tint, step(0.3, along)) * mix(0.9, 1.08, step(0.5, fract(UV.x * 7.31))) * (1.0 - veil);
	EMISSION = haze * veil;
	NORMAL = normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
	ROUGHNESS = 1.0;
}

void light() {
	if (LIGHT_IS_DIRECTIONAL) {
		DIFFUSE_LIGHT += LIGHT_COLOR / PI * smoothstep(0.38, 0.62, ATTENUATION);
	} else {
		DIFFUSE_LIGHT += LIGHT_COLOR / PI * ATTENUATION * 0.8;
	}
}
