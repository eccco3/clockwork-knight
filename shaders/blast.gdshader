// A puff of a green alchemical blast: a quad that faces the camera and lives out its whole life here, so that
// scripts/blasts.gd writes it once and never touches it again. Its instance says everything about it:
//   its origin              where it was thrown from
//   its basis' x, y, z      its velocity; its size born and dying with the power it hurries to grow by; the
//                           ground's normal where its blast burst
//   its colour              its lift (m/s2), its drag (1/s), its spin (rad/s), and the ground's level along
//                           that normal, below which it fades out instead of cutting into the ground
//   its custom data         the second it is born, the seconds it lasts, its kind, a seed
// Light and cover go out together, premultiplied: fire adds its light, smoke covers what is behind it, and a
// ball of fire turns from the one into the other as it cools.
shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, skip_vertex_transform, shadows_disabled, fog_disabled;

const int FLASH = 0;
const int FIRE = 1;
const int SMOKE = 2;
const int HAZE = 3;
const int SPARK = 4;
const int WISP = 5;

uniform float now = 0.0;
// The air's fog density: puffs thin out with distance as the scene does.
uniform float thins = 0.0;
uniform sampler2D billows : repeat_enable, filter_linear_mipmap;
uniform vec3 hot : source_color = vec3(0.78, 1.0, 0.60);
uniform vec3 flame : source_color = vec3(0.14, 0.92, 0.10);
uniform vec3 ember : source_color = vec3(0.02, 0.30, 0.04);
uniform vec3 soot : source_color = vec3(0.035, 0.075, 0.04);
uniform vec3 fume : source_color = vec3(0.40, 0.58, 0.33);
uniform float glare = 4.5;

varying float life;
varying flat int kind;
varying flat float seed;
varying float height;
varying flat float thin;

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
	vec2 corner = VERTEX.xy * size;
	// haze lies low and wide; everything else turns as it goes
	corner = kind == HAZE ? corner * vec2(1.0, 0.5)
		: vec2(corner.x * cos(roll) - corner.y * sin(roll), corner.x * sin(roll) + corner.y * cos(roll));
	vec3 world = centre + (INV_VIEW_MATRIX * vec4(corner, 0.0, 0.0)).xyz;
	height = dot(world, ground) - COLOR.a;
	VERTEX = (VIEW_MATRIX * vec4(world, 1.0)).xyz;
	thin = exp(-thins * length(VERTEX));
}

void fragment() {
	vec2 at = UV - 0.5;
	float fall = clamp(1.0 - length(at) * 2.0, 0.0, 1.0);
	vec2 own = vec2(seed * 3.1, seed * 5.7);
	float broad = texture(billows, at * 0.55 + own + vec2(0.0, life * 0.12)).r;
	float fine = texture(billows, at * 1.7 - own).r;
	float n = broad * 0.7 + fine * 0.3;
	// nothing of a puff reaches its quad's edge, nor cuts into the ground
	float rim = smoothstep(0.0, 0.14, fall);
	float touch = rim * smoothstep(0.0, 0.3, height);
	vec3 light = vec3(0.0);
	float cover = 0.0;
	if (kind == FLASH) {
		light = hot * glare * 4.0 * fall * fall * (1.0 - life);
	} else if (kind == FIRE) {
		// tongues of fire between rolls of soot: the hot veins shrink as the ball cools
		float roll = smoothstep(0.32, 0.68, n);
		float body = smoothstep(0.0, 0.25, fall - (roll - 0.35) * (0.3 + 0.8 * life)) * touch;
		float heat = clamp((1.25 - life * 1.5) * (0.15 + roll) * (0.35 + 0.85 * fall), 0.0, 1.0);
		cover = body * (1.0 - heat) * smoothstep(0.03, 0.3, life) * (1.0 - smoothstep(0.7, 1.0, life)) * 0.85;
		light = (mix(ember, flame, smoothstep(0.05, 0.5, heat)) * (0.3 + 3.0 * heat * heat) + hot * smoothstep(0.6, 1.0, heat) * 3.0) * glare * body
			+ soot * cover;
	} else if (kind == SMOKE || kind == WISP) {
		float body = smoothstep(0.0, 0.4, fall - (n - 0.25) * (0.5 + 0.7 * life)) * (kind == SMOKE ? touch : rim);
		cover = body * smoothstep(0.0, 0.12, life) * (1.0 - smoothstep(0.45, 1.0, life)) * (kind == SMOKE ? 0.62 : 0.3);
		light = mix(soot, fume, clamp(n * 1.3 - 0.2, 0.0, 1.0)) * cover + flame * body * pow(1.0 - life, 8.0) * (kind == SMOKE ? 0.2 : 0.8);
	} else if (kind == HAZE) {
		float body = smoothstep(0.0, 0.5, fall - (n - 0.3) * 0.6) * touch;
		cover = body * smoothstep(0.0, 0.08, life) * (1.0 - smoothstep(0.45, 1.0, life)) * 0.32;
		light = fume * (0.55 + 0.6 * fine) * cover + flame * 0.07 * body * pow(1.0 - life, 2.0);
	} else {
		light = mix(flame, hot, 0.5) * glare * 3.0 * fall * fall * (1.0 - life * life);
	}
	ALBEDO = light * thin;
	ALPHA = cover * thin;
}
