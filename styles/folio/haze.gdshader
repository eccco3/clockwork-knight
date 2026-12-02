// The haze a green blast leaves, as Folio draws it: a hatched pool of pale mist inked round, painted on the ground
// itself, so that it lies over a crest or in a hollow as the ground does, and wearing away into lumps as it dies.
// Being heavy, it neither climbs nor sinks more than SLAB metres from the plane its blast burst on, and its line
// follows where it stops. It is the pass after styles/folio/blast.gdshader over the same puffs, which
// scripts/blasts.gd writes as shaders/blast.gdshader's header says, each on the box the style gives them, and draws
// the haze's alone: each as the box round its pool and that slab, by its far faces and only where something lies
// nearer than they do, so that the ground beyond costs nothing. Every pixel finds what it shows from the depth the
// view leaves, and only the ground, its roughness 0.03, takes the paint.
shader_type spatial;
render_mode unshaded, depth_test_inverted, depth_draw_never, cull_front, skip_vertex_transform, shadows_disabled, fog_disabled;

#include "res://styles/folio/ink.gdshaderinc"

const int HAZE = 3;
const float SLAB = 1.0;
// The ink round a pool, in pixels at 1080 lines, thickened here and there to twice that by a broken line.
const float LINE = 1.3;
// The most a pool's coordinates may change across a pixel, as a share of its half width.
const float BLUR = 0.2;

uniform float now = 0.0;
uniform vec3 pool : source_color = vec3(0.78, 0.86, 0.68);
uniform vec3 mist : source_color = vec3(0.42, 0.62, 0.44);
uniform sampler2D depth_tex : hint_depth_texture, filter_nearest, repeat_disable;
uniform sampler2D normal_tex : hint_normal_roughness_texture, filter_nearest, repeat_disable;

varying flat float life;
varying flat float seed;
// The pool's middle, on its plane; its half width, where `at` is 1; the ground's normal; and its way across: all
// as the eye sees them.
varying flat vec3 middle;
varying flat float reach;
varying flat vec3 up;
varying flat vec3 across;

float hash12(vec2 p) {
	vec3 q = fract(vec3(p.xyx) * 0.1031);
	q += dot(q, q.yzx + 33.33);
	return fract((q.x + q.y) * q.z);
}

// Smooth noise at `p`, and how fast it changes there.
vec3 noise2(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	vec2 u = f * f * (3.0 - 2.0 * f);
	float a = hash12(i);
	float b = hash12(i + vec2(1, 0));
	float c = hash12(i + vec2(0, 1));
	float k = a - b - c + hash12(i + vec2(1, 1));
	return vec3(a + (b - a) * u.x + (c - a) * u.y + k * u.x * u.y, 6.0 * f * (1.0 - f) * (vec2(b - a, c - a) + k * u.yx));
}

void vertex() {
	float age = now - INSTANCE_CUSTOM.x;
	life = age / INSTANCE_CUSTOM.y;
	seed = INSTANCE_CUSTOM.w;
	vec3 grows = MODEL_MATRIX[1].xyz;
	float coast = COLOR.g > 0.0 ? (1.0 - exp(-COLOR.g * age)) / COLOR.g : age;
	vec3 centre = MODEL_MATRIX[3].xyz + MODEL_MATRIX[0].xyz * coast + vec3(0.0, 0.5 * COLOR.r * age * age, 0.0);
	bool shown = int(INSTANCE_CUSTOM.z + 0.5) == HAZE && life >= 0.0 && life < 1.0;
	reach = shown ? 0.2 * mix(grows.x, grows.y, 1.0 - pow(1.0 - life, grows.z)) : 0.0;
	up = normalize(MODEL_MATRIX[2].xyz);
	middle = centre - up * (dot(centre, up) - COLOR.a);
	vec3 side = normalize(cross(up, abs(up.x) < 0.9 ? vec3(1.0, 0.0, 0.0) : vec3(0.0, 0.0, 1.0)));
	float roll = seed * 6.2832 + COLOR.b * age;
	across = side * cos(roll) + cross(up, side) * sin(roll);
	vec3 box = shown ? VERTEX * vec3(2.0 * reach, 2.0 * SLAB, 2.0 * reach) : vec3(0.0);
	VERTEX = (VIEW_MATRIX * vec4(middle + across * box.x + up * box.y + cross(across, up) * box.z, 1.0)).xyz;
	// the frame, as the eye sees it
	middle = (VIEW_MATRIX * vec4(middle, 1.0)).xyz;
	up = mat3(VIEW_MATRIX) * up;
	across = mat3(VIEW_MATRIX) * across;
}

void fragment() {
	float raw = texture(depth_tex, SCREEN_UV).r;
	vec4 seen = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, raw, 1.0);
	vec3 there = seen.xyz / seen.w - middle;
	vec2 at = vec2(dot(there, across), dot(there, cross(up, across))) / reach;
	float high = abs(dot(there, up));
	// how they change across a pixel, taken before any pixel is discarded, and no faster than a step to something
	// standing in the pool would make them
	vec2 dx = dFdx(at);
	vec2 dy = dFdy(at);
	dx *= min(1.0, BLUR / max(length(dx), 1e-6));
	dy *= min(1.0, BLUR / max(length(dy), 1e-6));
	float steep = max(min(fwidth(high), BLUR * reach), 1e-6);
	float far = length(at);
	if (far > 1.0 || raw <= 0.0 || high > SLAB || texture(normal_tex, SCREEN_UV).w > 0.2) {
		discard;
	}
	// how many pixels in from where the pool stops this one lies: its edge, the holes it wears and the slab
	float round_ = atan(at.y, at.x);
	float edge = (0.8 + 0.12 * noise2(vec2(round_ * 1.5, seed * 9.0)).x) * smoothstep(0.0, 0.05, life);
	float in_edge = (edge - far) * far / max(abs(dot(at, dx)) + abs(dot(at, dy)), 1e-6);
	float in_slab = (SLAB - high) / steep;
	float worn = smoothstep(0.2, 0.95, life) * 0.95 - 0.05;
	float in_worn = 1e6;
	if (worn > 0.0) {
		vec3 lumps = noise2(at * 2.6 + seed * 31.0) * vec3(0.7, 1.82, 1.82) + noise2(at * 6.0 - seed * 17.0) * vec3(0.3, 1.8, 1.8);
		in_worn = (lumps.x - worn) / max(abs(dot(lumps.yz, dx)) + abs(dot(lumps.yz, dy)), 1e-6);
	}
	float inside = min(in_edge, min(in_slab, in_worn));
	if (inside < 0.0) {
		discard;
	}
	float to_px = 1080.0 / VIEWPORT_SIZE.y;
	float line = max(clamp(LINE + 0.5 - inside * to_px, 0.0, 1.0),
		0.7 * step(min(in_edge, in_slab) * to_px, 2.0 * LINE) * step(0.45, fract(round_ * 2.2 + seed * 7.0)));
	// half dark, which only the pen's first set of strokes reaches
	float hatch = inked(0.5, vec4(stroke_set(at * reach * 2.0, dx * reach * 2.0, dy * reach * 2.0, slant + 0.6, 0.0, to_px), 0.0, 0.0));
	ALBEDO = mix(mix(pool, mist, hatch), ink, line);
}
