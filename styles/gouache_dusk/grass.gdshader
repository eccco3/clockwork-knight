// Gouache dusk's grass: a few long wisps to a tuft, dark at the root as the ground's shade and catching the low
// sun at their tips wherever it reaches them. One tuft in `share` stays, and tufts thin out with distance as the
// realistic grass does: one stays while its INSTANCE_CUSTOM.r is below the share left at that distance. UV.x is a
// wisp's random number, UV.y the height along it.
shader_type spatial;
render_mode cull_disabled, world_vertex_coords, ambient_light_disabled;

#include "res://styles/gouache_dusk/paint.gdshaderinc"

uniform vec3 root : source_color = vec3(0.10, 0.27, 0.36);
uniform vec3 blade : source_color = vec3(0.22, 0.46, 0.44);
uniform vec3 tip : source_color = vec3(1.0, 0.66, 0.34);
uniform float share = 0.85;
uniform float full_range = 14.0;
uniform float range = 46.0;
uniform float sway = 0.06;

varying vec3 colour;
varying float lifted;

void vertex() {
	vec3 o = MODEL_MATRIX[3].xyz;
	float left = (1.0 - smoothstep(full_range, range, distance(o, CAMERA_POSITION_WORLD))) * share;
	float s = smoothstep(INSTANCE_CUSTOM.r, INSTANCE_CUSTOM.r + 0.05, left * 1.05);
	float lean = sin(TIME * 1.1 + o.x * 0.31 + o.z * 0.23 + UV.x * 6.0);
	VERTEX = o + (VERTEX - o) * s + vec3(0.8, 0.0, 0.45) * lean * sway * UV.y * UV.y * s;
	colour = mix(root, blade * mix(vec3(1.0), vec3(0.8, 0.9, 1.25), step(0.6, INSTANCE_CUSTOM.g)), smoothstep(0.0, 0.7, UV.y))
		* mix(0.85, 1.12, fract(UV.x * 7.31));
	lifted = smoothstep(0.5, 0.95, UV.y);
}

void fragment() {
	ALBEDO = colour;
	NORMAL = normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
	ROUGHNESS = 1.0;
	veil = hazed(length(VERTEX));
	ALBEDO *= 1.0 - veil;
	EMISSION = haze * veil;
}

void light() {
	if (LIGHT_IS_DIRECTIONAL) {
		float reached = smoothstep(0.3, 0.7, ATTENUATION);
		DIFFUSE_LIGHT += mix(shade, mid, reached * (0.4 + 0.6 * lifted));
		SPECULAR_LIGHT += tip * lifted * reached * 1.3 * (1.0 - veil);
	} else {
		DIFFUSE_LIGHT += lamplit(LIGHT_COLOR, ATTENUATION * 0.8 / PI);
	}
}
