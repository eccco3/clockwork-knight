// A puff of a green blast as Folio draws it, on a quad that faces the camera and lives out its whole life here,
// written once by scripts/blasts.gd exactly as shaders/blast.gdshader's header says. Nothing is blended, so the
// lens inks round every puff: the flash is a pale star, fire a scalloped ball that cools from a pale core through
// green into cream smoke, smoke cream puffs shaded blue-grey and hatched on the side from the sun as if each were
// round, the haze a hatched pool of pale mist lying flat on the ground inside a broken line, and sparks short
// strokes along the way they fly. Each puff
// wears away into lumps as it dies. Its strokes are laid in metres across the puff and turn with it.
shader_type spatial;
render_mode unshaded, cull_disabled, skip_vertex_transform, shadows_disabled, fog_disabled;

#include "res://styles/folio/ink.gdshaderinc"

const int FLASH = 0;
const int FIRE = 1;
const int SMOKE = 2;
const int HAZE = 3;
const int SPARK = 4;
const int WISP = 5;

uniform float now = 0.0;
uniform vec3 hot : source_color = vec3(0.97, 0.98, 0.80);
uniform vec3 flame : source_color = vec3(0.62, 0.85, 0.40);
uniform vec3 ember : source_color = vec3(0.27, 0.55, 0.36);
uniform vec3 fume : source_color = vec3(0.91, 0.90, 0.81);
uniform vec3 pool : source_color = vec3(0.78, 0.86, 0.68);
uniform vec3 mist : source_color = vec3(0.42, 0.62, 0.44);

varying float life;
varying flat int kind;
varying flat float seed;
varying flat float wide;
varying float height;
varying flat vec3 sunward;

float hash12(vec2 p) {
	vec3 q = fract(vec3(p.xyx) * 0.1031);
	q += dot(q, q.yzx + 33.33);
	return fract((q.x + q.y) * q.z);
}

float noise2(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash12(i), hash12(i + vec2(1, 0)), f.x), mix(hash12(i + vec2(0, 1)), hash12(i + vec2(1, 1)), f.x), f.y);
}

void vertex() {
	float age = now - INSTANCE_CUSTOM.x;
	life = age / INSTANCE_CUSTOM.y;
	kind = int(INSTANCE_CUSTOM.z + 0.5);
	seed = INSTANCE_CUSTOM.w;
	vec3 velocity = MODEL_MATRIX[0].xyz;
	vec3 grows = MODEL_MATRIX[1].xyz;
	vec3 ground = MODEL_MATRIX[2].xyz;
	float coast = COLOR.g > 0.0 ? (1.0 - exp(-COLOR.g * age)) / COLOR.g : age;
	vec3 centre = MODEL_MATRIX[3].xyz + velocity * coast + vec3(0.0, 0.5 * COLOR.r * age * age, 0.0);
	float size = life < 0.0 || life >= 1.0 ? 0.0 : mix(grows.x, grows.y, 1.0 - pow(1.0 - life, grows.z));
	float roll = seed * 6.2832 + COLOR.b * age;
	vec2 corner = VERTEX.xy * size * (kind == WISP ? 0.4 : kind == SMOKE ? 0.4 : kind == HAZE ? 0.4 : 0.56);
	vec2 turn = vec2(cos(roll), sin(roll));
	if (kind == SPARK) {
		vec3 now_flying = velocity * exp(-COLOR.g * age) + vec3(0.0, COLOR.r * age, 0.0);
		vec2 seen = (VIEW_MATRIX * vec4(now_flying, 0.0)).xy;
		turn = length(seen) > 0.001 ? normalize(seen) : vec2(1.0, 0.0);
		corner = VERTEX.xy * vec2(size * 3.5, size * 0.3);
	}
	corner = vec2(corner.x * turn.x - corner.y * turn.y, corner.x * turn.y + corner.y * turn.x);
	wide = size;
	vec3 world = centre + (INV_VIEW_MATRIX * vec4(corner, 0.0, 0.0)).xyz;
	if (kind == HAZE) {
		// the haze lies on the ground, flat, with the ground's own facing, so the lens draws no line round it; small
		// enough that the hill's curve lifts its edge no more than it is raised
		vec3 n = normalize(ground);
		vec3 across = normalize(cross(n, abs(n.x) < 0.9 ? vec3(1.0, 0.0, 0.0) : vec3(0.0, 0.0, 1.0)));
		world = centre - n * (dot(centre, n) - COLOR.a - 0.03) + across * corner.x + cross(n, across) * corner.y;
		NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
	}
	height = dot(world, ground) - COLOR.a;
	VERTEX = (VIEW_MATRIX * vec4(world, 1.0)).xyz;
	vec3 s = normalize((VIEW_MATRIX * vec4(sun_way, 0.0)).xyz);
	sunward = vec3(s.x * turn.x + s.y * turn.y, s.y * turn.x - s.x * turn.y, s.z);
}

