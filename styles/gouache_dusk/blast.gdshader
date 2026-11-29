// A puff of a green blast as Gouache dusk paints it: an opaque dab on a quad that faces the camera and lives out
// its whole life here, written once by scripts/blasts.gd exactly as shaders/blast.gdshader's header says. Nothing
// is blended: the flash is a pale star, fire a ball of three flat tones that cool outward into fume, smoke a
// dusky dab the low sun rims on its side, the haze a pale pool lying on the ground, and each breaks up like dry
// brush as it goes. The brushwork is laid in the puff and turns with it.
shader_type spatial;
render_mode unshaded, cull_disabled, skip_vertex_transform, shadows_disabled, fog_disabled;

const int FLASH = 0;
const int FIRE = 1;
const int SMOKE = 2;
const int HAZE = 3;
const int SPARK = 4;
const int WISP = 5;

uniform float now = 0.0;
uniform sampler2D brush : repeat_enable, filter_linear_mipmap;
uniform vec3 hot : source_color = vec3(0.95, 1.0, 0.74);
uniform vec3 flame : source_color = vec3(0.46, 0.92, 0.30);
uniform vec3 ember : source_color = vec3(0.10, 0.54, 0.32);
uniform vec3 fume : source_color = vec3(0.22, 0.26, 0.46);
uniform vec3 soot : source_color = vec3(0.13, 0.15, 0.33);
uniform vec3 pool : source_color = vec3(0.34, 0.68, 0.46);
uniform vec3 rim : source_color = vec3(1.0, 0.62, 0.30);
// Where the sun stands, for the side of a puff it rims.
uniform vec3 sun = vec3(0.0, 0.2, 1.0);

varying float life;
varying flat int kind;
varying flat float seed;
varying float height;
varying flat vec2 sunward;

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
	vec2 corner = VERTEX.xy * size * (kind == WISP ? 0.35 : kind == SMOKE ? 0.34 : kind == HAZE ? 0.55 : 0.52);
	corner = kind == HAZE ? corner * vec2(1.0, 0.4)
		: vec2(corner.x * cos(roll) - corner.y * sin(roll), corner.x * sin(roll) + corner.y * cos(roll));
	vec3 world = centre + (INV_VIEW_MATRIX * vec4(corner, 0.0, 0.0)).xyz;
	height = dot(world, ground) - COLOR.a;
	VERTEX = (VIEW_MATRIX * vec4(world, 1.0)).xyz;
	vec2 side = (VIEW_MATRIX * vec4(sun, 0.0)).xy;
	side = length(side) > 0.001 ? normalize(side) : vec2(0.0, 1.0);
	sunward = kind == HAZE ? side : vec2(side.x * cos(roll) + side.y * sin(roll), side.y * cos(roll) - side.x * sin(roll));
}

void fragment() {
	vec2 at = (UV - 0.5) * 2.0;
	at.y = -at.y;
	float far = length(at);
	float round_ = atan(at.y, at.x);
	vec3 paint = texture(brush, at * 0.3 + vec2(seed * 3.1, seed * 5.7)).rgb;
	float tooth = texture(brush, at * 1.3 - vec2(seed * 7.3, seed * 1.9)).g;
	float edge = 0.8 + 0.07 * sin(round_ * 5.0 + seed * 40.0) + (paint.b - 0.5) * 0.3;
	float dry = 0.0;
	vec3 col;
	if (kind == FLASH) {
		edge = (0.3 + 0.7 * pow(abs(sin(round_ * 3.5 + seed * 6.0)), 5.0)) * (1.0 - life * 0.6);
		col = mix(hot, flame, step(0.42 * (1.0 - life), far));
	} else if (kind == FIRE) {
		float cools = far * 0.9 + life * 1.1 + (paint.b - 0.5) * 0.5;
		col = cools < 0.5 ? hot : cools < 0.95 ? flame : cools < 1.35 ? ember : fume;
		edge *= 1.0 - smoothstep(0.7, 1.0, life);
		dry = smoothstep(0.55, 1.0, life) * 0.7;
	} else if (kind == SMOKE || kind == WISP) {
		float lit = dot(at, sunward) + (paint.r - 0.5) * 0.3;
		col = mix(soot, fume, step(-0.1, lit + at.y * 0.3));
		col = mix(col, rim, step(edge - 0.11, far) * step(0.45, lit));
		col = mix(col, ember, (1.0 - smoothstep(0.0, 0.12, life)) * step(far, 0.5));
		edge *= 1.0 - 0.5 * smoothstep(0.6, 1.0, life);
		dry = smoothstep(kind == SMOKE ? 0.35 : 0.2, 1.0, life);
	} else if (kind == HAZE) {
		col = mix(pool, mix(pool, ember, 0.45), step(0.5 + (paint.r - 0.5) * 0.3, far));
		edge *= smoothstep(0.0, 0.05, life);
		dry = smoothstep(0.12, 0.9, life);
	} else {
		edge = 0.7;
		col = mix(hot, flame, life);
	}
	// whole dabs go first, the tooth only frays their edges: tooth alone is a stipple from any distance
	if (far > edge || mix(paint.r, tooth, 0.12) < dry * 0.9 - 0.05 ||(kind != FLASH && kind != SPARK && kind != WISP && height < 0.0)) {
		discard;
	}
	ALBEDO = col;
}
