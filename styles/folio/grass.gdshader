// Folio's grass: a tuft is a few quick pen strokes, dark at the root and greener toward the tip where the sun
// reaches it. Only one tuft in `share` stays, and tufts thin out with distance as the realistic grass does: one
// stays while its INSTANCE_CUSTOM.r is below the share left at that distance. UV.x is a stroke's random number,
// UV.y the height along it. Its roughness tells the lens to draw no line round it: it is a line already.
shader_type spatial;
render_mode cull_disabled, world_vertex_coords, ambient_light_disabled;

#include "res://styles/folio/ink.gdshaderinc"

uniform vec3 root : source_color = vec3(0.17, 0.21, 0.21);
uniform vec3 tip : source_color = vec3(0.34, 0.42, 0.29);
uniform float share = 0.6;
uniform float full_range = 12.0;
uniform float range = 42.0;
uniform float sway = 0.05;

varying float lifted;
varying float hue;

void vertex() {
	vec3 o = MODEL_MATRIX[3].xyz;
	float left = (1.0 - smoothstep(full_range, range, distance(o, CAMERA_POSITION_WORLD))) * share;
	float s = smoothstep(INSTANCE_CUSTOM.r, INSTANCE_CUSTOM.r + 0.05, left * 1.05);
	float lean = sin(TIME * 1.3 + o.x * 0.37 + o.z * 0.29 + UV.x * 5.0);
	VERTEX = o + (VERTEX - o) * s + vec3(0.7, 0.0, 0.5) * lean * sway * UV.y * UV.y * s;
	lifted = UV.y;
	hue = fract(UV.x * 7.31);
}

void fragment() {
	ALBEDO = mix(root, tip * mix(0.9, 1.1, hue), smoothstep(0.15, 0.9, lifted));
	NORMAL = normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
	veil = hazed(length(VERTEX));
	ALBEDO *= 1.0 - veil;
	EMISSION = paper * veil;
	ROUGHNESS = 1.0;
}

void light() {
	if (LIGHT_IS_DIRECTIONAL) {
		DIFFUSE_LIGHT += mix(vec3(0.62, 0.66, 0.8), vec3(1.0), smoothstep(0.3, 0.7, ATTENUATION) * lifted);
	} else {
		lamplit(LIGHT_COLOR, ATTENUATION * 0.8 / PI, DIFFUSE_LIGHT);
	}
}
