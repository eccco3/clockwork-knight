// Pulp's inks, shared by everything it lights: paint printed in three tones under a low sun, full, half and solid
// spot black, with a hot orange rim down the dark side, and a blast's lamp as one flat flash of its green. `print`
// is the style's noise, laid by each shader in its own space, never over the screen, so nothing slides as the view
// moves: its red wanders slowly, its green is the paper's tooth, its blue broad blotches.

uniform sampler2D print : repeat_enable, filter_linear_mipmap;
uniform vec3 ink : source_color = vec3(0.043, 0.039, 0.063);
// What paint in full light and in half light is multiplied by; in shade it is ink.
uniform vec3 full : source_color = vec3(1.0, 0.96, 0.88);
uniform vec3 half_light : source_color = vec3(0.70, 0.62, 0.70);
// Where half light and full light begin, by how squarely a surface faces the sun (-1 to 1).
uniform float to_half = -0.02;
uniform float to_full = 0.36;
uniform vec3 rim : source_color = vec3(1.0, 0.54, 0.16);
uniform float rim_at = 0.6;
uniform vec3 flash : source_color = vec3(0.62, 1.0, 0.34);
// How strongly a lamp must light a surface to flash it.
uniform float flash_at = 1.1;

// Set by each fragment(): how far one pixel turns its surface, which keeps the borders of tones a pixel wide, and
// how far its own noise nudges them.
varying float blur;
varying float nudge;

// How much of a surface facing the sun by `facing` and lit by `shadowed` (0 wholly in shadow) stands out of the
// ink, and how much of that is in full light.
vec2 lit(float facing, float shadowed, float to_h, float to_f) {
	float k = mix(-1.0, facing, smoothstep(0.38, 0.62, shadowed)) + nudge;
	float b = max(blur, 0.004);
	return vec2(smoothstep(to_h - b, to_h + b, k), smoothstep(to_f - b, to_f + b, k));
}

// The tone paint takes, for DIFFUSE_LIGHT, given lit().
vec3 toned(vec2 tone) {
	return mix(half_light, full, tone.y) * tone.x;
}

// A lamp's light as one flat step: whatever stands close in a blast is flashed in its green.
vec3 flashed(vec3 colour, float reaches) {
	vec3 light = colour * reaches;
	float much = max(light.r, max(light.g, light.b));
	return much > 0.0001 ? flash * smoothstep(flash_at, flash_at * 1.15, much) * 0.8 : vec3(0.0);
}

// The weight of the ink lines round a surface, 0 to 1, as it goes out in the roughness for styles/pulp/lines.gdshader;
// none at all is kept for the haze's dots, which the lens never inks.
float weighed(float weight) {
	return clamp(weight, 0.02, 1.0);
}

float hash2(vec2 p) {
	vec3 q = fract(vec3(p.xyx) * 0.1031);
	q += dot(q, q.yzx + 33.33);
	return fract((q.x + q.y) * q.z);
}
