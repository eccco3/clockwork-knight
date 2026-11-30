// A puff of a green blast as Pulp prints it: an opaque shape on a quad that faces the camera and lives out its
// whole life here, written once by scripts/blasts.gd exactly as shaders/blast.gdshader's header says. Nothing is
// blended, and every shape is ringed in ink, as the lens rings it again where it stands before something else.
// The flash is a star of uneven spikes, pale at its heart; fire, balls of flat greens with scalloped rims that
// cool outward and with age into soot; smoke, cream puffs in half light on the side away from the sun, which
// crumble into pieces as they go; the haze, a pool of green dots on the ground, solid at its heart and thinning
// to its rim, through which the ground shows as through any tone, which the lens leaves unringed and which drop
// away one by one as it clears; sparks, pale specks.
shader_type spatial;
render_mode unshaded, cull_disabled, skip_vertex_transform, shadows_disabled, fog_disabled;

const int FLASH = 0;
const int FIRE = 1;
const int SMOKE = 2;
const int HAZE = 3;
const int SPARK = 4;
const int WISP = 5;

uniform float now = 0.0;
uniform sampler2D print : repeat_enable, filter_linear_mipmap;
uniform vec3 ink : source_color = vec3(0.043, 0.039, 0.063);
uniform vec3 hot : source_color = vec3(0.96, 1.0, 0.70);
uniform vec3 flame : source_color = vec3(0.55, 0.96, 0.28);
uniform vec3 ember : source_color = vec3(0.13, 0.62, 0.25);
uniform vec3 soot : source_color = vec3(0.17, 0.23, 0.22);
uniform vec3 puff : source_color = vec3(0.97, 0.92, 0.78);
uniform vec3 puff_shade : source_color = vec3(0.66, 0.58, 0.66);
uniform vec3 pool : source_color = vec3(0.42, 0.82, 0.36);
// Where the sun stands, for the side of a puff it leaves in half light.
uniform vec3 sun = vec3(0.0, 0.2, 1.0);
// Pixels of ink round each shape, at 720 rows to the screen.
uniform float outline = 1.3;
// Metres between the haze's dots, and the fewest and most pixels between them at 720 rows to the screen, so far
// off they spread rather than shrink, and close by they print finer rather than swell.
uniform float dots = 0.13;
uniform vec2 apart = vec2(5.0, 10.0);
// How far past white the flash's heart, the fire's hottest and sparks burn, for the glow to catch.
uniform float bloom = 0.0;

varying float life;
varying flat int kind;
varying flat float seed;
varying float height;
varying flat vec2 sunward;
varying flat vec2 span;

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
	vec2 corner = VERTEX.xy * size * (kind == WISP ? 0.35 : kind == SMOKE ? 0.36 : kind == HAZE ? 0.55 : kind == FLASH ? 0.6 : 0.5);
	float deep = max(-(VIEW_MATRIX * vec4(centre, 1.0)).z, 0.1);
	float pixel = 2.0 * deep / (720.0 * PROJECTION_MATRIX[1][1]);
	span = size * 0.55 * vec2(1.0, 0.4) / clamp(dots, apart.x * pixel, apart.y * pixel);
	corner = kind == HAZE ? corner * vec2(1.0, 0.4)
		: vec2(corner.x * cos(roll) - corner.y * sin(roll), corner.x * sin(roll) + corner.y * cos(roll));
	vec3 world = centre + (INV_VIEW_MATRIX * vec4(corner, 0.0, 0.0)).xyz;
	height = dot(world, ground) - COLOR.a;
	VERTEX = (VIEW_MATRIX * vec4(world, 1.0)).xyz;
	vec2 side = (VIEW_MATRIX * vec4(sun, 0.0)).xy;
	side = length(side) > 0.001 ? normalize(side) : vec2(0.0, 1.0);
	sunward = kind == HAZE ? side : vec2(side.x * cos(roll) + side.y * sin(roll), side.y * cos(roll) - side.x * sin(roll));
}

float hash1(float n) {
	return fract(sin(n * 127.1 + 311.7) * 43758.5453);
}

