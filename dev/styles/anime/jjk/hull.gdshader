// The outline: the figure's shell pushed out along its normals and seen from inside, as wide on screen as `px`
// pixels at REACH metres, heavier nearer and never under THIN pixels, times the weight in each point's alpha; it
// swells on the side turned from the moon and thins on the lit side, as a brush line does. It is part of the
// figure, so it holds still on it; parts that overlap draw each other's interior lines.
shader_type spatial;
render_mode unshaded, cull_front, shadows_disabled, fog_disabled;

const float REACH = 5.0;
const float THIN = 1.0;
const float THICK = 0.012;

uniform float px = 2.4;
uniform vec3 moon = vec3(0.4, 0.7, 0.6);
uniform vec3 ink : source_color = vec3(0.016, 0.012, 0.035);
instance uniform float ash : instance_index(1) = 0.0;

varying vec3 place_m;

float hash(vec3 p) {
	p = fract(p * 0.3183099 + 0.1);
	p *= 17.0;
	return fract(p.x * p.y * p.z * (p.x + p.y + p.z));
}

float flakes(vec3 p) {
	vec3 i = floor(p);
	vec3 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(hash(i), hash(i + vec3(1, 0, 0)), f.x), mix(hash(i + vec3(0, 1, 0)), hash(i + vec3(1, 1, 0)), f.x), f.y),
		mix(mix(hash(i + vec3(0, 0, 1)), hash(i + vec3(1, 0, 1)), f.x), mix(hash(i + vec3(0, 1, 1)), hash(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}

void vertex() {
	place_m = VERTEX;
	float far = -(MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).z;
	float metre = max(far, 0.05) * 2.0 / (abs(PROJECTION_MATRIX[1][1]) * VIEWPORT_SIZE.y);
	float lit = dot(normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz), moon);
	float wide = clamp(px * pow(REACH / max(far, 0.2), 0.45) * (1.15 - 0.4 * lit), THIN, 6.5) * metre;
	VERTEX += NORMAL * min(wide, THICK) * COLOR.a;
}

void fragment() {
	if (ash > 0.0 && flakes(place_m * 26.0) * 0.6 + flakes(place_m * 7.0) * 0.4 + place_m.y * 0.25 < ash * 1.6 - 0.2) {
		discard;
	}
	ALBEDO = ink;
}
