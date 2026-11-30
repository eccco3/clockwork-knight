// A puff of a blast as the show's effects animators draw one: a flash with a ring that races out, balls of fire
// painted in hard bands of white, orange and red that char into heavy brown-black smoke, lit on the sun's side
// and eaten away at the edge as it thins, dust that lies low, and sparks drawn as streaks. Every shape is opaque
// and cut hard, and the drawings change only `drawings` times a second. The puff's instance is laid out as
// shaders/blast.gdshader's, which scripts/blasts.gd writes.
shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, skip_vertex_transform, shadows_disabled, fog_disabled;

#include "res://dev/styles/anime/csm/haze.gdshaderinc"

const int FLASH = 0;
const int FIRE = 1;
const int SMOKE = 2;
const int HAZE = 3;
const int SPARK = 4;
const int WISP = 5;

uniform float now = 0.0;
uniform sampler2D billows : repeat_enable, filter_linear_mipmap;
uniform float drawings = 12.0;
uniform vec3 white_hot : source_color = vec3(1.0, 0.97, 0.84);
uniform vec3 flame : source_color = vec3(1.0, 0.6, 0.16);
uniform vec3 ember : source_color = vec3(0.8, 0.2, 0.07);
uniform vec3 soot : source_color = vec3(0.1, 0.075, 0.065);
uniform vec3 smoke_lit : source_color = vec3(0.4, 0.33, 0.28);
uniform vec3 dust : source_color = vec3(0.66, 0.61, 0.52);
uniform vec3 dust_shade : source_color = vec3(0.47, 0.44, 0.4);
uniform vec3 fume : source_color = vec3(0.56, 0.55, 0.53);
uniform vec3 edge_ink : source_color = vec3(0.05, 0.035, 0.03);
uniform float glare = 2.4;
// Toward the sun, in the world.
uniform vec3 sun_way = vec3(0.0, 0.8, 0.6);

varying float life;
varying flat int kind;
varying flat float seed;
varying float height;
varying float veil;
varying vec2 local;
varying flat vec3 sun_here;

void vertex() {
	float age = floor(now * drawings) / drawings - INSTANCE_CUSTOM.x;
	life = age / INSTANCE_CUSTOM.y;
	kind = int(INSTANCE_CUSTOM.z + 0.5);
	seed = INSTANCE_CUSTOM.w;
	vec3 velocity = MODEL_MATRIX[0].xyz;
	vec3 grows = MODEL_MATRIX[1].xyz;
	vec3 ground = MODEL_MATRIX[2].xyz;
	float coast = COLOR.g > 0.0 ? (1.0 - exp(-COLOR.g * age)) / COLOR.g : age;
	vec3 centre = MODEL_MATRIX[3].xyz + velocity * coast + vec3(0.0, 0.5 * COLOR.r * age * age, 0.0);
	float size = life < 0.0 || life >= 1.0 ? 0.0 : mix(grows.x, grows.y, 1.0 - pow(1.0 - life, grows.z));
	local = VERTEX.xy * 2.0;
	vec2 corner;
	float roll = seed * 6.2832 + COLOR.b * age;
	if (kind == SPARK) {
		// a streak along the way it flies now, as long as it is fast
		vec3 going = velocity * exp(-COLOR.g * age) + vec3(0.0, COLOR.r * age, 0.0);
		vec2 way = (VIEW_MATRIX * vec4(going, 0.0)).xy;
		way = length(way) > 1e-4 ? normalize(way) : vec2(1.0, 0.0);
		float streak = clamp(length(going) * 0.05, 0.6, 3.0);
		corner = way * VERTEX.x * size * streak * 4.0 + vec2(-way.y, way.x) * VERTEX.y * size * 0.35;
		roll = 0.0;
	} else if (kind == HAZE) {
		corner = VERTEX.xy * size * vec2(1.0, 0.5);
		roll = 0.0;
	} else {
		corner = VERTEX.xy * size;
		corner = vec2(corner.x * cos(roll) - corner.y * sin(roll), corner.x * sin(roll) + corner.y * cos(roll));
	}
	vec3 sun = (VIEW_MATRIX * vec4(normalize(sun_way), 0.0)).xyz;
	sun_here = vec3(sun.x * cos(roll) + sun.y * sin(roll), -sun.x * sin(roll) + sun.y * cos(roll), sun.z);
	vec3 world = centre + (INV_VIEW_MATRIX * vec4(corner, 0.0, 0.0)).xyz;
	height = dot(world, ground) - COLOR.a;
	VERTEX = (VIEW_MATRIX * vec4(world, 1.0)).xyz;
	veil = hazed(length(VERTEX));
}

