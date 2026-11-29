// Gouache dusk's ground: teal paint laid in bands that follow the land's contours, each band one flat tone with a
// dry ragged edge, brushed in long dabs along the contour; where the scene's moss map has no moss the paint
// turns toward bare earth. All of it lies in the world, so nothing slides as the view moves.
shader_type spatial;
render_mode world_vertex_coords, ambient_light_disabled;

#include "res://styles/gouache_dusk/paint.gdshaderinc"

uniform sampler2D moss_map : repeat_disable, filter_linear;
uniform float map_size = 320.0;
uniform vec2 moss_edge = vec2(0.42, 0.72);
uniform vec3 low : source_color = vec3(0.13, 0.36, 0.44);
uniform vec3 high : source_color = vec3(0.24, 0.52, 0.44);
uniform vec3 bare : source_color = vec3(0.46, 0.38, 0.46);
// Metres of height to a band, the heights between which the land turns from `low` to `high`, and how far the
// bands wander from the true contours.
uniform float band = 1.1;
uniform vec2 rises = vec2(0.0, 6.0);
uniform float wanders = 1.0;

varying vec3 world;

void vertex() {
	world = VERTEX;
}

vec3 tone_of(float id) {
	float r = fract(sin(id * 12.9898) * 43758.5453);
	vec3 tone = mix(low, high, smoothstep(rises.x, rises.y, id * band));
	tone = mix(tone, tone * vec3(0.82, 1.0, 1.16), step(0.5, fract(r * 7.0)));
	return tone * (0.84 + 0.32 * r);
}

void fragment() {
	vec3 broad = texture(brush, world.xz * 0.013).rgb;
	vec3 fine = texture(brush, world.xz * 0.31).rgb;
	float h = (world.y + (broad.b - 0.5) * wanders) / band;
	float id = floor(h);
	float edge = smoothstep(0.0, 0.07, fract(h) - 0.05 + (fine.g - 0.5) * 0.22);
	vec3 tone = mix(tone_of(id - 1.0), tone_of(id), edge);
	float mossy = smoothstep(moss_edge.x, moss_edge.y, texture(moss_map, world.xz / map_size + 0.5).r + (fine.g - 0.5) * 0.08);
	tone = mix(mix(tone, bare, 0.28), tone, mossy);
	float dab = texture(brush, vec2(dot(world.xz, vec2(0.8, 0.6)) * 0.045, h * 1.6 + dot(world.xz, vec2(-0.6, 0.8)) * 0.03)).r;
	tone *= 1.0 + (dab - 0.5) * 0.16;
	tone += (dab - 0.5) * vec3(-0.015, 0.01, 0.03);
	vec3 even = mix(low, high, smoothstep(rises.x, rises.y, world.y)) * mix(1.0, 0.82, 1.0 - mossy);
	ALBEDO = max(mix(tone, even, smoothstep(22.0, 90.0, length(VERTEX)) * 0.9), vec3(0.0));
	ROUGHNESS = 1.0;
	veil = max(hazed(length(VERTEX)), smoothstep(128.0, 154.0, length(VERTEX)));
	ALBEDO *= 1.0 - veil;
	EMISSION = haze * veil;
	wobble = (dab - 0.5) * 0.05 + (fine.g - 0.5) * 0.03;
}

void light() {
	if (LIGHT_IS_DIRECTIONAL) {
		DIFFUSE_LIGHT += sunlit(dot(NORMAL, LIGHT), ATTENUATION);
	} else {
		DIFFUSE_LIGHT += lamplit(LIGHT_COLOR, ATTENUATION * (dot(NORMAL, LIGHT) * 0.4 + 0.6) / PI);
	}
}
