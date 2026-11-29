shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, skip_vertex_transform, shadows_disabled, fog_disabled;
// A puff of a green alchemical blast as the engraver cuts it, drawn on the finished print: scripts/blasts.gd
// writes each puff once, as shaders/blast.gdshader's header says, and it lives its life here. Nothing fades in
// a print, so every puff is a cut shape in its own outline that grows, is eaten away in holes and is gone:
// the flash a star with a bare heart, green points and rays; a ball of fire a lobed globe washed green, ruled
// round like a thing in the round, whose wash leaves it and whose lines swell as it cools to soot; smoke the
// same globes bare; a spark a blot. The haze that lies on the ground is left out: a print has no mist.
#include "ink.gdshaderinc"
#include "sheet.gdshaderinc"

const int FLASH = 0;
const int FIRE = 1;
const int SMOKE = 2;
const int HAZE = 3;
const int SPARK = 4;
const int WISP = 5;
const float TURN = 6.2832;

uniform float now = 0.0;
uniform sampler2D billows : repeat_enable, filter_linear_mipmap;

varying float life;
varying flat int kind;
varying flat float seed;
varying float height;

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
	float roll = seed * TURN + COLOR.b * age * 0.5;
	vec2 corner = VERTEX.xy * size;
	corner = kind == HAZE ? corner * vec2(1.0, 0.5)
		: vec2(corner.x * cos(roll) - corner.y * sin(roll), corner.x * sin(roll) + corner.y * cos(roll));
	vec3 world = centre + (INV_VIEW_MATRIX * vec4(corner, 0.0, 0.0)).xyz;
	height = dot(world, ground) - COLOR.a;
	VERTEX = (VIEW_MATRIX * vec4(world, 1.0)).xyz;
}

// An outline `wide` pixels broad where `gap` passes nought.
float outline(float gap, float wide) {
	return 1.0 - smoothstep(wide * 0.5, wide * 0.5 + 1.0, abs(gap) / max(fwidth(gap), 0.000001));
}

void fragment() {
	vec2 at = (UV - 0.5) * 2.0;
	float r = length(at);
	float a = atan(at.y, at.x);
	float ink = 0.0;
	float cover = 0.0;
	float wash = 0.0;
	float eaten = texture(billows, at * 0.35 + vec2(seed * 3.1, seed * 5.7)).r;
	if (kind == FLASH) {
		float point = a * 9.0 / TURN + seed;
		float star = mix(0.30, 0.50 + 0.48 * hash2(vec2(floor(point), seed * 17.0)), pow(1.0 - abs(fract(point) - 0.5) * 2.0, 1.6));
		cover = step(r, star);
		wash = step(star * 0.42, r);
		ink = max(outline(r - star, 2.2), outline(r - star * 0.42, 1.0) * cover);
		float beam = a * 37.0 / TURN + seed * 3.0;
		float reach = 0.55 + 0.45 * hash2(vec2(floor(beam), 5.0));
		float across = (abs(fract(beam) - 0.5) * TURN / 37.0) * r / max(fwidth(r), 0.000001);
		float rays = (1.0 - smoothstep(0.5, 1.5, across)) * step(star + 0.07, r) * step(r, reach)
			* step(0.4, hash2(vec2(floor(beam), 9.0)));
		ink = max(ink, rays);
		cover = max(cover, rays);
	} else if (kind == FIRE || kind == SMOKE || kind == WISP) {
		float gone = kind == FIRE ? smoothstep(0.72, 1.0, life) : smoothstep(0.35, 1.0, life);
		float rim = (0.70 + 0.22 * abs(sin(a * 2.5 + seed * 20.0)) + 0.05 * sin(a * 7.0 + seed * 5.0)) * smoothstep(0.0, 0.06, life);
		cover = step(r, rim) * step(gone * 0.9, eaten + 0.25 * (1.0 - gone));
		float cool = kind == FIRE ? smoothstep(0.2, 0.8, life) - 0.3 : -0.1;
		wash = kind == FIRE ? 1.0 - smoothstep(0.3, 0.75, life) : (kind == WISP ? 0.6 * (1.0 - life) : 0.0);
		float shade = clamp(length(at - vec2(-0.28, 0.32) * rim) / rim * 0.72 - 0.16 + cool * 0.6, 0.0, 0.95);
		float rings = ruled(length(at - vec2(0.36, -0.42)) * 30.0, 5.0);
		float spokes = ruled(atan(at.y + 0.42, at.x - 0.36) * 24.0, 6.0);
		ink = max(cut(rings, min(shade * 1.15 - 0.2, 0.9)), cut(spokes, min((shade - 0.7) * 1.5, 0.5)));
		ink = max(ink, outline(r - rim, kind == WISP ? 1.2 : 2.0)) * cover;
		ink = max(ink, outline(eaten + 0.25 * (1.0 - gone) - gone * 0.9, 1.0) * cover * step(0.01, gone));
	} else if (kind == SPARK) {
		ink = step(r, 0.5 * (1.0 - life * life));
		cover = ink;
	}
	if (height < 0.0 || cover < 0.004) {
		discard;
	}
	ALBEDO = mix(sheet(FRAGCOORD.xy, SCREEN_UV) * mix(vec3(1.0), WASH, wash), black(FRAGCOORD.xy), ink);
	ALPHA = cover;
}