void fragment() {
	vec2 at = (UV - 0.5) * 2.0;
	at.y = -at.y;
	float far = length(at);
	float round_ = atan(at.y, at.x);
	float lumps = noise2(at * 2.6 + seed * 31.0) * 0.7 + noise2(at * 6.0 - seed * 17.0) * 0.3;
	float edge = 0.84 + 0.1 * cos(round_ * (5.0 + floor(seed * 3.0)) + seed * 40.0);
	float worn = 0.0;
	bool shaded = false;
	vec3 col;
	if (kind == FLASH) {
		edge = (0.28 + 0.72 * pow(abs(cos(round_ * 3.5 + seed * 6.0)), 7.0)) * (1.0 - life * 0.5);
		col = mix(hot, flame, step(0.36 * (1.0 - life), far));
	} else if (kind == FIRE) {
		float cools = far * 0.75 + life * 1.15 + (lumps - 0.5) * 0.4;
		col = cools < 0.45 ? hot : cools < 0.95 ? flame : cools < 1.35 ? ember : fume;
		shaded = cools >= 0.95;
		edge *= 1.0 - 0.45 * smoothstep(0.7, 1.0, life);
		worn = smoothstep(0.6, 1.0, life);
	} else if (kind == SMOKE || kind == WISP) {
		col = life < 0.08 && far < 0.5 ? ember : fume;
		shaded = true;
		edge *= 1.0 - 0.35 * smoothstep(0.6, 1.0, life);
		worn = smoothstep(kind == SMOKE ? 0.45 : 0.25, 1.0, life);
	} else if (kind == HAZE) {
		edge = (0.8 + 0.12 * noise2(vec2(round_ * 1.5, seed * 9.0))) * smoothstep(0.0, 0.05, life);
		worn = smoothstep(0.2, 0.95, life);
		float rim = step(edge - 1.3 * fwidth(far), far) * step(0.45, fract(round_ * 2.2 + seed * 7.0));
		col = mix(mix(pool, mist, inked(0.5, pen(at * wide * 0.4, 0.6, VIEWPORT_SIZE))), ink, 0.7 * rim);
	} else {
		edge = 1.0;
		col = hot;
	}
	if (far > edge || lumps < worn * 0.95 - 0.05 || (kind != FLASH && kind != SPARK && kind != WISP && height < 0.0)) {
		discard;
	}
	if (shaded) {
		vec2 flat_ = at / edge;
		vec3 round_n = vec3(flat_, sqrt(max(1.0 - dot(flat_, flat_), 0.0)));
		float lit = dot(round_n, sunward);
		float tone = smoothstep(terminator - soft, terminator + soft, lit);
		float hatch = inked(smoothstep(terminator + soft, terminator - 0.65, lit), pen(at * wide * 0.5, 0.0, VIEWPORT_SIZE));
		col = mix(mix(col * shade, col, tone), ink, hatch);
	}
	ALBEDO = col;
	ROUGHNESS = kind == HAZE ? 0.03 : 0.5;
}
