// A puff of a blast as the show's effects animators draw cursed energy: opaque, hard-edged cel shapes on a quad
// that faces the camera, written once by scripts/blasts.gd exactly as shaders/blast.gdshader's header says, and
// timed on twos, every shape held for two frames of twenty-four. The flash is a white star crowned with black ink
// spikes; fire is energy in three tones from a white-violet core out to indigo, ringed in black ink, that turns
// to ink and tears apart as it dies; smoke and the dust that rolls along the ground are two flat tones under an
// ink line, lit cold on the moon's side; sparks are small bright diamonds; a bomb's trail is ink with a violet
// edge. Everything above 1 blooms.
shader_type spatial;
render_mode unshaded, cull_disabled, skip_vertex_transform, shadows_disabled, fog_disabled;

const int FLASH = 0;
const int FIRE = 1;
const int SMOKE = 2;
const int HAZE = 3;
const int SPARK = 4;
const int WISP = 5;
const float TWOS = 12.0;

uniform float now = 0.0;
uniform sampler2D daub : repeat_enable, filter_linear_mipmap;
uniform vec3 hot : source_color = vec3(0.96, 0.92, 1.0);
uniform vec3 flame : source_color = vec3(0.56, 0.34, 1.0);
uniform vec3 cinder : source_color = vec3(0.16, 0.07, 0.42);
uniform vec3 ink : source_color = vec3(0.012, 0.008, 0.03);
uniform vec3 smoke_lit : source_color = vec3(0.36, 0.34, 0.50);
uniform vec3 smoke_shade : source_color = vec3(0.12, 0.10, 0.20);
uniform vec3 rim : source_color = vec3(0.45, 0.95, 1.0);
uniform vec3 moon = vec3(0.4, 0.7, 0.6);
uniform float glare = 2.4;

varying float life;
varying flat int kind;
varying flat float seed;
varying float height;
varying flat vec2 moonward;

void vertex() {
	float age = floor((now - INSTANCE_CUSTOM.x) * TWOS) / TWOS;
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
	float share = kind == FLASH ? 1.4 : kind == FIRE ? 0.62 : kind == SMOKE ? 0.42 : kind == HAZE ? 0.6 : kind == WISP ? 0.4 : 1.0;
	vec2 corner = VERTEX.xy * size * share;
	corner = kind == HAZE ? corner * vec2(1.0, 0.42)
		: vec2(corner.x * cos(roll) - corner.y * sin(roll), corner.x * sin(roll) + corner.y * cos(roll));
	vec3 world = centre + (INV_VIEW_MATRIX * vec4(corner, 0.0, 0.0)).xyz;
	height = dot(world, ground) - COLOR.a;
	VERTEX = (VIEW_MATRIX * vec4(world, 1.0)).xyz;
	vec2 side = (VIEW_MATRIX * vec4(moon, 0.0)).xy;
	side = length(side) > 0.001 ? normalize(side) : vec2(0.0, 1.0);
	moonward = kind == HAZE ? side : vec2(side.x * cos(roll) + side.y * sin(roll), side.y * cos(roll) - side.x * sin(roll));
}

void fragment() {
	vec2 at = (UV - 0.5) * 2.0;
	at.y = -at.y;
	float far = length(at);
	float round_ = atan(at.y, at.x);
	vec3 dabs = texture(daub, at * 0.28 + vec2(seed * 3.1, seed * 5.7)).rgb;
	float tooth = texture(daub, at * 1.1 - vec2(seed * 7.3, seed * 1.9)).g;
	float lumps = 0.78 + 0.08 * sin(round_ * 5.0 + seed * 40.0) + 0.05 * sin(round_ * 9.0 - seed * 23.0) + (dabs.b - 0.5) * 0.3;
	vec3 col = vec3(0.0);
	float edge = lumps;
	float torn = 0.0;
	if (kind == FLASH) {
		float spikes = pow(abs(sin(round_ * 4.5 + seed * 6.0)), 9.0) * (0.55 + 0.45 * sin(round_ * 2.0 + seed * 13.0));
		edge = (0.22 + 0.78 * spikes) * (1.0 - life * 0.5);
		float core = 0.3 * (1.0 - life);
		col = far < core ? hot * glare * 2.0 : far < core + 0.06 ? flame * glare : ink;
	} else if (kind == FIRE) {
		float cools = far * 0.85 + life * 1.05 + (dabs.r - 0.5) * 0.4;
		col = cools < 0.42 ? hot * glare * 1.6 : cools < 0.78 ? flame * glare : cools < 1.05 ? cinder * 1.4 : ink;
		col = far > edge - 0.09 ? ink : col;
		edge *= 1.0 - 0.25 * smoothstep(0.6, 1.0, life);
		torn = smoothstep(0.45, 1.0, life);
	} else if (kind == SMOKE || kind == WISP) {
		float lit = dot(at, moonward) + (dabs.r - 0.5) * 0.35;
		col = mix(smoke_shade, smoke_lit, step(0.05, lit));
		if (kind == WISP) {
			col = mix(ink, flame * glare * 0.8, step(0.55, lit));
		}
		col = far > edge - 0.08 ? ink : col;
		col = mix(col, rim * 1.3, step(edge - 0.14, far) * step(far, edge - 0.08) * step(0.5, lit));
		col = mix(col, flame * glare, (1.0 - smoothstep(0.0, 0.15, life)) * step(far, 0.45));
		torn = smoothstep(kind == SMOKE ? 0.4 : 0.15, 1.0, life);
	} else if (kind == HAZE) {
		col = far > edge - 0.07 ? ink : mix(smoke_shade, smoke_lit * 0.8, step(0.2, dot(at, moonward) + (dabs.r - 0.5) * 0.4));
		edge *= smoothstep(0.0, 0.06, life);
		torn = smoothstep(0.15, 0.9, life);
	} else {
		edge = 1.0 - abs(at.x) * 1.0 - abs(at.y) * 0.25;
		far = 1.0 - edge;
		edge = 1.0;
		col = mix(hot, rim, life) * glare * 1.5;
	}
	// whole shapes go first, the tooth only frays their edges
	if (far > edge || mix(dabs.r, tooth, 0.15) < torn * 0.95 - 0.05 || (kind != FLASH && kind != SPARK && kind != WISP && height < 0.0)) {
		discard;
	}
	ALBEDO = col;
}