// The dot of a hexagonal grid one unit apart nearest `p`: a whole number naming it, the same at every pixel it
// covers, and how far `p` lies from it.
vec2 nearest_dot(vec2 p) {
	vec2 r = vec2(1.0, 1.7320508);
	vec2 a = floor(p / r);
	vec2 b = floor(p / r - 0.5);
	vec2 to_a = p - r * (a + 0.5);
	vec2 to_b = p - r * (b + 1.0);
	return dot(to_a, to_a) < dot(to_b, to_b) ? vec2(a.x * 2.0 + a.y * 517.0, length(to_a))
		: vec2(b.x * 2.0 + 1.0 + b.y * 517.0, length(to_b));
}

void fragment() {
	vec2 at = (UV - 0.5) * 2.0;
	at.y = -at.y;
	float far = length(at);
	float round_ = atan(at.y, at.x);
	vec3 noise = texture(print, at * 0.22 + vec2(seed * 3.1, seed * 5.7)).rgb;
	float edge = 0.82 + 0.09 * abs(sin(round_ * 3.5 + seed * 40.0)) + (noise.b - 0.5) * 0.2;
	float crumbles = 0.0;
	bool dotted = true;
	bool burns = false;
	vec3 col;
	if (kind == FLASH) {
		float t = round_ / TAU * 11.0 + seed * 7.0;
		float tip = 1.0 - abs(fract(t) * 2.0 - 1.0);
		float long_ = 0.6 + 0.4 * hash1(mod(floor(t), 11.0) + seed * 13.0);
		edge = mix(0.36, long_, tip * tip * (3.0 - 2.0 * tip)) * (1.0 - life * 0.3);
		burns = far < edge * 0.55;
		col = burns ? hot : flame;
	} else if (kind == FIRE) {
		edge = 0.8 + 0.12 * abs(sin(round_ * 4.5 + seed * 30.0)) + (noise.b - 0.5) * 0.15;
		float cools = far * 0.85 + life * 1.05 + (noise.r - 0.5) * 0.35;
		burns = cools < 0.45;
		col = burns ? hot : cools < 0.9 ? flame : cools < 1.3 ? ember : soot;
		edge *= 1.0 - 0.6 * smoothstep(0.7, 1.0, life);
		crumbles = smoothstep(0.6, 1.0, life) * 0.7;
	} else if (kind == SMOKE || kind == WISP) {
		float lit = dot(at, sunward) + (noise.r - 0.5) * 0.4 + at.y * 0.25;
		col = lit > -0.15 ? puff : puff_shade;
		col = mix(col, ember, (1.0 - smoothstep(0.0, 0.1, life)) * step(far, 0.55));
		edge *= 1.0 - 0.35 * smoothstep(0.6, 1.0, life);
		crumbles = smoothstep(kind == SMOKE ? 0.45 : 0.25, 1.0, life);
	} else if (kind == HAZE) {
		col = far < 0.55 + (noise.r - 0.5) * 0.3 ? pool : mix(pool, ember, 0.5);
		edge *= smoothstep(0.0, 0.05, life);
		float clears = smoothstep(0.2, 0.95, life);
		vec2 near = nearest_dot(at * span);
		float tone = mix(0.62, 0.18, smoothstep(0.15, 1.0, far / max(edge, 0.001))) * (1.0 - 0.3 * clears);
		dotted = near.y < tone && hash1(near.x * 0.013 + seed * 7.0) >= clears;
		ROUGHNESS = 0.0;  // the lens never inks it: styles/pulp/lines.gdshader
	} else {
		edge = 0.7;
		burns = true;
		col = mix(hot, flame, life);
	}
	float wide = outline * VIEWPORT_SIZE.y / 720.0;
	float pixel = fwidth(far);
	float left = mix(noise.r, noise.g, 0.15) - (crumbles * 0.95 - 0.05);
	float left_pixel = fwidth(left);
	if (far > edge || left < 0.0 || !dotted || (kind != FLASH && kind != SPARK && kind != WISP && height < 0.0)) {
		discard;
	}
	float rim = max(step(edge - wide * pixel, far), crumbles > 0.0 ? step(left, wide * left_pixel) : 0.0);
	ALBEDO = kind == SPARK || kind == HAZE ? col : mix(col, ink, rim);
	ALBEDO *= burns && rim < 0.5 ? 1.0 + bloom : 1.0;
}
