// Pulp's ground: mustard earth with olive patches where the scene's moss map has moss, cut hard and a little
// ragged; ink marks scattered over it, dashes and specks, each faded out before it would thin under a pixel; half
// light where the land turns from the sun, and solid ink only where something casts its shadow. Far off, the land
// gives way to the plain the sky paints below the horizon. All of it lies in the world.
shader_type spatial;
render_mode world_vertex_coords, ambient_light_disabled;

#include "res://styles/pulp/ink.gdshaderinc"

uniform sampler2D moss_map : repeat_disable, filter_linear;
uniform float map_size = 320.0;
uniform vec2 moss_edge = vec2(0.42, 0.72);
uniform vec3 earth : source_color = vec3(0.79, 0.70, 0.29);
uniform vec3 moss : source_color = vec3(0.47, 0.53, 0.20);
uniform vec3 plain : source_color = vec3(0.86, 0.62, 0.30);
// Where the ground turns from the sun into half light, by how squarely it faces it.
uniform float turns = 0.2;
// Metres between the marks' places, and the share of places that hold one.
uniform float mark_cell = 0.8;
uniform float marks = 0.45;
// Metres over which the land gives way to the plain.
uniform vec2 gives_way = vec2(70.0, 126.0);

varying vec3 world;
varying float veil;

void vertex() {
	world = VERTEX;
}

float to_segment(vec2 p, vec2 a, vec2 b) {
	vec2 ab = b - a;
	return length(p - a - ab * clamp(dot(p - a, ab) / dot(ab, ab), 0.0, 1.0));
}

// How much ink a mark covers at `at`: in some places a short dash at any angle, in others a fleck.
float mark(vec2 at, float pixel) {
	vec2 cell = floor(at / mark_cell);
	if (hash2(cell) > marks) {
		return 0.0;
	}
	vec2 middle = (cell + 0.2 + 0.6 * vec2(hash2(cell + 3.1), hash2(cell + 7.7))) * mark_cell;
	float turn = hash2(cell + 11.3) * 3.1416;
	float stroke = hash2(cell + 5.9) < 0.3 ? 0.0 : 0.05 + 0.12 * hash2(cell + 13.1);
	vec2 half_way = vec2(cos(turn), sin(turn) * 0.35) * stroke;
	float wide = 0.012 + 0.014 * hash2(cell + 2.3);
	float off = to_segment(at, middle - half_way, middle + half_way);
	return (1.0 - smoothstep(wide - pixel * 0.5, wide + pixel * 0.5, off)) * (1.0 - smoothstep(wide * 0.7, wide * 1.6, pixel));
}

void fragment() {
	vec2 at = world.xz;
	vec3 slow = texture(print, at * 0.029).rgb;
	vec3 fine = texture(print, at * 0.13).rgb;
	float mossy = texture(moss_map, at / map_size + 0.5).r + (slow.r - 0.5) * 0.18 + (fine.r - 0.5) * 0.04;
	float cut = mix(moss_edge.x, moss_edge.y, 0.62);
	float w = fwidth(mossy) * 0.8 + 0.001;
	vec3 paint = mix(earth, moss, smoothstep(cut - w, cut + w, mossy));
	float pixel = length(fwidth(at));
	paint = mix(paint, ink, mark(at, pixel));
	veil = smoothstep(gives_way.x, gives_way.y, length(VERTEX));
	ALBEDO = paint * (1.0 - veil);
	EMISSION = plain * veil;
	ROUGHNESS = weighed((slow.r - 0.5) * 2.0 + 0.5);
	SPECULAR = 0.0;
	blur = length(fwidth(NORMAL)) * 0.6;
	nudge = (slow.b - 0.5) * 0.08 + (fine.g - 0.5) * 0.03;
}

void light() {
	if (LIGHT_IS_DIRECTIONAL) {
		float sun = smoothstep(0.38, 0.62, ATTENUATION);
		float b = max(blur, 0.006);
		float full_share = smoothstep(turns - b, turns + b, dot(NORMAL, LIGHT) + nudge);
		DIFFUSE_LIGHT += mix(half_light, full, full_share) * sun;
		SPECULAR_LIGHT += ink * (1.0 - sun) * (1.0 - veil);
	} else {
		SPECULAR_LIGHT += flashed(LIGHT_COLOR, ATTENUATION * max(dot(NORMAL, LIGHT), 0.0)) * (1.0 - veil);
	}
}
