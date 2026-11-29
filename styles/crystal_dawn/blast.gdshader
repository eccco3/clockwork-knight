// A puff of a green blast as Crystal dawn cuts it: a solid crystal that lives out its whole life here, written
// once by scripts/blasts.gd exactly as shaders/blast.gdshader's header says. Its mesh is a twenty-sided crystal
// with a point standing on each face (UV.x is 1 on the points, UV.y a random number for each face), which each
// kind draws out its own way: the flash a star of long points, fire shards flung along their flight, smoke
// lumps that tumble up and dwindle, the haze low crystals that grow on the ground and sink back, sparks and
// wisps splinters. Nothing fades: every puff swells fast and shrinks away.
shader_type spatial;
render_mode skip_vertex_transform, specular_disabled;

const int FLASH = 0;
const int FIRE = 1;
const int SMOKE = 2;
const int HAZE = 3;
const int SPARK = 4;
const int WISP = 5;
// How far a face's middle stands from the crystal's, its corners standing 1.
const float FACE = 0.7947;

uniform float now = 0.0;
uniform vec3 hot : source_color = vec3(0.90, 1.0, 0.66);
uniform vec3 flame : source_color = vec3(0.42, 0.95, 0.26);
uniform vec3 ember : source_color = vec3(0.08, 0.50, 0.22);
uniform vec3 fume : source_color = vec3(0.50, 0.56, 0.68);
uniform vec3 pool : source_color = vec3(0.56, 0.88, 0.46);

varying vec3 body;
varying vec3 light_out;

vec3 turned(vec3 p, vec3 axis, float angle) {
	return p * cos(angle) + cross(axis, p) * sin(angle) + axis * dot(axis, p) * (1.0 - cos(angle));
}

void vertex() {
	float age = now - INSTANCE_CUSTOM.x;
	float life = age / INSTANCE_CUSTOM.y;
	int kind = int(INSTANCE_CUSTOM.z + 0.5);
	float seed = INSTANCE_CUSTOM.w;
	vec3 velocity = MODEL_MATRIX[0].xyz;
	vec3 grows = MODEL_MATRIX[1].xyz;
	vec3 ground = MODEL_MATRIX[2].xyz;
	float coast = COLOR.g > 0.0 ? (1.0 - exp(-COLOR.g * age)) / COLOR.g : age;
	vec3 centre = MODEL_MATRIX[3].xyz + velocity * coast + vec3(0.0, 0.5 * COLOR.r * age * age, 0.0);
	float size = life < 0.0 || life >= 1.0 ? 0.0 : mix(grows.x, grows.y, 1.0 - pow(1.0 - life, grows.z));
	vec3 flight = velocity * exp(-COLOR.g * age) + vec3(0.0, COLOR.r * age, 0.0);
	vec3 along = length(flight) > 0.001 ? normalize(flight) : vec3(0.0, 1.0, 0.0);
	float heat = 1.0 - life;
	float tone = mix(0.6, 1.25, UV.y);

	float points = 0.0;   // how far the points stand out
	float drawn = 1.0;    // how long it is drawn out along its flight
	float low = 1.0;      // how flat it lies on the ground
	float scale = 1.0;
	float lumps = 0.0;
	body = vec3(0.0);
	light_out = vec3(0.0);
	if (kind == FLASH) {
		points = 0.6 + 2.6 * sin(min(life * 2.2, 1.0) * 3.1416);
		scale = 0.3;
		body = hot * tone;
		light_out = hot * tone * 0.6 * heat;
	} else if (kind == FIRE) {
		points = 0.3 + 1.7 * heat;
		drawn = 1.0 + 1.2 * heat * heat;
		scale = 0.17 * (1.0 - smoothstep(0.55, 1.0, life));
		vec3 fire = mix(mix(ember, flame, smoothstep(0.1, 0.55, heat)), hot, smoothstep(0.75, 1.0, heat));
		body = fire * tone * 0.4;
		light_out = fire * tone * (0.4 + 0.3 * heat);
	} else if (kind == SMOKE) {
		lumps = 0.3;
		scale = 0.13 * (1.0 - smoothstep(0.6, 1.0, life) * smoothstep(0.6, 1.0, life));
		body = mix(ember * 1.4, fume, smoothstep(0.0, 0.22, life)) * tone;
		light_out = flame * 0.6 * pow(heat, 8.0);
	} else if (kind == HAZE) {
		points = 0.5 + 0.5 * sin(seed * 40.0 + UV.y * 20.0);
		low = 0.1;
		scale = 0.17 * smoothstep(0.0, 0.04, life) * (1.0 - smoothstep(0.45, 1.0, life));
		centre -= ground * (dot(centre, ground) - COLOR.a);
		body = mix(pool, ember, 0.3 + 0.5 * life) * tone;
		light_out = pool * 0.35 * heat * heat;
	} else if (kind == SPARK) {
		points = 0.2;
		drawn = 3.5;
		scale = 0.5;
		body = hot;
		light_out = mix(flame, hot, 0.5) * 0.7 * (1.0 - life * life);
	} else {
		lumps = 0.2;
		scale = 0.6 * (1.0 - smoothstep(0.5, 1.0, life));
		body = mix(flame, fume, smoothstep(0.0, 0.5, life)) * tone;
		light_out = flame * 0.6 * pow(heat, 3.0);
	}
	vec3 p = NORMAL * mix(1.0, FACE + points, UV.x);
	p *= 1.0 + lumps * (fract(sin(dot(NORMAL, vec3(12.9, 78.2, 37.7)) + seed * 91.0) * 43758.5) - 0.5);
	vec3 axis = normalize(vec3(sin(seed * 31.0), cos(seed * 17.0), sin(seed * 53.0 + 1.0)));
	p = turned(p, axis, seed * 6.2832 + (COLOR.b + (kind == SMOKE ? 0.6 : 0.0)) * age);
	p += along * dot(p, along) * (drawn - 1.0);
	p -= ground * dot(p, ground) * (1.0 - low);
	VERTEX = (VIEW_MATRIX * vec4(centre + p * size * scale * 0.5, 1.0)).xyz;
}

void fragment() {
	NORMAL = normalize(cross(dFdy(VERTEX), dFdx(VERTEX)));
	ALBEDO = body;
	EMISSION = light_out;
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}

void light() {
	DIFFUSE_LIGHT += smoothstep(-0.2, 0.7, dot(NORMAL, LIGHT)) * ATTENUATION * LIGHT_COLOR / PI;
}