// Coverage of where `d` is above zero, cut hard over a pixel.
float cut(float d) {
	return clamp(d / max(fwidth(d), 1e-5) + 0.5, 0.0, 1.0);
}

void fragment() {
	float r = length(local);
	vec2 own = vec2(seed * 3.1, seed * 5.7);
	float broad = texture(billows, local * 0.3 + own + vec2(0.0, life * 0.08)).r;
	float fine = texture(billows, local * 0.85 - own).r;
	float n = broad * 0.7 + fine * 0.3;
	// a ball's lumpy body, deepest at its middle; the ground cuts it
	float shape = (1.0 - r) + (n - 0.5) * 0.75;
	float ground = cut(height);
	vec3 light = vec3(0.0);
	float cover = 0.0;
	if (kind == FLASH) {
		float star = cut(0.55 * (1.0 - life) - r - (fine - 0.5) * 0.5);
		float ring = cut(0.028 - abs(r - (0.35 + 0.6 * life))) * (1.0 - step(0.6, life));
		light = white_hot * glare * mix(1.2, 3.0, star) * max(star, ring);
		cover = max(star, ring);
	} else if (kind == FIRE) {
		float body = cut(shape - 0.2 - life * 0.55) * ground;
		float heat = shape * 1.35 - life * 1.5 + (fine - 0.5) * 0.25;
		vec3 c = heat > 0.8 ? white_hot * glare * 1.6 : heat > 0.5 ? flame * glare : heat > 0.22 ? ember * glare * 0.8
			: (dot(vec3(local, sqrt(max(1.0 - r * r, 0.0))), sun_here) > 0.25 ? smoke_lit : soot);
		float rim = cut(shape - 0.2 - life * 0.55 - 0.06);
		light = mix(heat > 0.22 ? c : edge_ink, c, rim) * body;
		cover = body;
	} else if (kind == SMOKE || kind == WISP) {
		float threshold = 0.16 + smoothstep(0.35, 1.0, life) * 0.75;
		float body = cut(shape - threshold) * (kind == SMOKE ? ground : 1.0);
		vec3 dir = vec3(local, sqrt(max(1.0 - r * r, 0.0)));
		bool sunny = dot(dir, sun_here) + (broad - 0.5) * 0.5 > 0.2;
		vec3 c = kind == SMOKE ? (sunny ? smoke_lit : soot) : (sunny ? fume : fume * 0.72);
		// a glow of the fire still on it, early on
		c = life < 0.12 && kind == SMOKE ? mix(c, ember * glare * 0.7, cut(0.6 - r - (n - 0.5))) : c;
		float rim = cut(shape - threshold - 0.05);
		light = mix(kind == SMOKE ? edge_ink : c * 0.6, c, rim) * body;
		cover = body;
	} else if (kind == HAZE) {
		float body = cut(shape - 0.25 - smoothstep(0.15, 0.8, life) * 0.8) * ground;
		vec3 dir = vec3(local, sqrt(max(1.0 - r * r, 0.0)));
		light = (dot(dir, sun_here) + (broad - 0.5) * 0.4 > 0.15 ? dust : dust_shade) * body;
		cover = body;
	} else {
		float body = cut(0.32 - abs(local.y) - max(-local.x, 0.0) * 0.3) * cut(1.0 - abs(local.x));
		light = mix(flame, white_hot, cut(0.12 - abs(local.y))) * glare * 2.0 * body;
		cover = body;
	}
	ALBEDO = mix(light, haze * cover, veil);
	ALPHA = cover;
}
